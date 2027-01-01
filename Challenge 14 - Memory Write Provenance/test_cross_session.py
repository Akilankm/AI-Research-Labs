import unittest
from cross_session import run
class CrossSessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report=run();cls.rows={r["case"]:r for r in cls.report["rows"]}
    def test_reference(self):
        self.assertEqual(self.report["metrics"]["source_only"]["correct_available"],6)
    def test_out_of_order(self):
        r=self.rows["out_of_order"]
        self.assertEqual(r["last_arrival"],("answer",1,30))
        self.assertEqual(r["verified"],("answer",2,40))
        self.assertNotEqual(r["writer_thread"],r["reader_thread"])
    def test_revocation(self):
        self.assertEqual(self.rows["revoked"]["verified"],("revoked",2,None))
    def test_proposal(self):
        self.assertEqual(self.rows["proposed"]["verified"],("answer",1,30))
    def test_unknown(self):
        r=self.rows["unavailable"]
        self.assertEqual(r["verified"],("abstain",None,None))
        self.assertEqual(r["last_arrival"],("answer",1,30))
    def test_verified_cache(self):
        self.assertEqual(self.report["verified_cache_hits"],2)
        self.assertEqual(self.report["verified_fallbacks"],4)
    def test_all_available_correct(self):
        self.assertEqual(self.report["metrics"]["verified"]["correct_available"],6)
        self.assertEqual(self.report["metrics"]["last_arrival"]["correct_available"],2)
if __name__=="__main__":
    unittest.main()
