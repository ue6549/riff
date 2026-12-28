"""Command line entry: `riff <command>`. JSON goes to stdout only when a command documents it; messages go to stderr and the terminal."""
from __future__ import annotations

import argparse
import os
import sys

from . import approval, assumptions, explain, hook, launch, stages, validate
from . import policy as pol
from .common import Fail, Feature, dumps, notify, repo_root, report_failure


def _feature(root, args):
    fid = args.feature or os.environ.get("RIFF_FEATURE_ID", "")
    return Feature(root, fid)


def _say(root, feature_id):
    """Prints a message with the meaning of every short code in it."""
    say = explain.for_feature(root, feature_id)
    return lambda text: notify(say(text))


def _summary(info):
    """The non-empty facts of a check, on one line."""
    parts = []
    for key, value in info.items():
        if key != "advisory" and value not in (None, "", [], {}):
            parts.append("%s: %s" % (key.replace("_", " "), "; ".join(" ".join(map(str, v)) if isinstance(v, (tuple, list)) else str(v) for v in value) if isinstance(value, list) else value))
    return ", ".join(parts)


def _run_id():
    rid = os.environ.get("RIFF_RUN_ID", "")
    if not rid:
        raise Fail("run id missing", "RIFF_RUN_ID is not set; workflow steps pass {{ context.run_id }}", None, "Run this through the workflow.")
    return rid


def _revise():
    return os.environ.get("RIFF_REVISE", "").strip().lower() in ("true", "1", "yes")


def build():
    p = argparse.ArgumentParser(prog="riff")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("preflight",):
        s = sub.add_parser(name)
        s.add_argument("gate", choices=("g1", "g2", "g3", "sdd"))
    s = sub.add_parser("init-feature")
    s = sub.add_parser("route")
    s.add_argument("gate", choices=("g1", "g2", "g3"))
    s.add_argument("--feature")
    s = sub.add_parser("final")
    s.add_argument("gate", choices=("g1", "g2", "g3"))
    s.add_argument("--feature")
    s = sub.add_parser("next")
    s.add_argument("--feature")
    s = sub.add_parser("halt")
    s = sub.add_parser("done-check")
    s.add_argument("--feature")
    s = sub.add_parser("launch")
    s.add_argument("--stage", required=True, choices=("specify", "clarify", "plan", "tasks", "analyze"))
    s.add_argument("--feature")
    s = sub.add_parser("post-session")
    s.add_argument("--stage", required=True, choices=("specify", "clarify", "plan", "tasks", "analyze"))
    s.add_argument("--feature")
    s = sub.add_parser("validate")
    s.add_argument("gate", choices=("g1", "g2", "g3"))
    s.add_argument("--feature")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("gate-ready")
    s.add_argument("gate", choices=("g1", "g2", "g3"))
    s.add_argument("--feature")
    for name in ("checkpoint-plan", "checkpoint", "approve", "invalidate", "verify"):
        s = sub.add_parser(name)
        s.add_argument("gate", choices=("g1", "g2", "g3"))
        s.add_argument("--feature")
    s = sub.add_parser("status")
    s.add_argument("--feature")
    s = sub.add_parser("feedback")
    s.add_argument("--feature")
    s = sub.add_parser("require-choice")
    s.add_argument("--kind", required=True, choices=("supersede", "checkpoint", "approve", "continue"))
    sub.add_parser("hook")
    s = sub.add_parser("guard")
    s.add_argument("launcher_pid", type=int)
    s.add_argument("child_pid", type=int)
    return p


def run(argv=None):
    args = build().parse_args(argv)
    if args.cmd == "hook":
        return hook.main()
    if args.cmd == "guard":
        return launch.guard(args.launcher_pid, args.child_pid)
    root = repo_root()
    policy = pol.load_policy()
    env = os.environ
    if args.cmd == "preflight":
        print(dumps(stages.preflight(root, args.gate, env.get("RIFF_FEATURE_ID", ""), env.get("RIFF_NEW_NAME", ""), env.get("RIFF_DESCRIPTION", ""))))
    elif args.cmd == "init-feature":
        print(dumps(stages.init_feature(root, _run_id(), env.get("RIFF_FEATURE_ID", ""), env.get("RIFF_NEW_NAME", ""), env.get("RIFF_DESCRIPTION", ""))))
    elif args.cmd == "route":
        route = {"g1": stages.route_g1, "g2": stages.route_g2, "g3": stages.route_g3}[args.gate]
        print(dumps(route(root, _feature(root, args), revise=_revise())))
    elif args.cmd == "final":
        feature = _feature(root, args)
        result = stages.final_outcome(root, feature, args.gate)
        result["message"] = explain.for_feature(root, feature.id)(result["message"])
        notify("riff: %s" % result["message"])
        print(dumps({k: v for k, v in result.items() if k != "info"}))
    elif args.cmd == "halt":
        raise Fail("composed workflow stopped", env.get("RIFF_MESSAGE", "no reason given"), None,
                   "Nothing was changed. Resolve the cause, then run `specify workflow run riff-sdd --input feature=%s` again; the workflow works out the next stage itself." % (env.get("RIFF_FEATURE_ID") or "<id>"))
    elif args.cmd == "done-check":
        feature = _feature(root, args)
        status = approval.status(root, feature, policy)
        missing = [g.upper() for g in status if not status[g]["valid"]]
        if missing:
            raise Fail("the composed workflow ended before every gate was approved", "not approved: %s (the iteration limit was reached, or the run was stopped)" % ", ".join(missing), None,
                       "Run `specify workflow run riff-sdd --input feature=%s` again; it continues from the current state." % feature.id)
        _say(root, feature.id)("riff: %s is approved through G3." % feature.id)
    elif args.cmd == "next":
        feature = _feature(root, args)
        from . import pipeline
        result = pipeline.next_action(root, feature, _run_id(), revise=_revise())
        say = explain.for_feature(root, feature.id)  # these two texts are shown again at the workflow's confirm gate
        result["message"], result["feedback"] = say(result["message"]), say(result["feedback"])
        notify("riff: next step for %s: %s: %s" % (feature.id, result["target"].upper(), result["message"]))
        print(dumps(result))
    elif args.cmd == "launch":
        stages.run_sessions(root, _feature(root, args), args.stage, _run_id(), env.get("RIFF_DESCRIPTION", ""), _revise())
    elif args.cmd == "post-session":
        feature = _feature(root, args)
        res = stages.post_session(root, feature, _run_id(), args.stage)
        say = _say(root, feature.id)
        say("riff: %s session checks passed (%s)" % (args.stage, _summary(res["info"])[:400]))
        for line in res["info"].get("advisory", []):
            say("riff advisory (not blocking): " + line[:300])
    elif args.cmd == "validate":
        feature = _feature(root, args)
        if args.gate == "g1":
            report, info = validate.validate_g1(feature, strict=False)
        elif args.gate == "g3":
            report, info = validate.validate_tasks(feature, strict=False)
            analysis_report, _ = validate.validate_analysis(feature, strict=False)
            report.errors += analysis_report.errors
        else:
            report, info = validate.validate_g2(feature, strict=False, spec_ids=validate.spec_ids_of(feature))
        if args.json:
            print(dumps({"report": report.as_dict(), "info": info}))
        report.raise_if_failed("%s artifacts are not valid" % args.gate.upper(), "Fix what is listed.")
    elif args.cmd == "gate-ready":
        feature = _feature(root, args)
        info = stages.gate_ready(root, feature, args.gate)
        _say(root, feature.id)("riff: %s entry checks passed (%s)" % (args.gate.upper(), _summary(info)[:400]))
    elif args.cmd == "checkpoint-plan":
        feature = _feature(root, args)
        stages.gate_ready(root, feature, args.gate)
        say = explain.for_feature(root, feature.id)
        print(say(approval.render_plan(approval.checkpoint_plan(root, feature, args.gate, policy), args.gate, feature)))
        if args.gate == "g3":
            _r, ainfo = validate.validate_analysis(feature, strict=False)
            if ainfo.get("open_advisory"):
                print("  Advisory analysis findings still open (they do not block G3; you approve them as they stand): "
                      + "; ".join("%s: %s" % (i, t) for i, t, _s in ainfo["open_advisory"]))
    elif args.cmd == "checkpoint":
        feature = _feature(root, args)
        stages.gate_ready(root, feature, args.gate)
        record = approval.make_checkpoint(root, feature, args.gate, policy, _run_id())
        print(explain.for_feature(root, feature.id)("checkpoint commit %s for %s %s" % (record["commit"][:10], args.gate.upper(), feature.id)))
        listed = assumptions.for_gate(feature, args.gate)  # this output is part of the approval screen
        if listed:
            print(listed)
    elif args.cmd == "approve":
        feature = _feature(root, args)
        stages.gate_ready(root, feature, args.gate)
        data, created = approval.approve(root, feature, args.gate, policy, _run_id())
        print("%s %s: %s approved by %s" % ("recorded" if created else "already recorded", approval.tag_name(feature, args.gate), args.gate.upper(), data.get("approver")))
    elif args.cmd == "verify":
        data = approval.verify(root, _feature(root, args), args.gate, policy)
        print("valid: %s approved by %s at %s" % (args.gate.upper(), data.get("approver"), data.get("approved_at")))
    elif args.cmd == "invalidate":
        feature = _feature(root, args)
        moved = approval.invalidate(root, feature, args.gate, policy)
        print(dumps({"superseded": moved}))
    elif args.cmd == "status":
        feature = _feature(root, args)
        print(dumps({"approvals": approval.status(root, feature, policy), "route": stages.route_g1(root, feature, revise=_revise()) if os.path.isfile(feature.path("spec.md")) else None}))
    elif args.cmd == "feedback":
        entries = stages.open_feedback(root, _feature(root, args))
        print(stages.feedback_text(entries) or "none")
    elif args.cmd == "require-choice":
        stages.require_choice(args.kind, env.get("RIFF_CHOICE", ""), env.get("RIFF_GATE", ""), env.get("RIFF_FEATURE_ID", ""))
    return 0


def main(argv=None):
    try:
        return run(argv)
    except Fail as fail:
        try:
            say = explain.for_feature(repo_root(), os.environ.get("RIFF_FEATURE_ID", ""))
        except Fail:
            say = str
        return report_failure(fail, say)
