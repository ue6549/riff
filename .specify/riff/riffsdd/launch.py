"""Interactive launcher for one Claude Code session in a workflow shell step.

- stdin stays as inherited (re-opening it as /dev/tty crashes Claude Code: kqueue EINVAL); stdout/stderr go to the tty device.
- Per-session settings (hook + sandbox) are generated from policy.json; no permission rule is added or changed.
- A stopped session can be continued, in the same stage only and only when the developer says so. Every other session starts fresh.
- On timeout, SIGTERM/SIGHUP or workflow death the whole descendant tree is killed. Nothing is restored or deleted."""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid

from . import policy as pol
from . import questions, scope
from .common import Fail, Feature, git_path, notify

DEFAULT_TIMEOUT = 3300  # seconds; the workflow step timeout must be larger so this watchdog fires first
STAGE_TIMEOUT = {"clarify": 4 * 3600, "plan": 4 * 3600}  # a person answers questions and thinks inside these sessions; their steps allow 6 hours
NAMESPACE = uuid.UUID("6f0b8d52-7f0e-4a73-9f58-0a6c2f5a1d11")
SETTINGS_FLAGS = ("disableAllHooks", "allowManagedHooksOnly")
# Claude Code's names for the general tool names in policy.json. Another agent translates the same names to its own.
CLAUDE_TOOLS = {"read": ("Read",), "write": ("Write", "Edit"), "shell": ("Bash",), "search": ("Glob", "Grep"), "ask": ("AskUserQuestion",),
                "web": ("WebSearch", "WebFetch")}


def session_id(run_id, stage, attempt):
    return str(uuid.uuid5(NAMESPACE, "%s:%s:%d" % (run_id, stage, attempt)))


def next_attempt(root, run_id, stage):
    attempts = [e.get("attempt", 0) for e in iter_evidence(root) if e.get("run_id") == run_id and e.get("stage") == stage]
    return (max(attempts) if attempts else 0) + 1


def iter_evidence(root):
    d = scope.sessions_dir(root)
    for name in sorted(os.listdir(d)):
        if name.endswith(".json") and not name.endswith(".settings.json"):
            try:
                with open(os.path.join(d, name)) as handle:
                    yield json.load(handle)
            except (OSError, ValueError):
                continue


def latest_evidence(root, run_id, stage):
    found = [e for e in iter_evidence(root) if e.get("run_id") == run_id and e.get("stage") == stage]
    return max(found, key=lambda e: e.get("attempt", 0)) if found else None


def ended_normally(ev):
    """A session the launcher saw through to the end: not interrupted, not terminated, exit code 0."""
    return ev.get("status") == "ended" and ev.get("termination") == "exited" and ev.get("exit_code") == 0


def reviewed(root, feature_id):
    """Whether a Clarify session of this feature ended normally since its last Specify session, that is, since the spec was written.
    Read from the session records, which live in this clone only: on another computer the answer is no, and Clarify runs once more."""
    mine = [e for e in iter_evidence(root) if e.get("feature") == feature_id]
    written = max((e.get("started_at", 0) for e in mine if e.get("stage") == "specify"), default=0)
    return any(e.get("stage") == "clarify" and ended_normally(e) and e.get("started_at", 0) > written for e in mine)


def stopped_sessions(root, feature_id, stages=None):
    """Sessions of this feature (of these stages) that did not end normally, oldest first: what was said only in their chat may be lost."""
    mine = [e for e in iter_evidence(root) if e.get("feature") == feature_id and (stages is None or e.get("stage") in stages)]
    return sorted((e for e in mine if not ended_normally(e)), key=lambda e: e.get("started_at", 0))


def stopped_last(root, feature_id, stage):
    """The last session of this stage and feature, if it was stopped. Only that one can be continued."""
    mine = sorted((e for e in iter_evidence(root) if e.get("feature") == feature_id and e.get("stage") == stage), key=lambda e: e.get("started_at", 0))
    return mine[-1] if mine and not ended_normally(mine[-1]) else None


def why_stopped(ev):
    if ev.get("status") != "ended":
        return "no end was recorded"
    if ev.get("termination") == "timeout":
        return "it reached its time limit"
    if ev.get("termination") != "exited":
        return "the terminal or the workflow was closed"
    return "the agent ended with error code %s" % ev.get("exit_code")


def when(ev):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ev.get("started_at", 0)))


def stopped_note(root, feature_id):
    """For the next session's opening message: the session just before it was stopped. Empty when it ended normally."""
    mine = sorted((e for e in iter_evidence(root) if e.get("feature") == feature_id), key=lambda e: e.get("started_at", 0))
    if not mine or ended_normally(mine[-1]):
        return ""
    last = mine[-1]
    return ("The session before this one (%s, started %s) was stopped: %s. Before anything else, look in the documents for questions that "
            "are still open and doubts written there, and raise them with me." % (last.get("stage"), when(last), why_stopped(last)))


def continue_note(ev):
    """The opening message of a continued session, under the stage's command."""
    return ("This chat was stopped (%s) and you are now continuing it. Before anything else, read your documents again: they may have "
            "changed since, so do not rely on what you remember of them." % why_stopped(ev))


def chat_file(sid):
    """Claude Code's record of a chat, or None. Claude Code deletes old ones after a while."""
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    found = glob.glob(os.path.join(base, "projects", "*", sid + ".jsonl"))
    return found[0] if found else None


def choose_continue(root, stage, feature_id, say, stdin=None):
    """The stopped session to continue, or None to start fresh. Asked only when the last session of this stage and feature was stopped."""
    ev = stopped_last(root, feature_id, stage)
    if ev is None:
        return None
    say("\n[riff] The last %s session of this feature was stopped (started %s: %s).\n" % (stage, when(ev), why_stopped(ev)))
    if not chat_file(ev["session"]):
        say("[riff] Its chat no longer exists, so this session starts fresh from the files.\n")
        return None
    while True:
        say("Choose [1] continue the old chat (suggested)   [2] start fresh from the files: ")
        line = (stdin or sys.stdin).readline()
        if not line or line.strip() == "2":
            return None
        if line.strip() == "1":
            return ev


def hook_command(root):
    return "env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=%s %s -B -m riffsdd hook" % (shell_quote(os.path.join(root, ".specify", "riff")), shell_quote(sys.executable))


def shell_quote(text):
    return "'" + text.replace("'", "'\\''") + "'"


def build_settings(root, stage, feature, policy):
    """Per-session settings for `claude --settings`, generated from the one stage policy. Permissions are not touched.
    1. Native sandbox: denyWrite for every repository path the stage may not write (Bash and every subprocess; no command parsing).
    2. A small hook for the Write/Edit tools: the allowlist that native rules cannot express (see hook.py).
    3. Switches for what `--tools` in guard_args does not reach, or says twice: no claude.ai connectors, no artifact publishing, no built-in
       `easel` plugin, no advisor model.
    4. No auto memory: what Claude Code remembers from earlier sessions is not part of the repository, and a session uses only the repository."""
    sp = pol.StagePolicy(policy, stage, feature.rel)
    return {"hooks": {"PreToolUse": [{"matcher": "Write|Edit|MultiEdit|NotebookEdit",
                                       "hooks": [{"type": "command", "command": hook_command(root)}]}]},
            "disableClaudeAiConnectors": True,
            "enableArtifact": False,
            "enabledPlugins": {"cc-plugin-easel@builtin": False},
            "env": {"CLAUDE_CODE_DISABLE_ADVISOR_TOOL": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
            "sandbox": {"enabled": True, "allowUnsandboxedCommands": False, "filesystem": {"denyWrite": sp.sandbox_deny_paths(root)}}}


def disallowed_tools(root, stage, feature, policy):
    """Native deny rules passed on the command line (`--disallowedTools`) for the Edit/Write tools on every path the stage may not write.
    Measured on Claude Code 2.1.323: the same rules inside a settings file were not enforced for the file tools; the command-line flag is."""
    return [pol.edit_rule(root, p) for p in pol.StagePolicy(policy, stage, feature.rel).sandbox_deny_paths(root)]


def sandbox_available():
    """The sandbox denyWrite list only protects Bash writes where the OS sandbox exists (macOS Seatbelt, Linux bubblewrap)."""
    if sys.platform == "darwin":
        return os.path.exists("/usr/bin/sandbox-exec")
    if sys.platform.startswith("linux"):
        return shutil.which("bwrap") is not None
    return False


def static_checks():
    """Fail closed when the guard cannot be active: OS sandbox missing, or hooks visibly disabled in settings we can read."""
    if not sandbox_available():
        raise Fail("OS sandbox unavailable", "this platform has no supported sandbox (macOS sandbox-exec or Linux bwrap), so Bash writes could not be confined",
                   None, "Governed sessions do not start without it. Use a supported machine.")
    home = os.path.expanduser("~")
    for path in (os.path.join(home, ".claude", "settings.json"), os.path.join(home, ".claude", "settings.local.json")):
        try:
            with open(path) as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            continue
        for flag in SETTINGS_FLAGS:
            if data.get(flag):
                raise Fail("runtime guard disabled", "%s sets %s, so the PreToolUse guard would not run" % (path, flag), [path],
                           "Remove the setting for governed sessions; the workflow will not start without the guard.")


def selftest_hook(root, settings, stage, feature, sid):
    """Run the configured hook command with one denied and one allowed write. Raises Fail if it does not behave."""
    command = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    env = dict(os.environ, RIFF_ROOT=root, RIFF_STAGE=stage, RIFF_FEATURE=feature.id, RIFF_SESSION=sid + "-selftest")
    allowed = os.path.join(root, feature.rel, {"plan": "plan.md", "tasks": "tasks.md", "analyze": "analysis.md"}.get(stage, "spec.md"))
    probes = [(os.path.join(root, "AGENTS.md"), True), (allowed, False)]
    for target, expect_deny in probes:
        payload = {"tool_name": "Write", "tool_input": {"file_path": target}, "cwd": root}
        proc = subprocess.run(command, shell=True, input=json.dumps(payload), capture_output=True, text=True, env=env, cwd=root)
        try:
            denied = json.loads(proc.stdout or "{}").get("hookSpecificOutput", {}).get("permissionDecision") == "deny"
        except ValueError:
            denied = None
        if denied is None or denied != expect_deny:
            raise Fail("runtime guard self-test failed", "the hook command gave %r for a write to %s (expected %s). stderr: %s" % (proc.stdout[:120], os.path.relpath(target, root), "deny" if expect_deny else "allow", proc.stderr.strip()[:120]),
                       [".specify/riff"], "Fix the guard (python3 -m riffsdd hook) before starting a governed session. The session was not started.")
    try:
        os.remove(os.path.join(scope.sessions_dir(root), sid + "-selftest.hooklog"))
    except OSError:
        pass


def descendants(pid):
    proc = subprocess.run(["ps", "-axo", "pid=,ppid="], capture_output=True, text=True)
    children = {}
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) == 2:
            children.setdefault(int(parts[1]), []).append(int(parts[0]))
    out, stack = [], [pid]
    while stack:
        for child in children.get(stack.pop(), []):
            out.append(child)
            stack.append(child)
    return out


def kill_tree(pid, grace=3.0):
    """Terminate `pid` and every descendant (found before and after the first signal). Returns survivors."""
    seen = set(descendants(pid)) | {pid}
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for target in sorted(seen, reverse=True):
            try:
                os.kill(target, sig)
            except (ProcessLookupError, PermissionError):
                pass
        deadline = time.time() + (grace if sig == signal.SIGTERM else 1.0)
        while time.time() < deadline and any(_alive(t) for t in seen):
            time.sleep(0.1)
        seen |= set(descendants(pid))
        if not any(_alive(t) for t in seen):
            return []
    return [t for t in seen if _alive(t)]


def _alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    proc = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True)
    return bool(proc.stdout.strip()) and not proc.stdout.strip().startswith("Z")


def tool_use_count(sid, root=None):
    """Diagnostic only: unique Write/Edit/Bash tool calls in Claude's transcript for this session, de-duplicated by tool_use id
    (None if the transcript is not found). Claude also logs request records that replay earlier calls; those are not new calls.
    A continued chat starts as a copy, so its count includes the calls of the chat it continues."""
    path = chat_file(sid)
    if not path:
        return None
    ids = set()
    with open(path) as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            content = (record.get("message") or {}).get("content") if record.get("type") == "assistant" else None
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_use" and block.get("name") in ("Write", "Edit", "MultiEdit", "NotebookEdit", "Bash"):
                    ids.add(block.get("id"))
    return len(ids)


STAGE_PERSONA = {
    "specify": "You are a requirements analyst defining what must be delivered. Skill: /speckit-specify.",
    "clarify": "You are a requirements analyst. You find what is unclear, missing, contradictory or wrongly assumed in the requirements, "
               "and settle it with the developer. Skill: /speckit-clarify.",
    "plan": "You are a software architect and test architect producing the plan, research and test plan. Skill: /speckit-plan.",
    "tasks": "You are an engineering lead turning the approved requirements, plan and test plan into an ordered task list an executor can follow without redesign. Skill: /speckit-tasks.",
    "analyze": "You are an independent engineering reviewer assessing the requirements, plan, test plan and tasks together, writing only your analysis. Skill: /speckit-analyze.",
}


APPROVAL_RULE = "Never write an Approval line or field into any document: approval is recorded only by the workflow."
WRITING_RULE = ("WRITING. Write for a smart reader who is new to this work and whose first language is not English. Use everyday words and short, "
                "complete sentences. Explain technical words. When you ask me to decide, give a small example and say what each option means. "
                "The first time you mention an ID in a message or section, give its meaning: `OD-003 (what an empty list shows)`. End your final "
                "message with a list of every ID you mentioned and its one-line meaning. Never ask me about an ID without explaining it.")


ATTENTION_RULE = ("NOTHING STAYS ONLY IN THE CHAT. A session can be stopped at any moment, and the next one knows only the files. Before you ask me a "
                  "question, write it in your document as open. When you change your mind about a decision, write that in the document before you tell "
                  "or ask me. If a script that the step needs fails, never work around it silently: tell me, and write what failed and what you did "
                  "instead under `Needs your attention`. Any other command that fails or is refused goes there only if it changed the result or left "
                  "something unchecked; if you read the same file another way, do not list it.\n"
                  "`Needs your attention` is at the top of your document (the plan's list also covers the test plan). It holds only what could change my "
                  "decision, and what went wrong in this session, such as a failed script or a check that could not run. Most important first. For each: "
                  "what it is, why it matters, what I can do. Do not repeat a decision I already made. Write `None` if there is nothing.")


def system_prompt(stage, feature, sid, run_id):
    return ("RIFF GOVERNED SESSION. Stage: %s. Feature: %s (directory %s). Session id: %s. Workflow run: %s.\n"
            "A deterministic workflow started this session. It owns progression and human approval; you never approve a gate and never create tags or commits. "
            "Write only the files the stage permits; runtime permissions deny other writes, and a denial is final (do not look for another way). "
            "Do not edit approval records, workflow state, skills, templates, scripts or product source. Do not run git commands that change state. "
            "Read files with your file-reading tool, not with shell commands such as sed. "
            "%s\n%s\n\n%s\n\n%s"
            % (stage, feature.id, feature.rel, sid, run_id, APPROVAL_RULE, STAGE_PERSONA[stage], ATTENTION_RULE, WRITING_RULE)
            + ("\n\n" + questions.prompt_text() if stage in questions.STAGES else ""))


FEEDBACK_INTRO = {
    "clarify": "Feedback awaiting clarification (from plan.md, tasks.md or analysis.md; discovered by script):",
    "plan": "Feedback from later stages awaiting a design or verification decision (from tasks.md or analysis.md; discovered by script):",
    "tasks": "Analysis findings assigned to the task list (from analysis.md; discovered by script):",
}


PROBLEM_INTRO = "The workflow's script checks found this wrong or unfinished in the documents. Fix exactly this, then say so:"


def initial_prompt(stage, feature, description, feedback_text, problems=(), stopped=""):
    extra = ("\n\n" + stopped) if stopped else ""
    extra += ("\n\n" + FEEDBACK_INTRO[stage] + "\n" + feedback_text) if feedback_text and stage in FEEDBACK_INTRO else ""
    if problems:
        extra += "\n\n" + PROBLEM_INTRO + "\n" + "\n".join("- " + p for p in problems[:12])
    if stage == "specify":
        return ("/speckit-specify %s\n\n(The feature %s is already initialized by the workflow; do not run create-new-feature. Fill its spec.md and requirements checklist.)%s"
                % (description, feature.id, extra))
    return "/speckit-%s (feature %s)%s" % (stage, feature.id, extra)


def claude_tools(policy, stage):
    """The built-in tools Claude Code may offer in this stage. A missing, empty or unknown list stops the launch."""
    names = policy["stages"][stage].get("tools")
    if not names or any(n not in CLAUDE_TOOLS for n in names):
        raise Fail("stage tools unreadable", "policy.json gives stage %r the tools %r; use one or more of: %s" % (stage, names, ", ".join(CLAUDE_TOOLS)),
                   [pol.POLICY_PATH], "Restore .specify/riff/policy.json from version control.")
    return [tool for name in names for tool in CLAUDE_TOOLS[name]]


def guard_args(exe, settings_path, root, stage, feature, policy):
    """`claude` and the flags that confine it, shared by governed sessions and tests/live_guard.py. Only the stage's built-in tools are offered
    (`--tools`). That flag does not cover MCP tools: no MCP server is loaded (`--strict-mcp-config` with no `--mcp-config`), and `mcp__*` is
    denied for any server that flag still loads."""
    denied = disallowed_tools(root, stage, feature, policy) + ["mcp__*"]
    return [exe, "--settings", settings_path, "--tools=" + ",".join(claude_tools(policy, stage)),
            "--strict-mcp-config", "--disallowedTools=" + ",".join(denied)]


def continue_args(old_sid):
    """Open an earlier chat as a copy under this session's new id (`--session-id`), so the earlier chat and its record stay as they were.
    The earlier chat brings only its messages; the guard flags and settings are the ones on this command line. Its system prompt is the
    exception: Claude Code records it with the chat and would reuse the old one, so recording is switched off."""
    return ["--resume", old_sid, "--fork-session", "--system-prompt-snapshot", "off"]


def session_args(exe, settings_path, root, stage, feature, policy, sid, run_id, description, feedback_text, problems=(), stopped="", resume=""):
    """The complete command for one governed session. `resume` is the id of a stopped session whose chat this one continues."""
    return guard_args(exe, settings_path, root, stage, feature, policy) + (continue_args(resume) if resume else []) + [
        "--session-id", sid, "--name", "riff-%s-%s" % (stage, feature.id), "--append-system-prompt", system_prompt(stage, feature, sid, run_id),
        initial_prompt(stage, feature, description, feedback_text, problems, stopped)]


def session_limit(stage, timeout=None):
    """Seconds one session may run. `RIFF_SESSION_TIMEOUT` replaces the limit of every stage."""
    return int(timeout or os.environ.get("RIFF_SESSION_TIMEOUT") or STAGE_TIMEOUT.get(stage, DEFAULT_TIMEOUT))


def launch(root, stage, feature, run_id, description="", feedback_text="", timeout=None, claude="claude", problems=(), note=""):
    from .common import current_branch
    policy = pol.load_policy()
    if not sys.stdin.isatty():
        raise Fail("no terminal", "stdin is not a terminal; an interactive Claude Code session needs one", None,
                   "Run the workflow from a real terminal: specify workflow run <id> ...")
    try:
        tty_path = os.ttyname(0)
    except OSError as exc:
        raise Fail("no terminal", "cannot name the controlling terminal (%s)" % exc)
    exe = shutil.which(claude)
    if not exe:
        raise Fail("claude not found", "`%s` is not on PATH" % claude, None, "Install Claude Code or fix PATH, then resume the workflow.")
    static_checks()
    attempt = next_attempt(root, run_id, stage)
    sid = session_id(run_id, stage, attempt)
    settings = build_settings(root, stage, feature, policy)
    settings_path = os.path.join(scope.sessions_dir(root), sid + ".settings.json")
    with open(settings_path, "w") as handle:
        json.dump(settings, handle, indent=1)
    selftest_hook(root, settings, stage, feature, sid)
    tty = open(tty_path, "w")

    def say(text):
        tty.write(text)
        tty.flush()
    if note:
        say("\n[riff] %s" % note)
    old = choose_continue(root, stage, feature.id, say)
    before = scope.snapshot(root)
    stopped = stopped_note(root, feature.id)  # read before this session's own record exists
    limit = session_limit(stage, timeout)
    evidence = {"session": sid, "run_id": run_id, "stage": stage, "attempt": attempt, "feature": feature.id, "started_at": time.time(),
                "status": "started", "timeout": limit, "before": before, "branch": current_branch(root)}
    if old:
        evidence["continued_from"] = old["session"]
    scope.save(root, sid, evidence)
    env = dict(os.environ, RIFF_ROOT=root, RIFF_STAGE=stage, RIFF_FEATURE=feature.id, RIFF_SESSION=sid, RIFF_RUN_ID=run_id,
               SPECIFY_FEATURE_DIRECTORY=feature.rel, SPECIFY_FEATURE_NO_PERSIST="1")
    say("\n[riff] %s %s session | feature %s | workflow run %s | session %s (attempt %d). Type /exit when the agent says it is finished.\n"
        % ("continuing the old chat in a" if old else "starting", stage, feature.id, run_id, sid[:8], attempt))
    state = {"reason": None}
    start = time.time()

    def run(resume, opening):
        """One `claude` process under the guard, watched until it ends."""
        args = session_args(exe, settings_path, root, stage, feature, policy, sid, run_id, description, feedback_text, problems, opening, resume)
        child = subprocess.Popen(args, stdin=None, stdout=tty, stderr=tty, cwd=root, env=env,
                                 preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))
        parent = os.getppid()
        # A guardian in its own session outlives a SIGKILLed launcher and then stops the agent tree (no orphaned agent).
        subprocess.Popen([sys.executable, "-B", "-m", "riffsdd", "guard", str(os.getpid()), str(child.pid)], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                         env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=os.path.join(root, ".specify", "riff")))

        def stop(reason):
            if state["reason"] is None:
                state["reason"] = reason
                kill_tree(child.pid)

        def on_signal(signum, _frame):
            stop("signal-%s" % signal.Signals(signum).name)

        for sig in (signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, on_signal)
        signal.signal(signal.SIGINT, signal.SIG_IGN)  # Ctrl-C belongs to Claude Code's prompt, not to the launcher

        def watchdog():
            while child.poll() is None:
                if time.time() - start > limit:
                    stop("timeout")
                elif os.getppid() != parent:
                    stop("workflow-process-died")
                time.sleep(1)
        threading.Thread(target=watchdog, daemon=True).start()
        return child, child.wait()

    child, code = run(old["session"] if old else "", continue_note(old) if old else stopped)
    # An old chat that cannot be opened ends `claude` with an error before this session has a chat of its own.
    if old and code != 0 and not state["reason"] and not chat_file(sid):
        say("\n[riff] The old chat could not be opened. Starting fresh from the files.\n")
        evidence["chat_not_opened"] = evidence.pop("continued_from")
        scope.save(root, sid, evidence)
        child, code = run("", stopped)
    survivors = descendants(child.pid) if state["reason"] else []
    after = scope.snapshot(root)
    logpath = os.path.join(scope.sessions_dir(root), sid + ".hooklog")
    entries = []
    if os.path.isfile(logpath):
        with open(logpath) as handle:
            entries = [json.loads(line) for line in handle if line.strip()]
    evidence.update({"status": "ended", "ended_at": time.time(), "exit_code": code, "termination": state["reason"] or "exited",
                     "after": after, "hook_calls": len(entries), "hook_denials": sum(1 for e in entries if e.get("decision") == "deny"),
                     "transcript_tool_calls": tool_use_count(sid, root)})
    scope.save(root, sid, evidence)
    tty.write("\n[riff] session %s ended: exit=%s termination=%s hook calls=%d denied=%d | feature %s | workflow run %s\n" % (sid[:8], code, evidence["termination"], evidence["hook_calls"], evidence["hook_denials"], feature.id, run_id))
    tty.flush()
    if state["reason"]:
        raise Fail("session was terminated", "the session ended by %s after %ds; the whole process tree was stopped" % (state["reason"], time.time() - start), None,
                   "Your files were not changed or restored. Run `specify workflow resume %s` to go on (you are asked whether to continue this chat or "
                   "start fresh), or fix the cause first." % run_id)
    if code != 0:
        raise Fail("agent exited with an error", "claude exited with code %s" % code, None, "Check the session output above, then run `specify workflow resume %s`." % run_id)
    return evidence


def guard(launcher_pid, child_pid):
    """Guardian loop: when the launcher dies while the agent still runs, kill the agent's process tree."""
    while _alive(child_pid):
        if not _alive(launcher_pid):
            kill_tree(child_pid)
            return 0
        time.sleep(0.5)
    return 0
