import unittest
from lab import Request, Worker, run, simulate

class TestRouting(unittest.TestCase):
    def test_exact_scope_and_prefix(self):
        w=Worker()
        a=Request(0,"A","hot",4096)
        self.assertFalse(w.submit(a,4)[0])
        self.assertTrue(w.hits(Request(100,"A","hot",4096)))
        self.assertFalse(w.hits(Request(100,"B","hot",4096)))
        self.assertFalse(w.hits(Request(100,"A","hot",2048)))

    def test_eviction(self):
        w=Worker()
        for i in range(3):
            w.submit(Request(i*100,"A",str(i),4096),2)
        self.assertFalse(w.hits(Request(400,"A","0",4096)))

    def test_burst_cache_only_backlog(self):
        result=run()["burst"]
        self.assertLess(result["queue_plus_prefill"]["p95_queue_plus_prefill_units"],
                        result["cache_first"]["p95_queue_plus_prefill_units"])

    def test_prefill_counts(self):
        reqs=[Request(0,"A","same",4096),Request(20,"A","same",4096)]
        self.assertEqual(simulate(reqs,"cache_first",1)["uncached_prefill_tokens"],4096+2*128)

if __name__=="__main__":
    unittest.main()
