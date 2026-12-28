"""Once a spec says it is ready, and again before approval, nothing may be closed by a word alone: every readiness area is filled in, a settled
decision or conflict says how it was settled, and a postponed one says why, at what risk, who owns it, who accepted it and when."""
import io
import os
import re
import unittest
from unittest import mock

from fixtures import *  # noqa
from riffsdd import assumptions, docs, launch, stages, validate
from riffsdd.common import Fail

SPEC = "specs/001-cache-count/spec.md"
TEMPLATE = os.path.join(REPO, ".specify", "templates", "overrides", "spec-template.md")
PERFORMANCE = "| performance | not applicable | no speed limit applies to this read |"
ROW = {"reason": "not measured yet", "risk": "scrolling may stutter", "owner": "maintainer", "who": "maintainer", "when": "2026-12-27"}
CONFLICT = ("| ID | Conflict | Developer's choice and rationale (PROVIDER) | Status |\n|---|---|---|---|\n| CON-001 | A default is added | %s | %s |")


def deferral(**changed):
    values = dict(ROW, **changed)
    return ("## Accepted Risks and Deferrals\n\n| ID | Item | Reason | Risk | Owner | Accepted by (provider/developer) | Date |\n|---|---|---|---|---|---|---|\n"
            "| OD-001 | speed limit | %(reason)s | %(risk)s | %(owner)s | %(who)s | %(when)s |\n\n" % values)


class Base(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.f = self.r.feature()

    def tearDown(self):
        self.r.cleanup()

    def write(self, *changes, **files):
        self.r.g1_files(**files)
        text = read(self.r.path(SPEC))
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        self.r.write(SPEC, text)
        return text

    def check(self, strict=False):
        return validate.validate_g1(self.f, strict=strict)[0]

    def assert_stops(self, code, *words):
        for strict in (False, True):  # after a session that says ready, and before approval
            report = self.check(strict)
            said = " ".join(m for c, m, _a in report.errors if c == code)
            self.assertTrue(said, "%s did not stop (strict=%s): %s" % (code, strict, report.errors))
            for word in words:
                self.assertIn(word, said)


class Areas(Base):
    def test_a_missing_row_a_missing_table_and_an_unknown_status_stop(self):
        self.write((PERFORMANCE + "\n", ""))
        self.assert_stops("AREA_MISSING", "'performance'")
        self.write(("## Requirements Readiness Assessment", "## Readiness"))
        self.assert_stops("AREA_MISSING", "missing or has no rows")
        for status in ("", "N/A", "covered (partly)", "CLARIFY"):
            self.write((PERFORMANCE, "| performance | %s | no speed limit |" % status))
            self.assert_stops("AREA_STATUS", "line ", "performance", "covered, open or not applicable")

    def test_an_empty_last_column_stops_even_when_it_says_none(self):
        for cell in ("", "None", "none.", "N/A", "NA", "-", "[reason]"):
            self.write((PERFORMANCE, "| performance | not applicable | %s |" % cell))
            self.assert_stops("AREA_EMPTY", "line ", "performance")

    def test_covered_names_a_requirement(self):
        self.write((PERFORMANCE, "| performance | covered | it is fast enough |"))
        self.assert_stops("AREA_REFS", "line ", "names no FR, NFR or AC")
        self.write((PERFORMANCE, "| performance | covered | NFR-001 |"))
        self.assertTrue(self.check(True).ok, self.check(True).errors)

    def test_unfinished_work_may_have_gaps(self):
        self.write((PERFORMANCE, "| performance | | |"), ready=False, od_status="OPEN")
        self.assertTrue(self.check().ok, self.check().errors)
        self.assertIn("AREA_STATUS", [c for c, _m, _a in self.check(True).errors])


class Settled(Base):
    def test_an_answered_or_withdrawn_decision_says_what_who_and_when(self):
        for status in ("ANSWERED", "WITHDRAWN", "SUPERSEDED"):
            for cell in ("", "None", "none yet", "TBD"):
                self.write(("| %s | 2026-12-22, maintainer: a |" % status, "| %s | %s |" % (status, cell)), od_status=status)
                self.assert_stops("ANSWER_MISSING", "line ", "OD-001", "Do not invent an answer", "set it back to OPEN")

    def test_an_answered_decision_says_the_date_the_person_and_the_answer(self):
        answered = "| ANSWERED | 2026-12-22, maintainer: a |"
        for cell, lacking in (("answered by provider", "the date, who (a person)"), ("yes", "the date, who (a person)"),
                              ("2026-12-28, the agent: A", "who (a person)"), ("2026-12-28, Dana: done", "what was decided or changed"),
                              ("Only during development. Dana, 2026-12-28", "what was decided or changed")):
            self.write((answered, "| ANSWERED | %s |" % cell))
            self.assert_stops("SETTLED_INCOMPLETE", "line ", "OD-001 is ANSWERED", lacking, "2026-01-31, <name>: <their answer>", "Never make up")
        self.write((answered, '| ANSWERED | 2026-12-28, Dana: "A", only for keys from 2025-01-01: the rest stay (as today) |'))
        self.assertTrue(self.check(True).ok, self.check(True).errors)
        self.write((answered, "| ANSWERED | yes |"), ready=False)
        self.assertNotIn("SETTLED_INCOMPLETE", [c for c, _m, _a in self.check().errors])
        self.write((answered.replace("ANSWERED", "WITHDRAWN"), "| WITHDRAWN | the requirement was removed |"), od_status="WITHDRAWN")
        self.assertTrue(self.check(True).ok, self.check(True).errors)

    def test_a_conflict_that_is_not_open_says_what_was_chosen(self):
        for status in ("DECIDED", "G1-CONFIRMED", "WITHDRAWN"):
            for cell in ("", "None", "[choice]"):
                self.write(("none found", CONFLICT % (cell, status)))
                self.assert_stops("CHOICE_MISSING", "line ", "CON-001", "Do not invent a choice", "set it back to OPEN")
            self.write(("none found", CONFLICT % ("keep the rule: callers rely on it (Dana, 2026-12-28)", status)))
            self.assertTrue(self.check(True).ok, self.check(True).errors)

    def test_a_decided_conflict_says_the_date_and_the_person(self):
        for status in ("DECIDED", "G1-CONFIRMED"):
            self.write(("none found", CONFLICT % ("keep the rule: callers rely on it", status)))
            self.assert_stops("SETTLED_INCOMPLETE", "line ", "CON-001", "the date", "who (a person)", "Never make up")
        self.write(("none found", CONFLICT % ("changed: the requirement no longer adds a default", "WITHDRAWN")))
        self.assertTrue(self.check(True).ok, self.check(True).errors)

    def test_an_open_conflict_needs_no_choice(self):
        self.write(("none found", CONFLICT % ("", "OPEN")), ready=False)
        self.assertEqual([c for c, _m, _a in self.check(True).errors if c == "CHOICE_MISSING"], [])


class Postponed(Base):
    def postponed(self, **changed):
        return self.write(("## Success Criteria", deferral(**changed) + "## Success Criteria"), od_status="ACCEPTED-DEFERRAL")

    def test_a_complete_row_passes(self):
        self.postponed()
        self.assertTrue(self.check(True).ok, self.check(True).errors)

    def test_no_row_stops_and_names_the_decision_line(self):
        self.write(od_status="ACCEPTED-DEFERRAL")
        self.assert_stops("DEFERRAL_MISSING", "line ", "OD-001", "Do not make up a name or a date", "set it back to OPEN")

    def test_each_missing_fact_stops_and_is_named(self):
        for key, name in (("reason", "reason"), ("risk", "risk"), ("owner", "owner"), ("who", "accepted by"), ("when", "date")):
            for empty in ("", "None", "UNASSIGNED"):
                self.postponed(**{key: empty})
                self.assert_stops("DEFERRAL_INCOMPLETE", "line ", "lacks: %s" % name, "set it back to OPEN")

    def test_the_agent_cannot_be_the_one_who_accepted_and_the_date_must_be_a_date(self):
        for who in ("agent", "The agent", "[name]"):
            self.postponed(who=who)
            self.assert_stops("DEFERRAL_INCOMPLETE", "accepted by")
        self.postponed(when="last week")
        self.assert_stops("DEFERRAL_INCOMPLETE", "date (write it as 2026-12-27)")

    def test_the_old_single_column_table_stops(self):
        old = ("## Accepted Risks and Deferrals\n\n| ID | Item | Reason | Risk | Owner | Accepted by (provider/developer; not the agent) / date |\n|---|---|---|---|---|---|\n"
               "| OD-001 | speed limit | later | stutter | maintainer | maintainer, 2026-12-27 |\n\n")
        self.write(("## Success Criteria", old + "## Success Criteria"), od_status="ACCEPTED-DEFERRAL")
        self.assert_stops("DEFERRAL_INCOMPLETE", "lacks: date")

    def test_unfinished_work_may_have_gaps(self):
        self.write(ready=False, od_status="ACCEPTED-DEFERRAL")
        self.assertTrue(self.check().ok, self.check().errors)


class AssumptionLines(Base):
    LINE = "- A-001 (`ASSUMED`): The cache is not resized during a read."

    def test_a_line_the_screen_cannot_read_stops_once_the_spec_says_it_is_ready(self):
        for written in ("- The cache is not resized (accepted by the provider).", "- A-001: no kind written.", "- [assumption]"):
            self.write((self.LINE, written + "\n" + self.LINE))
            self.assert_stops("ASSUMPTION_UNREADABLE", "line ", "A-001 (`ASSUMED` or `REC`)")

    def test_unfinished_work_may_have_such_a_line(self):
        self.write((self.LINE, "- a loose note\n" + self.LINE), ready=False, od_status="OPEN")
        self.assertTrue(self.check().ok, self.check().errors)
        self.assertIn("ASSUMPTION_UNREADABLE", [c for c, _m, _a in self.check(True).errors])


class Screen(Base):
    def test_each_postponed_decision_is_one_line_with_who_and_when(self):
        text = self.write(("## Success Criteria", deferral() + "## Success Criteria"), od_status="ACCEPTED-DEFERRAL")
        self.assertEqual(assumptions.deferral_lines(text), ["POSTPONED. Approving the specification accepts that these stay unanswered:",
                                                            "    OD-001: Which default? [accepted by maintainer, 2026-12-27]"])
        self.assertEqual(assumptions.for_gate(self.f, "g1").split("\n")[1:3], ["READ %s before you approve." % SPEC,
                                                                              "POSTPONED. Approving the specification accepts that these stay unanswered:"])

    def test_the_whole_screen_has_the_decided_conflicts_and_what_needs_attention_first(self):
        self.write(("none found", CONFLICT % ("2026-12-28, Dana: keep the rule", "DECIDED")),
                   ("## Needs your attention\n\nNone", "## Needs your attention\n\n- The advice is weak."))
        said = assumptions.for_gate(self.f, "g1")
        self.assertIn("    CON-001: A default is added\n      Chosen: 2026-12-28, Dana: keep the rule", said)
        self.assertTrue(said.startswith("NEEDS YOUR ATTENTION:\n    - The advice is weak.\nREAD "), said)

    def test_nothing_postponed_adds_nothing_and_document_text_cannot_redraw_the_screen(self):
        self.assertEqual(assumptions.deferral_lines(self.write()), [])
        text = self.write(("Which default?", "Which\x1b[2J default?"), ("## Success Criteria", deferral(who="me\x1b[1A") + "## Success Criteria"),
                          od_status="ACCEPTED-DEFERRAL")
        self.assertNotIn("\x1b", "".join(assumptions.deferral_lines(text)))


class Form(unittest.TestCase):
    """The empty spec template and what a finished spec writes where there is nothing to say."""

    def setUp(self):
        with open(TEMPLATE, encoding="utf-8") as handle:
            self.text = handle.read()

    def test_part_1_holds_what_is_approved_and_keeps_the_headings_the_script_reads(self):
        first, second = self.text.split("\n## Part 2")
        for title in ("### Summary", "#### Assumptions", "#### Accepted Risks and Deferrals", "#### Contract Conflicts", "### Needs your attention",
                      "### Scope", "### User Story 1", "#### Functional Requirements", "#### Key Entities", "### Success Criteria", "### G1 Record"):
            self.assertIn("\n" + title, first)
        for title in ("### Acceptance Checks", "### Edge Cases", "### Open Decisions", "### Current Behavior", "### Requirements Readiness Assessment",
                      "### Planning notes", "### Clarifications"):
            self.assertIn("\n" + title, second)

    def test_an_answer_record_in_part_2_is_read(self):
        self.assertEqual(docs.answered_feedback(self.text.replace("     Write `None` until there is something. -->", "     -->\n\n- RF-01 answered: yes")), {"RF-01"})

    def test_the_unfilled_form_is_never_a_written_spec(self):
        self.assertTrue(docs.is_untouched_spec(self.text))
        self.assertIn("# Feature Specification: [FEATURE NAME]", self.text)
        self.assertIn("**FR-001**: [Actor] MUST [observable behavior]", self.text)

    def test_the_form_has_no_example_row_the_script_would_read_as_open(self):
        body = docs.uncomment(self.text)
        for title, prefix in (("Contract Conflicts", "CON"), ("Open Decisions", "OD")):
            self.assertEqual(docs.register_rows(docs.section_lines(body, title), prefix), ([], []))
        self.assertEqual(validate.deferrals(body), {})
        self.assertNotIn("[NEEDS CLARIFICATION", docs.clean(self.text))

    def test_none_is_accepted_where_there_is_nothing_to_say(self):
        spec_text = spec()
        for title in ("Contract Conflicts", "Open Decisions", "Success Criteria", "Assumptions"):
            spec_text = re.sub(r"(?ms)^(## %s[^\n]*\n).*?(?=^## )" % title, r"\1\nNone\n\n", spec_text)
        spec_text += "\n## Accepted Risks and Deferrals\n\nNone\n\n## Planning notes\n\nNone\n\n## Clarifications\n\nNone\n"
        r = Repo()
        try:
            f = r.feature()
            r.g1_files()
            r.write(SPEC, spec_text)
            report = validate.validate_g1(f, strict=True)[0]
            self.assertTrue(report.ok, report.errors)
            self.assertEqual(assumptions.for_gate(f, "g1"), "Needs your attention: nothing is listed.\nREAD %s before you approve.\n"
                             "Assumptions and agent suggestions waiting for confirmation: none." % SPEC)
        finally:
            r.cleanup()


class Question(unittest.TestCase):
    def test_the_fix_or_pause_question_says_how_many_problems_it_does_not_show(self):
        out = io.StringIO()
        stages.ask_continue("clarify", ["problem %d" % n for n in range(1, 10)], stdin=io.StringIO("2\n"), out=out, failed=True)
        self.assertIn("  - problem 6\n  - and 3 more\n", out.getvalue())
        self.assertNotIn("problem 7", out.getvalue())


class Start(unittest.TestCase):
    """What is checked before the first session, so a run does not fail after every question was answered."""

    def test_an_empty_git_user_name_stops_the_run_at_the_start(self):
        r = Repo(full=True)
        try:
            r.git("config", "--unset", "user.name")
            with mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}), \
                    mock.patch.object(stages.shutil, "which", return_value="/bin/true"):
                with self.assertRaises(Fail) as caught:
                    stages.preflight(r.root, "g1", new_name="a-name", description="a change")
            self.assertEqual(caught.exception.title, "approver unknown")
            self.assertIn("git config user.name", caught.exception.next_action)
        finally:
            r.cleanup()

    def test_clarify_and_plan_get_longer_than_the_other_stages_and_the_setting_replaces_all(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RIFF_SESSION_TIMEOUT", None)
            self.assertEqual([launch.session_limit(s) for s in ("specify", "clarify", "plan", "tasks")], [3300, 14400, 14400, 3300])
            os.environ["RIFF_SESSION_TIMEOUT"] = "60"
            self.assertEqual(launch.session_limit("clarify"), 60)


class Launcher(unittest.TestCase):
    def test_every_stage_is_told_the_writing_rule_and_never_to_write_an_approval(self):
        feature = type("F", (), {"id": "001-x", "rel": "specs/001-x"})()
        for stage in launch.STAGE_PERSONA:
            said = launch.system_prompt(stage, feature, "s", "r")
            self.assertIn("Never write an Approval line or field", said)
            self.assertIn("Write for a smart reader who is new to this work", said)
            self.assertIn("Never ask me about an ID without explaining it.", said)


if __name__ == "__main__":
    unittest.main()
