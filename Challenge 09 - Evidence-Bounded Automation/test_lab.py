import unittest
from lab import upper_bound, select, fixture


class TestBounds(unittest.TestCase):
    def test_zero_error_is_not_zero_risk(self):
        self.assertAlmostEqual(upper_bound(0, 30, .025), .115703, places=5)

    def test_fixed_threshold_selection(self):
        a, b = select(fixture())
        self.assertEqual((a["accepted"], b["accepted"]), (30, 400))
        self.assertEqual((a["passes"], b["passes"]), (False, True))

    def test_empty_selection_never_passes(self):
        self.assertFalse(select(fixture(), thresholds=(1.1,))[0]["passes"])

    def test_more_failures_increase_bound(self):
        self.assertGreater(upper_bound(1, 400, .025), upper_bound(0, 400, .025))

    def test_correction_more_conservative(self):
        self.assertGreater(upper_bound(0, 400, .025), upper_bound(0, 400, .05))


if __name__ == "__main__":
    unittest.main()
