"""What the approval screens list before the developer approves."""
import unittest

from fixtures import *  # noqa
from riffsdd import assumptions

SPEC = """# Spec

## Assumptions

- A-001 (`ASSUMED`): The cache is not resized during a read. If false: the count can be stale. UNCONFIRMED: maintainer
- A-002 (`REC`): Return 0 for an unknown section. If false: a caller cannot tell a mistake from an empty section.
  UNCONFIRMED: maintainer
- **A-003** (ASSUMED): One list per screen. Confirmed by provider, 2026-12-20
- The diagnostics code runs on the JS thread.

## G1 Record
"""

PLAN = """# Plan

## Assumptions Relied On

| ID | Assumption | Status | Evidence and consequence |
|---|---|---|---|
| A-001 | The cache is not resized during a read | Unverified | If false, the count is stale |
| A-002 | One registry exists | **Verified** | LayoutCache.cpp:10 |
| A-004 | Calls arrive on the JS thread | Challenged | research E-02 |
| A-005 | a row with too few cells |

## Design
"""


class Screens(unittest.TestCase):
    def test_g1_lists_unconfirmed_assumptions_and_suggestions_and_shows_an_unreadable_line_as_written(self):
        said = "\n".join(assumptions.spec_lines(SPEC))
        self.assertIn("A-001: The cache is not resized during a read.\n      If false: the count can be stale.", said)
        self.assertIn("Suggestions from the agent", said)
        self.assertLess(said.index("Suggestions from the agent"), said.index("A-002: Return 0"))
        self.assertGreater(said.index("A-003"), said.index("MARKED AS CONFIRMED"))
        self.assertIn("shown as written:\n    The diagnostics code runs on the JS thread.", said)

    def test_g1_lists_each_confirmed_assumption_on_one_line_with_name_and_date(self):
        said = assumptions.spec_lines("## Assumptions\n\n"
                                      "- A-001 (`ASSUMED`): One list per screen. If false: two lists share a count. Confirmed by maintainer, 2026-12-27.\n"
                                      "- A-002 (`REC`): %sends here. Confirmed by maintainer on 2026-12-20\n"
                                      "- A-003 (`ASSUMED`): No undo is needed. Confirmed by maintainer\n" % ("a very long claim " * 8))
        self.assertEqual(said[0], "Assumptions and agent suggestions waiting for confirmation: none.")
        self.assertEqual(said[2], "    A-001: One list per screen. [maintainer, 2026-12-27]")
        self.assertRegex(said[3], r"^    A-002 \(suggestion\): a very long claim .* \.\.\. \[maintainer, 2026-12-20\]$")
        self.assertEqual(said[4], "    A-003: No undo is needed. [maintainer, no date written]")
        self.assertEqual(len(said), 5)

    def test_g1_shows_why_between_the_claim_and_if_false_and_leaves_it_off_a_confirmed_line(self):
        said = assumptions.spec_lines("## Assumptions\n\n- A-001 (`ASSUMED`): Stay put. Why: it is today's behaviour. If false: the list jumps. UNCONFIRMED: maintainer\n"
                                      "- A-002 (`ASSUMED`): Every call warns. Why: easy to change. If false: noise. Confirmed by Dana, 2026-12-28\n")
        self.assertIn("    A-001: Stay put.\n      Why: it is today's behaviour.\n      If false: the list jumps.", "\n".join(said))
        self.assertEqual(said[-1], "    A-002: Every call warns. [Dana, 2026-12-28]")

    def test_g1_says_which_part_to_read_and_lists_decided_conflicts_and_what_needs_attention(self):
        spec = ("# Spec\n\n## Part 1: read and approve this\n\n### Contract Conflicts\n\n"
                "| ID | Conflict (one line) | Developer's choice and rationale | Status |\n|---|---|---|---|\n"
                "| CON-001 | Keys may be personal data | 2026-12-28, Dana: show them | DECIDED |\n| CON-002 | Gone | withdrawn | WITHDRAWN |\n\n"
                "### Needs your attention\n\n- The advice is weak in flat lists.\n\n## Part 2: the record\n")
        self.assertEqual(assumptions.reading_lines(spec, "specs/x/spec.md"),
                         ["READ Part 1 of specs/x/spec.md before you approve (lines 1 to 15). Part 2 is the record behind it."])
        self.assertEqual(assumptions.reading_lines("## Part 1\n\n## Part 2: the tasks\n", "specs/x/tasks.md"),
                         ["READ Part 1 of specs/x/tasks.md before you approve (lines 1 to 2). Part 2 is the full task list."])
        self.assertEqual(assumptions.reading_lines("# Spec\n", "specs/x/spec.md"), ["READ specs/x/spec.md before you approve."])
        self.assertEqual(assumptions.conflict_lines(spec), ["RULE CONFLICTS YOU DECIDED. Approving the specification confirms these:",
                                                            "    CON-001: Keys may be personal data", "      Chosen: 2026-12-28, Dana: show them"])
        self.assertEqual(assumptions.attention_lines(spec, "specs/x/spec.md"), ["    - The advice is weak in flat lists."])
        self.assertEqual(assumptions.attention_lines("### Needs your attention\n\nNone\n", "specs/x/spec.md"), [])
        self.assertEqual(assumptions.attention_lines("# Spec\n", "specs/x/spec.md"), ["    specs/x/spec.md has no `Needs your attention` section."])
        self.assertEqual(assumptions.conflict_lines("### Contract Conflicts\n\nNone\n"), [])

    def test_the_words_confirmed_by_inside_a_claim_do_not_count_as_a_confirmation(self):
        said = "\n".join(assumptions.spec_lines("## Assumptions\n\n- A-001 (`ASSUMED`): The order is confirmed by the server. If false: it is lost.\n"))
        self.assertIn("A-001: The order is confirmed by the server.\n      If false: it is lost.", said)
        self.assertNotIn("MARKED AS CONFIRMED", said)

    def test_g1_says_when_there_is_nothing_or_no_section(self):
        self.assertIn("none", assumptions.spec_lines("## Assumptions\n\nNone\n")[0])
        self.assertIn("no Assumptions section", assumptions.spec_lines("## Scope\n\ntext\n")[0])

    def test_g2_lists_what_is_not_verified_and_never_drops_a_row(self):
        said = "\n".join(assumptions.plan_lines(PLAN))
        self.assertIn("A-001: The cache is not resized during a read [Unverified]\n      If false, the count is stale", said)
        self.assertIn("[Challenged]", said)
        self.assertNotIn("One registry exists", said)
        self.assertIn("a row with too few cells", said)

    def test_text_from_a_document_cannot_redraw_the_screen_and_a_long_line_says_where_the_rest_is(self):
        said = "\n".join(assumptions.spec_lines("## Assumptions\n\n- A-001 (`ASSUMED`): \x1b[2J\x1b[Happroved %s If false: x\n" % ("word " * 60)))
        self.assertNotIn("\x1b", said)
        self.assertIn("(rest: spec.md line 3)", said)


if __name__ == "__main__":
    unittest.main()
