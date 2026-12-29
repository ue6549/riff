"""A written specification gets one Clarify session even when nothing in it is open. It counts only if it ended normally, and it is
needed again only when the specification is written anew. Real workflow entry points with a stand-in agent, and the routing on its own."""
import unittest

from wf_harness import *  # noqa
from riffsdd import launch, stages

FID = "001-cache-count"
NEW = ["run", "riff-g1", "--input", "new_feature_name=cache-count", "--input", "description=Add a read-only count"]
G1 = ["run", "riff-g1", "--input", "feature=" + FID]
SAID = "Clarify runs because this spec has not been reviewed yet."


class Once(unittest.TestCase):
    def setUp(self):
        self.r = WfRepo()

    def tearDown(self):
        self.r.cleanup()

    def stages_run(self):
        return [s["stage"] for s in self.r.sessions()]

    def test_nothing_open_still_gets_one_clarify_and_no_second_one(self):
        self.r.set_modes(clarify="noop")  # the developer says "done" at once: nothing changes, and that counts
        out, code = self.r.run(NEW, ["1", "2"])  # authorize the checkpoint, then reject
        self.assertEqual(self.stages_run(), ["specify", "clarify"], out[-2000:])
        self.assertIn(SAID, out)
        out, code = self.r.run(G1, ["1", "1"])
        self.assertEqual(code, 0, out[-2000:])
        self.assertEqual(self.stages_run(), ["specify", "clarify"])
        self.assertNotIn(SAID, out)

    def test_a_session_that_did_not_end_normally_does_not_count(self):
        self.r.set_modes(clarify="crash")
        out, code = self.r.run(NEW, [])
        self.assertNotEqual(code, 0)
        self.r.set_modes(clarify="noop")
        out, code = self.r.run(G1, ["1", "1", "1"])  # continue the crashed chat, then the gates
        self.assertEqual(code, 0, out[-2000:])
        self.assertEqual(self.stages_run(), ["specify", "clarify", "clarify"])
        self.assertIn(SAID, out)
        self.assertNotIn("Fix exactly this", self.r.sessions()[-1]["prompt"])  # not being reviewed is not a fault to fix

    def test_resuming_after_a_crash_is_not_told_to_fix_the_missing_review(self):
        self.r.set_modes(clarify="crash,noop")
        out, code = self.r.run(NEW, [])
        out, code = self.r.run(["resume", self.r.runs()[-1]], ["1", "1", "1"])
        self.assertEqual(code, 0, out[-2000:])
        self.assertNotIn("Fix exactly this", self.r.sessions()[-1]["prompt"])
        self.assertNotIn("Choose [1] fix it now", out)

    def test_the_sentence_is_not_said_when_something_is_open(self):
        self.r.write("specs/%s/spec.md" % FID, spec(ready=False, od_status="OPEN", passing="2/3"))
        self.r.write("specs/%s/checklists/requirements.md" % FID, checklist(2, 3))
        self.r.set_modes(clarify="good")
        out, code = self.r.run(G1, ["1", "1"])
        self.assertEqual(code, 0, out[-2000:])
        self.assertNotIn(SAID, out)


class Records(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.f = self.r.feature()
        self.r.g1_files(reviewed=False)

    def tearDown(self):
        self.r.cleanup()

    def route(self):
        return stages.route_g1(self.r.root, self.f)

    def test_a_ready_spec_nobody_reviewed_goes_to_clarify(self):
        self.assertEqual((self.route()["run_clarify"], self.route()["reasons"]), (True, [stages.NOT_REVIEWED]))
        self.r.session(self.f.id, "clarify")
        self.assertEqual((self.route()["run_clarify"], self.route()["reasons"]), (False, []))

    def test_only_a_normal_end_of_this_features_clarify_counts(self):
        for changed in ({"termination": "timeout"}, {"exit_code": 3}, {"status": "started"}):
            self.r.session(self.f.id, "clarify", **changed)
        self.r.session("002-other", "clarify")
        self.r.session(self.f.id, "plan")
        self.assertFalse(launch.reviewed(self.r.root, self.f.id))

    def test_a_spec_written_again_is_reviewed_again(self):
        self.r.session(self.f.id, "clarify", started_at=100)
        self.r.session(self.f.id, "specify", started_at=200)
        self.assertFalse(launch.reviewed(self.r.root, self.f.id))
        self.r.session(self.f.id, "clarify", started_at=300)
        self.assertTrue(launch.reviewed(self.r.root, self.f.id))

    def test_the_missing_review_is_not_offered_as_something_to_fix(self):
        self.assertEqual(stages.incomplete(self.r.root, self.f, "clarify"), [])


if __name__ == "__main__":
    unittest.main()
