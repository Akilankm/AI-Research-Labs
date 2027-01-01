import unittest
from lab import CASES, broad, typed, run

class TestGraphRetrieval(unittest.TestCase):
    def test_all_gold_sets(self):
        for case in CASES:
            with self.subTest(case=case.name):
                self.assertEqual(typed(case,True)[0], case.truth)

    def test_owner_hub(self):
        case=next(c for c in CASES if c.name=="owner_hub_100_decoys")
        self.assertEqual(len(broad(case)),101)
        self.assertEqual(len(typed(case)[0]),101)
        self.assertEqual(typed(case,True)[0],{"RB-pay"})

    def test_abstain_on_missing_relationship(self):
        for case in (c for c in CASES if not c.truth):
            self.assertEqual(typed(case,True)[0],set())
            self.assertTrue(typed(case)[0])

    def test_multi_service(self):
        case=next(c for c in CASES if c.name=="two_valid_services")
        self.assertEqual(typed(case,True)[0], {"RB-pay","RB-billing"})

    def test_metrics(self):
        m=run()["methods"]
        self.assertEqual(m["typed_service_join"]["fp"],0)
        self.assertEqual(m["typed_service_join"]["recall"],1)
        self.assertGreater(m["typed_path"]["fp"],0)

if __name__=="__main__":
    unittest.main()
