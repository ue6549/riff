"""Every printed message says what a short code is about."""
import unittest

from fixtures import *  # noqa
from riffsdd import explain

KNOWN = {"OD-001": "Which default?", "RF-01": "empty section", "G1": "requirements"}


class Codes(unittest.TestCase):
    def test_the_first_mention_of_a_code_gets_its_meaning(self):
        self.assertEqual(explain.annotate("OD-001 is OPEN, so OD-001 blocks G1.", KNOWN), "OD-001 (Which default?) is OPEN, so OD-001 blocks G1 (requirements).")

    def test_commands_paths_quoted_values_and_explained_codes_stay_as_they_are(self):
        for text in ("specify workflow run riff-g1", "riff/approval/001-x/G1", "needs `READY FOR G1 REVIEW`", "result 'G1'", "RF-01: empty section", "G1 (requirements)", "OD-999 is OPEN"):
            self.assertEqual(explain.annotate(text, KNOWN), text)

    def test_meanings_come_from_the_documents(self):
        r = Repo()
        try:
            r.g1_files()
            r.g2_files(rf=[("RF-01", "OPEN")], hd=[("HD-01", "OPEN")])
            known = explain.meanings(r.feature())
            self.assertEqual(known["OD-001"], "Which default?")
            self.assertEqual(known["HD-01"], "Which lock?")
            self.assertIn("RF-01", known)
            self.assertIn("FR-001", known)
            self.assertIn("CHK001", known)
        finally:
            r.cleanup()


if __name__ == "__main__":
    unittest.main()
