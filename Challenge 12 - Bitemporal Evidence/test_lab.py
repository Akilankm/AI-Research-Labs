import unittest
from lab import lookup, ROWS


class Tests(unittest.TestCase):
    def test_original_decision(self):
        self.assertEqual(lookup("2027-01-10", "2027-01-15")["revision"], "v1")
        self.assertTrue(lookup("2027-01-10", "2027-01-15")["amount_90_eligible"])

    def test_hindsight_revision(self):
        self.assertEqual(lookup("2027-01-10", "2027-01-30")["revision"], "v2")
        self.assertFalse(lookup("2027-01-10", "2027-01-30")["amount_90_eligible"])

    def test_effective_only_leaks_revision(self):
        self.assertEqual(lookup("2027-01-10", "2027-01-15", "effective_only")["revision"], "v2")

    def test_latest_uses_future_policy(self):
        self.assertEqual(lookup("2027-01-10", "2027-01-15", "latest")["revision"], "v3")

    def test_boundary(self):
        self.assertEqual(lookup("2027-01-10", "2027-01-20")["revision"], "v2")
        self.assertEqual(lookup("2027-02-01", "2027-01-30")["revision"], "v3")

    def test_unknown_or_overlapping_abstain(self):
        self.assertIsNone(lookup("2027-01-10", "2026-12-31"))
        self.assertIsNone(lookup("2027-01-10", "2027-01-15", rows=ROWS+[ROWS[0]]))


if __name__ == "__main__":
    unittest.main()
