"""Synthetic FIFO model of inference replica routing; no GPU, no LLM."""
from collections import OrderedDict
from dataclasses import dataclass, field
from math import ceil
import json
from pathlib import Path

@dataclass(frozen=True)
class Request:
    arrival: float
    trust_group: str
    prefix: str
    prefix_tokens: int
    suffix_tokens: int = 128
    decode_tokens: int = 32

    @property
    def key(self):
        # A toy logical key. Production uses authenticated trust scope and
        # token-block hashes plus model/cache identity, not labels.
        return (self.trust_group, self.prefix, self.prefix_tokens)

@dataclass
class Worker:
    next_free: float = 0.0
    cache: OrderedDict = field(default_factory=OrderedDict)

    def hits(self, request):
        # Projected state immediately after earlier assigned FIFO work.
        return request.key in self.cache

    def prefill(self, request):
        uncached = request.suffix_tokens + (0 if self.hits(request) else request.prefix_tokens)
        return uncached, uncached / 512

    def queue(self, request):
        return max(0, self.next_free-request.arrival)

    def submit(self, request, capacity):
        hit = self.hits(request)
        uncached, prefill_time = self.prefill(request)
        wait = self.queue(request)
        # Entire prefix can be retained once this request finishes prefill;
        # later projected work cannot execute before it in this FIFO model.
        if request.key in self.cache:
            self.cache.move_to_end(request.key)
        else:
            self.cache[request.key] = True
            if len(self.cache) > capacity:
                self.cache.popitem(last=False)
        self.next_free = request.arrival + wait + prefill_time + request.decode_tokens / 16
        return hit, uncached, wait, wait+prefill_time

def simulate(requests, method, num_workers=4, capacity=4):
    workers=[Worker() for _ in range(num_workers)]
    rows=[]
    for i,req in enumerate(requests):
        if method=="round_robin":
            chosen=i % num_workers
        elif method=="least_queued_work":
            chosen=min(range(num_workers),key=lambda j:(workers[j].queue(req),j))
        elif method=="cache_first":
            chosen=min(range(num_workers),key=lambda j:(not workers[j].hits(req),workers[j].queue(req),j))
        elif method=="queue_plus_prefill":
            chosen=min(range(num_workers),key=lambda j:(workers[j].queue(req)+workers[j].prefill(req)[1], workers[j].queue(req),j))
        else:
            raise ValueError(method)
        hit,uncached,wait,ttft_proxy=workers[chosen].submit(req,capacity)
        rows.append((hit,uncached,wait,ttft_proxy))
    ordered=sorted(row[-1] for row in rows)
    return {"requests":len(rows),"cache_hit_rate":round(sum(r[0] for r in rows)/len(rows),4),
            "uncached_prefill_tokens":sum(r[1] for r in rows),
            "p95_queue_plus_prefill_units":round(ordered[ceil(.95*len(ordered))-1],3),
            "max_queue_units":round(max(r[2] for r in rows),3)}

def workload(interval):
    # Same ordered requests for each strategy; every fourth request is a
    # rotating colder prefix. No random seed required.
    return [Request(i*interval,"tenant-A","hot" if i%4 else f"cold-{(i//4)%7}",
                    4096 if i%4 else 2048) for i in range(120)]

METHODS=("round_robin","least_queued_work","cache_first","queue_plus_prefill")

def run():
    return {"synthetic":True,"actual_gpu_benchmark":False,
            "sparse":{m:simulate(workload(12),m) for m in METHODS},
            "burst":{m:simulate(workload(1),m) for m in METHODS}}

if __name__=="__main__":
    result=run()
    Path("results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
