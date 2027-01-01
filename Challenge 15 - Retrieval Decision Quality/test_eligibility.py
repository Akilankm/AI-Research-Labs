import unittest
from eligibility_audit import parse,metrics
class EligibilityTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(parse('{"doc_a":false,"doc_b":false,"doc_c":false}'),set())
    def test_multiple(self):
        self.assertEqual(parse('{"doc_a":true,"doc_b":false,"doc_c":true}'),{0,2})
    def test_reject_nonbool(self):
        with self.assertRaises(ValueError):
            parse('{"doc_a":"true","doc_b":false,"doc_c":false}')
    def test_reject_incomplete(self):
        with self.assertRaises(ValueError):
            parse('{"doc_a":true,"doc_b":false}')
    def test_metrics(self):
        rows=[{"labels":[1,0,1],"selected":[0,1]},{"labels":[0,0,0],"selected":[]}]
        m=metrics(rows,"selected")
        self.assertEqual((m["tp"],m["fp"],m["fn"],m["correct_abstentions"]),(1,1,1,1))
if __name__=="__main__":unittest.main()
