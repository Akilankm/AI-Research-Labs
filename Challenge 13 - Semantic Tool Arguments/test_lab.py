import unittest
from lab import bind, direct, FIXTURES

class BindingTests(unittest.TestCase):
    def test_decimal_binary(self):
        self.assertEqual(bind('Set 2.5 GiB.',{'target_literal':'2.5 GiB'}),2684354560)
    def test_decimal_si(self):
        self.assertEqual(bind('Set 2.5 GB.',{'target_literal':'2.5 GB'}),2500000000)
    def test_nonliteral_rejected(self):
        with self.assertRaises(ValueError): bind('Set 2 GB.',{'target_literal':'2 GiB'})
    def test_substring_rejected(self):
        with self.assertRaises(ValueError): bind('Set 12 GB.',{'target_literal':'2 GB'})
    def test_fractional_bytes_rejected(self):
        with self.assertRaises(ValueError): bind('Set 0.1 KiB.',{'target_literal':'0.1 KiB'})
    def test_wrong_target_may_still_pass(self):
        self.assertEqual(bind('Old 1 GB. New 2 GB.',{'target_literal':'1 GB'}),1000000000)
    def test_bool_not_int(self):
        with self.assertRaises(ValueError): direct({'quota_bytes':True})
    def test_fixture_count(self):
        self.assertEqual(len(FIXTURES),16)
if __name__=='__main__': unittest.main()
