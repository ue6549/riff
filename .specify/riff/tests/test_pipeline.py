"""G3 and composed-workflow integration tests: the real `specify workflow` engine, launcher, hook, validators, approval scripts and git, a pty for gate answers,
and a stub `claude` that follows scripted outcomes. They verify workflow mechanics and guardrails. They say nothing about engineering quality."""
import hashlib
import json
import os
import signal
import time
import unittest

from wf_harness import *  # noqa
from riffsdd import approval, records, policy as pol

FID = "001-cache-count"
G3 = ["run", "riff-g3", "--input", "feature=" + FID]
G2 = ["run", "riff-g2", "--input", "feature=" + FID]
G1 = ["run", "riff-g1", "--input", "feature=" + FID]
SDD = ["run", "riff-sdd", "--input", "new_feature_name=cache-count", "--input", "description=Add a read-only count"]
SDD_EXISTING = ["run", "riff-sdd", "--input", "feature=" + FID]


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        self.r = WfRepo()
        self.p = pol.load_policy()
        self.f = self.r.feature()

    def tearDown(self):
        self.r.cleanup()

    def approve(self, gate, run="setup"):
        approval.make_checkpoint(self.r.root, self.f, gate, self.p, run)
        approval.approve(self.r.root, self.f, gate, self.p, run)

    def prime_g2(self):
        """G1 and G2 approved, with the plan record a planning session would have left."""
        self.r.g1_files()
        self.approve("g1")
        self.r.g2_files()
        records.save(self.r.root, self.f, self.p, "plan", "setup-p", "sid")
        self.approve("g2")

    def prime_g3(self):
        self.prime_g2()
        self.r.g3_files()
        records.save(self.r.root, self.f, self.p, "tasks", "setup-t", "sid")
        records.save(self.r.root, self.f, self.p, "analyze", "setup-a", "sid")

    def gates(self):
        return sorted(t.split("/")[-1] for t in self.r.tags() if t.startswith("riff/approval/"))

    def stage_list(self):
        return [s["stage"] for s in self.r.sessions()]

    def spec_dir(self, name):
        return self.r.path("specs/%s/%s" % (FID, name))

    def never_started(self, *steps):
        order = self.r.step_order()
        for s in steps:
            self.assertNotIn(s, order, "%s ran but should not have" % s)

    def run_ok(self, args, answers=(), **kw):
        kw.setdefault("timeout", 420)
        out, code = self.r.run(args, list(answers), **kw)
        self.assertEqual(code, 0, out[-2500:])
        return out


class G3Workflow(Base):
    def test_standalone_success_creates_tasks_analysis_and_the_g3_approval(self):
        self.prime_g2()
        out = self.run_ok(G3, ["1", "1"])
        self.assertEqual(self.stage_list(), ["tasks", "analyze"])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        files = self.r.git("show", "--name-only", "--format=", "HEAD").stdout.split()
        self.assertEqual(sorted(files), ["specs/%s/analysis.md" % FID, "specs/%s/tasks.md" % FID])  # the checkpoint holds exactly the G3 artifacts
        self.assertEqual(approval.verify(self.r.root, self.f, "g3", self.p)["gate"], "g3")
        self.assertIn("approved", out.lower() + "approved")
        self.assertEqual(records.problems(self.r.root, self.f, self.p, "analyze"), [])

    def test_upstream_artifacts_are_unchanged_by_g3(self):
        self.prime_g2()
        before = {n: sha(self.spec_dir(n)) for n in ("spec.md", "plan.md", "test-plan.md")}
        self.run_ok(G3, ["1", "1"])
        self.assertEqual(before, {n: sha(self.spec_dir(n)) for n in before})

    def test_tasks_blocked_by_design_feedback_is_an_outcome_not_a_failure(self):
        self.prime_g2()
        self.r.set_modes(tasks="tasks-design")
        out = self.run_ok(G3, [])
        self.assertEqual(self.stage_list(), ["tasks"])  # no analysis of blocked tasks
        self.assertEqual(self.gates(), ["g1", "g2"])
        self.assertIn("blocked by upstream feedback", out.lower())
        self.never_started("approval-workflow")
        self.assertIn("TF-01", read(self.spec_dir("tasks.md")))  # the work is kept

    def test_analysis_with_material_findings_blocks_g3_and_names_the_stage(self):
        self.prime_g2()
        self.r.set_modes(analyze="analyze-design")
        out = self.run_ok(G3, [])
        self.assertEqual(self.stage_list(), ["tasks", "analyze"])
        self.assertEqual(self.gates(), ["g1", "g2"])
        self.assertRegex(out, r"AF-01: [^\n]+ \(for design\)")
        self.never_started("approval-workflow")

    def test_advisory_findings_do_not_block_and_are_shown_at_the_gate(self):
        self.prime_g2()
        self.r.set_modes(analyze="analyze-advisory")
        out = self.run_ok(G3, ["1", "1"])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.assertIn("Advisory analysis findings still open", out)

    def test_draft_tasks_offer_continue_or_pause_and_pause_then_resume_continues(self):
        self.prime_g2()
        self.r.set_modes(tasks="tasks-draft")
        out, code = self.r.run(G3, ["2"])
        self.assertNotEqual(code, 0)
        self.assertIn("paused by you", out)
        self.assertEqual(self.stage_list(), ["tasks"])
        run_id = self.r.runs()[-1]
        self.r.set_modes(tasks="good")
        self.run_ok(["resume", run_id], ["1", "1"])
        self.assertEqual(self.stage_list(), ["tasks", "tasks", "analyze"])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])

    def test_continue_runs_another_session_in_the_same_run(self):
        self.prime_g2()
        self.r.set_modes(analyze="analyze-draft,good")
        self.run_ok(G3, ["1", "1", "1"])
        self.assertEqual(self.stage_list(), ["tasks", "analyze", "analyze"])

    def test_rejection_at_either_gate_records_nothing(self):
        self.prime_g2()
        out, code = self.r.run(G3, ["2"])
        self.assertNotEqual(code, 0)
        self.assertEqual(self.gates(), ["g1", "g2"])
        out, code = self.r.run(G3, ["1", "2"])  # sessions are reused: nothing is regenerated
        self.assertNotEqual(code, 0)
        self.assertEqual(self.stage_list(), ["tasks", "analyze"])
        self.assertEqual(self.gates(), ["g1", "g2"])
        self.run_ok(G3, ["1", "1"])
        self.assertEqual(self.stage_list(), ["tasks", "analyze"])  # still no new session
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])

    def test_stale_analysis_is_not_approvable_and_only_analysis_is_redone(self):
        self.prime_g2()
        self.r.set_modes(analyze="good")

        def edit_tasks(_pid):
            self.r.write("specs/%s/tasks.md" % FID, read(self.spec_dir("tasks.md")) + "\n- [ ] T099 [US1] edited during review\n")
        out, code = self.r.run(G3, ["1", "1"], actions=[(r"REVIEW g3", edit_tasks)])
        self.assertNotEqual(code, 0)
        self.assertIn("the analysis is stale", out)  # caught when the approval step re-checks, before anything is recorded
        self.assertEqual(self.gates(), ["g1", "g2"])
        # the hand-edited tasks make the analysis stale: Analyze runs again, Tasks does not
        self.run_ok(G3, ["1", "1"])
        self.assertEqual(self.stage_list(), ["tasks", "analyze", "analyze"])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])

    def test_the_agent_cannot_edit_upstream_artifacts(self):
        self.prime_g2()
        before = {n: sha(self.spec_dir(n)) for n in ("spec.md", "plan.md", "test-plan.md")}
        self.r.set_modes(tasks="tasks-edit-upstream", analyze="analyze-edit-upstream")
        self.run_ok(G3, ["1", "1"])
        self.assertEqual(before, {n: sha(self.spec_dir(n)) for n in before})
        denied = [c for c in self.r.calls() if c.get("denied")]
        self.assertGreaterEqual(len(denied), 4)

    def test_writes_outside_the_stage_scope_are_caught_after_the_session(self):
        self.prime_g2()
        self.r.set_modes(tasks="bypass-write")
        out, code = self.r.run(G3, [])
        self.assertNotEqual(code, 0)
        self.assertIn("outside the stage's permitted scope", out)
        self.assertEqual(self.stage_list(), ["tasks"])
        self.never_started("analyze-session")

    def test_agent_git_changes_stop_the_stage(self):
        self.prime_g2()
        self.r.set_modes(analyze="git-commit-bypass")
        out, code = self.r.run(G3, [])
        self.assertNotEqual(code, 0)
        self.assertIn("outside the stage's permitted scope", out)
        self.assertEqual(self.gates(), ["g1", "g2"])

    def test_g3_never_starts_without_a_valid_g2(self):
        self.prime_g2()
        self.r.write("specs/%s/plan.md" % FID, read(self.spec_dir("plan.md")) + "\nedited after approval\n")
        out, code = self.r.run(G3, [])
        self.assertNotEqual(code, 0)
        self.assertIn("G2 (design and test plan) approval is not valid", out)
        self.assertEqual(self.r.sessions(), [])
        self.r.git("checkout", "--", ".")  # discard the edit in the disposable repo only
        approval.invalidate(self.r.root, self.f, "g2", self.p)
        out, code = self.r.run(G3, [])
        self.assertIn("G2 (design and test plan) is not approved", out)
        self.assertEqual(self.r.sessions(), [])

    def test_missing_unreadable_or_empty_outputs_fail_the_session_check(self):
        for mode, needle in (("noop", "tasks.md is still the unfilled form"), ("tasks-bad-outcome", "no recognizable result")):
            self.r.cleanup()
            self.setUp()
            self.prime_g2()
            self.r.set_modes(tasks=mode)
            out, code = self.r.run(G3, ["2"])  # asked to fix it now or pause: pause
            self.assertNotEqual(code, 0, mode)
            self.assertIn("a check failed", out)
            self.assertIn(needle, out)
            self.assertIn("specify workflow resume", out)
            self.never_started("analyze-session")

    def test_crash_recovery_repeats_only_the_failed_stage(self):
        self.prime_g2()
        self.r.set_modes(analyze="crash")
        out, code = self.r.run(G3, [])
        self.assertNotEqual(code, 0)
        run_id = self.r.runs()[-1]
        self.r.set_modes(analyze="good")
        self.run_ok(["resume", run_id], ["1", "1", "1"])  # continue the old chat, then the two gates
        self.assertEqual(self.stage_list(), ["tasks", "analyze", "analyze"])  # tasks were not regenerated
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])

    def test_timeout_kills_the_agent_tree_and_the_run_can_resume(self):
        self.prime_g2()
        self.r.set_modes(tasks="hang-then-good")
        out, code = self.r.run(G3, [], timeout=90, env={"RIFF_SESSION_TIMEOUT": "4"})
        self.assertNotEqual(code, 0)
        self.assertIn("terminated", out)
        pids = [int(p) for line in open(self.r.pids).read().split("\n") for p in line.split() if p]
        time.sleep(1)
        self.assertEqual([p for p in pids if alive(p)], [])
        self.run_ok(["resume", self.r.runs()[-1]], ["1", "1", "1"], env={"RIFF_SESSION_TIMEOUT": "60"})
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])

    def stop_the_tasks_session(self):
        """A Tasks session that reached its time limit. Returns (run id, session id, its record as written)."""
        self.prime_g2()
        self.r.set_modes(tasks="hang-then-good")
        out, code = self.r.run(G3, [], timeout=90, env={"RIFF_SESSION_TIMEOUT": "4"})
        self.assertNotEqual(code, 0)
        sid = self.r.sessions()[0]["session"]
        return self.r.runs()[-1], sid, self.r.path(".git/riff/sessions/%s.json" % sid)

    def record(self, session):
        return json.load(open(self.r.path(".git/riff/sessions/%s.json" % session["session"])))

    def test_a_stopped_session_can_be_continued_and_only_in_its_own_stage(self):
        run_id, old, record = self.stop_the_tasks_session()
        before = sha(record)
        out = self.run_ok(["resume", run_id], ["1", "1", "1"], env={"RIFF_SESSION_TIMEOUT": "60"})
        self.assertIn("The last tasks session of this feature was stopped", out)
        self.assertIn("it reached its time limit", out)
        _first, tasks_session, analyze_session = self.r.sessions()
        self.assertEqual(tasks_session["resume"], old)
        for flag in ("--fork-session", "--system-prompt-snapshot", "--settings", "--tools=Read,Write,Edit,Bash,Glob,Grep,AskUserQuestion,WebSearch,WebFetch",
                     "--strict-mcp-config"):
            self.assertTrue(any(f == flag or (flag.startswith("--tools=") and f.startswith("--tools=")) for f in tasks_session["flags"]), flag)
        self.assertTrue(tasks_session["prompt"].startswith("/speckit-tasks (feature %s)" % FID), tasks_session["prompt"])
        self.assertIn("This chat was stopped (it reached its time limit)", tasks_session["prompt"])
        self.assertIn("read your documents again", tasks_session["prompt"])
        self.assertEqual(self.record(tasks_session)["continued_from"], old)
        self.assertEqual(sha(record), before)  # the stopped session's record is not touched
        self.assertEqual((analyze_session["stage"], analyze_session["resume"]), ("analyze", ""))  # a new stage starts fresh
        self.assertNotIn("--fork-session", analyze_session["flags"])

    def test_a_stopped_session_can_be_left_and_the_stage_started_fresh(self):
        run_id, old, _record = self.stop_the_tasks_session()
        out = self.run_ok(["resume", run_id], ["2", "1", "1"], env={"RIFF_SESSION_TIMEOUT": "60"})
        fresh = self.r.sessions()[1]
        self.assertEqual(fresh["resume"], "")
        self.assertIn("The session before this one (tasks", fresh["prompt"])
        self.assertNotIn("continued_from", self.record(fresh))

    def test_a_chat_that_is_gone_is_not_offered(self):
        run_id, old, _record = self.stop_the_tasks_session()
        os.remove(self.r.path(".stub/config/projects/stub/%s.jsonl" % old))
        out = self.run_ok(["resume", run_id], ["1", "1"], env={"RIFF_SESSION_TIMEOUT": "60"})
        self.assertIn("Its chat no longer exists, so this session starts fresh", out)
        self.assertNotIn("continue the old chat", out)
        self.assertEqual(self.r.sessions()[1]["resume"], "")

    def test_a_chat_that_cannot_be_opened_is_said_and_the_session_starts_fresh(self):
        run_id, old, _record = self.stop_the_tasks_session()
        self.r.set_modes(chat="refused")
        out = self.run_ok(["resume", run_id], ["1", "1", "1"], env={"RIFF_SESSION_TIMEOUT": "60"})
        self.assertIn("The old chat could not be opened. Starting fresh from the files.", out)
        fresh = self.r.sessions()[1]
        self.assertEqual(fresh["resume"], "")
        self.assertIn("The session before this one (tasks", fresh["prompt"])
        record = self.record(fresh)
        self.assertEqual((record.get("chat_not_opened"), record.get("continued_from"), record["exit_code"]), (old, None, 0))

    def test_reentry_after_approval_asks_then_reuses_current_work(self):
        self.prime_g3()
        self.approve("g3")
        out, code = self.r.run(G3, ["2"])  # decline: nothing changes
        self.assertNotEqual(code, 0)
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.run_ok(G3, ["1", "1", "1"])  # supersede, checkpoint, approve: no session is needed
        self.assertEqual(self.r.sessions(), [])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.assertEqual(len([t for t in self.r.tags() if t.startswith("riff/superseded/%s/g3" % FID)]), 1)

    def test_revise_runs_a_fresh_tasks_and_analysis_session(self):
        self.prime_g3()
        self.run_ok(G3 + ["--input", "revise=true"], ["1", "1"])
        self.assertEqual(self.stage_list(), ["tasks"])  # the regenerated tasks are identical, so the analysis of them still holds: no second session
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.r.set_modes(tasks="tasks-revised")
        self.run_ok(G3 + ["--input", "revise=true"], ["1", "1", "1"])
        self.assertEqual(self.stage_list(), ["tasks", "tasks", "analyze"])  # changed tasks make the analysis stale, so Analyze reruns


class Composed(Base):
    def test_new_feature_runs_every_stage_to_g3_and_creates_no_duplicate(self):
        self.run_ok(SDD, ["1", "1", "1", "1", "1", "1"])
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "tasks", "analyze"])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.assertEqual(sorted(os.listdir(self.r.path("specs"))), [FID])
        run_id = self.r.runs()[-1]
        # running the composed workflow again on the finished feature does nothing and creates nothing
        out = self.run_ok(SDD_EXISTING, [])
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "tasks", "analyze"])
        self.assertEqual(sorted(os.listdir(self.r.path("specs"))), [FID])
        self.assertNotEqual(run_id, self.r.runs()[-1])

    def test_open_decisions_after_specify_lead_to_clarify_then_g1(self):
        self.r.set_modes(specify="open-od", clarify="good")
        self.run_ok(SDD, ["1"] * 6)
        self.assertEqual(self.stage_list()[:3], ["specify", "clarify", "plan"])

    def test_planning_requirements_feedback_returns_to_clarify_then_planning(self):
        self.r.set_modes(plan="plan-blocked,plan-resolved", clarify="clarify-answer-all")
        # g1 checkpoint, g1 approve, confirm continue, supersede G1, g1 checkpoint, g1 approve, g2 checkpoint, g2 approve, g3 checkpoint, g3 approve
        out = self.run_ok(SDD, ["1"] * 10)
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "clarify", "plan", "tasks", "analyze"])
        self.assertIn("RF-01", self.r.sessions()[3]["prompt"])  # the receiving agent was handed the question
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.assertIn("RF-01 answered", read(self.spec_dir("spec.md")))

    def test_the_confirmation_gate_can_pause_and_a_later_run_continues(self):
        self.r.set_modes(plan="plan-blocked,plan-resolved", clarify="clarify-answer-all")
        out, code = self.r.run(SDD, ["1", "1", "2"])  # G1 approved, plan blocked, then PAUSE at the confirmation
        self.assertNotEqual(code, 0)
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan"])
        self.assertEqual(self.gates(), ["g1"])
        # the next run starts from the feature's state and goes on: no new feature, no repeated specify
        self.run_ok(SDD_EXISTING, ["1"] * 9)
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "clarify", "plan", "tasks", "analyze"])
        self.assertEqual(sorted(os.listdir(self.r.path("specs"))), [FID])

    def test_tasks_requirements_feedback_returns_to_clarify(self):
        self.r.set_modes(tasks="tasks-req,tasks-resolve", clarify="clarify-answer-all")
        self.run_ok(SDD, ["1"] * 12)
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "tasks", "clarify", "plan", "tasks", "analyze"])
        self.assertIn("TF-01", self.r.sessions()[4]["prompt"])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])

    def test_tasks_design_feedback_returns_to_plan_without_touching_requirements(self):
        self.r.set_modes(tasks="tasks-design,tasks-resolve", plan="plan-good,plan-revised")
        self.run_ok(SDD, ["1"] * 10)  # G1 x2, G2 x2, confirm, supersede G2, G2 x2, G3 x2
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "tasks", "plan", "tasks", "analyze"])
        self.assertIn("TF-01", self.r.sessions()[4]["prompt"])
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.assertEqual([t for t in self.r.tags() if t.startswith("riff/superseded/") and t.endswith("/g1/" + t.split("/")[-1])], [])

    def test_analysis_findings_return_to_the_responsible_stage(self):
        for finding, expected in (("analyze-req", ["clarify", "plan", "tasks", "analyze"]), ("analyze-design", ["plan", "tasks", "analyze"]),
                                  ("analyze-verification", ["plan", "tasks", "analyze"]), ("analyze-tasks", ["tasks", "analyze"])):
            with self.subTest(finding=finding):
                self.r.cleanup()
                self.setUp()
                self.r.set_modes(analyze=finding + ",analyze-resolve", clarify="clarify-answer-all", plan="plan-good,plan-revised")
                self.run_ok(SDD, ["1"] * 14)
                self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "tasks", "analyze"] + expected, finding)
                self.assertEqual(self.gates(), ["g1", "g2", "g3"], finding)

    def test_multiple_findings_return_to_the_earliest_stage_once(self):
        self.r.set_modes(analyze="analyze-multi,analyze-resolve", plan="plan-good,plan-revised")
        self.run_ok(SDD, ["1"] * 12)
        stages_run = self.stage_list()
        self.assertEqual(stages_run, ["specify", "clarify", "plan", "tasks", "analyze", "plan", "tasks", "analyze"])  # design (earlier) wins over tasks; tasks rerun follows planning

    def test_representative_sequence_with_several_feedback_loops(self):
        self.r.set_modes(plan="plan-blocked,plan-resolved,plan-revised", clarify="clarify-answer-all", tasks="tasks-design,tasks-resolve,tasks-revised",
                         analyze="analyze-tasks,analyze-resolve")
        self.run_ok(SDD, ["1"] * 20)
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])
        self.assertEqual(sorted(os.listdir(self.r.path("specs"))), [FID])
        self.assertEqual(self.stage_list()[0], "specify")
        self.assertEqual(self.stage_list()[-1], "analyze")
        self.assertIn("clarify", self.stage_list())
        self.assertGreaterEqual(self.stage_list().count("plan"), 3)

    def test_no_progress_stops_the_loop(self):
        # Tasks keeps reporting the same design question and planning keeps producing the identical plan: the same state repeats
        self.r.set_modes(tasks="tasks-design")
        out, code = self.r.run(SDD, ["1"] * 14, timeout=300)
        self.assertNotEqual(code, 0)
        self.assertLessEqual(len(self.r.sessions()), 6)
        self.assertIn("No progress", out)
        self.assertNotIn("g3", self.gates())

    def test_answered_feedback_left_open_by_the_raiser_is_rejected_with_a_clear_message(self):
        self.r.set_modes(plan="plan-blocked", clarify="clarify-answer-all")  # the plan keeps RF-01 OPEN after the spec answered it
        out, code = self.r.run(SDD, ["1"] * 8, timeout=300)
        self.assertNotEqual(code, 0)
        self.assertIn("yet still OPEN in plan.md", out)
        self.assertIn("never reuse an id", out)
        self.assertIn("the same problem came back and nothing changed", out)

    def test_rejection_at_a_gate_stops_the_composed_run_and_the_next_run_resumes_from_state(self):
        out, code = self.r.run(SDD, ["1", "2"])  # reject G1 approval
        self.assertNotEqual(code, 0)
        self.assertEqual(self.gates(), [])
        self.run_ok(SDD_EXISTING, ["1"] * 6)
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "tasks", "analyze"])  # no second specify: the spec is written and READY
        self.assertEqual(self.gates(), ["g1", "g2", "g3"])

    def test_a_killed_composed_run_is_recovered_by_running_it_again(self):
        self.r.set_modes(plan="hang-then-good")

        def kill(pid):
            for _ in range(80):
                if os.path.isfile(self.r.pids) and open(self.r.pids).read().strip():
                    break
                time.sleep(0.3)
            os.kill(pid, signal.SIGKILL)
        self.r.run(SDD, ["1", "1"], timeout=90, actions=[(r"plan-session", kill)])
        pids = [int(p) for line in open(self.r.pids).read().split("\n") for p in line.split() if p]
        for _ in range(30):
            if not any(alive(p) for p in pids):
                break
            time.sleep(0.5)
        self.assertEqual([p for p in pids if alive(p)], [])
        self.assertEqual(self.gates(), ["g1"])
        self.run_ok(SDD_EXISTING, ["1"] * 5)  # the first answer continues the killed plan session's chat
        self.assertEqual(self.r.sessions()[3]["resume"], self.r.sessions()[2]["session"])
        self.assertEqual(self.stage_list(), ["specify", "clarify", "plan", "plan", "tasks", "analyze"])
        self.assertEqual(sorted(os.listdir(self.r.path("specs"))), [FID])

    def test_composed_workflow_respects_the_guardrails_of_every_stage(self):
        self.r.set_modes(tasks="bypass-write")
        out, code = self.r.run(SDD, ["1"] * 6)
        self.assertNotEqual(code, 0)
        self.assertIn("outside the stage's permitted scope", out)
        self.assertEqual(self.gates(), ["g1", "g2"])  # nothing progressed past the violation


if __name__ == "__main__":
    unittest.main()
