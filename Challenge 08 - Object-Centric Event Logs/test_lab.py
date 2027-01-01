import unittest
from lab import fixture, evaluate


class Tests(unittest.TestCase):
    def test_shared_dispatch(self):
        r = evaluate(fixture())
        self.assertEqual((r["physical_dispatches"], r["order_dispatch_exposures"]), (1, 2))

    def test_cost_grain(self):
        r = evaluate(fixture())
        self.assertEqual((r["physical_cost"], r["naive_flattened_cost"]), (28, 40))

    def test_different_items_not_rework(self):
        r = evaluate(fixture())
        self.assertEqual((r["order_adjacent_inspect_pairs"], r["item_adjacent_inspect_pairs"]), (2, 0))

    def test_true_repeat_remains_visible(self):
        events = fixture()
        events.insert(1, {"event": "e6", "activity": "inspect", "orders": ["o1"],
                          "items": ["i1"], "cost": 4})
        self.assertEqual(evaluate(events)["item_adjacent_inspect_pairs"], 1)

    def test_no_shared_event_no_count_inflation(self):
        events = fixture()[:-1]
        r = evaluate(events)
        self.assertEqual(r["physical_cost"], r["naive_flattened_cost"])


if __name__ == "__main__":
    unittest.main()
