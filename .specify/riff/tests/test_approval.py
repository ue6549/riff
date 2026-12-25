import os
import unittest

from fixtures import *  # noqa
from riffsdd import approval, policy as pol
from riffsdd.common import Fail

FID = "001-cache-count"


class Approval(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.f = self.r.feature()
        self.p = pol.load_policy()
        self.r.g1_files()

    def tearDown(self):
        self.r.cleanup()

    def approve_g1(self, run="run-1"):
        approval.make_checkpoint(self.r.root, self.f, "g1", self.p, run)
        return approval.approve(self.r.root, self.f, "g1", self.p, run)

    def approve_g2(self, run="run-2"):
        self.r.g2_files()
        approval.make_checkpoint(self.r.root, self.f, "g2", self.p, run)
        return approval.approve(self.r.root, self.f, "g2", self.p, run)

    def tags(self):
        return self.r.git("tag", "-l").stdout.split()

    def test_branch_guard(self):
        self.r.git("checkout", "-q", "-b", "main")
        with self.assertRaises(Fail) as cm:
            approval.checkpoint_plan(self.r.root, self.f, "g1", self.p)
        self.assertIn("protected", cm.exception.reason)

    def test_checkpoint_commits_only_artifacts_and_keeps_other_changes(self):
        self.r.write("docs/readme.md", "changed docs\n")
        self.r.write("packages/lib/src/staged.ts", "staged\n")
        self.r.git("add", "packages/lib/src/staged.ts")
        self.r.write("notes.txt", "untracked\n")
        plan = approval.checkpoint_plan(self.r.root, self.f, "g1", self.p)
        self.assertEqual(sorted(plan["files"]), ["specs/%s/checklists/requirements.md" % FID, "specs/%s/spec.md" % FID])
        self.assertTrue({"docs/readme.md", "notes.txt", "packages/lib/src/staged.ts"} <= set(plan["unrelated"]))
        rec = approval.make_checkpoint(self.r.root, self.f, "g1", self.p, "run-1")
        committed = self.r.git("show", "--name-only", "--format=", rec["commit"]).stdout.split()
        self.assertEqual(sorted(committed), sorted(plan["files"]))
        status = self.r.git("status", "--porcelain").stdout
        self.assertIn(" M docs/readme.md", status)
        self.assertIn("A  packages/lib/src/staged.ts", status)
        self.assertIn("?? notes.txt", status)

    def test_approve_creates_feature_and_gate_specific_tag(self):
        data, created = self.approve_g1()
        self.assertTrue(created)
        self.assertEqual(self.tags(), ["riff/approval/%s/g1" % FID])
        self.assertIn("self-asserted", data["approver"])
        self.assertEqual(set(data["artifacts"]), {"specs/%s/spec.md" % FID, "specs/%s/checklists/requirements.md" % FID})

    def test_approve_is_idempotent_and_checkpoint_reuses_commit(self):
        self.approve_g1()
        head = self.r.git("rev-parse", "HEAD").stdout
        again, created = approval.approve(self.r.root, self.f, "g1", self.p, "run-1")
        self.assertFalse(created)
        rec = approval.make_checkpoint(self.r.root, self.f, "g1", self.p, "run-1")
        self.assertEqual(self.r.git("rev-parse", "HEAD").stdout, head)
        self.assertEqual(rec["commit"], head.strip())

    def test_approve_requires_this_runs_checkpoint(self):
        approval.make_checkpoint(self.r.root, self.f, "g1", self.p, "run-A")
        with self.assertRaises(Fail) as cm:
            approval.approve(self.r.root, self.f, "g1", self.p, "run-B")
        self.assertIn("stale", cm.exception.title)
        self.assertEqual(self.tags(), [])

    def test_approve_without_checkpoint(self):
        with self.assertRaises(Fail):
            approval.approve(self.r.root, self.f, "g1", self.p, "run-1")

    def test_artifact_changed_during_review(self):
        approval.make_checkpoint(self.r.root, self.f, "g1", self.p, "run-1")
        self.r.write("specs/%s/spec.md" % FID, spec() + "\nedited while paused\n")
        with self.assertRaises(Fail) as cm:
            approval.approve(self.r.root, self.f, "g1", self.p, "run-1")
        self.assertIn("changed during review", cm.exception.title)
        self.assertEqual(self.tags(), [])

    def test_new_watched_file_during_review(self):
        approval.make_checkpoint(self.r.root, self.f, "g1", self.p, "run-1")
        self.r.write("specs/%s/checklists/extra.md" % FID, "x\n")
        with self.assertRaises(Fail) as cm:
            approval.approve(self.r.root, self.f, "g1", self.p, "run-1")
        self.assertIn("watch set", cm.exception.title)

    def test_missing_approver_name(self):
        self.r.git("config", "--unset", "user.name")
        env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
        approval.make_checkpoint(self.r.root, self.f, "g1", self.p, "run-1")
        old = dict(os.environ)
        os.environ.update(env)
        try:
            with self.assertRaises(Fail) as cm:
                approval.approve(self.r.root, self.f, "g1", self.p, "run-1")
        finally:
            os.environ.clear()
            os.environ.update(old)
        self.assertIn("approver", cm.exception.title)

    def test_verify_detects_modified_deleted_new(self):
        self.approve_g1()
        approval.verify(self.r.root, self.f, "g1", self.p)
        spec_path = self.r.path("specs/%s/spec.md" % FID)
        original = read(spec_path)
        self.r.write("specs/%s/spec.md" % FID, original + "x\n")
        with self.assertRaises(Fail) as cm:
            approval.verify(self.r.root, self.f, "g1", self.p)
        self.assertIn("changed after approval", cm.exception.reason)
        self.r.write("specs/%s/spec.md" % FID, original)
        approval.verify(self.r.root, self.f, "g1", self.p)  # content restored: valid again
        os.remove(spec_path)
        with self.assertRaises(Fail) as cm:
            approval.verify(self.r.root, self.f, "g1", self.p)
        self.assertIn("deleted", cm.exception.reason)
        self.r.write("specs/%s/spec.md" % FID, original)
        self.r.write("specs/%s/spec-v2.md" % FID, "new watched\n")
        with self.assertRaises(Fail) as cm:
            approval.verify(self.r.root, self.f, "g1", self.p)
        self.assertIn("new file", cm.exception.reason)

    def test_downstream_files_do_not_invalidate_g1(self):
        self.approve_g1()
        self.r.g2_files()
        self.r.write("specs/%s/research.md" % FID, "research\n")
        self.r.write("specs/%s/tasks.md" % FID, "tasks\n")
        self.r.write("specs/%s/contracts/api.md" % FID, "contract\n")
        approval.verify(self.r.root, self.f, "g1", self.p)

    def test_uncommitted_change_is_detected_without_commit(self):
        self.approve_g1()
        self.r.write("specs/%s/checklists/requirements.md" % FID, checklist() + "- [ ] CHK009 late item\n")
        with self.assertRaises(Fail):
            approval.verify(self.r.root, self.f, "g1", self.p)

    def test_g2_requires_valid_g1_and_records_it(self):
        self.r.g2_files()
        approval.make_checkpoint(self.r.root, self.f, "g2", self.p, "run-2")
        with self.assertRaises(Fail):
            approval.approve(self.r.root, self.f, "g2", self.p, "run-2")  # no G1 approval
        self.approve_g1()
        data, _ = approval.approve(self.r.root, self.f, "g2", self.p, "run-2")
        self.assertEqual(data["upstream"], approval.tag_object(self.r.root, "riff/approval/%s/g1" % FID))

    def test_g2_invalid_when_g1_artifact_changes(self):
        self.approve_g1()
        self.approve_g2()
        approval.verify(self.r.root, self.f, "g2", self.p)
        self.r.write("specs/%s/spec.md" % FID, spec() + "\nmore\n")
        with self.assertRaises(Fail):
            approval.verify(self.r.root, self.f, "g2", self.p)

    def test_invalidate_supersedes_dependents_and_deletes_nothing(self):
        self.approve_g1()
        self.approve_g2()
        moved = approval.invalidate(self.r.root, self.f, "g1", self.p)
        self.assertEqual(len(moved), 2)
        tags = self.tags()
        self.assertFalse([t for t in tags if t.startswith("riff/approval/")])
        self.assertEqual(len([t for t in tags if t.startswith("riff/superseded/")]), 2)
        with self.assertRaises(Fail):
            approval.verify(self.r.root, self.f, "g2", self.p)

    def test_g2_stays_invalid_after_g1_reapproved(self):
        self.approve_g1()
        self.approve_g2()
        approval.invalidate(self.r.root, self.f, "g1", self.p)
        self.approve_g1(run="run-3")
        with self.assertRaises(Fail) as cm:
            approval.verify(self.r.root, self.f, "g2", self.p)
        self.assertIn("approval", cm.exception.reason)

    def test_invalidate_g2_leaves_g1(self):
        self.approve_g1()
        self.approve_g2()
        approval.invalidate(self.r.root, self.f, "g2", self.p)
        approval.verify(self.r.root, self.f, "g1", self.p)

    def test_tags_are_local_only_no_remote_configured(self):
        self.approve_g1()
        self.assertEqual(self.r.git("remote").stdout.strip(), "")

    def test_status_reports_both_gates(self):
        self.approve_g1()
        st = approval.status(self.r.root, self.f, self.p)
        self.assertTrue(st["g1"]["valid"])
        self.assertFalse(st["g2"]["exists"])


if __name__ == "__main__":
    unittest.main()
