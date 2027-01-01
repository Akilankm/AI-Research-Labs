# Cache-aware routing is not cache-hit maximization

Run: `python3 lab.py && python3 -m unittest -v` (stdlib only).
Four replicas, each with four prefix entries in LRU order; 120 synthetic
requests per workload, same sequence for each strategy. Hot and rotating
cold prefix lengths 4096 and 2048 tokens, suffix 128, decode 32. One simulated
worker handles one request at a time; prefill rate 512 tokens/unit, decode 16
tokens/unit. FIFO uses projected cache and queue after prior assigned requests.

## Results: burst (arrival interval 1 time unit)

| Policy | Cache hits | Uncached prefill tokens | p95 queue + prefill units |
|---|---:|---:|---:|
| Round robin | 72.50% | 89088 | 56.00 |
| Least queued work | 75.00% | 84992 | 8.25 |
| Cache first | 93.33% | 33792 | 85.00 |
| Queue + prefill | 90.83% | 44032 | 6.50 |

In sparse traffic (interval 12), the last three policies all return p95 4.25
units; this illustrates why testing different request arrival regimes matters.

## Mechanism
A model's KV cache stores attention keys and values for exact token prefixes.
With replicated servers the cache resides where a prefix was processed. Route
based on expected queue delay plus estimated uncached prefill time, not hits
alone. A cache hit can still wait behind a long queue. The simple heuristic
shows how deliberately accepting a few extra misses can reduce modeled tail
latency. Relative to least queued work it processes 48.2% fewer uncached tokens
in this fixture (not a measured cost reduction).

Input: authenticated trust group, model/prefix/token identity, queue work,
cache state; output: replica assignment and request-level telemetry. Customer:
platform team serving long-context RAG and agents under latency/cost targets.
In production use trusted cache namespace/cryptographic salt, model and adapter
identity, token-level prefix hashes, real cache events, queue/remaining token
estimates, TTFT/TPOT and prefill/decode saturation metrics. Measure p50/p95/p99
and throughput with representative loads. Salt alone isn't a full isolation
boundary. Test token changes, memory pressure, stale state and replica loss.
In practice continuous batching, speculative decoding and disaggregated
prefill/decode complicate the estimate. This simulation assumes perfectly
projected future FIFO cache state, no batching, constant rates, identical
workers, fixed cache entries not KV byte capacity, full-prefix reuse only.
All times are synthetic units, not milliseconds, not real GPU timings.
No real model ran. Four tests passed.

## Original sources, checked 2026-12-31
- https://llm-d.ai/docs/architecture/kv-management/prefix-cache-aware-routing
  describes approximate and precise cache routing using replica cache state.
- https://docs.vllm.ai/en/latest/design/prefix_caching/
  documents exact prefix caching and optional isolation via cache salt.
- https://arxiv.org/abs/2608.19677
  CacheRoute (Aug 2026): research on balancing affinity and load, with
  workload-dependent limitations. This lab does not reproduce that research.
