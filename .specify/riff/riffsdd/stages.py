"""Stage operations used by the workflows: preflight, feature init, routing, post-session checks, validation gates."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess

from . import approval, docs, explain, launch, records, scope, validate
from . import policy as pol
from .common import FEATURE_ID_RE, Fail, Feature, current_branch, git, git_path

SCRIPTS = (".specify/scripts/bash/check-prerequisites.sh", ".specify/scripts/bash/create-new-feature.sh",
           ".specify/scripts/bash/setup-plan.sh", ".specify/scripts/bash/resolve-template.sh")
SKILLS = {"specify": ".claude/skills/speckit-specify/SKILL.md", "clarify": ".claude/skills/speckit-clarify/SKILL.md", "plan": ".claude/skills/speckit-plan/SKILL.md",
          "tasks": ".claude/skills/speckit-tasks/SKILL.md", "analyze": ".claude/skills/speckit-analyze/SKILL.md"}
GATE_OF_STAGE = {"requirements": "g1", "design": "g2", "verification": "g2", "tasks": "g3"}
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")


def _run_script(root, rel, args, env_extra=None):
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        raise Fail("Spec Kit script missing", "%s does not exist" % rel, [rel], "Restore .specify/scripts from version control; do not continue.")
    env = dict(os.environ, SPECIFY_FEATURE_NO_PERSIST="1")
    env.update(env_extra or {})
    proc = subprocess.run(["bash", path] + args, cwd=root, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        raise Fail("Spec Kit script failed", "%s %s exited %d: %s" % (rel, " ".join(args), proc.returncode, (proc.stderr.strip() or proc.stdout.strip())[:400]), [rel],
                   "Fix the cause shown, then resume the workflow. The workflow does not fall back to feature.json or guess a path.")
    return proc


def common_preflight(root, stages):
    branch = current_branch(root)
    if not branch or branch in approval.PROTECTED_BRANCHES:
        raise Fail("unsafe branch", "current branch is %r; governed work never runs on a protected or detached branch" % (branch or "detached HEAD"), None,
                   "Switch to a feature branch yourself (git switch -c <name>), then run the workflow again.")
    missing = [t for t in ("git", "python3", "bash") if not shutil.which(t)]
    if missing:
        raise Fail("required tool missing", "not on PATH: " + ", ".join(missing))
    if not shutil.which("claude"):
        raise Fail("required tool missing", "`claude` is not on PATH", None, "Install Claude Code or fix PATH.")
    approval.approver_name(root)  # an approval names who approved; without a name the run would fail only after every question was answered
    for rel in SCRIPTS:
        if not os.path.isfile(os.path.join(root, rel)):
            raise Fail("Spec Kit script missing", "%s does not exist" % rel, [rel])
    for stage in stages:
        if not os.path.isfile(os.path.join(root, SKILLS[stage])):
            raise Fail("skill missing", "%s does not exist" % SKILLS[stage], [SKILLS[stage]], "Regenerate skills with the Spec Kit CLI (see docs/adlc/adoption-notes.md).")
    pol.load_policy()
    return branch


def resolve_existing(root, feature_id):
    feature = Feature(root, feature_id)
    if not feature.exists:
        raise Fail("feature not found", "%s does not exist" % feature.rel, [feature.rel],
                   "Check the id (directory name under specs/), or start a new feature with --input new_feature_name=<name> --input description=<text>.")
    proc = _run_script(root, SCRIPTS[0], ["--json", "--paths-only"], {"SPECIFY_FEATURE_DIRECTORY": feature.rel})
    try:
        got = os.path.realpath(json.loads(proc.stdout)["FEATURE_DIR"])
    except (ValueError, KeyError) as exc:
        raise Fail("Spec Kit prerequisite output unreadable", str(exc), [SCRIPTS[0]])
    if got != os.path.realpath(feature.dir):
        raise Fail("feature path mismatch", "Spec Kit resolved %s but the workflow expects %s" % (got, feature.dir), [feature.rel])
    return feature


def preflight(root, gate, feature_id="", new_name="", description=""):
    needed = {"g1": ("specify", "clarify"), "g2": ("plan",), "g3": ("tasks", "analyze"), "sdd": ("specify", "clarify", "plan", "tasks", "analyze")}[gate]
    gate = "g1" if gate == "sdd" else gate  # the composed workflow starts like G1 but needs every stage's skill
    branch = common_preflight(root, needed)
    policy = pol.load_policy()
    out = {"gate": gate, "branch": branch}
    if feature_id:
        feature = resolve_existing(root, feature_id)
        out.update(mode="existing", feature_id=feature.id, feature_dir=feature.rel)
        if gate == "g1":
            if not os.path.isfile(feature.path("spec.md")):
                raise Fail("specification missing", "%s has no spec.md" % feature.rel, [feature.rel],
                           "Start from scratch with a new feature name, or restore spec.md from version control.")
        else:
            upstream = "g1" if gate == "g2" else "g2"
            if not os.path.isfile(feature.path("spec.md")):
                raise Fail("specification missing", "%s needs an approved spec.md" % gate.upper(), [feature.relpath("spec.md")], "Run G1 first: specify workflow run riff-g1 --input feature=%s" % feature.id)
            approval.verify(root, feature, upstream, policy)
            needed = ("plan-template.md", "test-plan-template.md") if gate == "g2" else ("tasks-template.md", "analysis-template.md")
            for name in needed:
                if not os.path.isfile(os.path.join(root, ".specify", "templates", "overrides", name)):
                    raise Fail("template missing", name + " is not installed", [".specify/templates/overrides/" + name])
        out["approvals"] = approval.status(root, feature, policy)
        return out
    if gate != "g1":
        raise Fail("feature id required", "G2 works only on an existing feature", None, "Pass --input feature=<id>.")
    if not NAME_RE.match(new_name or ""):
        raise Fail("new feature name invalid", "new_feature_name %r must match %s (lowercase letters, digits, hyphens)" % (new_name, NAME_RE.pattern), None,
                   "Pass --input feature=<existing id>, or --input new_feature_name=<short-name> --input description=<what you want>.")
    if not (description or "").strip():
        raise Fail("description missing", "a new feature needs --input description=\"...\"", None, "Describe the change in a sentence or two.")
    proc = _run_script(root, SCRIPTS[1], ["--dry-run", "--json", "--short-name", new_name, description[:200]])
    try:
        planned = json.loads(proc.stdout)["BRANCH_NAME"]
    except (ValueError, KeyError) as exc:
        raise Fail("feature creation dry run unreadable", str(exc), [SCRIPTS[1]])
    out.update(mode="new", feature_id=planned, feature_dir="specs/" + planned)
    return out


def init_feature(root, run_id, feature_id="", new_name="", description=""):
    """New: run create-new-feature.sh once per workflow run (retry-safe). Existing: resolve only."""
    if feature_id:
        return {"feature_id": resolve_existing(root, feature_id).id, "created": False}
    record = os.path.join(git_path(root, "riff"), "init")
    os.makedirs(record, exist_ok=True)
    rpath = os.path.join(record, run_id + ".json")
    if os.path.isfile(rpath):
        with open(rpath) as handle:
            data = json.load(handle)
        if os.path.isdir(os.path.join(root, data["feature_dir"])):
            data["created"] = False
            data["resumed"] = True
            return data
    proc = _run_script(root, SCRIPTS[1], ["--json", "--short-name", new_name, description[:200]])
    name = json.loads(proc.stdout)["BRANCH_NAME"]
    data = {"feature_id": name, "feature_dir": "specs/" + name, "created": True}
    with open(rpath, "w") as handle:
        json.dump(data, handle)
    return data


FEEDBACK_SOURCES = (("plan.md", "RF"), ("tasks.md", "TF"), ("analysis.md", "AF"))
STAGE_GROUPS = {"requirements": ("requirements",), "design": ("design", "verification"), "tasks": ("tasks",)}


def open_feedback(root, feature, unaddressed_only=False, stage="requirements"):
    """OPEN feedback entries addressed to a stage group, from plan.md (RF: always requirements), tasks.md (TF) and, for MATERIAL findings, analysis.md (AF).
    `stage` is `requirements` (Clarify), `design` (Plan: design and verification) or `tasks`. With unaddressed_only (requirements), skip entries the
    spec answers with an explicit `- <id> answered: ...` record in its Clarifications."""
    found = []
    for name, _prefix in FEEDBACK_SOURCES:
        path = feature.path(name)
        if not os.path.isfile(path):
            continue
        text = docs.read_text(path)
        if name == "plan.md":
            entries, _b = validate.rf_entries(text)
        elif name == "tasks.md":
            entries, _b = validate.tf_entries(text)
        else:
            entries, _b = validate.af_entries(text)
            entries = [e for e in entries if e["severity"] == "MATERIAL"]
        for e in entries:
            if e["status"].startswith("OPEN") and e["stage"] in STAGE_GROUPS[stage]:
                found.append(dict(e, source=name))
    if unaddressed_only and os.path.isfile(feature.path("spec.md")):
        answered = docs.answered_feedback(docs.read_text(feature.path("spec.md")))
        found = [e for e in found if e["id"] not in answered]
    # Feedback raised by Tasks or Analyze is addressed once the receiving stage has run after the raiser's session; the raiser then closes it.
    raiser = {"tasks.md": "tasks", "analysis.md": "analyze"}
    receiver = {"design": "plan", "tasks": "tasks"}.get(stage)
    if receiver:
        found = [e for e in found if e["source"] not in raiser or records.saved_at(root, feature, receiver) < records.saved_at(root, feature, raiser[e["source"]])]
    return found


def feedback_text(entries):
    return "\n".join("- %s (%s): %s. Question: %s" % (e["id"], e.get("source", "plan.md"), e["title"], e["question"] or "(see %s)" % e.get("source", "plan.md")) for e in entries)


def feedback_for(root, feature, stage):
    """The text handed to a session so the receiving agent does not need the question retyped."""
    which = {"clarify": "requirements", "plan": "design", "tasks": "tasks"}.get(stage)
    if which is None:
        return ""
    return feedback_text(open_feedback(root, feature, stage=which))


DOC_OF_STAGE = {"specify": "spec.md", "clarify": "spec.md", "plan": "plan.md", "tasks": "tasks.md", "analyze": "analysis.md"}
READY_CLAIM = {"spec.md": validate.G1_OUTCOMES[0], "plan.md": validate.G2_OUTCOMES[2], "tasks.md": validate.TASKS_OUTCOMES[2], "analysis.md": validate.ANALYSIS_OUTCOMES[2]}


def unwritten(feature, name):
    """Whether nobody has written this document yet: it is missing, or it is still the unfilled form."""
    if not os.path.isfile(feature.path(name)):
        return True
    text = docs.read_text(feature.path(name))
    return docs.is_untouched_spec(text) if name == "spec.md" else docs.is_untouched_form(name, text)


def check_errors(feature, stage):
    """What the checks cannot accept in this stage's document: records it cannot read, and, once the document says it is ready, anything
    that would stop its approval. Open items in a document that says it is not ready are normal work, not an error."""
    name = DOC_OF_STAGE[stage]
    if unwritten(feature, name):
        return []

    def check(strict):
        if name == "spec.md":
            return validate.validate_g1(feature, strict=strict)
        if name == "plan.md":
            return validate.validate_g2(feature, strict=strict, spec_ids=validate.spec_ids_of(feature))
        return (validate.validate_tasks if name == "tasks.md" else validate.validate_analysis)(feature, strict=strict)

    report, info = check(False)
    if (info.get("readiness" if name == "spec.md" else "outcome") or "").startswith(READY_CLAIM[name]):
        report, info = check(True)
    return [m for _c, m, _a in report.errors]


NOT_REVIEWED = "this spec has not been reviewed yet"  # a written spec gets one Clarify session even when nothing in it is open


def route_g1(root, feature, revise=False):
    reasons = []
    spec = feature.path("spec.md")
    text = docs.read_text(spec) if os.path.isfile(spec) else ""
    if docs.is_untouched_spec(text):
        return {"run_specify": True, "run_clarify": False, "reasons": ["the specification has not been written yet"], "open_feedback": []}
    _report, info = validate.validate_g1(feature, strict=False)
    rf = open_feedback(root, feature, unaddressed_only=True)
    if revise:
        reasons.append("the developer asked to revise the requirements")
    if info.get("blockers"):
        reasons.append("open requirements items: " + "; ".join(info["blockers"][:5]))
    if rf:
        reasons.append("planning feedback awaits clarification: " + ", ".join(e["id"] for e in rf))
    if not info.get("readiness", "").startswith("READY FOR G1 REVIEW"):
        reasons.append("readiness is %r" % info.get("readiness", "missing")[:40])
    reasons.extend("a check failed: " + error for error in check_errors(feature, "clarify"))
    if not launch.reviewed(root, feature.id):
        reasons.append(NOT_REVIEWED)
    return {"run_specify": False, "run_clarify": bool(reasons), "reasons": reasons, "open_feedback": [e["id"] for e in rf]}


def incomplete(root, feature, stage):
    """Why a finished session left work to do (empty list: nothing to do, or a blocked outcome the workflow routes). Used to offer another session."""
    if stage == "clarify":
        route = route_g1(root, feature)
        return [r for r in route["reasons"] if r != NOT_REVIEWED]  # a session that has yet to end normally is not something to fix
    if stage == "plan":
        _report, info = validate.validate_g2(feature)
        if info.get("outcome") == validate.G2_OUTCOMES[1]:
            return ["the plan is a draft; open human decisions: %s" % (", ".join(info["open_decisions"]) or "none recorded")]
    if stage == "tasks":
        _report, info = validate.validate_tasks(feature)
        if info.get("outcome") == validate.TASKS_OUTCOMES[1]:
            return ["the task list is a draft"]
    if stage == "analyze":
        _report, info = validate.validate_analysis(feature)
        if info.get("outcome") == validate.ANALYSIS_OUTCOMES[1]:
            return ["the analysis is incomplete"]
    return []


def ask_continue(stage, reasons, stdin=None, out=None, failed=False):
    """Ask the developer, on the terminal, whether to run another session now. True = another session, False = pause."""
    import sys
    stdin = stdin or sys.stdin
    if out is None:  # the engine captures a shell step's stdout/stderr; the terminal itself is what the developer sees
        try:
            out = open(os.ttyname(stdin.fileno()), "w")
        except (OSError, ValueError, AttributeError):
            out = sys.stderr
    label = {"clarify": "clarification", "plan": "planning", "tasks": "task breakdown", "analyze": "analysis"}.get(stage, stage)
    out.write("\n[riff] The %s session ended, but %s:\n" % (label, "a check failed" if failed else "the work is not complete"))
    for reason in reasons[:6]:
        out.write("  - %s\n" % reason)
    if len(reasons) > 6:
        out.write("  - and %d more\n" % (len(reasons) - 6))
    while True:
        out.write("Choose [1] fix it now: a new %s session is told exactly this   [2] pause here: " % label)
        out.flush()
        line = stdin.readline()
        if not line:
            return False  # end of input: pause, never loop
        answer = line.strip().lower()
        if answer in ("1", "r", "resume", "c", "continue"):
            return True
        if answer in ("2", "p", "pause", "s", "stop"):
            return False


def _documents(root, feature):
    return {rel: approval.blob(root, rel) for rel in approval.list_files(root, feature)}


FORMS = {"tasks": "tasks-template.md", "analyze": "analysis-template.md"}


def make_form(root, feature, stage):
    """Create the stage's document from its form before the session, outside the sandbox, so the agent has a place for open items from the start.
    A document that is there is left as it is. The plan is made with Spec Kit's own script: inside the sandbox that script's `mktemp` is refused
    on macOS, and with plan.md there, the script the skill runs has nothing to copy."""
    name = DOC_OF_STAGE[stage]
    if os.path.isfile(feature.path(name)):
        return
    if stage == "plan":
        _run_script(root, SCRIPTS[2], ["--json"], {"SPECIFY_FEATURE_DIRECTORY": feature.rel})
    else:
        shutil.copyfile(os.path.join(root, ".specify", "templates", "overrides", FORMS[stage]), feature.path(name))


def run_sessions(root, feature, stage, run_id, description="", revise=False):
    """One session, then another for as long as the developer asks. Each session is told what is wrong or unfinished right now.
    Stops when nothing is left, when the developer pauses, or when the same problem comes back with no document changed."""
    findings = feedback_for(root, feature, stage)  # computed once: later sessions of this run are handed the same findings
    problems = document_problems(root, feature, stage)
    seen = None  # what was left after the last session, with the documents as they were then
    if not problems and stage != "specify" and launch.next_attempt(root, run_id, stage) > 1:
        problems = incomplete(root, feature, stage)  # continuing after a pause or a crash: say what is still unfinished
    again = "specify workflow resume %s" % run_id
    note = ""
    if stage == "clarify" and route_g1(root, feature, revise)["reasons"] == [NOT_REVIEWED]:
        note = "Clarify runs because %s." % NOT_REVIEWED
    if stage in ("plan", "tasks", "analyze"):
        make_form(root, feature, stage)
    while True:
        launch.launch(root, stage, feature, run_id, description, findings, problems=problems, note=note)
        note = ""
        if stage == "specify":
            return  # the next workflow step checks the result; if it fails it stops there and prints the problem
        try:
            post_session(root, feature, run_id, stage)  # a failed session or a write outside the stage's scope stops here
            problems = document_problems(root, feature, stage)
        except Fail as fail:
            if not fail.problems:
                raise
            problems = fail.problems
        failed = bool(problems)
        if not failed:
            problems = incomplete(root, feature, stage)
        if not problems:
            return
        say = explain.for_feature(root, feature.id)
        listed = "".join("\n    - " + say(p) for p in problems[:12])
        now = (problems, _documents(root, feature))
        if now == seen:
            raise Fail("the same problem came back and nothing changed", "the %s session changed no document, and this is still there:%s" % (stage, listed), None,
                       "Stopped so it cannot repeat. Fix it by hand or decide what is needed, then: " + again)
        seen = now
        if not ask_continue(stage, [say(p) for p in problems], failed=failed):
            raise Fail("paused by you", "the %s session ended with this left:%s" % (stage, listed), None,
                       "Nothing was changed or restored. To continue: %s  (the documents are checked again and the new session is told what is wrong then)." % again)


def recovery(run_id, stage, feature_id):
    rerun = "specify workflow run riff-%s --input feature=%s" % ({"specify": "g1", "clarify": "g1", "plan": "g2", "tasks": "g3", "analyze": "g3"}[stage], feature_id)
    if stage == "specify":
        return "To continue: %s  (the next session works on the specification as it is now, and is told what is wrong with it)." % rerun
    return ("Fix the listed items yourself and run `specify workflow resume %s` to repeat this check only. "
            "Or run `%s`: the next %s session is told this problem (nothing is regenerated)." % (run_id, rerun, stage))


def records_save(root, feature, policy, stage, run_id, sid, ev):
    changed = records.drift(root, feature, policy, stage, ev["after"])
    if changed:
        raise Fail("files changed after the %s session ended" % stage, "the stage record would claim the session examined revisions it never saw: %s" % ", ".join(changed[:4]), changed[:4],
                   "Run the stage again so the record describes what the agent actually examined: specify workflow run riff-%s --input feature=%s (it reuses work that is still current)." % (
                       {"plan": "g2", "tasks": "g3", "analyze": "g3"}[stage], feature.id))
    records.save(root, feature, policy, stage, run_id, sid)


def answered_left_open(feature, stage):
    """Feedback this stage raised that the specification answers, yet is still OPEN: (sentence, its file, its prefix), or None."""
    if stage not in ("plan", "tasks", "analyze"):
        return None
    source, prefix = {"plan": ("plan.md", "RF"), "tasks": ("tasks.md", "TF"), "analyze": ("analysis.md", "AF")}[stage]
    if not os.path.isfile(feature.path("spec.md")) or not os.path.isfile(feature.path(source)):
        return None
    answered = docs.answered_feedback(docs.read_text(feature.path("spec.md")))
    text = docs.read_text(feature.path(source))
    entries = {"RF": validate.rf_entries, "TF": validate.tf_entries, "AF": validate.af_entries}[prefix](text)[0]
    reopened = sorted(e["id"] for e in entries if e["status"].startswith("OPEN") and e["id"] in answered)
    if reopened:
        return "%s answered in the spec's Clarifications, yet still OPEN in %s" % (", ".join(reopened), source), source, prefix


def document_problems(root, feature, stage):
    """What is wrong in the documents now, in the words the next session and the developer are given."""
    left = answered_left_open(feature, stage)
    return check_errors(feature, stage) + (["%s. %s" % (left[0], how_to_close(left[2]))] if left else [])


def how_to_close(prefix):
    return ("Close the answered entry (`Status: RESOLVED (<date>, <who>: what the spec now says)`). If the answer does not settle the question, close it "
            "as `RESOLVED (<date>, <who>: superseded by %s-nn)` and raise a NEW entry with the next number; never reuse an id." % prefix)


def check_answered_entries_closed(root, feature, stage, run_id):
    """A stage that raised feedback must close it once the spec answers it. An answered entry left OPEN (or re-used for a new question) would never be asked again."""
    reopened = answered_left_open(feature, stage)
    if reopened:
        sentence, source, prefix = reopened
        fail = Fail("answered feedback was left open", sentence, [feature.relpath(source)],
                    "%s %s" % (how_to_close(prefix), recovery(run_id, stage, feature.id)))
        fail.problems = ["%s. %s" % (sentence, how_to_close(prefix))]
        raise fail


def post_session(root, feature, run_id, stage):
    """Check that a session of this run ended normally, stayed in scope, and left valid artifacts (or a valid incomplete outcome)."""
    ev = launch.latest_evidence(root, run_id, stage)
    if ev is None:
        raise Fail("no session evidence", "no %s session was recorded for this workflow run" % stage, None,
                   "The session never started or its record is gone. " + recovery(run_id, stage, feature.id))
    sid = ev["session"]
    if ev.get("status") != "ended":
        raise Fail("session did not finish", "session %s has status %r (it was interrupted before the launcher could record the end)" % (sid[:8], ev.get("status")), None,
                   recovery(run_id, stage, feature.id))
    if not launch.ended_normally(ev):
        raise Fail("session did not complete normally", "termination=%s exit_code=%s" % (ev.get("termination"), ev.get("exit_code")), None, recovery(run_id, stage, feature.id))
    policy = pol.load_policy()
    sp = pol.StagePolicy(policy, stage, feature.rel)
    bad = [(p, k) for p, k in scope.changes(ev["before"], ev["after"]) if not sp.write_allowed(p)]
    git_bad = scope.git_violations(ev["before"], ev["after"])
    if bad or git_bad:
        reason = "; ".join(["%s %s" % (p, k) for p, k in bad] + git_bad)
        raise Fail("changes outside the stage's permitted scope", reason, [p for p, _k in bad] or None,
                   "Nothing was reverted. Review with git status and git diff and undo the unintended changes yourself. " + recovery(run_id, stage, feature.id))
    if stage in ("specify", "clarify"):
        report, info = validate.validate_g1(feature, strict=False)
        report.raise_if_failed("the %s session did not leave a usable G1 specification" % stage, recovery(run_id, stage, feature.id))
    elif stage == "plan":
        approval.verify(root, feature, "g1", policy)
        report, info = validate.validate_g2(feature, strict=False, spec_ids=validate.spec_ids_of(feature))
        report.raise_if_failed("the planning session did not leave a usable plan", recovery(run_id, stage, feature.id))
        check_answered_entries_closed(root, feature, "plan", run_id)
        records_save(root, feature, policy, "plan", run_id, sid, ev)
    elif stage == "tasks":
        approval.verify(root, feature, "g2", policy)
        report, info = validate.validate_tasks(feature, strict=False)
        report.raise_if_failed("the tasks session did not leave a usable task list", recovery(run_id, stage, feature.id))
        check_answered_entries_closed(root, feature, "tasks", run_id)
        records_save(root, feature, policy, "tasks", run_id, sid, ev)
    else:
        approval.verify(root, feature, "g2", policy)
        report, info = validate.validate_analysis(feature, strict=False)
        report.raise_if_failed("the analysis session did not leave a usable analysis", recovery(run_id, stage, feature.id))
        check_answered_entries_closed(root, feature, "analyze", run_id)
        records_save(root, feature, policy, "analyze", run_id, sid, ev)
    info = dict(info, advisory=["%s: %s" % (c, m) for c, m, _a in report.warnings])
    return {"session": sid, "stage": stage, "info": info}


def gate_ready(root, feature, gate):
    """Entry condition for the checkpoint and approval gates. Raises Fail with the next action."""
    policy = pol.load_policy()
    if gate == "g1":
        report, info = validate.validate_g1(feature, strict=True)
        report.raise_if_failed("G1 is not ready for review",
                               "Continue clarification with a new session: specify workflow run riff-g1 --input feature=%s . "
                               "(`specify workflow resume` would only repeat this check and fail again.)" % feature.id)
        rf = open_feedback(root, feature, unaddressed_only=True)
        if rf:
            raise Fail("planning feedback is still unanswered", "open requirements feedback that the specification does not record as answered: %s" % ", ".join(e["id"] for e in rf),
                       sorted({feature.relpath(e["source"]) for e in rf} | {feature.relpath("spec.md")}),
                       "Run clarification, which reads the feedback itself: specify workflow run riff-g1 --input feature=%s --input revise=true" % feature.id)
        return info
    if gate == "g2":
        approval.verify(root, feature, "g1", policy)
        report, info = validate.validate_g2(feature, strict=False)
        report.raise_if_failed("the plan is not in a usable state", "Fix what is listed, then run: specify workflow run riff-g2 --input feature=%s" % feature.id)
        if info["open_rf"]:
            raise Fail("planning is blocked by requirements feedback", "open: " + "; ".join(info["open_rf"]), [feature.relpath("plan.md")],
                       "Return to clarification, which finds the feedback itself: specify workflow run riff-g1 --input feature=%s . "
                       "After G1 is approved again, run: specify workflow run riff-g2 --input feature=%s" % (feature.id, feature.id))
        if info["outcome"] != validate.G2_OUTCOMES[2]:
            raise Fail("the plan is a draft", "outcome is %s; open human decisions: %s" % (info["outcome"], ", ".join(info["open_decisions"]) or "none recorded"),
                       [feature.relpath("plan.md")], "Decide the open items (edit plan.md or run planning again), then: specify workflow run riff-g2 --input feature=%s" % feature.id)
        report, info = validate.validate_g2(feature, strict=True)
        report.raise_if_failed("the plan is not ready for approval", "Fix what is listed, then run: specify workflow run riff-g2 --input feature=%s" % feature.id)
        return info
    approval.verify(root, feature, "g2", policy)
    hint = "specify workflow run riff-g3 --input feature=%s" % feature.id
    report, tinfo = validate.validate_tasks(feature, strict=True)
    report.raise_if_failed("the task list is not ready", "Fix what is listed, then run: " + hint)
    stale = records.problems(root, feature, policy, "tasks")
    if stale:
        raise Fail("the task list is stale", "; ".join(stale[:4]), [feature.relpath("tasks.md")],
                   "Tasks were not produced from the current approved artifacts. Run: %s (Tasks runs again where its inputs changed)" % hint)
    report, ainfo = validate.validate_analysis(feature, strict=True)
    report.raise_if_failed("the analysis does not allow G3 review", "Resolve the findings, then run: " + hint)
    stale = records.problems(root, feature, policy, "analyze")
    if stale:
        raise Fail("the analysis is stale", "; ".join(stale[:4]), [feature.relpath("analysis.md")],
                   "An analysis only counts for the exact artifacts it examined. Run analysis again: " + hint)
    return {"tasks": tinfo["tasks"], "outcome": ainfo["outcome"], "advisory_findings": ainfo["open_advisory"]}


def route_g2(root, feature, revise=False):
    """Whether a planning session is needed: not when the plan is current, ready and has no open design feedback (valid work is reused)."""
    policy = pol.load_policy()
    reasons = []
    text = docs.read_text(feature.path("plan.md")) if os.path.isfile(feature.path("plan.md")) else ""
    if revise:
        reasons.append("the developer asked to revise the plan")
    if docs.is_untouched_form("plan.md", text):
        reasons.append("there is no plan yet")
    else:
        _report, info = validate.validate_g2(feature)
        stale = records.problems(root, feature, policy, "plan")
        if stale:
            reasons.append("the plan was not produced from the current requirements: " + stale[0])
        errors = check_errors(feature, "plan")
        if errors:
            reasons.append("a check failed: " + errors[0])
        elif info.get("outcome") != validate.G2_OUTCOMES[2]:
            reasons.append("the plan outcome is %s" % (info.get("outcome") or "missing"))
        for e in open_feedback(root, feature, stage="design"):
            reasons.append("%s from %s awaits a design decision" % (e["id"], e["source"]))
        for e in open_feedback(root, feature):
            if e["source"] == "plan.md" and e["id"] in docs.answered_feedback(docs.read_text(feature.path("spec.md"))):
                reasons.append("%s was answered in the specification; planning closes it" % e["id"])
    return {"run_plan": bool(reasons), "reasons": reasons}


def route_g3(root, feature, revise=False):
    """Whether a Tasks session and an Analyze session are needed. Valid work is reused; Analyze always follows Tasks work."""
    policy = pol.load_policy()
    t_reasons, a_reasons = [], []
    if revise:
        t_reasons.append("the developer asked to revise the tasks")
    if unwritten(feature, "tasks.md"):
        t_reasons.append("there is no task list yet")
    else:
        _report, info = validate.validate_tasks(feature)
        stale = records.problems(root, feature, policy, "tasks")
        if stale:
            t_reasons.append("the task list was not produced from the current approved artifacts: " + stale[0])
        errors = check_errors(feature, "tasks")
        if errors:
            t_reasons.append("a check failed: " + errors[0])
        elif info.get("outcome") != validate.TASKS_OUTCOMES[2]:
            t_reasons.append("the task list outcome is %s" % (info.get("outcome") or "missing"))
        for e in open_feedback(root, feature, stage="tasks"):
            t_reasons.append("%s from analysis.md is assigned to the task list" % e["id"])
    if t_reasons:
        pass  # Analyze follows Tasks work: it is decided again after the tasks session (route-2)
    elif unwritten(feature, "analysis.md"):
        a_reasons.append("there is no analysis yet")
    else:
        stale = records.problems(root, feature, policy, "analyze")
        if stale:
            a_reasons.append("the analysis is stale: " + stale[0])
        else:
            _report, info = validate.validate_analysis(feature)
            errors = check_errors(feature, "analyze")
            if errors:
                a_reasons.append("a check failed: " + errors[0])
            elif info.get("outcome") != validate.ANALYSIS_OUTCOMES[2]:
                a_reasons.append("the analysis outcome is %s" % (info.get("outcome") or "unreadable"))
    return {"run_tasks": bool(t_reasons), "run_analyze": bool(a_reasons), "tasks_reasons": t_reasons, "analyze_reasons": a_reasons}


def _hop(stage):
    return GATE_OF_STAGE[stage]


def _cmd(gate, feature):
    return "specify workflow run riff-%s --input feature=%s" % (gate, feature.id)


def final_outcome(root, feature, gate):
    """Where a gate workflow stands after its stage work. Engineering outcomes (ready, blocked by upstream feedback, draft) are returned, not raised:
    only a tooling or safety failure is a failure. `next` is the gate workflow that should run next (the earliest affected stage)."""
    policy = pol.load_policy()
    if gate == "g1":
        info = gate_ready(root, feature, "g1")
        return {"ready": True, "outcome": "ready", "next": None, "message": "G1 is ready for review.", "info": info}
    if gate == "g2":
        approval.verify(root, feature, "g1", policy)
        report, info = validate.validate_g2(feature, strict=False)
        report.raise_if_failed("the plan is not in a usable state", "Fix what is listed, then run: specify workflow run riff-g2 --input feature=%s" % feature.id)
        if info["open_rf"]:
            return {"ready": False, "outcome": "blocked", "next": "g1", "message": "Planning is blocked by requirements feedback: %s. Next: %s . "
                    "(`riff-sdd --input feature=%s` does the whole loop for you.)" % ("; ".join(info["open_rf"]), _cmd("g1", feature), feature.id)}
        if info["outcome"] != validate.G2_OUTCOMES[2]:
            return {"ready": False, "outcome": "draft", "next": "g2", "message": "The plan is a draft (%s). Next: %s" % (info["outcome"], _cmd("g2", feature))}
        return {"ready": True, "outcome": "ready", "next": None, "message": "The plan is ready for review.", "info": gate_ready(root, feature, "g2")}
    approval.verify(root, feature, "g2", policy)
    report, tinfo = validate.validate_tasks(feature)
    report.raise_if_failed("the task list is not in a usable state", "Fix what is listed, then run: specify workflow run riff-g3 --input feature=%s" % feature.id)
    if tinfo["open_feedback"]:  # decided by the open entries, not by the outcome line the agent wrote
        stage = validate.earliest_stage(tinfo["open_feedback"])
        return {"ready": False, "outcome": "blocked", "next": _hop(stage) if stage else "g2",
                "message": "Tasks are blocked by upstream feedback: %s. Next: %s" % ("; ".join("%s: %s (for %s)" % (i, t, st) for i, t, st in tinfo["open_feedback"]),
                                                                                                    _cmd(_hop(stage) if stage else "g2", feature))}
    if tinfo["outcome"] != validate.TASKS_OUTCOMES[2]:
        return {"ready": False, "outcome": "draft", "next": "g3", "message": "The task list is a draft. Next: %s" % _cmd("g3", feature)}
    if records.problems(root, feature, policy, "tasks"):
        return {"ready": False, "outcome": "stale", "next": "g3", "message": "The task list does not match the current approved artifacts. Next: %s --input revise=true" % _cmd("g3", feature)}
    if not os.path.isfile(feature.path("analysis.md")) or records.problems(root, feature, policy, "analyze"):
        return {"ready": False, "outcome": "stale", "next": "g3", "message": "There is no current analysis of these exact artifacts. Next: %s" % _cmd("g3", feature)}
    report, ainfo = validate.validate_analysis(feature)
    report.raise_if_failed("the analysis is not in a usable state", "Fix what is listed, then run: specify workflow run riff-g3 --input feature=%s" % feature.id)
    if ainfo["open_material"]:
        stage = validate.earliest_stage(ainfo["open_material"])
        return {"ready": False, "outcome": "blocked", "next": _hop(stage) if stage else "g2",
                "message": "Analysis found material issues: %s. Next: %s" % ("; ".join("%s: %s (for %s)" % (i, t, st) for i, t, st in ainfo["open_material"]),
                                                                                         _cmd(_hop(stage) if stage else "g2", feature))}
    if ainfo["outcome"] != validate.ANALYSIS_OUTCOMES[2]:
        return {"ready": False, "outcome": "draft", "next": "g3", "message": "The analysis is incomplete. Next: %s" % _cmd("g3", feature)}
    return {"ready": True, "outcome": "ready", "next": None, "message": "Tasks and analysis are ready for G3 review.", "info": gate_ready(root, feature, "g3")}


CHOICES = {
    "supersede": ("proceed", "permission to supersede the existing approval", "Nothing was changed. Run the workflow again when you want to reopen {gate}."),
    "checkpoint": ("authorize", "authorization for the checkpoint commit", "No commit was made and nothing was approved. Run the workflow again to review."),
    "approve": ("approve", "{gate} approval", "{gate} was rejected. Nothing was recorded. To change it: specify workflow run riff-{gate_l} --input feature={feature}"),
    "continue": ("continue", "permission to continue to the earlier stage", "Nothing was changed. Run `specify workflow run riff-sdd --input feature={feature}` again when you want to continue: the workflow works out the next stage itself."),
}


def require_choice(kind, choice, gate, feature_id):
    expect, what, next_action = CHOICES[kind]
    fmt = {"gate": gate.upper(), "gate_l": gate.lower(), "feature": feature_id or "<id>"}
    if (choice or "").strip().lower() != expect:
        raise Fail("%s was not given" % what.format(**fmt), "the decision recorded at the gate was %r" % (choice or "none"), None, next_action.format(**fmt))
