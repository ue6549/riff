"""The Plan stage: what a READY plan must show, the G2 screen, and the forms and skill against each other. No agent session runs."""
import os
import re
import unittest

from fixtures import *  # noqa

from riffsdd import assumptions, docs, validate

SPECIFY_DIR = os.path.join(REPO, ".specify")
PLAN = "specs/001-cache-count/plan.md"
ASSUMED = "## Assumptions Relied On\n\n| ID | Assumption | Status | Evidence, and what follows if it is false |\n|---|---|---|---|\n%s\n\n"
DESIGN_ROW = "| D-01 | read under the existing lock | SRC cache.cpp:10 | PROPOSED | FR-001 |"


def codes(report):
    return sorted({c for c, _m, _a in report.errors})


class SettledEntries(unittest.TestCase):
    def test_the_accepted_ways_to_write_date_who_and_what(self):
        for written in ("(2026-12-28, Dana: one mutex)", "(Dana, 2026-12-28): one mutex", "(2026-12-28) Dana: one mutex", "by Dana on 2026-12-28: one mutex",
                        "by Dana on 2026-12-28, one mutex", "(2026-12-28, the maintainer: use one mutex (as today))", "one mutex (Dana, 2026-12-28)",
                        "(2026-12-28, Riff Team: A)", "(2026-12-28, Dana — one mutex)"):
            self.assertEqual(docs.settled_lacks(written, person=True), [], written)

    def test_what_is_missing_is_named(self):
        who, what, date = "who (a person)", "what was decided or changed", "the date"
        for written, lacking in (("", [date, who, what]), ("(2026-12-28)", [who, what]), ("(Dana: one mutex)", [date, who]),
                                 ("(2026-12-28: one mutex)", [who]), ("(2026-12-28, Dana)", [what]), ("(2026-12-28, the agent: one mutex)", [who]),
                                 ("(2026-12-28, planning session: one mutex)", [who]), ("(2026-12-28, Dana: done)", [what]),
                                 ("(2026-12-28, <name>: <what was chosen>)", [who, what]), ("2026-12-28, Dana, one mutex", [who])):
            self.assertEqual(docs.settled_lacks(written, person=True), lacking, written)

    def test_a_stage_may_close_feedback_but_may_not_decide(self):
        self.assertEqual(docs.settled_lacks("(2026-12-28, planning session: spec now says FR-010)"), [])

    def test_proof_is_a_pointer_not_a_word(self):
        for cell in ("E-03", "`cpp/LayoutCache.cpp:10 @ 9d572d8`", "packages/x/cache.test.js", "ADR-0003", "docs/adr/ADR-0003-threads.md",
                     "research.md E-01", "KB-012, checked in cache.cpp:10"):
            self.assertTrue(docs.proof_written(cell), cell)
        for cell in ("", "None", "-", "checked", "yes, I looked", "see above", "[evidence]", "TP-001 will show it"):
            self.assertFalse(docs.proof_written(cell), cell)

    def test_knowledge_and_documents_are_not_proof(self):
        for cell in ("KB-012", "CF-014", "KB-012, CF-014", "docs/architecture/kb/ledger.md", "hld.md", "spec.md A-003", "README.md:10"):
            self.assertFalse(docs.proof_written(cell), cell)


class Base(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.g1_files()
        self.r.g2_files()
        self.f = self.r.feature()

    def tearDown(self):
        self.r.cleanup()

    def plan(self, *changes, **kw):
        text = plan(**kw)
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        self.r.write(PLAN, text)
        return text

    def stops_when_ready_and_not_in_a_draft(self, code, *words, **kw):
        changes = kw.pop("changes", ())
        self.plan(*changes, **kw)
        for strict in (False, True):
            report = validate.validate_g2(self.f, strict=strict)[0]
            self.assertIn(code, codes(report), report.errors)
            message = next(m for c, m, _a in report.errors if c == code)
            for word in words:
                self.assertIn(word, message)
        self.plan(*changes, outcome="DRAFT — NEEDS REVIEW", **kw)
        self.assertNotIn(code, codes(validate.validate_g2(self.f, strict=False)[0]))


class ReadyPlan(Base):
    def test_a_human_decision_closed_by_one_word(self):
        self.stops_when_ready_and_not_in_a_draft("SETTLED_INCOMPLETE", "human decision HD-01 is DECIDED", "the date", "who (a person)",
                                                 "what was decided", "DECIDED (2026-01-31, <name>: <what was chosen>)", "Never make up", hd=[("HD-01", "DECIDED")])

    def test_a_design_decision_marked_as_human_without_who_and_when(self):
        self.stops_when_ready_and_not_in_a_draft("SETTLED_INCOMPLETE", "design decision D-01 is HUMAN-DECIDED", "HUMAN-DECIDED (<name>, 2026-01-31)",
                                                 changes=[(DESIGN_ROW, DESIGN_ROW.replace("PROPOSED", "HUMAN-DECIDED"))])
        self.plan((DESIGN_ROW, DESIGN_ROW.replace("PROPOSED", "HUMAN-DECIDED (Dana, 2026-12-28)")))
        self.assertTrue(validate.validate_g2(self.f, strict=True)[0].ok)

    def test_feedback_closed_by_one_word(self):
        self.stops_when_ready_and_not_in_a_draft("SETTLED_INCOMPLETE", "RF-01 is RESOLVED", "the date, who", "what was decided", rf=[("RF-01", "RESOLVED")])

    def test_verified_with_nothing_that_proves_it(self):
        row = "| A-002 | One registry exists | Verified | %s |"
        for evidence in ("", "checked", "KB-012", "docs/architecture/kb/hld.md"):
            self.stops_when_ready_and_not_in_a_draft("UNPROVEN_ASSUMPTION", "A-002", "what proves it", "mark it Unverified", "does not prove it",
                                                     changes=[("## Design Decisions", ASSUMED % (row % evidence) + "## Design Decisions")])
        self.plan(("## Design Decisions", ASSUMED % (row % "cache.cpp:10") + "## Design Decisions"))
        self.assertTrue(validate.validate_g2(self.f, strict=True)[0].ok)

    def test_the_missing_requirement_is_found_without_the_caller_passing_the_ids(self):
        self.plan(("| FR-002, AC-002 |", "| AC-002 |"))
        self.r.write("specs/001-cache-count/test-plan.md", test_plan().replace("FR-002", "AC-002"))
        report = validate.validate_g2(self.f, strict=True)[0]
        self.assertIn("TRACEABILITY", codes(report))
        self.assertIn("FR-002", report.errors[0][1])


class LaterStages(Base):
    def test_a_task_feedback_or_finding_closed_by_one_word_stops_a_ready_document(self):
        self.r.g3_files(tasks_kw={"tf": [("TF-01", "RESOLVED", "design")]}, analysis_kw={"af": [("AF-01", "RESOLVED", "MATERIAL", "design")]})
        for check in (validate.validate_tasks, validate.validate_analysis):
            for strict in (False, True):
                self.assertIn("SETTLED_INCOMPLETE", codes(check(self.f, strict=strict)[0]))
        self.r.g3_files(tasks_kw={"tf": [("TF-01", "RESOLVED (2026-12-28, tasks session: the plan names the lock)", "design")]},
                        analysis_kw={"af": [("AF-01", "RESOLVED (2026-12-28, analyze session: task T002 added)", "MATERIAL", "design")]})
        for check in (validate.validate_tasks, validate.validate_analysis):
            self.assertTrue(check(self.f, strict=True)[0].ok, check(self.f, strict=True)[0].errors)


class Screen(Base):
    def test_it_says_what_to_read_lists_each_human_decision_and_what_is_not_proven(self):
        self.plan(("## Design Decisions", ASSUMED % "| A-002 | One registry exists | Verified | checked |" + "## Design Decisions"),
                  hd=[("HD-01", "DECIDED (2026-12-28, Dana: one mutex)"), ("HD-02", "WITHDRAWN (not needed)")])
        said = assumptions.for_gate(self.f, "g2")
        self.assertEqual(said.split("\n"), [
            "Needs your attention: nothing is listed.", "READ %s before you approve." % PLAN, "READ specs/001-cache-count/test-plan.md before you approve.",
            "DECISIONS RECORDED AS MADE BY A PERSON. Check that each one is yours:", "    HD-01: Which lock? -> DECIDED (2026-12-28, Dana: one mutex)",
            "NOT PROVEN. Approving the plan accepts these:", "    A-002: One registry exists [marked Verified, but nothing is written that proves it]",
            "      checked"])

    def test_nothing_decided_by_a_person_is_said(self):
        self.plan()
        self.assertIn("Decisions recorded as made by a person: none.", assumptions.for_gate(self.f, "g2"))


class Forms(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(SPECIFY_DIR, "preset-src", "riff-design", "commands", "speckit.plan.md"), encoding="utf-8") as handle:
            self.skill = handle.read()

    def test_the_plan_form_keeps_what_is_approved_in_part_1_and_the_headings_the_script_reads(self):
        first, second = form("plan-template.md").split("\n## Part 2")
        for title in ("Summary", "Human Decisions Required", "Design Decisions", "Assumptions Relied On", "Rule Breaks", "Risks and Open Questions", "G2 Record"):
            self.assertIn("\n### " + title, first)
        for title in ("Requirements Traceability", "Technical Context", "Constitution Check", "Affected Modules and Boundaries", "Implementation Design",
                      "Cross-Cutting Design", "Requirements Feedback", "Project Structure", "Revision History"):
            self.assertIn("\n### " + title, second)

    def test_the_unfilled_plan_form_has_no_result_and_shows_nothing_as_decided(self):
        text = form("plan-template.md")
        self.assertEqual(assumptions.decision_lines(text), ["Decisions recorded as made by a person: none."])
        self.assertEqual(validate.rf_entries(text), ([], []))
        report = validate.Report()
        self.assertIsNone(validate._outcome(text, validate.G2_OUTCOMES, report, "plan.md")[0])

    def test_the_test_plan_form_puts_what_is_not_proven_first(self):
        first, second = form("test-plan-template.md").split("\n## Part 2")
        for title in ("Coverage Gaps and Risks", "Not Verifiable / Manual-Only", "Known-Red Baseline"):
            self.assertIn("\n### " + title, first)
        for title in ("Verification Matrix", "Does this plan detect a wrong design?", "Layer Coverage Summary", "Baseline runs"):
            self.assertIn("\n### " + title, second)
        self.assertIn('"baseline, before the change"', second)
        self.assertIn("recorded in test-report.md", second)
        self.assertNotIn("Traceability", first + second)  # the plan has that table; it is written once

    def test_the_skill_reads_the_spec_form_as_it_is(self):
        """Each part of the spec that the skill names exists in the spec form, in the part the skill says."""
        first, second = form("spec-template.md").lower().split("\n## part 2")
        said = re.search(r"`FEATURE_SPEC`\. \*\*Part 1 is the binding text\*\*: (.*?)\. \*\*Part 2 is the record\*\* behind it: (.*?)\. Read both", self.skill)
        names = {"summary": "### summary", "assumptions": "#### assumptions", "postponed decisions": "#### accepted risks and deferrals",
                 "contract conflicts": "#### contract conflicts", "needs attention": "### needs your attention", "scope": "### scope",
                 "user stories": "### user story", "requirements": "### requirements", "key terms": "#### key entities (key terms)",
                 "success criteria": "### success criteria", "g1 record": "### g1 record", "acceptance checks": "### acceptance checks",
                 "edge cases": "### edge cases", "open decisions": "### open decisions", "current behavior": "### current behavior",
                 "readiness table": "### requirements readiness assessment", "planning notes": "### planning notes",
                 "answers to later stages": "### clarifications"}
        for listed, part in ((said.group(1).lower(), first), (said.group(2).lower(), second)):
            found = [n for n in names if n in listed]
            self.assertTrue(found)
            for name in found:
                self.assertIn("\n" + names[name], part, name)
        self.assertEqual(sorted(n for n in names if n in (said.group(1) + said.group(2)).lower()), sorted(names))

    def test_the_skill_keeps_the_setup_script_and_the_words_the_checks_read(self):
        self.assertIn("sh: scripts/bash/setup-plan.sh --json", self.skill)
        self.assertIn("strategy: replace", self.skill)
        for word in validate.G2_OUTCOMES + ("RESOLVED (<YYYY-MM-DD>, planning session:", "baseline, before the change", "Assumptions Relied On"):
            self.assertIn(word, self.skill)


class DeliveryForms(unittest.TestCase):
    """The task and analysis forms, and the two skills that fill them."""
    FORMS = (("tasks-template.md", ("Needs your attention", "Summary", "Upstream Feedback", "Tasks Record"), ("Phase 1", "Requirements with no task",
              "Dependencies")),
             ("analysis-template.md", ("Needs your attention", "Summary", "Findings", "Analysis Record"), ("What was examined", "Assessment")))

    def test_what_is_approved_is_in_part_1(self):
        for name, first_titles, second_titles in self.FORMS:
            first, second = form(name).split("\n## Part 2")
            for title in first_titles:
                self.assertIn("\n### " + title, first, name)
            for title in second_titles:
                self.assertIn("\n### " + title, second, name)

    def test_an_unfilled_form_holds_no_task_no_entry_and_no_result(self):
        tasks_form, analysis_form = form("tasks-template.md"), form("analysis-template.md")
        self.assertEqual(validate.TASK_ITEM_RE.findall(docs.clean(tasks_form)), [])
        self.assertEqual(validate.tf_entries(tasks_form), ([], []))
        self.assertEqual(validate.af_entries(analysis_form), ([], []))
        for text, outcomes in ((tasks_form, validate.TASKS_OUTCOMES), (analysis_form, validate.ANALYSIS_OUTCOMES)):
            self.assertIsNone(validate._outcome(text, outcomes, validate.Report(), "x.md")[0])

    def test_the_example_entries_of_the_forms_can_be_read_once_copied_out(self):
        for name, read_entries in (("tasks-template.md", validate.tf_entries), ("analysis-template.md", validate.af_entries)):
            text = form(name)
            example = text[text.index("\n#### ") + 1:]
            example = example[:example.index("\n-->")]
            example = re.sub(r"\[[^\]]*\]", "x", example)
            entries, problems = read_entries(text.replace("None found", example))
            self.assertEqual([(e["id"][3:], e["status"]) for e in entries], [("01", "OPEN")], name)
            self.assertEqual(problems, [], name)
            broken = read_entries(text.replace("None found", example.replace("#### ", "#### Entry ")))[1]
            self.assertEqual(len(broken), 1, "a heading that cannot be read is reported, not skipped: " + name)

    def test_the_skills_keep_the_scripts_and_the_words_the_checks_read(self):
        for name, script, words in (("speckit.tasks.md", "scripts/bash/setup-tasks.sh --json", validate.TASKS_OUTCOMES + ("test-report.md", "#### TF-nn", "[TaskID] [P?] [Story?]")),
                                    ("speckit.analyze.md", "scripts/bash/check-prerequisites.sh --json --require-spec --require-tasks --include-tasks",
                                     validate.ANALYSIS_OUTCOMES + ("#### AF-nn", "MATERIAL", "ADVISORY"))):
            with open(os.path.join(SPECIFY_DIR, "preset-src", "riff-delivery", "commands", name), encoding="utf-8") as handle:
                skill = handle.read()
            self.assertIn("sh: " + script, skill)
            self.assertIn("strategy: replace", skill)
            for word in words:
                self.assertIn(word, skill)


if __name__ == "__main__":
    unittest.main()
