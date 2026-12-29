"""Workflow integration tests: real `specify workflow` entry points, real launcher, real hook command, stub `claude`.
Gate answers come from a script: this verifies mechanics, not human judgement (see the human-run checklist)."""
import hashlib
import json
import os
import shutil
import subprocess
import signal
import time
import unittest

from wf_harness import *  # noqa
from riffsdd import approval, policy as pol

FID = "001-cache-count"
NEW = ["run", "riff-g1", "--input", "new_feature_name=cache-count", "--input", "description=Add a read-only count"]
G1 = ["run", "riff-g1", "--input", "feature=" + FID]
G2 = ["run", "riff-g2", "--input", "feature=" + FID]
REV = G1 + ["--input", "revise=true"]
SDD = ["run", "riff-sdd", "--input", "new_feature_name=cache-count", "--input", "description=Add a read-only count"]


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


class WF(unittest.TestCase):
    def setUp(self):
        self.r = WfRepo()
        self.p = pol.load_policy()

    def tearDown(self):
        self.r.cleanup()

    # helpers
    def prime_g1(self, **kw):
        self.r.g1_files(**kw)
        f = self.r.feature()
        approval.make_checkpoint(self.r.root, f, "g1", self.p, "setup")
        approval.approve(self.r.root, f, "g1", self.p, "setup")

    def prime_g2(self):
        self.r.g2_files()
        f = self.r.feature()
        approval.make_checkpoint(self.r.root, f, "g2", self.p, "setup2")
        approval.approve(self.r.root, f, "g2", self.p, "setup2")

    def commits(self):
        return self.r.git("log", "--format=%s").stdout.splitlines()

    def tag_kinds(self):
        return sorted(t.split("/")[1] + "/" + t.split("/")[-1] for t in self.r.tags() if t.startswith("riff/approval/"))

    def never_started(self, *steps):
        order = self.r.step_order()
        for s in steps:
            self.assertNotIn(s, order, "%s ran but should have been blocked" % s)

    # ---- G1
    def test_g1_new_feature_through_approval(self):
        self.r.set_modes(specify="good")
        out, code = self.r.run(NEW, ["1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])
        sessions = self.r.sessions()
        self.assertEqual([s["stage"] for s in sessions], ["specify", "clarify"])
        self.assertTrue(sessions[0]["has_tty"] and sessions[0]["stdout_tty"])
        order = self.r.step_order()
        self.assertLess(order.index("preflight"), order.index("init"))
        self.assertLess(order.index("specify-session"), order.index("specify-check"))
        self.assertLess(order.index("specify-check"), order.index("ready"))
        self.assertLess(order.index("checkpoint"), order.index("approve-gate"))
        self.assertLess(order.index("approve-gate"), order.index("approve"))
        self.assertLess(order.index("specify-check"), order.index("clarify-session"))  # nothing is open, and the new spec is still reviewed
        self.assertLess(order.index("clarify-session"), order.index("ready"))
        self.assertIn("checkpoint(g1)", self.commits()[0])
        self.assertIn("Approval", self.r.git("tag", "-n9", "riff/approval/%s/g1" % FID).stdout.replace("approver", "Approval"))

    def test_g1_reject_at_approval_gate_records_nothing(self):
        self.r.set_modes(specify="good")
        out, code = self.r.run(NEW, ["1", "2"])
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.tags(), [])
        self.assertIn("G1 was rejected", out)
        self.assertIn("riff-g1", out)
        self.never_started("approve")
        self.assertEqual(self.r.step_status()["approve-choice"], "failed")

    def test_g1_reject_at_checkpoint_gate_makes_no_commit(self):
        self.r.set_modes(specify="good")
        before = len(self.commits())
        out, code = self.r.run(NEW, ["2"])
        self.assertNotEqual(code, 0)
        self.assertEqual(len(self.commits()), before)
        self.never_started("checkpoint", "approve-gate", "approve")
        self.assertIn("No commit was made", out)

    def test_g1_preflight_failure_shows_reason_and_blocks_everything(self):
        out, code = self.r.run(["run", "riff-g1", "--input", "new_feature_name=Bad Name", "--input", "description=x"], [])
        self.assertNotEqual(code, 0)
        self.assertIn("RIFF CHECK FAILED: new feature name invalid", out)
        self.assertIn("Next:", out)
        self.never_started("init", "specify-session")
        self.assertEqual(self.r.sessions(), [])

    def test_missing_claude_fails_closed_before_any_work(self):
        # `specify` is linked alone into an empty folder: the folder it is installed in usually holds a real `claude` too.
        bindir = self.r.path(".stub/specify-only")
        os.makedirs(bindir)
        os.symlink(SPECIFY, os.path.join(bindir, "specify"))
        path = os.pathsep.join((bindir, "/usr/bin", "/bin"))
        self.assertIsNone(shutil.which("claude", path=path), "a `claude` is reachable on the test PATH; not starting the workflow")
        out, code = pty_run([SPECIFY, "workflow"] + NEW, self.r.root, self.r.env({"PATH": path}), [], 60)
        self.assertNotEqual(code, 0)
        self.assertIn("`claude` is not on PATH", out)
        self.never_started("init")

    def test_no_terminal_blocks_the_session(self):
        out, code = self.r.run(NEW, [], tty=False)
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.sessions(), [])
        self.assertIn("no terminal", out.lower() + self.r.step_text("specify-session").lower())

    def test_noop_session_is_not_completion(self):
        self.r.set_modes(specify="noop")
        out, code = self.r.run(NEW, [])
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.step_status()["specify-check"], "failed")
        self.assertIn("TEMPLATE_UNTOUCHED", out)
        self.assertIn("specify workflow run riff-g1 --input feature=%s" % FID, out)  # a specify session stops; this command starts the next one
        self.never_started("route-2", "ready", "checkpoint-plan", "checkpoint")
        self.assertEqual(self.r.tags(), [])

    def test_crash_then_resume_runs_a_fresh_session_and_does_not_recreate_the_feature(self):
        self.r.set_modes(specify="crash")
        out, code = self.r.run(NEW, [])
        self.assertNotEqual(code, 0)
        self.assertIn("claude exited with code 3", out)
        run_id = self.r.runs()[-1]
        self.r.set_modes(specify="good")
        out, code = self.r.run(["resume", run_id], ["2", "1", "1"])  # start fresh from the files
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual(sorted(os.listdir(self.r.path("specs"))), [FID])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["specify", "specify", "clarify"])
        self.assertEqual(self.r.sessions()[1]["resume"], "")
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_clarify_that_changes_nothing_leaves_a_valid_incomplete_result_and_stops_at_readiness(self):
        self.r.write("specs/%s/spec.md" % FID, spec(ready=False, od_status="OPEN", passing="2/3"))
        self.r.write("specs/%s/checklists/requirements.md" % FID, checklist(2, 3))
        self.r.set_modes(clarify="noop")
        out, code = self.r.run(G1, ["2"])  # asked whether to continue: pause
        self.assertNotEqual(code, 0)
        self.assertIn("work is not complete", out)
        self.assertIn("paused by you", out)
        self.assertEqual(self.r.step_status()["clarify-session"], "failed")
        self.never_started("clarify-check", "checkpoint-plan")
        self.assertEqual(self.r.tags(), [])

    def test_open_decisions_after_specify_lead_to_clarify_automatically(self):
        self.r.set_modes(specify="open-od", clarify="good")
        out, code = self.r.run(NEW, ["1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["specify", "clarify"])
        self.assertEqual(self.r.step_status()["specify-check"], "completed")
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_clarify_sees_planning_feedback_it_was_not_told_about(self):
        self.r.g1_files()
        self.r.g2_files(outcome="BLOCKED — REQUIREMENTS CLARIFICATION", rf=[("RF-01", "OPEN")], blockers="RF-01")
        self.r.set_modes(clarify="noop")
        out, code = self.r.run(G1, ["2"])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["clarify"])
        self.assertIn("RF-01", self.r.sessions()[0]["prompt"])  # feedback discovered by script, not typed by the human
        self.assertNotEqual(code, 0)
        self.assertIn("planning feedback awaits clarification: RF-01", out)  # the developer is told it is still open
        self.assertEqual(self.r.tags(), [])

    def test_scope_violation_without_hook_is_caught_by_post_check(self):
        self.r.set_modes(specify="bypass-write")
        out, code = self.r.run(NEW, [])
        self.assertNotEqual(code, 0)
        self.assertIn("outside the stage's permitted scope", out)
        self.assertIn("docs/readme.md", out)
        self.never_started("ready")

    def test_empty_hook_log_is_diagnostic_not_a_failure(self):
        self.r.set_modes(specify="nohook")
        out, code = self.r.run(NEW, ["1", "1"])
        self.assertEqual(code, 0, out[-800:])
        self.assertEqual(self.r.step_status()["specify-check"], "completed")

    def test_agent_git_commit_is_detected(self):
        self.r.set_modes(specify="git-commit-bypass")
        out, code = self.r.run(NEW, [])
        self.assertNotEqual(code, 0)
        self.assertIn("HEAD moved", out)

    def test_hook_denies_prohibited_operations_without_blocking_legitimate_work(self):
        self.r.set_modes(specify="probe-denials", clarify="noop")
        before = sha(self.r.path("docs/readme.md"))
        out, code = self.r.run(NEW, ["2"])
        denials = [c for c in self.r.calls() if "tool" in c]
        self.assertEqual([c["denied"] for c in denials], [True, True, True, False, False])
        self.assertEqual(sha(self.r.path("docs/readme.md")), before)
        self.assertEqual(self.r.step_status()["specify-check"], "completed")

    def test_timeout_kills_agent_and_grandchildren(self):
        self.r.set_modes(specify="hang")
        out, code = self.r.run(NEW, [], timeout=90, env={"RIFF_SESSION_TIMEOUT": "4"})
        self.assertNotEqual(code, 0)
        self.assertIn("terminated", out)
        self.assertIn("timeout", out)
        pids = [int(p) for line in open(self.r.pids).read().split("\n") for p in line.split() if p]
        time.sleep(1)
        self.assertEqual([p for p in pids if alive(p)], [])
        self.never_started("specify-check")

    def _kill_engine(self, sig):
        def fire(pid):
            for _ in range(60):
                if os.path.isfile(self.r.pids) and open(self.r.pids).read().strip():
                    break
                time.sleep(0.3)
            os.kill(pid, sig)
        return fire

    def test_sigkill_of_workflow_process_leaves_no_agent_running(self):
        self.r.set_modes(specify="hang")
        self.r.run(NEW, [], timeout=60, actions=[(r"specify-session", self._kill_engine(signal.SIGKILL))])
        pids = [int(p) for line in open(self.r.pids).read().split("\n") for p in line.split() if p]
        for _ in range(30):
            if not any(alive(p) for p in pids):
                break
            time.sleep(0.5)
        self.assertEqual([p for p in pids if alive(p)], [], "agent tree survived the death of the workflow process")

    def test_sigterm_of_workflow_process_leaves_no_agent_running(self):
        self.r.set_modes(specify="hang")
        self.r.run(NEW, [], timeout=60, actions=[(r"specify-session", self._kill_engine(signal.SIGTERM))])
        pids = [int(p) for line in open(self.r.pids).read().split("\n") for p in line.split() if p]
        for _ in range(30):
            if not any(alive(p) for p in pids):
                break
            time.sleep(0.5)
        self.assertEqual([p for p in pids if alive(p)], [])

    def _no_survivors(self):
        pids = [int(p) for line in open(self.r.pids).read().split("\n") for p in line.split() if p]
        for _ in range(30):
            if not any(alive(p) for p in pids):
                break
            time.sleep(0.5)
        self.assertEqual([p for p in pids if alive(p)], [], "agent tree survived")

    def test_specify_killed_midway_then_running_the_stage_again_starts_a_fresh_session_without_recreating_the_feature(self):
        for sig in (signal.SIGTERM, signal.SIGKILL):
            with self.subTest(signal=sig.name):
                self.r.cleanup()
                self.setUp()
                self.r.set_modes(specify="hang-then-good")
                self.r.run(NEW, [], timeout=60, actions=[(r"specify-session", self._kill_engine(sig))])
                self._no_survivors()
                self.assertEqual(self.r.tags(), [])
                run_id = self.r.runs()[-1]
                # the engine died, so its run stays "running" and the engine refuses `resume`: the stage is run again on the existing feature
                out, code = self.r.run(["resume", run_id], [])
                self.assertIn("Cannot resume", out)
                out, code = self.r.run(G1, ["2", "1", "1"])  # start fresh from the files
                self.assertEqual(code, 0, out[-1500:])
                self.assertEqual(sorted(os.listdir(self.r.path("specs"))), [FID])
                self.assertEqual([s["stage"] for s in self.r.sessions()], ["specify", "specify", "clarify"])
                self.assertEqual(self.r.sessions()[1]["resume"], "")
                self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_clarify_killed_midway_keeps_the_spec_and_running_the_stage_again_starts_a_fresh_session(self):
        for sig in (signal.SIGTERM, signal.SIGKILL):
            with self.subTest(signal=sig.name):
                self.r.cleanup()
                self.setUp()
                self.incomplete_g1()
                before = sha(self.r.path("specs/%s/spec.md" % FID))
                self.r.set_modes(clarify="hang-then-good")
                self.r.run(G1, [], timeout=60, actions=[(r"clarify-session", self._kill_engine(sig))])
                self._no_survivors()
                self.assertEqual(self.r.tags(), [])
                self.assertEqual(sha(self.r.path("specs/%s/spec.md" % FID)), before)  # nothing restored, nothing lost
                out, code = self.r.run(G1, ["2", "1", "1"])  # start fresh from the files
                self.assertEqual(code, 0, out[-1500:])
                self.assertEqual([s["stage"] for s in self.r.sessions()], ["clarify", "clarify"])
                self.assertEqual(self.r.sessions()[1]["resume"], "")
                self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_clarify_timeout_then_resume_starts_a_fresh_session(self):
        self.incomplete_g1()
        self.r.set_modes(clarify="hang-then-good")
        out, code = self.r.run(G1, [], timeout=90, env={"RIFF_SESSION_TIMEOUT": "4"})
        self.assertNotEqual(code, 0)
        self.assertIn("terminated", out)
        self._no_survivors()
        run_id = self.r.runs()[-1]
        out, code = self.r.run(["resume", run_id], ["2", "1", "1"], env={"RIFF_SESSION_TIMEOUT": "60"})
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual([(s["stage"], bool(s["resume"])) for s in self.r.sessions()], [("clarify", False), ("clarify", False)])

    def test_pause_then_resume_rechecks_instead_of_trusting_earlier_steps(self):
        self.r.g1_files()
        out, code = self.r.run(G1, [], tty=False)
        self.assertIn("paused", out.lower())
        run_id = self.r.runs()[-1]
        self.assertEqual(self.r.state(run_id)["status"], "paused")
        # the reviewer-to-be breaks the spec while the workflow is paused
        self.r.write("specs/%s/spec.md" % FID, spec(ready=True, od_status="OPEN"))
        out, code = self.r.run(["resume", run_id], ["1"])
        self.assertNotEqual(code, 0)
        self.assertIn("OD-001 (Which default?) is OPEN", out)
        self.assertEqual(self.r.tags(), [])
        self.assertNotIn("checkpoint(g1)", self.commits()[0])

    def test_artifact_edited_during_review_is_not_approved(self):
        self.r.g1_files()

        def edit(_pid):
            self.r.write("specs/%s/spec.md" % FID, read(self.r.path("specs/%s/spec.md" % FID)) + "\nedited during review\n")
        out, code = self.r.run(G1, ["1", "1"], actions=[(r"REVIEW g1", edit)])
        self.assertNotEqual(code, 0)
        self.assertIn("artifacts changed during review", out)
        self.assertEqual(self.r.tags(), [])

    def test_legacy_approved_field_is_not_an_approval(self):
        self.r.g1_files(approval_line="\n- **Approval**: APPROVED (Someone, 2026-01-01)")
        out, code = self.r.run(G2, [])
        self.assertNotEqual(code, 0)
        self.assertIn("G1 (requirements) is not approved", out)
        self.assertEqual(self.r.sessions(), [])

    def test_reentry_supersedes_existing_approval_only_after_confirmation(self):
        self.prime_g1()
        out, code = self.r.run(G1, ["2"])  # decline to supersede
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])
        out, code = self.r.run(G1, ["1", "1", "1"])
        self.assertEqual(code, 0, out[-1200:])
        kinds = self.r.tags()
        self.assertEqual(len([t for t in kinds if t.startswith("riff/superseded/")]), 1)
        self.assertEqual(len([t for t in kinds if t.startswith("riff/approval/")]), 1)
        self.assertEqual(self.r.sessions(), [])  # nothing to clarify: no session

    # ---- re-entry, revision and recovery
    def test_revise_reopens_ready_and_approved_requirements_after_confirmation(self):
        self.prime_g1()
        self.r.set_modes(clarify="noop")
        out, code = self.r.run(REV, ["2"])  # decline: nothing changes, no session
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.sessions(), [])
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])
        out, code = self.r.run(REV, ["1", "1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["clarify"])  # revise forces a session although the spec is READY
        self.assertEqual(len([t for t in self.r.tags() if t.startswith("riff/superseded/")]), 1)
        self.assertEqual(len([t for t in self.r.tags() if t.startswith("riff/approval/")]), 1)

    def test_revise_on_ready_but_unapproved_requirements_runs_clarify_then_reaches_approval(self):
        self.r.g1_files()
        self.r.set_modes(clarify="noop")
        out, code = self.r.run(REV, ["1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["clarify"])
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def incomplete_g1(self):
        self.r.write("specs/%s/spec.md" % FID, spec(ready=False, od_status="OPEN", passing="2/3"))
        self.r.write("specs/%s/checklists/requirements.md" % FID, checklist(2, 3))

    def test_unfinished_clarification_offers_another_session_in_the_same_run(self):
        self.incomplete_g1()
        self.r.set_modes(clarify="open-then-good")
        out, code = self.r.run(G1, ["1", "1", "1"])  # 1 = resume clarification, then the two approval gates
        self.assertEqual(code, 0, out[-1500:])
        self.assertIn("work is not complete", out)
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["clarify", "clarify"])
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_pausing_clarification_then_resume_starts_a_new_clarification_session(self):
        self.incomplete_g1()
        self.r.set_modes(clarify="noop")
        out, code = self.r.run(G1, ["2"])
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.tags(), [])
        run_id = self.r.runs()[-1]
        self.r.set_modes(clarify="good")
        out, code = self.r.run(["resume", run_id], ["1", "1"])  # resume repeats the paused step: a fresh session, not just the readiness check
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["clarify", "clarify"])
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_end_of_input_at_the_question_pauses_and_never_loops(self):
        self.incomplete_g1()
        self.r.set_modes(clarify="noop")
        out, code = self.r.run(G1, ["x", "2"])  # an unrecognized answer is asked again
        self.assertNotEqual(code, 0)
        self.assertEqual(len(self.r.sessions()), 1)

    def test_failed_check_fixed_by_hand_then_resume_continues(self):
        self.r.set_modes(specify="noop")
        out, code = self.r.run(NEW, [])
        self.assertNotEqual(code, 0)
        run_id = self.r.runs()[-1]
        self.r.g1_files(reviewed=False)  # the developer fixes the files
        out, code = self.r.run(["resume", run_id], ["1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["specify", "clarify"])  # the check is repeated, not Specify; Clarify reviews the spec
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_after_a_rejection_resume_does_not_re_ask_but_running_the_stage_again_can_approve(self):
        self.r.g1_files()
        out, code = self.r.run(G1, ["1", "2"])
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.tags(), [])
        run_id = self.r.runs()[-1]
        out, code = self.r.run(["resume", run_id], [])  # resume replays the recorded choice: the same rejection, no approval
        self.assertNotEqual(code, 0)
        self.assertIn("rejected", out)
        self.assertEqual(self.r.tags(), [])
        out, code = self.r.run(G1, ["1", "1"])  # the stage command starts a new run and asks again
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual(self.r.tags(), ["riff/approval/%s/g1" % FID])

    def test_g2_reentry_supersedes_only_g2_after_confirmation(self):
        self.prime_g1()
        self.prime_g2()
        self.r.set_modes(plan="good")
        g1_tag = approval.tag_object(self.r.root, "riff/approval/%s/g1" % FID)
        out, code = self.r.run(G2, ["2"])  # decline
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.sessions(), [])
        self.assertEqual(self.tag_kinds(), ["approval/g1", "approval/g2"])
        out, code = self.r.run(G2, ["1", "1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["plan"])
        self.assertEqual(len([t for t in self.r.tags() if t.startswith("riff/superseded/%s/g2" % FID)]), 1)
        self.assertEqual(approval.tag_object(self.r.root, "riff/approval/%s/g1" % FID), g1_tag)

    def test_g2_stops_before_any_session_when_the_approved_spec_changed(self):
        self.prime_g1()
        self.r.write("specs/%s/spec.md" % FID, read(self.r.path("specs/%s/spec.md" % FID)) + "\nedited after approval\n")
        out, code = self.r.run(G2, [])
        self.assertNotEqual(code, 0)
        self.assertIn("changed after approval", out)
        self.assertEqual(self.r.sessions(), [])

    # ---- G2
    def test_g2_without_g1_approval_never_starts_a_session(self):
        self.r.g1_files()
        out, code = self.r.run(G2, [])
        self.assertNotEqual(code, 0)
        self.assertIn("G1 (requirements) is not approved", out)
        self.assertIn("riff-g1", out)
        self.assertEqual(self.r.sessions(), [])
        self.never_started("plan-session")

    def test_g2_with_valid_g1_through_approval(self):
        self.prime_g1()
        self.r.set_modes(plan="good")
        out, code = self.r.run(G2, ["1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual(self.tag_kinds(), ["approval/g1", "approval/g2"])
        data = approval.parse_tag(self.r.root, "riff/approval/%s/g2" % FID)
        self.assertEqual(data["upstream"], approval.tag_object(self.r.root, "riff/approval/%s/g1" % FID))
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["plan"])

    def test_g2_modifying_the_spec_is_a_violation(self):
        self.prime_g1()
        self.r.set_modes(plan="bypass-write")
        out, code = self.r.run(G2, [])
        self.assertNotEqual(code, 0)
        self.assertIn("outside the stage's permitted scope", out)

    def test_g2_reject_at_either_gate(self):
        self.prime_g1()
        self.r.set_modes(plan="good")
        out, code = self.r.run(G2, ["1", "2"])
        self.assertNotEqual(code, 0)
        self.assertEqual(self.tag_kinds(), ["approval/g1"])
        out, code = self.r.run(G2, ["2"])
        self.assertNotEqual(code, 0)
        self.assertEqual(self.tag_kinds(), ["approval/g1"])

    def test_g2_stops_when_g1_is_invalidated_during_review(self):
        self.prime_g1()
        self.r.set_modes(plan="good")
        f = self.r.feature()

        def invalidate(_pid):
            approval.invalidate(self.r.root, f, "g1", self.p)
        out, code = self.r.run(G2, ["1", "1"], actions=[(r"REVIEW g2", invalidate)])
        self.assertNotEqual(code, 0)
        self.assertIn("G1 (requirements) is not approved", out)
        self.assertNotIn("riff/approval/%s/g2" % FID, self.r.tags())

    def test_composed_workflow_reuses_the_stage_workflows_and_adds_no_checks_of_its_own(self):
        self.r.set_modes(specify="good", plan="good")
        out, code = self.r.run(SDD, ["1"] * 6, timeout=300)
        self.assertEqual(code, 0, out[-2000:])
        self.assertEqual(self.tag_kinds(), ["approval/g1", "approval/g2", "approval/g3"])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["specify", "clarify", "plan", "tasks", "analyze"])
        order = self.r.step_order()
        self.assertLess(order.index("approve"), order.index("plan-session"))
        composed = open(self.r.path(".specify/workflows/riff-sdd/workflow.yml")).read()
        for stage_command in ("post-session", "riff validate", "launch --stage", "gate-ready", "checkpoint", "approve"):
            self.assertNotIn(stage_command, composed)  # every stage check lives in the gate workflows it calls

    def test_composed_workflow_stops_when_g1_is_rejected(self):
        self.r.set_modes(specify="good", plan="good")
        out, code = self.r.run(SDD, ["1", "2"], timeout=120)
        self.assertNotEqual(code, 0)
        self.assertEqual(self.r.tags(), [])
        self.assertEqual([s["stage"] for s in self.r.sessions()], ["specify", "clarify"])

    def test_planning_feedback_round_trip(self):
        self.prime_g1()
        g1_tag_before = approval.tag_object(self.r.root, "riff/approval/%s/g1" % FID)
        spec_before = sha(self.r.path("specs/%s/spec.md" % FID))
        # 1. planning finds a requirements question: blocked, nothing approved, work kept
        self.r.set_modes(plan="plan-blocked")
        out, code = self.r.run(G2, [])
        self.assertEqual(code, 0, out[-1500:])  # blocked by requirements feedback is an engineering outcome, not a failure
        self.assertIn("blocked by requirements feedback", out)
        self.assertIn("specify workflow run riff-g1 --input feature=%s" % FID, out)
        self.assertEqual(self.tag_kinds(), ["approval/g1"])
        self.never_started("checkpoint-plan", "checkpoint")
        self.assertIn("RF-01", read(self.r.path("specs/%s/plan.md" % FID)))
        self.assertEqual(sha(self.r.path("specs/%s/spec.md" % FID)), spec_before)
        plan_before = sha(self.r.path("specs/%s/plan.md" % FID))
        # 2. G1 re-entry finds the feedback itself, supersedes G1 after confirmation, never edits plan.md
        self.r.set_modes(clarify="clarify-answer-rf")
        out, code = self.r.run(G1, ["1", "1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertIn("RF-01", self.r.sessions()[-1]["prompt"])
        self.assertEqual(sha(self.r.path("specs/%s/plan.md" % FID)), plan_before)
        self.assertNotEqual(approval.tag_object(self.r.root, "riff/approval/%s/g1" % FID), g1_tag_before)
        # 3. the old G2 (none yet) and any plan cannot ride on the new G1 until planning re-enters
        self.r.set_modes(plan="plan-resolved")
        out, code = self.r.run(G2, ["1", "1"])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual(self.tag_kinds(), ["approval/g1", "approval/g2"])
        self.assertIn("RESOLVED", read(self.r.path("specs/%s/plan.md" % FID)))
        # clarification asked once: a second G1 pass does not ask again for the already-answered feedback
        self.assertEqual(len([s for s in self.r.sessions() if s["stage"] == "clarify"]), 1)


    def test_a_mention_of_planning_feedback_does_not_answer_it(self):
        self.r.g1_files()
        self.r.g2_files(outcome="BLOCKED — REQUIREMENTS CLARIFICATION", rf=[("RF-01", "OPEN")], blockers="RF-01")
        self.r.set_modes(clarify="clarify-mention-rf")
        out, code = self.r.run(G1, ["2"])
        self.assertNotEqual(code, 0)
        self.assertIn("planning feedback awaits clarification: RF-01", out)
        self.assertEqual(self.r.tags(), [])

    def test_blocked_plan_with_incomplete_planning_is_kept_and_cannot_be_approved(self):
        self.prime_g1()
        self.r.set_modes(plan="plan-blocked-partial")
        out, code = self.r.run(G2, [])
        self.assertEqual(code, 0, out[-1500:])
        self.assertEqual(self.r.step_status()["plan-check"], "completed")  # a valid incomplete outcome, not a session failure
        self.assertIn("blocked by requirements feedback", out)
        self.assertEqual(self.tag_kinds(), ["approval/g1"])
        self.never_started("checkpoint-plan", "checkpoint")
        self.assertIn("pending RF-01", read(self.r.path("specs/%s/plan.md" % FID)))  # work preserved
        self.assertTrue(os.path.isfile(self.r.path("specs/%s/test-plan.md" % FID)))

    def cli(self, *args, run_id="r-cli"):
        env = dict(os.environ, RIFF_RUN_ID=run_id, RIFF_FEATURE_ID=FID)
        proc = subprocess.run([self.r.path(".specify/riff/riff")] + list(args), cwd=self.r.root, env=env, capture_output=True, text=True)
        return proc.returncode, proc.stdout + proc.stderr

    def test_checkpoint_and_approval_recheck_readiness_so_a_resumed_run_cannot_skip_it(self):
        # the workflow's `ready` step may be a step that already completed before a resume; the operations re-check on their own
        self.prime_g1()
        self.r.g2_files()
        code, out = self.cli("checkpoint", "g2")
        self.assertEqual(code, 0, out)
        path = self.r.path("specs/%s/plan.md" % FID)
        good = read(path)
        with open(path, "w") as handle:
            handle.write(good.replace("READY FOR G2 REVIEW", "DRAFT — NEEDS REVIEW"))
        code, out = self.cli("approve", "g2")
        self.assertNotEqual(code, 0)
        self.assertIn("draft", out.lower())
        with open(path, "w") as handle:
            handle.write(good)
        # upstream approval is rechecked too: change the approved spec after the checkpoint
        spec_path = self.r.path("specs/%s/spec.md" % FID)
        with open(spec_path, "a") as handle:
            handle.write("\nedited after approval\n")
        code, out = self.cli("approve", "g2")
        self.assertNotEqual(code, 0)
        self.assertIn("G1 (requirements) approval is not valid", out)
        self.assertEqual(self.tag_kinds(), ["approval/g1"])


if __name__ == "__main__":
    unittest.main()
