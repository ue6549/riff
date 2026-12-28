"""Six ways an open point used to be skipped because of a small formatting difference, so that a gate opened. Each must now be read or stop the gate."""
import unittest

from fixtures import *  # noqa
from riffsdd import docs, questions, validate

SPEC = "specs/001-cache-count/spec.md"
PLAN = "specs/001-cache-count/plan.md"
CONFLICTS = "| ID | Conflict | Developer's choice and rationale | Status |\n|---|---|---|---|\n| %s | A default is added that rule 3 forbids | keep the rule (Dana, 2026-12-28) | %s |"


class Base(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.f = self.r.feature()
        self.r.g1_files()

    def tearDown(self):
        self.r.cleanup()

    def edit(self, rel, old, new):
        text = read(self.r.path(rel))
        self.assertIn(old, text)
        self.r.write(rel, text.replace(old, new, 1))

    def assert_stops(self, result, *words):
        report = result[0]
        self.assertFalse(report.ok, "the gate would open")
        said = " ".join(m for _c, m, _a in report.errors)
        for word in words:
            self.assertIn(word, said)


class Status(Base):
    def test_a_conflict_with_a_blank_or_unknown_status_stops_and_names_line_and_allowed_values(self):
        for status in ("", "open-ish", "TBD"):
            self.r.g1_files()
            self.edit(SPEC, "none found", CONFLICTS % ("CON-001", status))
            self.assert_stops(validate.validate_g1(self.f, strict=False), "line ", "CON-001", "OPEN, DECIDED, G1-CONFIRMED or WITHDRAWN")

    def test_the_listed_statuses_are_read(self):
        for status in ("DECIDED (G1 confirmation pending)", "G1-CONFIRMED", "WITHDRAWN", "**DECIDED**"):
            self.r.g1_files()
            self.edit(SPEC, "none found", CONFLICTS % ("CON-001", status))
            report, _info = validate.validate_g1(self.f, strict=True)
            self.assertTrue(report.ok, report.errors)

    def test_a_table_without_a_status_column_stops(self):
        self.edit(SPEC, "none found", "| ID | Conflict |\n|---|---|\n| CON-001 | something |")
        self.assert_stops(validate.validate_g1(self.f, strict=False), "CON-001")


class Identifier(Base):
    def test_a_bold_linked_or_quoted_id_is_read(self):
        for written in ("**CON-001**", "[CON-001](#con-001)", "`CON-001`", "__CON-001__"):
            self.r.g1_files()
            self.edit(SPEC, "none found", CONFLICTS % (written, "OPEN"))
            _report, info = validate.validate_g1(self.f, strict=True)
            self.assertTrue(any(b.startswith("CON-001") for b in info["blockers"]), "%s was skipped: %s" % (written, info["blockers"]))
        self.r.g1_files()
        self.edit(SPEC, "| OD-001 | Which default? | acceptance | a or b | ANSWERED |", "| **OD-001** | Which default? | acceptance | a or b | OPEN |")
        _report, info = validate.validate_g1(self.f, strict=True)
        self.assertTrue(any(b.startswith("OD-001") for b in info["blockers"]), info["blockers"])

    def test_an_id_that_cannot_be_read_stops(self):
        for written in ("OD one", "OD-001 / OD-002", ""):
            self.r.g1_files()
            self.edit(SPEC, "| OD-001 |", "| %s |" % written)
            self.assert_stops(validate.validate_g1(self.f, strict=False), "line ", "OD-001")

    def test_a_row_outside_a_table_with_a_header_is_not_skipped(self):
        self.edit(SPEC, "| 2026-12-22, maintainer: a |", "| 2026-12-22, maintainer: a |\n\n| OD-002 | Second question | x | a | OPEN | |")
        self.assert_stops(validate.validate_g1(self.f, strict=False), "line ", "OD-002")


class Section(Base):
    def test_a_missing_or_renamed_section_stops(self):
        for heading in ("## Open Decisions", "## Contract Conflicts"):
            self.r.g1_files()
            self.edit(SPEC, heading, "## Other things")
            self.assert_stops(validate.validate_g1(self.f, strict=False), heading[3:])

    def test_none_found_inside_the_section_is_fine(self):
        report, _info = validate.validate_g1(self.f, strict=True)
        self.assertTrue(report.ok, report.errors)


class OpenBlockers(Base):
    def test_only_a_plain_none_is_none(self):
        for value in ("None except OD-006", "none, but OD-006", "n/a", "-", ""):
            self.r.g1_files()
            self.edit(SPEC, "- **Open blockers**: none", "- **Open blockers**: " + value)
            self.assert_stops(validate.validate_g1(self.f, strict=True), "Open blockers", "none")

    def test_plain_none_passes(self):
        for value in ("none", "None.", "**none**"):
            self.r.g1_files()
            self.edit(SPEC, "- **Open blockers**: none", "- **Open blockers**: " + value)
            report, _info = validate.validate_g1(self.f, strict=True)
            self.assertTrue(report.ok, "%s: %s" % (value, report.errors))


class FeedbackHeading(Base):
    def test_an_entry_is_read_at_any_heading_level(self):
        for marks in ("#", "##", "####", "######"):
            self.r.g2_files(rf=[("RF-01", "OPEN")], outcome=validate.G2_OUTCOMES[0])
            self.edit(PLAN, "### RF-01", marks + " RF-01")
            _report, info = validate.validate_g2(self.f)
            self.assertEqual([e.split(":")[0] for e in info["open_rf"]], ["RF-01"], marks)

    def test_a_decorated_heading_is_read_and_an_unreadable_one_stops(self):
        self.r.g2_files(rf=[("RF-01", "OPEN")], outcome=validate.G2_OUTCOMES[0])
        self.edit(PLAN, "### RF-01", "### **RF-01**")
        self.assertEqual(len(validate.validate_g2(self.f)[1]["open_rf"]), 1)
        self.r.g2_files(rf=[("RF-01", "OPEN")])
        self.edit(PLAN, "### RF-01:", "### Question RF-01:")
        self.assert_stops(validate.validate_g2(self.f), "line ", "RF-01")

    def test_the_other_feedback_documents(self):
        self.r.g3_files(tasks_kw={"tf": [("TF-01", "OPEN", "design")]}, analysis_kw={"af": [("AF-01", "OPEN", "MATERIAL", "tasks")]})
        self.edit("specs/001-cache-count/tasks.md", "### TF-01", "#### TF-01")
        self.edit("specs/001-cache-count/analysis.md", "### AF-01", "#### AF-01")
        self.assertEqual([e[0] for e in validate.validate_tasks(self.f)[1]["open_feedback"]], ["TF-01"])
        self.assertEqual([e[0] for e in validate.validate_analysis(self.f)[1]["open_material"]], ["AF-01"])


class WithdrawnDecision(Base):
    def test_withdrawn_with_a_reason_does_not_block(self):
        self.r.g2_files(hd=[("HD-01", "WITHDRAWN (the spec now fixes the lock)")])
        report, _info = validate.validate_g2(self.f, strict=True)
        self.assertTrue(report.ok, report.errors)

    def test_withdrawn_without_a_reason_stops(self):
        self.r.g2_files(hd=[("HD-01", "WITHDRAWN")])
        self.assert_stops(validate.validate_g2(self.f, strict=False), "line ", "HD-01", "WITHDRAWN (why)")

    def test_a_bold_human_decision_id_is_not_skipped(self):
        self.r.g2_files(hd=[("**HD-01**", "OPEN")])
        report, info = validate.validate_g2(self.f, strict=True)
        self.assertFalse(report.ok)
        self.assertEqual(info["open_decisions"], ["HD-01"])


class OpenArea(Base):
    """A row of the readiness table marked `open` blocks G1 unless every open decision it names was accepted as a risk."""

    def row(self, text, od="ANSWERED"):
        self.r.g1_files(od_status=od)
        self.edit(SPEC, "| performance | not applicable | no speed limit applies to this read |", "| performance | open | %s |" % text)
        return validate.validate_g1(self.f, strict=True)

    def test_open_blocks_and_accepted_risk_does_not(self):
        self.assert_stops(self.row("OD-001", "OPEN"), "performance")
        self.assert_stops(self.row("OD-001", "ANSWERED"), "performance")
        self.assert_stops(self.row("no decision named"), "performance")
        self.row("OD-001", "ACCEPTED-DEFERRAL")
        self.edit(SPEC, "## Success Criteria", "## Accepted Risks and Deferrals\n\n| ID | Item | Reason | Risk | Owner | Accepted by | Date |\n|---|---|---|---|---|---|---|\n"
                  "| OD-001 | speed limit | not measured yet | slow scrolling | maintainer | maintainer | 2026-12-27 |\n\n## Success Criteria")
        report, _info = validate.validate_g1(self.f, strict=True)
        self.assertTrue(report.ok, report.errors)



class QuestionList(Base):
    def test_the_spec_template_has_one_row_for_each_area(self):
        template = open(os.path.join(REPO, ".specify", "templates", "overrides", "spec-template.md"), encoding="utf-8").read()
        rows, _orphans = docs.numbered_rows(docs.section_lines(docs.uncomment(template), "Requirements Readiness Assessment"))
        self.assertEqual([cells[0] for _n, cells in rows[0][1]], [a["id"] for a in questions.areas()])

if __name__ == "__main__":
    unittest.main()
