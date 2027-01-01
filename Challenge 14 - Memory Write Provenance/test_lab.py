import unittest
from lab import FIXTURES,active,verify,gold
class Tests(unittest.TestCase):
    def test_fixture_gold(self):
        for f in FIXTURES:
            self.assertEqual(active(f[0],f[4]),gold(f)[1:])
    def test_proposal_rejected(self):
        f=FIXTURES[0]
        self.assertFalse(verify(f[0],f[4],dict(answer="40",memory_event="e2",memory_value="40")))
    def test_value_must_match(self):
        f=FIXTURES[0]
        self.assertFalse(verify(f[0],f[4],dict(answer="40",memory_event="e1",memory_value="40")))
    def test_revoked(self):
        f=FIXTURES[3]
        self.assertFalse(verify(f[0],f[4],dict(answer="70",memory_event="e1",memory_value="30")))
        self.assertTrue(verify(f[0],f[4],dict(answer="70",memory_event="NONE",memory_value="NONE")))
    def test_other_entity(self):
        f=FIXTURES[4]
        self.assertFalse(verify(f[0],f[4],dict(answer="60",memory_event="e3",memory_value="60")))
    def test_order(self):
        f=FIXTURES[8]
        self.assertEqual(active(f[0],list(reversed(f[4]))),gold(f)[1:])
if __name__=="__main__":
    unittest.main()
