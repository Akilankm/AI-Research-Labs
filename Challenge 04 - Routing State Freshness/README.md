# Routing State Freshness — private follow-up lab

Origin: Dec 31, 2026 discussion of the KV-cache routing post (questions about how rapidly traffic shifts during overload and how often the router refreshes queue estimates). This is an independent follow-up learning artifact, not a promised production test or a LinkedIn reply.

## Question
How much of the routing error can be removed merely by tracking one's own dispatches, before trying faster worker telemetry?

## Evidence
- [llm-d request scheduler](https://llm-d.ai/docs/dev/architecture/router/scheduling): endpoint selection uses configurable filters/scorers including queues and token load.
- [llm-d precise prefix cache routing](https://llm-d.ai/docs/1.0/well-lit-paths/foundations/precise-prefix-cache-routing): cache affinity plus in-flight token load and event-driven cache state; actual llm-d is not equivalent to this model.
- [vLLM metrics](https://docs.vllm.ai/en/latest/design/metrics/): request queue time, TTFT, running and waiting requests, KV usage, cache queries.
- [llm-d predicted latency scheduling](https://llm-d.ai/blog/predicted-latency-based-scheduling-for-llms): reason about latency, SLO and load alongside cache reuse.

## Method
One deterministic FIFO router, four workers, 120 requests in twenty simultaneous six-request bursts spaced 5 synthetic units apart. Four A and two B per burst. Workers 0/1 hold A, 2/3 hold B throughout: fixed cache residency isolates queue-state error. Warm prefill = 0.25 units, cold = 8.25 units; all decode = 2 units. Routing score = estimated waiting work + prefill. Polls refresh exact projected next-free timestamps when an arriving request finds the configured poll interval elapsed. They are checked on arrivals, not emitted by a background timer.

Compare:
- Poll-only: snapshots may be stale even for multiple requests at the same timestamp.
- Dispatch reservation: add predicted service time immediately upon dispatch, reconcile at the same poll cadence. Assumes one router sees all of its own assignments.
- Hidden stall variant: 30 extra synthetic units at worker 0 at t=35, not seen until the next poll. Other than the controlled capacity loss, service predictions are exact. No rerouting in-flight work.

Run: `python3 -m unittest -v && python3 lab.py`. Six passing tests. No dependency or network needed. Files preserve the original experiment unchanged.

## Result (synthetic time units; not milliseconds)
| Condition | Poll cadence | Poll-only p95 TTFT proxy | Dispatch reservations p95 |
|---|---:|---:|---:|
| No stall | 1 | 7.0 | 2.5 |
| No stall | 5 | 7.0 | 2.5 |
| No stall | 10 | 11.0 | 2.5 |
| No stall | 20 | 16.75 | 2.5 |
| Hidden stall | 1 | 41.25 | 10.75 |
| Hidden stall | 5 | 41.25 | 10.75 |
| Hidden stall | 10 | 53.25 | 11.5 |
| Hidden stall | 20 | 71.5 | 11.5 |

No-stall cache-hit rate is 100% for both here (by construction and routing outcome); the latency difference is not due to hit rate. With a hidden stall at cadence 20, local reservations still incur 0.5 mean absolute selected-queue estimate error. The apparent equality at cadence 1 vs 5 arises because bursts arrive every 5 units and this is an arrival-driven snapshot check.

## Value chain / architecture decision
Input: dispatch acknowledgments, prompt/output cost estimates, local in-flight work and authoritative worker snapshots/events. Process: estimate each worker's queue + uncached prefill, reserve estimated work at dispatch, reconcile on completion or fresh snapshots, discount unhealthy/stale workers and handle admission control. Output: routing decisions and telemetry lag/queue prediction errors. Customer: inference platform owner and latency-sensitive enterprise callers. Value: avoid tail latency and wasted compute from queue underestimation; quantify with p95/p99 TTFT, prefill work, throughput and telemetry cost. This is a *bounded experiment* with directly transferable distributed-system thinking, not a universal prescription.

## Production caveats
No actual GPUs, LLMs, multi-router concurrency, continuous batching, variable decode length, stochastic traffic, eviction, delayed/drop-out-of-order messages, telemetry cost, retries, cancellation, real worker health signals or admission limits. Estimated prefill and decode are intentionally exact except for the hidden stall. Real deployments should test burst distributions, telemetry delays, worker slowdowns, multiple router reconciliation, uncertain service estimates and SLO breaches. Do not recommend a fixed refresh interval from this toy. A real worker stall requires progress/health observations; local reservations alone are not failure detection.

## Career / portfolio narrative
Explain why a cache affinity policy that is numerically correct can still be operationally wrong when state is stale. Show how dispatch bookkeeping closes the feedback loop, but engine events remain necessary. This answers the next design question organically, based on actual professional discussion, without inventing any production experience or commitments.
