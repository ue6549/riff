"""G3 governance, deterministic: policy, validators, stage records (stale protection), approval chain and supersession, outcome classification, routing, dispatcher.
No agent and no workflow engine: these check the scripts' rules directly."""
import os
import unittest

from fixtures import *  # noqa
from riffsdd import approval, pipeline, records, stages, validate
from riffsdd import policy as pol
from riffsdd.common import Fail

FID = "001-cache-count"


def codes(report):
    return sorted({c for c, _m, _a in report.errors})


class Base(unittest.TestCase):
    def setUp(self):
        self.r = Repo(full=True)
        self.f = self.r.feature()
        self.p = pol.load_policy()

    def tearDown(self):
        self.r.cleanup()

    def approve(self, gate, run="setup"):
        approval.make_checkpoint(self.r.root, self.f, gate, self.p, run)
        approval.approve(self.r.root, self.f, gate, self.p, run)

    def upstream(self):
        """G1 and G2 approved, with the records the stage sessions would have left."""
        self.r.g1_files()
        self.approve("g1")
        self.r.g2_files()
        records.save(self.r.root, self.f, self.p, "plan", "run-p", "sid-p")
        self.approve("g2")

    def g3_ready(self, **kw):
        self.r.g3_files(**kw)
        records.save(self.r.root, self.f, self.p, "tasks", "run-t", "sid-t")
        records.save(self.r.root, self.f, self.p, "analyze", "run-a", "sid-a")


class Policy(Base):
    def test_stage_write_matrix(self):
        feature = self.f.rel
        tasks = pol.StagePolicy(self.p, "tasks", feature)
        analyze = pol.StagePolicy(self.p, "analyze", feature)
        self.assertTrue(tasks.write_allowed(feature + "/tasks.md"))
        self.assertTrue(analyze.write_allowed(feature + "/analysis.md"))
        for stage in (tasks, analyze):
            for rel in ("spec.md", "plan.md", "test-plan.md", "research.md", "checklists/requirements.md", "contracts/x.md", "data-model.md"):
                self.assertFalse(stage.write_allowed(feature + "/" + rel), (stage.stage, rel))
        self.assertFalse(tasks.write_allowed(feature + "/analysis.md"))
        self.assertFalse(analyze.write_allowed(feature + "/tasks.md"))
        # no earlier stage may write the new artifacts
        for name in ("specify", "clarify", "plan"):
            st = pol.StagePolicy(self.p, name, feature)
            self.assertFalse(st.write_allowed(feature + "/tasks.md"))
            self.assertFalse(st.write_allowed(feature + "/analysis.md"))

    def test_sandbox_denies_analysis_even_before_it_exists(self):
        deny = pol.StagePolicy(self.p, "plan", self.f.rel).sandbox_deny_paths(self.r.root)
        self.assertIn(os.path.join(self.r.root, self.f.rel, "analysis.md"), deny)
        self.assertIn(os.path.join(self.r.root, self.f.rel, "tasks.md"), deny)

    def test_gate_order_and_dependencies(self):
        self.assertEqual(approval.gate_order(self.p), ["g1", "g2", "g3"])
        self.assertEqual(self.p["gates"]["g3"]["requires"], "g2")


class TasksValidation(Base):
    def run_t(self, strict=False):
        return validate.validate_tasks(self.f, strict=strict)

    def test_missing_artifact(self):
        self.assertIn("MISSING_ARTIFACT", codes(self.run_t()[0]))

    def test_ready_passes_both_strengths(self):
        self.r.write("specs/%s/tasks.md" % FID, tasks())
        for strict in (False, True):
            rep, info = self.run_t(strict)
            self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(info["tasks"], 2)

    def test_unrecognizable_outcome_is_an_unreadable_record(self):
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="looks fine"))
        self.assertEqual(codes(self.run_t()[0]), ["NO_OUTCOME"])

    def test_blocked_needs_a_readable_open_feedback_entry(self):
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", blockers="TF-01"))
        self.assertIn("BLOCKED_WITHOUT_FEEDBACK", codes(self.run_t()[0]))
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "design")], blockers="TF-01"))
        rep, info = self.run_t()
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(info["open_feedback"][0][2], "design")

    def test_feedback_records_must_be_readable(self):
        self.r.write("specs/%s/tasks.md" % FID, tasks(tf=[("TF-01", "maybe", "design")]))
        self.assertIn("FEEDBACK_STATUS", codes(self.run_t()[0]))
        self.r.write("specs/%s/tasks.md" % FID, tasks(tf=[("TF-01", "OPEN", "tasks")]))  # Tasks cannot blame itself
        self.assertIn("FEEDBACK_STAGE", codes(self.run_t()[0]))

    def test_incomplete_outcomes_are_valid_sessions_but_not_approvable(self):
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="DRAFT — NEEDS REVIEW", blockers="incomplete"))
        self.assertTrue(self.run_t()[0].ok)
        self.assertIn("NOT_READY", codes(self.run_t(True)[0]))

    def test_strict_requires_task_items_and_no_open_feedback(self):
        self.r.write("specs/%s/tasks.md" % FID, tasks(items=0))
        self.assertIn("NO_TASKS", codes(self.run_t(True)[0]))
        self.r.write("specs/%s/tasks.md" % FID, tasks(tf=[("TF-01", "OPEN", "design")]))
        self.assertIn("OPEN_FEEDBACK", codes(self.run_t(True)[0]))

    def test_a_ready_list_names_every_requirement_of_the_spec(self):
        self.r.write("specs/%s/spec.md" % FID, spec())
        without = tasks().replace("FR-002, ", "")
        self.r.write("specs/%s/tasks.md" % FID, without)
        for strict in (False, True):
            report = self.run_t(strict)[0]
            self.assertEqual(codes(report), ["TRACEABILITY"])
            self.assertIn("never mentions FR-002", report.errors[0][1])
        # a range, or an ID that only a comment holds, does not count
        for hidden in ("FR-001..FR-003", "<!-- FR-002 needs no work -->"):
            self.r.write("specs/%s/tasks.md" % FID, without + "\n" + hidden)
            self.assertIn("TRACEABILITY", codes(self.run_t()[0]), hidden)
        # a requirement that needs no work says so, with its ID
        self.r.write("specs/%s/tasks.md" % FID, without + "\n## Requirements with no task\n\n- FR-002: the empty case already returns 0.\n")
        self.assertTrue(self.run_t(True)[0].ok, self.run_t(True)[0].errors)
        # a draft is not stopped, only told
        self.r.write("specs/%s/tasks.md" % FID, without.replace("READY FOR ANALYSIS", "DRAFT — NEEDS REVIEW"))
        report = self.run_t()[0]
        self.assertTrue(report.ok, report.errors)
        self.assertEqual([c for c, _m, _a in report.warnings], ["TRACEABILITY"])

    def test_legacy_approval_field_is_invalid(self):
        self.r.write("specs/%s/tasks.md" % FID, tasks(extra="- **Approval**: APPROVED"))
        self.assertIn("LEGACY_APPROVAL", codes(self.run_t()[0]))


class AnalysisValidation(Base):
    def run_a(self, strict=False):
        return validate.validate_analysis(self.f, strict=strict)

    def test_ready_passes_both_strengths(self):
        self.r.write("specs/%s/analysis.md" % FID, analysis())
        for strict in (False, True):
            self.assertTrue(self.run_a(strict)[0].ok)

    def test_blocked_requires_a_material_open_finding(self):
        self.r.write("specs/%s/analysis.md" % FID, analysis(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-01", "OPEN", "ADVISORY", "tasks")], blockers="AF-01"))
        self.assertIn("BLOCKED_WITHOUT_FINDINGS", codes(self.run_a()[0]))

    def test_material_finding_blocks_approval_whatever_the_record_says(self):
        self.r.write("specs/%s/analysis.md" % FID, analysis(af=[("AF-01", "OPEN", "MATERIAL", "design")]))
        rep, _ = self.run_a(True)
        self.assertIn("OPEN_FINDING", codes(rep))
        self.assertTrue(self.run_a(False)[0].ok)  # a session that says READY too early is accepted as a session; the approval check catches it
        self.assertIn("FINDING_OUTCOME", [c for c, _m, _a in self.run_a(False)[0].warnings])

    def test_advisory_findings_do_not_block_and_are_listed(self):
        self.r.write("specs/%s/analysis.md" % FID, analysis(af=[("AF-01", "OPEN", "ADVISORY", "tasks")]))
        rep, info = self.run_a(True)
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(info["open_advisory"][0][0], "AF-01")

    def test_unreadable_findings(self):
        self.r.write("specs/%s/analysis.md" % FID, analysis(af=[("AF-01", "OPEN", "HUGE", "design")]))
        self.assertIn("FEEDBACK_SEVERITY", codes(self.run_a()[0]))
        self.r.write("specs/%s/analysis.md" % FID, analysis(af=[("AF-01", "OPEN", "MATERIAL", "somewhere")], outcome="BLOCKED — MATERIAL FINDINGS"))
        self.assertIn("FEEDBACK_STAGE", codes(self.run_a()[0]))

    def test_earliest_stage_rule(self):
        self.assertEqual(validate.earliest_stage([("a", "t", "tasks"), ("b", "t", "verification")]), "verification")
        self.assertEqual(validate.earliest_stage([("a", "t", "tasks"), ("b", "t", "design"), ("c", "t", "requirements")]), "requirements")
        self.assertIsNone(validate.earliest_stage([]))


class Records(Base):
    def test_unrecorded_output_is_not_current(self):
        self.upstream()
        self.r.g3_files()
        self.assertIn("no record", records.problems(self.r.root, self.f, self.p, "analyze")[0])

    def test_analysis_goes_stale_when_any_examined_artifact_changes(self):
        self.upstream()
        self.g3_ready()
        self.assertEqual(records.problems(self.r.root, self.f, self.p, "analyze"), [])
        for rel, mutate in (("tasks.md", lambda t: t + "\n- [ ] T099 extra\n"), ("plan.md", lambda t: t + "\nedit\n"), ("spec.md", lambda t: t + "\nedit\n"),
                            ("test-plan.md", lambda t: t + "\nedit\n"), ("analysis.md", lambda t: t + "\nhand edit\n")):
            path = self.r.path("specs/%s/%s" % (FID, rel))
            original = read(path)
            self.r.write("specs/%s/%s" % (FID, rel), mutate(original))
            self.assertTrue(records.problems(self.r.root, self.f, self.p, "analyze"), rel)
            self.r.write("specs/%s/%s" % (FID, rel), original)
            self.assertEqual(records.problems(self.r.root, self.f, self.p, "analyze"), [], rel)

    def test_a_new_upstream_file_makes_the_analysis_stale(self):
        self.upstream()
        self.g3_ready()
        self.r.write("specs/%s/data-model.md" % FID, "# model\n")
        self.assertIn("appeared", records.problems(self.r.root, self.f, self.p, "analyze")[0])

    def test_tasks_are_stale_after_upstream_change_but_may_be_hand_edited(self):
        self.upstream()
        self.g3_ready()
        self.assertEqual(records.problems(self.r.root, self.f, self.p, "tasks"), [])
        self.r.write("specs/%s/tasks.md" % FID, read(self.r.path("specs/%s/tasks.md" % FID)) + "\n<!-- hand edit -->\n")
        self.assertEqual(records.problems(self.r.root, self.f, self.p, "tasks"), [])  # the edit staleness is the analysis' concern
        self.r.write("specs/%s/plan.md" % FID, read(self.r.path("specs/%s/plan.md" % FID)) + "\nedit\n")
        self.assertTrue(records.problems(self.r.root, self.f, self.p, "tasks"))

    def test_the_record_lives_where_an_agent_cannot_write(self):
        path = records.record_path(self.r.root, self.f, "analyze")
        self.assertIn(os.sep + ".git" + os.sep + "riff" + os.sep, path)
        sandbox = pol.StagePolicy(self.p, "analyze", self.f.rel).sandbox_deny_paths(self.r.root)
        self.assertTrue(any(d.endswith(os.path.join(".git", "riff")) for d in sandbox))


class Gate(Base):
    def test_entry_checks_pass_for_current_ready_artifacts(self):
        self.upstream()
        self.g3_ready()
        info = stages.gate_ready(self.r.root, self.f, "g3")
        self.assertEqual(info["tasks"], 2)

    def test_stale_analysis_cannot_reach_a_checkpoint_or_approval(self):
        self.upstream()
        self.g3_ready()
        self.r.write("specs/%s/tasks.md" % FID, tasks(items=3))  # tasks changed after the analysis
        with self.assertRaises(Fail) as caught:
            stages.gate_ready(self.r.root, self.f, "g3")
        self.assertIn("stale", caught.exception.title)

    def test_tasks_nobody_produced_cannot_reach_a_checkpoint(self):
        self.upstream()
        self.r.g3_files()  # files exist, but no tasks session recorded producing them
        with self.assertRaises(Fail) as caught:
            stages.gate_ready(self.r.root, self.f, "g3")
        self.assertIn("task list is stale", caught.exception.title)

    def test_g1_approval_is_blocked_until_each_requirements_feedback_has_an_answer_record(self):
        self.r.g1_files()
        self.r.g2_files(outcome="BLOCKED — REQUIREMENTS CLARIFICATION", rf=[("RF-01", "OPEN")], blockers="RF-01")
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-02", "OPEN", "requirements")], blockers="TF-02"))
        self.r.write("specs/%s/analysis.md" % FID, analysis(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-03", "OPEN", "MATERIAL", "requirements")], blockers="AF-03"))
        spec_path = self.r.path("specs/%s/spec.md" % FID)
        good = read(spec_path)
        with self.assertRaises(Fail) as caught:
            stages.gate_ready(self.r.root, self.f, "g1")
        self.assertIn("RF-01", caught.exception.reason)
        for ident in ("RF-01", "TF-02", "AF-03"):
            self.r.write("specs/%s/spec.md" % FID, good.replace("## Assumptions\n", "## Assumptions\n\n- A-009 (`ASSUMED`): %s was discussed but not decided. If false: unknown.\n" % ident, 1))
            with self.assertRaises(Fail):  # a mention does not answer anything
                stages.gate_ready(self.r.root, self.f, "g1")
        answers = "".join("- %s answered: decided by the provider\n" % i for i in ("RF-01", "TF-02", "AF-03"))
        self.r.write("specs/%s/spec.md" % FID, good.replace("## Assumptions\n", "## Clarifications\n\n" + answers + "\n## Assumptions\n", 1))
        stages.gate_ready(self.r.root, self.f, "g1")  # all three answered

    def test_g3_needs_a_valid_g2_approval(self):
        self.r.g1_files()
        self.approve("g1")
        self.r.g2_files()
        self.g3_ready()
        with self.assertRaises(Fail) as caught:
            stages.gate_ready(self.r.root, self.f, "g3")
        self.assertIn("G2 is not approved", caught.exception.title)

    def test_each_blocker_stops_g3(self):
        self.upstream()
        self.g3_ready(tasks_kw={"outcome": "DRAFT — NEEDS REVIEW", "blockers": "x"})
        with self.assertRaises(Fail):
            stages.gate_ready(self.r.root, self.f, "g3")
        self.g3_ready(analysis_kw={"af": [("AF-01", "OPEN", "MATERIAL", "design")], "outcome": "BLOCKED — MATERIAL FINDINGS", "blockers": "AF-01"})
        with self.assertRaises(Fail):
            stages.gate_ready(self.r.root, self.f, "g3")

    def test_approval_binds_the_exact_reviewed_files_and_the_upstream_chain(self):
        self.upstream()
        self.g3_ready()
        self.approve("g3")
        self.assertEqual(approval.verify(self.r.root, self.f, "g3", self.p)["gate"], "g3")
        # changing tasks.md invalidates G3 only
        path = "specs/%s/tasks.md" % FID
        good = read(self.r.path(path))
        self.r.write(path, good + "\nedit\n")
        with self.assertRaises(Fail):
            approval.verify(self.r.root, self.f, "g3", self.p)
        self.assertEqual(approval.verify(self.r.root, self.f, "g2", self.p)["gate"], "g2")
        self.r.write(path, good)
        # changing an approved upstream file invalidates the chain below it
        self.r.write("specs/%s/plan.md" % FID, read(self.r.path("specs/%s/plan.md" % FID)) + "\nedit\n")
        for gate in ("g2", "g3"):
            with self.assertRaises(Fail):
                approval.verify(self.r.root, self.f, gate, self.p)
        self.assertEqual(approval.verify(self.r.root, self.f, "g1", self.p)["gate"], "g1")

    def test_a_replaced_upstream_approval_invalidates_g3(self):
        self.upstream()
        self.g3_ready()
        self.approve("g3")
        approval.invalidate(self.r.root, self.f, "g2", self.p)  # supersede cascades to g3
        self.assertEqual(sorted(t for t in self.r.tags() if t.startswith("riff/approval/")), ["riff/approval/%s/g1" % FID])
        self.assertEqual(len([t for t in self.r.tags() if t.startswith("riff/superseded/")]), 2)

    def test_supersession_cascade_per_gate(self):
        self.upstream()
        self.g3_ready()
        self.approve("g3")
        moved = approval.invalidate(self.r.root, self.f, "g3", self.p)
        self.assertEqual([m[0].split("/")[-1] for m in moved], ["g3"])
        self.assertEqual(sorted(t for t in self.r.tags() if t.startswith("riff/approval/")), ["riff/approval/%s/g1" % FID, "riff/approval/%s/g2" % FID])
        self.g3_ready()
        self.approve("g3", run="again")
        moved = approval.invalidate(self.r.root, self.f, "g1", self.p)
        self.assertEqual(sorted(m[0].split("/")[-1] for m in moved), ["g1", "g2", "g3"])

    def test_approval_requires_this_runs_checkpoint(self):
        self.upstream()
        self.g3_ready()
        approval.make_checkpoint(self.r.root, self.f, "g3", self.p, "run-A")
        with self.assertRaises(Fail) as caught:
            approval.approve(self.r.root, self.f, "g3", self.p, "run-B")
        self.assertIn("stale checkpoint", caught.exception.title)

    def test_files_changed_during_review_are_not_approved(self):
        self.upstream()
        self.g3_ready()
        approval.make_checkpoint(self.r.root, self.f, "g3", self.p, "run-A")
        self.r.write("specs/%s/analysis.md" % FID, read(self.r.path("specs/%s/analysis.md" % FID)) + "\nedit\n")
        with self.assertRaises(Fail) as caught:
            approval.approve(self.r.root, self.f, "g3", self.p, "run-A")
        self.assertIn("changed during review", caught.exception.title)


class Outcomes(Base):
    def final(self):
        return stages.final_outcome(self.r.root, self.f, "g3")

    def test_ready(self):
        self.upstream()
        self.g3_ready()
        self.assertEqual(self.final()["outcome"], "ready")

    def test_tasks_blocked_routes_to_the_earliest_stage_of_the_open_feedback(self):
        self.upstream()
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "design"), ("TF-02", "OPEN", "requirements")], blockers="x"))
        result = self.final()
        self.assertEqual((result["outcome"], result["next"]), ("blocked", "g1"))

    def test_tasks_draft_and_stale(self):
        self.upstream()
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="DRAFT — NEEDS REVIEW", blockers="x"))
        self.assertEqual((self.final()["outcome"], self.final()["next"]), ("draft", "g3"))
        self.r.write("specs/%s/tasks.md" % FID, tasks())  # ready but no record of the session
        self.assertEqual(self.final()["outcome"], "stale")

    def test_analysis_findings_route_by_responsible_stage(self):
        self.upstream()
        for stage, expected in (("requirements", "g1"), ("design", "g2"), ("verification", "g2"), ("tasks", "g3")):
            self.g3_ready(analysis_kw={"outcome": "BLOCKED — MATERIAL FINDINGS", "af": [("AF-01", "OPEN", "MATERIAL", stage)], "blockers": "AF-01"})
            result = self.final()
            self.assertEqual((result["outcome"], result["next"]), ("blocked", expected), stage)

    def test_multiple_findings_go_to_the_earliest_stage(self):
        self.upstream()
        self.g3_ready(analysis_kw={"outcome": "BLOCKED — MATERIAL FINDINGS", "blockers": "x",
                                   "af": [("AF-01", "OPEN", "MATERIAL", "tasks"), ("AF-02", "OPEN", "MATERIAL", "verification"), ("AF-03", "OPEN", "MATERIAL", "requirements")]})
        self.assertEqual(self.final()["next"], "g1")

    def test_g2_outcomes(self):
        self.r.g1_files()
        self.approve("g1")
        self.r.g2_files(outcome="BLOCKED — REQUIREMENTS CLARIFICATION", rf=[("RF-01", "OPEN")], blockers="RF-01")
        self.assertEqual((stages.final_outcome(self.r.root, self.f, "g2")["outcome"], stages.final_outcome(self.r.root, self.f, "g2")["next"]), ("blocked", "g1"))
        self.r.g2_files(outcome="DRAFT — NEEDS REVIEW", hd=[("HD-01", "OPEN")], blockers="HD-01")
        self.assertEqual(stages.final_outcome(self.r.root, self.f, "g2")["outcome"], "draft")
        self.r.g2_files()
        self.assertEqual(stages.final_outcome(self.r.root, self.f, "g2")["outcome"], "ready")


class Reviewed(Base):
    """Defects an independent review found in the first version of this milestone; each has a direct test."""

    def answer(self, *ids):
        text = read(self.r.path("specs/%s/spec.md" % FID))
        lines = "".join("- %s answered: decided\n" % i for i in ids)
        self.r.write("specs/%s/spec.md" % FID, text.replace("## Assumptions\n", "## Clarifications\n\n" + lines + "\n## Assumptions\n", 1))

    def test_an_answered_entry_cannot_stay_open_or_be_reused(self):
        self.r.g1_files()
        self.answer("RF-01", "TF-01", "AF-01")
        self.r.g2_files(outcome="BLOCKED — REQUIREMENTS CLARIFICATION", rf=[("RF-01", "OPEN")], blockers="RF-01")
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "requirements")], blockers="TF-01"))
        self.r.write("specs/%s/analysis.md" % FID, analysis(outcome="BLOCKED — MATERIAL FINDINGS", af=[("AF-01", "OPEN", "MATERIAL", "requirements")], blockers="AF-01"))
        for stage in ("plan", "tasks", "analyze"):
            with self.assertRaises(Fail) as caught:
                stages.check_answered_entries_closed(self.r.root, self.f, stage, "run")
            self.assertIn("answered feedback was left open", caught.exception.title)
        # closed, or superseded by a new id, is fine
        self.r.g2_files(outcome="BLOCKED — REQUIREMENTS CLARIFICATION", rf=[("RF-01", "RESOLVED (2026-12-23, planning session: superseded by RF-02)"), ("RF-02", "OPEN")], blockers="RF-02")
        stages.check_answered_entries_closed(self.r.root, self.f, "plan", "run")

    def test_template_samples_are_not_live_entries(self):
        base = os.path.join(REPO, ".specify", "templates", "overrides")
        self.assertEqual(validate.rf_entries(read(os.path.join(base, "plan-template.md")))[0], [])
        self.assertEqual(validate.tf_entries(read(os.path.join(base, "tasks-template.md")))[0], [])
        self.assertEqual(validate.af_entries(read(os.path.join(base, "analysis-template.md")))[0], [])
        # an unfilled bracket title is not an entry even outside a comment
        self.assertEqual(validate.rf_entries("## Requirements Feedback\n\n### RF-01: [readable title]\n- **Status**: OPEN\n")[0], [])

    def test_a_record_is_refused_when_a_file_changed_after_the_session_ended(self):
        from riffsdd import scope
        self.upstream()
        self.r.g3_files()
        snapshot = scope.snapshot(self.r.root)
        self.assertEqual(records.drift(self.r.root, self.f, self.p, "analyze", snapshot), [])
        self.r.write("specs/%s/tasks.md" % FID, read(self.r.path("specs/%s/tasks.md" % FID)) + "\n- [ ] T050 later hand edit\n")
        self.assertEqual(records.drift(self.r.root, self.f, self.p, "analyze", snapshot), ["specs/%s/tasks.md" % FID])
        self.r.write("specs/%s/analysis.md" % FID, read(self.r.path("specs/%s/analysis.md" % FID)) + "\nedited\n")
        self.assertIn("specs/%s/analysis.md" % FID, records.drift(self.r.root, self.f, self.p, "analyze", snapshot))
        # tasks and plan outputs may be hand-fixed; only their inputs must match
        self.assertEqual(records.drift(self.r.root, self.f, self.p, "tasks", snapshot), [])
        # and the stage refuses to write the record
        with self.assertRaises(Fail) as caught:
            stages.records_save(self.r.root, self.f, self.p, "analyze", "run", "sid", {"after": snapshot})
        self.assertIn("files changed after the analyze session ended", caught.exception.title)
        stages.records_save(self.r.root, self.f, self.p, "tasks", "run", "sid", {"after": scope.snapshot(self.r.root)})  # nothing drifted: saved

    def test_an_outcome_line_cannot_hide_open_feedback_from_routing(self):
        self.upstream()
        self.r.write("specs/%s/tasks.md" % FID, tasks(tf=[("TF-01", "OPEN", "design")]))  # says READY but an entry is OPEN
        records.save(self.r.root, self.f, self.p, "tasks", "r", "s")
        result = stages.final_outcome(self.r.root, self.f, "g3")
        self.assertEqual((result["outcome"], result["next"]), ("blocked", "g2"))
        self.r.write("specs/%s/tasks.md" % FID, tasks())
        records.save(self.r.root, self.f, self.p, "tasks", "r", "s")
        self.r.write("specs/%s/analysis.md" % FID, analysis(af=[("AF-01", "OPEN", "MATERIAL", "tasks")]))  # READY line, open material finding
        records.save(self.r.root, self.f, self.p, "analyze", "r", "s")
        result = stages.final_outcome(self.r.root, self.f, "g3")
        self.assertEqual((result["outcome"], result["next"]), ("blocked", "g3"))

    def test_the_analysis_record_covers_the_constraints_and_constitution_it_cites(self):
        self.upstream()
        self.g3_ready()
        base = records.load(self.r.root, self.f, "analyze")["inputs"]
        self.assertTrue(any(k.endswith("constitution.md") for k in base))
        self.r.write(".specify/memory/constitution.md", read(self.r.path(".specify/memory/constitution.md")) + "\nchange\n")
        self.assertTrue(any("constitution" in p for p in records.problems(self.r.root, self.f, self.p, "analyze")))


class Routing(Base):
    def test_g3_route_reuses_current_work(self):
        self.upstream()
        self.g3_ready()
        route = stages.route_g3(self.r.root, self.f)
        self.assertEqual((route["run_tasks"], route["run_analyze"]), (False, False))
        route = stages.route_g3(self.r.root, self.f, revise=True)
        self.assertTrue(route["run_tasks"])
        self.assertFalse(route["run_analyze"])  # decided again after the tasks session

    def test_g3_route_runs_only_what_changed(self):
        self.upstream()
        self.g3_ready()
        self.r.write("specs/%s/analysis.md" % FID, analysis() + "\n")  # analysis hand-edited
        route = stages.route_g3(self.r.root, self.f)
        self.assertEqual((route["run_tasks"], route["run_analyze"]), (False, True))
        self.g3_ready()
        self.r.write("specs/%s/plan.md" % FID, read(self.r.path("specs/%s/plan.md" % FID)) + "\nnew\n")
        route = stages.route_g3(self.r.root, self.f)
        self.assertTrue(route["run_tasks"])

    def test_g3_route_blocked_tasks_do_not_trigger_analysis(self):
        self.upstream()
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "design")], blockers="TF-01"))
        records.save(self.r.root, self.f, self.p, "tasks", "r", "s")
        route = stages.route_g3(self.r.root, self.f)
        self.assertEqual((route["run_tasks"], route["run_analyze"]), (True, False))

    def test_g2_route_reuses_a_current_ready_plan(self):
        self.r.g1_files()
        self.approve("g1")
        self.r.g2_files()
        self.assertTrue(stages.route_g2(self.r.root, self.f)["run_plan"])  # no record yet
        records.save(self.r.root, self.f, self.p, "plan", "r", "s")
        self.assertFalse(stages.route_g2(self.r.root, self.f)["run_plan"])
        self.assertTrue(stages.route_g2(self.r.root, self.f, revise=True)["run_plan"])
        self.r.write("specs/%s/spec.md" % FID, read(self.r.path("specs/%s/spec.md" % FID)) + "\nedit\n")
        self.assertTrue(stages.route_g2(self.r.root, self.f)["run_plan"])

    def test_answered_feedback_is_recognised_for_all_three_prefixes(self):
        from riffsdd import docs
        text = "## Clarifications\n\n- RF-01 answered: a\n- TF-02 answered: b\n- **AF-03 answered**: c\n- AF-04 mention only\n"
        self.assertEqual(docs.answered_feedback(text), {"RF-01", "TF-02", "AF-03"})


class Dispatcher(Base):
    def nxt(self, run="r1", revise=False):
        return pipeline.next_action(self.r.root, self.f, run, revise=revise)

    def test_new_feature_starts_at_g1(self):
        self.r.write("specs/%s/spec.md" % FID, "x")
        result = self.nxt()
        self.assertEqual((result["target"], result["confirm"]), ("g1", False))

    def test_forward_progress_needs_no_confirmation(self):
        self.r.g1_files()
        self.approve("g1")
        self.assertEqual((self.nxt()["target"], self.nxt("r2")["confirm"]), ("g2", False))
        self.r.g2_files()
        self.approve("g2")
        self.assertEqual(self.nxt("r3")["target"], "g3")
        self.g3_ready()
        self.approve("g3")
        self.assertEqual(self.nxt("r4")["target"], "done")

    def test_feedback_routes_backward_with_confirmation_and_text(self):
        self.upstream()
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "requirements")], blockers="TF-01"))
        records.save(self.r.root, self.f, self.p, "tasks", "r", "s")
        result = self.nxt()
        self.assertEqual((result["target"], result["confirm"]), ("g1", True))
        self.assertIn("TF-01", result["feedback"])

    def test_design_feedback_is_addressed_once_planning_ran_after_it_was_raised(self):
        self.upstream()
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "design")], blockers="TF-01"))
        records.save(self.r.root, self.f, self.p, "tasks", "r", "s")
        self.assertEqual(self.nxt()["target"], "g2")
        records.save(self.r.root, self.f, self.p, "plan", "r2", "s2")  # planning ran after the feedback was raised
        self.assertEqual(self.nxt("r2")["target"], "g3")

    def test_earliest_stage_wins(self):
        self.upstream()
        self.g3_ready(analysis_kw={"outcome": "BLOCKED — MATERIAL FINDINGS", "blockers": "x",
                                   "af": [("AF-01", "OPEN", "MATERIAL", "tasks"), ("AF-02", "OPEN", "MATERIAL", "design")]})
        self.assertEqual(self.nxt()["target"], "g2")

    def test_no_progress_is_detected_within_a_run_only(self):
        self.r.g1_files()
        self.approve("g1")
        self.assertEqual(self.nxt("same")["target"], "g2")
        self.assertEqual(self.nxt("same")["target"], "stop")  # nothing changed between two dispatches of G2
        self.assertEqual(self.nxt("new-run")["target"], "g2")  # a new run may try again

    def test_alternating_stages_that_change_nothing_are_stopped_too(self):
        self.upstream()
        self.r.write("specs/%s/tasks.md" % FID, tasks(outcome="BLOCKED — UPSTREAM FEEDBACK", tf=[("TF-01", "OPEN", "design")], blockers="TF-01"))
        records.save(self.r.root, self.f, self.p, "tasks", "r", "s")
        self.assertEqual(self.nxt("loop")["target"], "g2")  # design feedback: planning runs
        records.save(self.r.root, self.f, self.p, "plan", "r", "s")  # ...and changes nothing
        self.assertEqual(self.nxt("loop")["target"], "g3")
        records.save(self.r.root, self.f, self.p, "tasks", "r", "s")  # tasks raise the same question again
        self.assertEqual(self.nxt("loop")["target"], "stop")  # G2 again with identical artifacts and the same feedback

    def test_revise_reopens_requirements_once(self):
        self.upstream()
        first = self.nxt("r", revise=True)
        self.assertEqual((first["target"], first["revise"], first["confirm"]), ("g1", "true", False))
        second = self.nxt("r", revise=True)
        self.assertNotEqual(second["revise"], "true")


if __name__ == "__main__":
    unittest.main()
