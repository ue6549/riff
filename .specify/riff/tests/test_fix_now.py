"""When a check fails because of what a document says: fix it now or pause; the next session is told exactly what is wrong.
Real workflow entry points with a stand-in agent."""
import unittest

from wf_harness import *  # noqa
from riffsdd import approval, policy as pol, questions

FID = "001-cache-count"
NEW = ["run", "riff-g1", "--input", "new_feature_name=cache-count", "--input", "description=Add a read-only count"]
G1 = ["run", "riff-g1", "--input", "feature=" + FID]
G2 = ["run", "riff-g2", "--input", "feature=" + FID]
SPEC = "specs/%s/spec.md" % FID
PROBLEM = "conflict CON-001 has status 'maybe'"  # as the session is told it
PRINTED = "conflict CON-001 (A default that rule 3 forbids) has status 'maybe'"  # as the developer reads it


class FixNow(unittest.TestCase):
    def setUp(self):
        self.r = WfRepo()

    def tearDown(self):
        self.r.cleanup()

    def unfinished_spec(self):
        self.r.write(SPEC, spec(ready=False, od_status="OPEN", passing="2/3"))
        self.r.write("specs/%s/checklists/requirements.md" % FID, checklist(2, 3))

    def test_fix_it_now_gives_the_new_session_the_exact_problem(self):
        self.unfinished_spec()
        self.r.set_modes(clarify="bad-status,good")
        out, code = self.r.run(G1, ["1", "1", "1"])  # fix it now, then the two approval gates
        self.assertEqual(code, 0, out[-2000:])
        self.assertIn("a check failed", out)
        first, second = self.r.sessions()
        self.assertNotIn(PROBLEM, first["prompt"])
        self.assertIn(PROBLEM, second["prompt"])
        for area in questions.areas():
            self.assertIn("- %s: %s" % (area["id"], area["question"]), first["system"])

    def test_pause_then_continue_checks_again_and_passes_what_is_wrong_then(self):
        self.unfinished_spec()
        self.r.set_modes(clarify="bad-status")
        out, code = self.r.run(G1, ["2"])
        self.assertNotEqual(code, 0)
        run_id = self.r.runs()[-1]
        self.assertIn("paused by you", out)
        self.assertIn(PRINTED, out)
        self.assertIn("specify workflow resume %s" % run_id, out)
        self.r.write(SPEC, read(self.r.path(SPEC)).replace("| maybe |", "| perhaps |"))  # the developer's own edit, still wrong
        self.r.set_modes(clarify="good")
        out, code = self.r.run(["resume", run_id], ["1", "1"])
        self.assertEqual(code, 0, out[-2000:])
        told = self.r.sessions()[-1]["prompt"]
        self.assertIn("'perhaps'", told)
        self.assertNotIn("'maybe'", told)

    def test_specify_stops_and_the_next_session_is_told(self):
        self.r.set_modes(specify="bad-status")
        out, code = self.r.run(NEW, [])
        self.assertNotEqual(code, 0)
        self.assertNotIn("Choose [", out)
        self.assertIn(PRINTED, out)
        self.assertIn("specify workflow run riff-g1 --input feature=%s" % FID, out)
        self.r.set_modes(clarify="good")
        out, code = self.r.run(G1, ["1", "1"])
        self.assertEqual(code, 0, out[-2000:])
        self.assertEqual(self.r.sessions()[-1]["stage"], "clarify")
        self.assertIn(PROBLEM, self.r.sessions()[-1]["prompt"])

    def test_the_same_problem_twice_with_nothing_changed_stops(self):
        self.unfinished_spec()
        self.r.set_modes(clarify="bad-status,noop")
        out, code = self.r.run(G1, ["1", "1", "1"])
        self.assertNotEqual(code, 0)
        self.assertIn("the same problem came back and nothing changed", out)
        self.assertEqual(out.count("Choose [1] fix it now"), 1)
        self.assertEqual(len(self.r.sessions()), 2)

    def test_a_plan_that_says_ready_with_an_open_decision_starts_planning_again(self):
        """Before, no session started and every new run failed at the same approval check."""
        self.r.g1_files()
        p, f = pol.load_policy(), self.r.feature()
        approval.make_checkpoint(self.r.root, f, "g1", p, "setup")
        approval.approve(self.r.root, f, "g1", p, "setup")
        self.r.write("specs/%s/plan.md" % FID, plan(hd=[("HD-01", "OPEN")]))
        self.r.write("specs/%s/test-plan.md" % FID, test_plan())
        self.r.set_modes(plan="good")
        out, code = self.r.run(G2, ["1", "1"])
        self.assertEqual(code, 0, out[-2000:])
        session = self.r.sessions()[0]
        self.assertIn("HD-01", session["prompt"])
        self.assertNotIn("QUESTION LIST", session["system"])


if __name__ == "__main__":
    unittest.main()
