import unittest
from lab import BASELINE, AUTOMATE, REDEPLOY, run, simulate

class WorkflowTests(unittest.TestCase):
    def test_same_staff_and_required_review(self):
        for scenario in run()["scenarios"].values():
            for result in scenario.values():
                self.assertEqual(result["staff_count"],3)
                self.assertTrue(result["reviewed_all_after_drain"])
                self.assertTrue(result["review_never_before_prep"])
                self.assertEqual(result["completed_by_horizon"]+result["remaining_at_horizon"],result["arrivals"])

    def test_constraint_remains_after_automation(self):
        self.assertEqual(simulate(BASELINE,3)["nominal_capacity_per_unit"],simulate(AUTOMATE,3)["nominal_capacity_per_unit"])

    def test_redeployment_improves_high_demand_completions(self):
        self.assertGreater(simulate(REDEPLOY,3)["completed_by_horizon"],simulate(AUTOMATE,3)["completed_by_horizon"])

    def test_demand_limits_low_demand_completions(self):
        self.assertEqual(simulate(REDEPLOY,8)["completed_by_horizon"],simulate(BASELINE,8)["completed_by_horizon"])

    def test_determinism(self):
        self.assertEqual(run(),run())

if __name__ == "__main__":
    unittest.main()
