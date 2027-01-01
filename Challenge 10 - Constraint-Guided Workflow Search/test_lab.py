import unittest
from lab import TASKS, CHECKS, solve, schedule, valid_order


class TestWorkflowSearch(unittest.TestCase):
    def test_constraints_choose_six(self):
        r = solve()
        self.assertEqual((r["all_permutations"], r["valid_permutations"]), (120, 6))

    def test_cannot_omit_or_duplicate(self):
        self.assertFalse(valid_order(TASKS[:-1]))
        self.assertFalse(valid_order((*TASKS[:-1], TASKS[0])))

    def test_review_cannot_precede_check(self):
        self.assertFalse(valid_order(("independent_review", *TASKS[:3], "record_decision")))

    def test_best_preserves_steps_and_precedence(self):
        r = solve()
        intervals = r["best_parallel"]["intervals"]
        self.assertEqual(set(intervals), set(TASKS))
        for c in CHECKS:
            self.assertLessEqual(intervals[c][1], intervals["independent_review"][0])
        self.assertEqual(intervals["independent_review"][1], intervals["record_decision"][0])
        self.assertEqual(intervals["independent_review"][2], "reviewer")

    def test_makespan(self):
        r = solve()
        self.assertEqual(r["fixed_serial"]["finish"], 19)
        self.assertEqual(r["best_parallel"]["finish"], 11)
        self.assertEqual(r["worst_parallel_finish"], 14)
        self.assertEqual(r["check_work_units"], 16)

    def test_invalid_cannot_schedule(self):
        with self.assertRaises(ValueError):
            schedule(TASKS[:-1])
