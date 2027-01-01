import unittest
from lab import audit, FIXTURES


class TestAudit(unittest.TestCase):
    def test_first_position_bias(self):
        r = audit(lambda prompt, choices: 0)
        self.assertEqual(r["correct_first"], len(FIXTURES))
        self.assertEqual(r["correct_reverse"], 0)
        self.assertEqual(r["swap_disagreements"], len(FIXTURES))
        self.assertIsNone(r["stable_winner_accuracy"])

    def test_always_valid_judge(self):
        correct = {row[1] for row in FIXTURES}
        r = audit(lambda prompt, choices: 0 if choices[0] in correct else 1)
        self.assertEqual(r["both_correct"], len(FIXTURES))
        self.assertEqual(r["stable_winner_accuracy"], 1)

    def test_consistency_does_not_prove_validity(self):
        wrong = {row[2] for row in FIXTURES}
        r = audit(lambda prompt, choices: 0 if choices[0] in wrong else 1)
        self.assertEqual(r["position_consistent"], len(FIXTURES))
        self.assertEqual(r["both_correct"], 0)
        self.assertEqual(r["stable_winner_accuracy"], 0)


if __name__ == "__main__":
    unittest.main()
