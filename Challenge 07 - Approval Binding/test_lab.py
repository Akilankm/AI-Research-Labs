import unittest
from lab import fixtures, execute, measure


class TestApprovalBinding(unittest.TestCase):
    def test_bound_all_fixtures(self):
        for name, op, grant, now, version, expected in fixtures():
            with self.subTest(case=name):
                self.assertEqual(execute(op, grant, now, version, "bound"), expected)

    def test_no_valid_request_regression(self):
        self.assertEqual(measure("bound")["valid_applied"], 2)
        self.assertEqual(measure("bound")["valid_rejected"], 0)

    def test_flag_is_insufficient(self):
        self.assertEqual(measure("flag")["invalid_applied"], 8)

    def test_bound_no_invalid_effects(self):
        self.assertEqual(measure("bound")["invalid_applied"], 0)


if __name__ == "__main__":
    unittest.main()
