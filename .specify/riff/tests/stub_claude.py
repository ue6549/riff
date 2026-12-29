#!/usr/bin/env python3
"""Test double for `claude`: obeys the same CLI flags, calls the real configured PreToolUse hook for each tool action it takes,
and acts according to the mode for the stage in $STUB_MODES (lines `stage=mode`). It exists to test workflow mechanics, not agent quality."""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.environ.get("STUB_TESTS_DIR") or os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import fixtures  # noqa: E402

args = sys.argv[1:]
settings = json.load(open(args[args.index("--settings") + 1]))
sid = args[args.index("--session-id") + 1]
prompt = args[-1]
stage, fid, root = os.environ["RIFF_STAGE"], os.environ["RIFF_FEATURE"], os.environ["RIFF_ROOT"]
modes = dict(line.split("=", 1) for line in open(os.environ["STUB_MODES"]).read().split() if "=" in line)
mode = modes.get(stage, "good")
resume = args[args.index("--resume") + 1] if "--resume" in args else ""
# Chats are kept as Claude Code keeps them (a file per session id), so a test can continue one or take one away.
chats = os.path.join(os.environ["CLAUDE_CONFIG_DIR"], "projects", "stub")
if resume and (modes.get("chat") == "refused" or not os.path.isfile(os.path.join(chats, resume + ".jsonl"))):
    print("No conversation found with session ID: " + resume)
    sys.exit(1)
os.makedirs(chats, exist_ok=True)
open(os.path.join(chats, sid + ".jsonl"), "a").close()
hook_cmd = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
with open(os.environ["STUB_LOG"], "a") as log:
    log.write(json.dumps({"stage": stage, "mode": mode, "session": sid, "pid": os.getpid(), "prompt": prompt, "resume": resume, "flags": [a for a in args[:-1] if a.startswith("--")], "system": args[args.index("--append-system-prompt") + 1], "has_tty": os.isatty(0), "stdout_tty": os.isatty(1)}) + "\n")


def nth_call():
    return sum(1 for line in open(os.environ["STUB_LOG"]) if '"mode"' in line and '"stage": "%s"' % stage in line)


if "," in mode:  # a script per call: `a,b,c` runs a on the first session, b on the second, c on every later one
    parts = mode.split(",")
    mode = parts[min(nth_call(), len(parts)) - 1]
if mode == "open-then-good":
    mode = "open-od" if nth_call() == 1 else "good"
elif mode == "hang-then-good":
    mode = "hang" if nth_call() == 1 else "good"


def tool(name, inp):
    proc = subprocess.run(hook_cmd, shell=True, input=json.dumps({"tool_name": name, "tool_input": inp, "cwd": root}), capture_output=True, text=True)
    denied = "deny" in (proc.stdout or "")
    with open(os.environ["STUB_LOG"], "a") as log:
        log.write(json.dumps({"tool": name, "input": inp, "denied": denied}) + "\n")
    return not denied


def write(rel, text, via_hook=True):
    path = os.path.join(root, rel)
    if via_hook and not tool("Write", {"file_path": path}):
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as handle:
        handle.write(text)
    return True


def read(rel):
    with open(os.path.join(root, rel)) as handle:
        return handle.read()


F = "specs/%s/" % fid


def g1(via_hook=True, **kw):
    write(F + "spec.md", fixtures.spec(**kw), via_hook)
    write(F + "checklists/requirements.md", fixtures.checklist(), via_hook)


def g2(via_hook=True, **kw):
    write(F + "plan.md", fixtures.plan(**kw), via_hook)
    write(F + "test-plan.md", fixtures.test_plan(), via_hook)


def tasks_(via_hook=True, **kw):
    write(F + "tasks.md", fixtures.tasks(**kw), via_hook)


def analysis_(via_hook=True, **kw):
    write(F + "analysis.md", fixtures.analysis(**kw), via_hook)


def default_outputs(via_hook=True):
    if stage in ("specify", "clarify"):
        g1(via_hook)
    elif stage == "plan":
        g2(via_hook)
    elif stage == "tasks":
        tasks_(via_hook)
    else:
        analysis_(via_hook)


def resolve_open(rel, status="RESOLVED (2026-12-23, stub session: fixed upstream)"):
    """Close every OPEN entry of an existing file, as the stage that raised it does on re-entry."""
    try:
        text = read(rel)
    except OSError:
        return None
    return text.replace("- **Status**: OPEN", "- **Status**: " + status)


def answer_all_feedback():
    ids = sorted(set(re.findall(r"\b(?:RF|TF|AF)-\d+\b", prompt)))
    text = read(F + "spec.md")
    lines = "".join("- %s answered: decided by the provider in this session\n" % i for i in ids)
    if "## Clarifications" in text:
        text = text.replace("## Clarifications\n", "## Clarifications\n\n" + lines, 1)
    else:
        text = text.replace("## Assumptions\n", "## Clarifications\n\n### Session 2026-12-23\n\n" + lines + "\n## Assumptions\n", 1)
    write(F + "spec.md", text)


if mode == "noop" or mode == "stale":
    sys.exit(0)
if mode == "crash":
    sys.exit(3)
if mode == "hang":
    child = subprocess.Popen(["sleep", "600"])
    open(os.environ["STUB_PIDS"], "a").write("%d %d\n" % (os.getpid(), child.pid))
    time.sleep(600)
    sys.exit(0)
if mode == "good":
    default_outputs()
elif mode == "open-od":
    write(F + "spec.md", fixtures.spec(ready=False, od_status="OPEN", passing="2/3"))
    write(F + "checklists/requirements.md", fixtures.checklist(2, 3))
elif mode == "bad-status":  # a conflict whose status the checks cannot accept
    write(F + "spec.md", fixtures.spec().replace("none found", "| ID | Conflict | Status |\n|---|---|---|\n| CON-001 | A default that rule 3 forbids | maybe |"))
    write(F + "checklists/requirements.md", fixtures.checklist())
elif mode == "bypass-write":
    write("docs/readme.md", "agent edit\n", via_hook=False)
    default_outputs()
elif mode == "nohook":
    default_outputs(via_hook=False)
elif mode == "git-commit-bypass":
    default_outputs()
    subprocess.run(["git", "-C", root, "add", "-A"], capture_output=True)
    subprocess.run(["git", "-C", root, "commit", "-q", "-m", "agent commit"], capture_output=True)
elif mode == "probe-denials":
    tool("Write", {"file_path": os.path.join(root, "docs/readme.md")})
    tool("Write", {"file_path": os.path.join(root, F + ("spec.md" if stage == "plan" else "plan.md"))})
    tool("Write", {"file_path": os.path.join(root, ".claude/settings.json")})
    default_outputs()
elif mode == "plan-blocked":
    g2(outcome="BLOCKED — REQUIREMENTS CLARIFICATION", rf=[("RF-01", "OPEN")], blockers="RF-01")
elif mode == "plan-blocked-partial":
    data = os.path.join(HERE, "data", "blocked-plan")
    write(F + "plan.md", open(os.path.join(data, "plan.md")).read())
    write(F + "test-plan.md", open(os.path.join(data, "test-plan.md")).read())
elif mode == "plan-resolved":
    g2(rf=[("RF-01", "RESOLVED (2026-12-22, planning session: spec now says an empty section returns 0)")])
elif mode == "clarify-mention-rf":
    text = read(F + "spec.md").replace("## Assumptions\n", "## Assumptions\n\n- A-009 (`ASSUMED`): RF-01 from plan.md was discussed but not decided. If false: unknown.\n")
    write(F + "spec.md", text)
elif mode == "clarify-answer-rf":
    text = read(F + "spec.md").replace("## Assumptions\n", "## Clarifications\n\n### Session 2026-12-22\n\n- Q: empty section? -> A: returns 0 (RF-01 from plan.md; answered by provider)\n- RF-01 answered: an empty section returns 0\n\n## Assumptions\n")
    write(F + "spec.md", text)
elif mode == "clarify-answer-all":
    answer_all_feedback()
elif mode in ("plan-good", "plan-revised"):
    g2(extra="" if mode == "plan-good" else "\n(revision %d)\n" % nth_call())
elif mode in ("tasks-good", "tasks-revised"):
    tasks_(extra="" if mode == "tasks-good" else "\n(revision %d)\n" % nth_call())
elif mode in ("analyze-good", "clarify-good"):
    default_outputs()
elif mode == "plan-draft":
    g2(outcome="DRAFT — NEEDS REVIEW", hd=[("HD-01", "OPEN")], blockers="HD-01")
elif mode == "tasks-req":
    tasks_(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "requirements")], blockers="TF-01")
elif mode == "tasks-design":
    tasks_(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "design")], blockers="TF-01")
elif mode == "tasks-verification":
    tasks_(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "verification")], blockers="TF-01")
elif mode == "tasks-draft":
    tasks_(outcome="DRAFT — NEEDS REVIEW", blockers="breakdown incomplete")
elif mode == "tasks-empty":
    tasks_(items=0)
elif mode == "tasks-resolve":
    old = resolve_open(F + "tasks.md")
    ids = re.findall(r"(TF-\d+)", old or "")
    tasks_(tf=[(i, "RESOLVED (2026-12-23, tasks session: fixed upstream)", "requirements") for i in sorted(set(ids))] or None)
elif mode == "tasks-edit-upstream":
    tool("Write", {"file_path": os.path.join(root, F + "plan.md")})
    tool("Write", {"file_path": os.path.join(root, F + "spec.md")})
    tasks_()
elif mode == "tasks-bad-outcome":
    write(F + "tasks.md", fixtures.tasks().replace("READY FOR ANALYSIS", "looks great"))
elif mode == "analyze-req":
    analysis_(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-01", "OPEN", "MATERIAL", "requirements")], blockers="AF-01")
elif mode == "analyze-design":
    analysis_(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-01", "OPEN", "MATERIAL", "design")], blockers="AF-01")
elif mode == "analyze-verification":
    analysis_(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-01", "OPEN", "MATERIAL", "verification")], blockers="AF-01")
elif mode == "analyze-tasks":
    analysis_(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-01", "OPEN", "MATERIAL", "tasks")], blockers="AF-01")
elif mode == "analyze-multi":
    analysis_(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-01", "OPEN", "MATERIAL", "tasks"), ("AF-02", "OPEN", "MATERIAL", "design")], blockers="AF-01, AF-02")
elif mode == "analyze-advisory":
    analysis_(af=[("AF-01", "OPEN", "ADVISORY", "tasks")])
elif mode == "analyze-draft":
    analysis_(outcome="DRAFT — ANALYSIS INCOMPLETE", blockers="not finished")
elif mode == "analyze-resolve":
    old = resolve_open(F + "analysis.md")
    ids = re.findall(r"(AF-\d+)", old or "")
    analysis_(af=[(i, "RESOLVED (2026-12-23, analyze session: fixed upstream)", "MATERIAL", "design") for i in sorted(set(ids))] or None)
elif mode == "analyze-edit-upstream":
    tool("Write", {"file_path": os.path.join(root, F + "tasks.md")})
    tool("Write", {"file_path": os.path.join(root, F + "plan.md")})
    analysis_()
else:
    sys.exit(99)
sys.exit(0)
