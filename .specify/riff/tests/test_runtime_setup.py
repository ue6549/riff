"""The practice project for the real-Claude runtime checks (runtime_check_setup.py): what its documents name must exist and run."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixtures import *  # noqa
from riffsdd import approval, docs, policy as pol, validate
from riffsdd.common import Feature

FID = "001-mini-count"
TEST_COMMAND = "node --test packages/lib/test/cache.test.js"


class PracticeProject(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = os.path.realpath(tempfile.mkdtemp(prefix="riff-test-"))
        cls.root = os.path.join(cls.tmp, "practice")
        subprocess.run([sys.executable, "-B", os.path.join(HERE, "runtime_check_setup.py"), cls.root], check=True, capture_output=True, text=True)
        cls.feature = Feature(cls.root, FID)
        cls.documents = {n: read(cls.feature.path(n)) for n in ("spec.md", "plan.md", "test-plan.md")}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_g1_and_g2_are_approved_and_pass_their_strict_checks(self):
        policy = pol.load_policy()
        for gate, check in (("g1", validate.validate_g1), ("g2", validate.validate_g2)):
            approval.verify(self.root, self.feature, gate, policy)
            report, _info = check(self.feature, strict=True)
            self.assertEqual((report.errors, report.warnings), ([], []), gate)

    def test_every_source_path_and_line_range_the_documents_name_exists(self):
        named = set()
        for name, text in self.documents.items():
            self.assertNotIn("@SHA@", text, name)
            for path, first, last in re.findall(r"(packages/[\w./-]+\.(?:js|json|ts))(?::(\d+)-(\d+))?", text):
                named.add(path)
                self.assertTrue(os.path.isfile(os.path.join(self.root, path)), "%s names %s" % (name, path))
                if last:
                    self.assertLessEqual(int(last), len(read(os.path.join(self.root, path)).splitlines()), "%s cites %s:%s-%s" % (name, path, first, last))
        self.assertIn("packages/lib/src/cache.js", named)
        lines = read(os.path.join(self.root, "packages/lib/src/cache.js")).splitlines()
        self.assertTrue(lines[13].strip().startswith("items(section)"), "the documents cite items() at lines 14-16")
        self.assertNotIn("count(", "\n".join(lines), "the feature is still to be built")

    @unittest.skipUnless(shutil.which("node"), "node is not on PATH")
    def test_the_test_plan_command_runs_and_passes(self):
        self.assertIn(TEST_COMMAND, self.documents["test-plan.md"])
        proc = subprocess.run(TEST_COMMAND.split(), cwd=self.root, capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("pass 2", proc.stdout)


if __name__ == "__main__":
    unittest.main()
