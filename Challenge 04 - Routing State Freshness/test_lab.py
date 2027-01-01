import unittest

from lab import Request, run, simulate, workload

class TestRoutingFreshness(unittest.TestCase):
    def test_conserved_requests(self):
        for scenario in run()["scenarios"].values():
            for cadence in scenario.values():
                for metric in cadence.values():
                    self.assertEqual(metric["requests"], 120)
                    self.assertEqual(sum(metric["assignments_by_worker"]),120)

    def test_exact_reservations_without_hidden_work(self):
        for cadence in (1,5,10,20):
            self.assertEqual(simulate(workload(),cadence,True)["mean_abs_selected_queue_error_units"], 0.0)

    def test_simultaneous_arrivals_break_poll_only(self):
        r = [Request(0,"A") for _ in range(4)]
        self.assertGreater(simulate(r, 1, False)["mean_abs_selected_queue_error_units"],0)
        self.assertEqual(simulate(r, 1, True)["mean_abs_selected_queue_error_units"],0)

    def test_hidden_stall_can_break_exact_prediction(self):
        self.assertGreater(simulate(workload(),20,True,True)["mean_abs_selected_queue_error_units"],0)

    def test_deterministic(self):
        self.assertEqual(run(),run())

    def test_invalid_interval(self):
        with self.assertRaises(ValueError):
            simulate(workload(),0,True)

if __name__ == "__main__":
    unittest.main()
