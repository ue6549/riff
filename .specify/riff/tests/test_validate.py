"""Workflow-control checks only. Engineering quality (section layout, references, traceability, matrices) is the agent's and the reviewer's job
and is deliberately not tested here."""
import os
import re
import unittest

from fixtures import *  # noqa
from riffsdd import docs, stages, validate

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
SPEC = "specs/001-cache-count/spec.md"
CHK = "specs/001-cache-count/checklists/requirements.md"


def codes(report):
    return sorted({c for c, _m, _a in report.errors})


def warn_codes(report):
    return sorted({c for c, _m, _a in report.warnings})


class G1(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.f = self.r.feature()

    def tearDown(self):
        self.r.cleanup()

    def run_g1(self, strict=True):
        return validate.validate_g1(self.f, strict=strict)

    def edit_spec(self, old, new):
        text = read(self.r.path(SPEC))
        self.assertIn(old, text)
        self.r.write(SPEC, text.replace(old, new, 1))

    def test_valid_passes_strict(self):
        self.r.g1_files()
        rep, _ = self.run_g1()
        self.assertTrue(rep.ok, rep.errors)

    # ---- hard checks after a session
    def test_missing_or_empty_artifacts(self):
        self.assertIn("MISSING_ARTIFACT", codes(self.run_g1()[0]))
        self.r.write(SPEC, "")
        self.assertIn("MISSING_ARTIFACT", codes(self.run_g1()[0]))
        self.r.g1_files()
        os.remove(self.r.path(CHK))
        self.assertIn("MISSING_ARTIFACT", codes(self.run_g1(strict=False)[0]))

    def test_untouched_template_is_detected_but_one_leftover_placeholder_is_not(self):
        self.r.write(SPEC, read(os.path.join(REPO, ".specify/templates/overrides/spec-template.md")))
        self.r.write(CHK, checklist())
        self.assertEqual(codes(self.run_g1(strict=False)[0]), ["TEMPLATE_UNTOUCHED"])
        self.r.g1_files()
        self.edit_spec("- **FR-002**: An empty section MUST report 0.", "- **FR-002**: An empty section MUST report [value].")
        rep, _ = self.run_g1()
        self.assertTrue(rep.ok, rep.errors)  # legitimate bracketed text is never a failure

    def test_no_recognizable_outcome_is_invalid_but_unusual_layout_is_not(self):
        self.r.g1_files()
        self.edit_spec("- **Readiness result**: READY FOR G1 REVIEW. Reasons: all checks pass", "- **Readiness result**: looks fine")
        self.assertEqual(codes(self.run_g1(strict=False)[0]), ["NO_OUTCOME"])
        # record not under a "G1 Record" heading, almost no sections, odd ids: still a usable result
        self.r.write(SPEC, "# Spec\n\nFR-1 prose\n\n- **FR-001**: thing\n\n## Contract Conflicts\n\nnone found\n\n## Open Decisions\n\nnone found\n\n"
                           "- **Readiness result**: NOT READY. Reasons: x\n")
        rep, _ = self.run_g1(strict=False)
        self.assertTrue(rep.ok, rep.errors)

    def test_duplicate_outcome_field_is_ambiguous(self):
        self.r.g1_files()
        self.r.write(SPEC, read(self.r.path(SPEC)) + "\n- **Readiness result**: NOT READY. Reasons: again\n")
        self.assertIn("DUPLICATE_FIELD", codes(self.run_g1(strict=False)[0]))

    def test_legacy_approval_field_is_invalid_even_when_approved(self):
        self.r.g1_files(approval_line="- **Approval**: APPROVED")
        self.assertIn("LEGACY_APPROVAL", codes(self.run_g1(strict=False)[0]))
        self.r.g1_files(approval_line="  - **Approval**: pending")
        self.assertIn("LEGACY_APPROVAL", codes(self.run_g1(strict=False)[0]))

    def test_valid_incomplete_results_pass_the_session_check(self):
        for kwargs in (dict(ready=False, od_status="OPEN"), dict(ready=True, od_status="OPEN"), dict(ready=False, marker=True)):
            self.r.g1_files(**kwargs)
            rep, info = self.run_g1(strict=False)
            self.assertTrue(rep.ok, (kwargs, rep.errors))
            self.assertTrue(info["blockers"], kwargs)

    def test_incomplete_but_inconsistent_claims_are_advisory_after_the_session(self):
        self.r.g1_files(ready=True, od_status="OPEN")
        rep, _ = self.run_g1(strict=False)
        self.assertIn("READY_CLAIM", warn_codes(rep))

    # ---- approval readiness (strict)
    def test_strict_requires_ready_result(self):
        self.r.g1_files(ready=False)
        self.assertIn("NOT_READY", codes(self.run_g1()[0]))

    def test_strict_blocks_open_decision_even_if_record_says_ready(self):
        self.r.g1_files(ready=True, od_status="OPEN")
        self.assertIn("UNRESOLVED", codes(self.run_g1()[0]))

    def test_strict_blocks_unrecognized_decision_status(self):
        self.r.g1_files()
        self.edit_spec("| ANSWERED |", "| maybe |")
        self.assertIn("unrecognized status", "; ".join(m for _c, m, _a in self.run_g1()[0].errors))

    def test_a_withdrawn_decision_is_closed(self):
        # regression: the Clarify skill withdraws superseded decisions; the validator once rejected that and looped the session
        self.r.g1_files()
        self.edit_spec("| ANSWERED |", "| WITHDRAWN |")
        self.assertNotIn("unrecognized status", "; ".join(m for _c, m, _a in self.run_g1()[0].errors))

    def test_strict_blocks_clarify_readiness_row(self):
        self.r.g1_files()
        self.edit_spec("| performance | not applicable |", "| performance | CLARIFY |")  # the word used before `open`
        rep, info = self.run_g1()
        self.assertIn("area performance is still open", "; ".join(info["blockers"]))
        self.assertIn("UNRESOLVED", codes(rep))

    def test_strict_blocks_any_unchecked_item_however_indented(self):
        self.r.g1_files()
        self.r.write(CHK, checklist() + "\n   - [ ] CHK009 Indented condition.\n* [ ] CHK010 Star bullet.\n")
        _rep, info = self.run_g1()
        self.assertEqual([b for b in info["blockers"] if "unchecked" in b], ["CHK009 unchecked", "CHK010 unchecked"])

    def test_strict_blocks_marker_and_open_conflict_and_blockers_text(self):
        self.r.g1_files(marker=True)
        self.assertIn("UNRESOLVED", codes(self.run_g1()[0]))
        self.r.g1_files()
        self.edit_spec("none found", "| ID | Status |\n|---|---|\n| CON-001 | OPEN |")
        self.assertIn("CON-001 is OPEN", self.run_g1()[1]["blockers"])
        self.r.g1_files()
        self.edit_spec("- **Open blockers**: none", "- **Open blockers**: OD-001")
        self.assertIn("UNRESOLVED", codes(self.run_g1()[0]))

    def test_strict_requires_checklist_items(self):
        self.r.g1_files()
        self.r.write(CHK, "# Checklist\n\nnothing here\n")
        self.assertIn("CHECKLIST_EMPTY", codes(self.run_g1()[0]))

    def test_suffixed_ids_and_loose_references_are_not_policed(self):
        self.r.g1_files()
        self.edit_spec("- **FR-002**: An empty", "- **FR-002a**: An empty")
        rep, _ = self.run_g1()
        self.assertTrue(rep.ok, rep.errors)
        self.edit_spec("(covers FR-002)", "(covers FR-777)")
        rep, _ = self.run_g1()
        self.assertTrue(rep.ok, rep.errors)  # dangling reference: the agent's self-review and the reviewer, not a script

    def test_checklist_count_text_is_not_policed(self):
        self.r.g1_files(passing="9/9")
        rep, _ = self.run_g1()
        self.assertTrue(rep.ok, rep.errors)

    def test_no_session_stamp_is_required(self):
        self.r.g1_files()
        self.assertNotIn("Assessed in session", read(self.r.path(SPEC)))
        self.assertTrue(self.run_g1()[0].ok)

    # ---- actual artifacts of the failed H1 run cd641fa8
    def test_real_incomplete_spec_from_run_cd641fa8_is_a_valid_incomplete_result(self):
        data = os.path.join(DATA, "failed-run-cd641fa8")
        self.r.write(SPEC, read(os.path.join(data, "spec.md")))
        self.r.write(CHK, read(os.path.join(data, "requirements.md")))
        rep, info = self.run_g1(strict=False)
        self.assertTrue(rep.ok, rep.errors)
        self.assertTrue(info["readiness"].startswith("NOT READY"))
        self.assertIn("OD-003 is OPEN", info["blockers"])
        self.assertEqual(info["checklist"], "15/25")
        # never approvable as is: an old area table, and assumption lines that do not say whether they are assumed or suggested
        self.assertEqual(codes(self.run_g1(strict=True)[0]), ["AREA_MISSING", "ASSUMPTION_UNREADABLE", "NOT_READY", "UNRESOLVED"])
        route = stages.route_g1(self.r.root, self.f)
        self.assertFalse(route["run_specify"])
        self.assertTrue(route["run_clarify"])


class Feedback(unittest.TestCase):
    """The answer record for planning feedback."""

    def test_only_an_explicit_record_inside_clarifications_answers(self):
        body = "## Clarifications\n\n### Session 2026-12-22\n\n- Q: x -> A: y (RF-01 from plan.md)\n- RF-02 answered: 0 for an empty section\n- **RF-03 answered**: see FR-004\n- RF-04 answered:\n\n## Assumptions\n\n- RF-05 answered: elsewhere\n"
        self.assertEqual(docs.answered_feedback(body), {"RF-02", "RF-03"})
        self.assertEqual(docs.answered_feedback("## Assumptions\n\nRF-01 from plan.md\n"), set())


class G2(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.f = self.r.feature()
        self.r.g1_files()

    def tearDown(self):
        self.r.cleanup()

    def run_g2(self, strict=False):
        return validate.validate_g2(self.f, strict=strict, spec_ids=validate.spec_ids_of(self.f))

    def test_valid_ready_passes_both_strengths(self):
        self.r.g2_files()
        for strict in (False, True):
            rep, info = self.run_g2(strict)
            self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(info["outcome"], validate.G2_OUTCOMES[2])

    def test_missing_plan_is_invalid_and_missing_test_plan_only_blocks_approval(self):
        self.assertIn("MISSING_ARTIFACT", codes(self.run_g2()[0]))
        self.r.write("specs/001-cache-count/plan.md", plan())
        self.assertTrue(self.run_g2()[0].ok)
        self.assertIn("MISSING_ARTIFACT", codes(self.run_g2(strict=True)[0]))

    def test_no_recognizable_outcome(self):
        self.r.g2_files(outcome="Finished")
        self.assertIn("NO_OUTCOME", codes(self.run_g2()[0]))

    def test_legacy_approval_in_plan(self):
        self.r.g2_files(extra="\n- **Approval**: APPROVED\n")
        self.assertIn("LEGACY_APPROVAL", codes(self.run_g2()[0]))

    def test_blocked_requires_a_readable_open_feedback_entry(self):
        self.r.g2_files(outcome=validate.G2_OUTCOMES[0], blockers="RF-01")
        self.assertIn("BLOCKED_WITHOUT_FEEDBACK", codes(self.run_g2()[0]))
        self.r.g2_files(outcome=validate.G2_OUTCOMES[0], rf=[("RF-01", "OPEN")], blockers="RF-01")
        rep, info = self.run_g2()
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(len(info["open_rf"]), 1)

    def test_feedback_heading_variants_are_read(self):
        self.r.g2_files(outcome=validate.G2_OUTCOMES[0], rf=[("RF-01", "OPEN")], blockers="RF-01")
        text = read(self.r.path("specs/001-cache-count/plan.md")).replace("### RF-01: ", "### RF-01 — ")
        self.r.write("specs/001-cache-count/plan.md", text)
        self.assertTrue(self.run_g2()[0].ok)

    def test_unreadable_feedback_status_is_invalid(self):
        self.r.g2_files(rf=[("RF-01", "maybe")])
        self.assertIn("RF_STATUS", codes(self.run_g2()[0]))

    def test_strict_blocks_open_feedback_draft_open_decision_and_blockers(self):
        self.r.g2_files(outcome=validate.G2_OUTCOMES[0], rf=[("RF-01", "OPEN")], blockers="RF-01")
        self.assertTrue({"NOT_READY", "OPEN_FEEDBACK"} <= set(codes(self.run_g2(True)[0])))
        self.r.g2_files(outcome=validate.G2_OUTCOMES[1])
        self.assertIn("NOT_READY", codes(self.run_g2(True)[0]))
        self.r.g2_files(hd=[("HD-01", "OPEN")])
        self.assertIn("OPEN_DECISION", codes(self.run_g2(True)[0]))
        self.r.g2_files(hd=[("HD-01", "DECIDED (2026-12-22, Dana: option a)")])
        self.assertTrue(self.run_g2(True)[0].ok)
        self.r.g2_files(blockers="TQ-01")
        self.assertIn("UNRESOLVED", codes(self.run_g2(True)[0]))

    def test_resolved_feedback_allows_ready(self):
        self.r.g2_files(rf=[("RF-01", "RESOLVED (2026-12-22, planning session: spec says 0)")])
        self.assertTrue(self.run_g2(True)[0].ok)

    def test_a_requirement_the_plan_never_writes_stops_a_ready_plan_and_is_a_warning_on_a_draft(self):
        self.r.g2_files()
        self.r.write("specs/001-cache-count/plan.md", plan().replace("FR-002, AC-002", "AC-002"))
        self.r.write("specs/001-cache-count/test-plan.md", test_plan().replace("FR-002", "AC-002"))
        for strict in (False, True):
            self.assertIn("TRACEABILITY", codes(self.run_g2(strict)[0]))
        self.r.write("specs/001-cache-count/plan.md", plan(outcome="DRAFT — NEEDS REVIEW").replace("FR-002, AC-002", "AC-002"))
        rep, _ = self.run_g2(False)
        self.assertTrue(rep.ok, rep.errors)
        self.assertIn("TRACEABILITY", warn_codes(rep))
        self.r.write("specs/001-cache-count/plan.md", plan().replace("FR-002, AC-002", "`FR-002`, AC-002"))  # written as code still counts
        self.assertTrue(self.run_g2(True)[0].ok)

    def test_realistic_blocked_plan_with_incomplete_planning_is_a_valid_outcome(self):
        data = os.path.join(DATA, "blocked-plan")
        self.r.write("specs/001-cache-count/plan.md", read(os.path.join(data, "plan.md")))
        self.r.write("specs/001-cache-count/test-plan.md", read(os.path.join(data, "test-plan.md")))
        rep, info = self.run_g2()
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(rep.warnings, [])  # no traceability noise on a blocked plan
        self.assertEqual(info["outcome"], validate.G2_OUTCOMES[0])
        self.assertFalse(self.run_g2(True)[0].ok)  # and it cannot be approved


if __name__ == "__main__":
    unittest.main()
