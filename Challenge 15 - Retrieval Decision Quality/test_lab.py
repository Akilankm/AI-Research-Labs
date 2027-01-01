import unittest
from fixtures import DEV,TEST
from lab import policy,calibrate,evaluate
class MetricsTests(unittest.TestCase):
    def test_splits(self):
        self.assertFalse(set(q for q,_ in DEV)&set(q for q,_ in TEST))
        self.assertEqual(len(DEV),8);self.assertEqual(len(TEST),16)
        self.assertEqual(sum(any(y for _,y in d) for _,d in TEST),9)
    def test_rank_not_abstention(self):
        g=[{"labels":[0,0],"scores":[.1,.2]}]
        self.assertEqual(policy(g)["fp"],1)
        self.assertEqual(policy(g,.5)["correct_abstentions"],1)
    def test_multiple_supports(self):
        g=[{"labels":[1,1,0],"scores":[.9,.8,.1]}]
        self.assertEqual(policy(g)["fn"],1)
        self.assertEqual(policy(g,.5)["fn"],0)
    def test_calibration_only_dev(self):
        dev=[{"labels":[1,0],"scores":[.8,.7]}]
        self.assertEqual(calibrate(dev)[0],.8)
        self.assertEqual(evaluate(dev,[{"labels":[0,1],"scores":[.99,.6]}])["dev_threshold"],.8)
if __name__=="__main__":
    unittest.main()
