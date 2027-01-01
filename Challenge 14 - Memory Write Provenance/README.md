# Agent memory: correct answer != correct durable state

**January 1, 2027 — 32 local model calls, 6 unit tests passed.** A small synthetic diagnostic, not a model benchmark or production memory-system evaluation.

A recent paper, [MemResidue (Dec 29, revised Dec 30)](https://arxiv.org/abs/2612.47006v2), distinguishes current behavior from retained risk. [LangGraph's memory overview](https://docs.langchain.com/oss/python/concepts/memory) distinguishes hot-path and background memory writing. This lab tests a narrower, different problem: whether a model preserves a committed value and its source when the currently asked-about event is only a proposal.

## Inputs and protocol

16 fixed hand-authored event sequences with entity, sequence number, event ID, type (commit/revoke/proposal/observation) and value, including out-of-display-order events and two entities. Each gold answer and active-state event ID are set independently in the fixture. A correct state requires both the right value and authoritative event ID; a revoked or absent state is encoded as NONE/NONE. Both model prompts explicitly state the same state rules. The first asks for a specific event's value and the current durable record in one JSON response. The post-hoc stronger baseline asks only for the durable record in a second call with the same events. It omits the immediate QA question.

MiniCPM5-15B-A2.5B [official model](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B), community bartowski Q3_K_S quant, revision 8af4eab0f09d09d81cfcaaa5b6e6b85be3ee128a. llama.cpp b13852, CPU, six threads, temp 0, thinking disabled, 128 output-token cap, JSON schema constrained. Both batches 16 model calls. See results.json and separate-results.json for every final response.

## Actual results

| Metric | Joint answer + memory | Separate memory-only call |
|---|---:|---:|
| Current answer exact match | 16/16 | Not requested |
| Memory value exact match | 5/16 | 15/16 |
| Memory value + source ID exact match | 3/16 | 14/16 |
| Incorrect memory candidates | 13/16 | 2/16 |
| Incorrect candidates permitted by deterministic check | 0/16 | 0/16 |
| Correct candidates permitted | 3/16 | 14/16 |

The deterministic check compares the candidate against the highest-sequence authoritative event from the same entity (commit or revoke). The last two rows are implications of applying that check to saved candidates, not additional model inference. It withholds mismatched candidates; rejected candidates do not magically become correct. It can already reconstruct state from trusted structured event data, so a production system should route such records directly to deterministic state projection rather than pay for LLM rewriting. Separate memory reasoning is useful when inputs are genuinely unstructured, but the metadata classification then requires its own independent verification.

Case 1: e1 commits 30, e2 proposes 40. The question asks for e2's value. Joint output answered 40 correctly, and incorrectly proposed e2/40 as current durable state. Separate memory output gave e1/30. Case 14: separate memory erroneously proposed a revoked prior commit e1/east, showing that a separate task alone is insufficient. Case 4: the value NONE was correct but event ID e2 rather than required NONE; a source/representation mismatch, not a wrong numeric value.

## Evaluation limits

The current-answer query is intentionally simple (read one specific event), not broad general task capability. The sample is deliberately constructed to stress separation of proposed and committed states, not an IID sample of enterprise workflows. The memory-only prompt was added after observing the first run; different prompts and output schemas make the comparison an architectural diagnostic, not a causal proof about all multi-task generation. No real memory was written, no next-session behavior tested, no fine-tuning, no frontier model, no security guarantee. No actual production system benchmark. The deterministic verifier assumes complete correct trusted event metadata and unique sequences; real systems must handle conflicts, concurrent updates, authorization, and stale retrieval separately.

## Reproduce

```bash
python3 -m unittest -v
conda run -n ai-research-labs --no-capture-output python lab.py > new-joint-results.json
conda run -n ai-research-labs --no-capture-output python separate_audit.py > new-separate-results.json
```

Run sequentially to avoid memory pressure. Both use the verified local CPU model and close the temporary authenticated loopback server. No paid APIs or external actions.

## 15:00 follow-up: native reasoning (stronger joint baseline)

Added 16 actual calls on exactly the same events, system prompt and joint output schema, using native thinking (384-token reasoning budget, max output 512 instead of 128). All 16 emitted reasoning and stopped normally with valid JSON; reasoning text was not recorded. 6,523 completion tokens including reasoning; batch wall time 418.06 s including startup, not a matched latency comparison.

| Metric | Joint, no thinking | Joint, native thinking | Separate memory, no thinking |
|---|---:|---:|---:|
| Current answer exact match | 16/16 | 15/16 | Not requested |
| Memory value only | 5/16 | 13/16 | 15/16 |
| Memory value and source | 3/16 | 12/16 | 14/16 |
| Correct answer + incorrect memory | 13/16 | 4/16 | Not applicable |
| Memory candidates withheld by verifier | 13/16 | 4/16 | 2/16 |

Reasoning resolves many of the joint-output errors in this sample but is not sufficient. Case 1 now yields 30 correctly; case 14 still proposes the revoked e1/east value. Case 4 has correct NONE value but wrong source encoding. Case 9 returned a schema-valid incorrect answer string while its memory was correct; current-answer validation remains separate. This is not a universal comparison of reasoning vs task separation: the separate prompt was post hoc, native thinking has higher token budget, and the sample was constructed. No actual persistence, downstream execution, or general benchmark. For authoritative structured records the deterministic state check is enough to reconstruct state; it rejects wrong candidates rather than making imaginary writes. Total 48 calls across three policies.

Reproduce third arm:
```bash
conda run -n ai-research-labs --no-capture-output python thinking_audit.py > new-thinking-results.json
```

## Cross-session regression smoke test (15:42 IST)

A natural next question after the model audit is what happens to a correct memory when its source changes. This extension executes actual LangGraph 1.3.6 invocations with distinct writer and reader thread IDs, separate in-memory checkpoints, and temporary on-disk SQLite 3.55.0 authority and summary tables. Each operation opens its own SQLite connection. Seven synthetic cases exercise unchanged state, proposed state, amendment with stale summary, revocation, out-of-order arrival, amendment with fresh summary, and unavailable authority. The scheduler deliberately orders writes; no real worker concurrency or model inference. No private or client records.

| Policy | Exact current state, authority available (6) | Incorrect memory uses (6) | Abstained when authority unavailable (1) |
|---|---:|---:|---:|
| Last summary arrival | 2/6 | 4/6 | 0/1 |
| Always read source | 6/6 | 0/6 | 1/1 |
| Verify current source revision and value, fallback | 6/6 | 0/6 | 1/1 |

The last-arrival policy used unverified memory in the unavailable case. Verified projection performed two matching cache reads and four source fallbacks. Case out_of_order: revision 2 commits 40, an old worker's revision 1 summary with value 30 arrives last; the next thread reads 40 after checking authoritative revision/value. Revoked state returns explicit revoked status, not the older committed value. Unavailable source returns abstention, not a stale value.

This is an actual local persistence smoke test, distinct from the 48-call model diagnostic. The gate reads the full authoritative state from SQLite in a consistent read transaction, so no latency advantage over source-only is demonstrated or claimed. No real concurrent conflict, crash/restart of LangGraph's checkpointer, production authorization or downstream write tested. Atomic write preconditions/recheck are still required for later consequential actions. For same-key events the source's sequence is the synthetic authority. Treat metadata from the model as untrusted. Source-only is the correctness reference by design and matched the verifier.

Seven new regression tests passed. Run in the existing Conda environment:

```bash
conda run -n ai-research-labs --no-capture-output python -m unittest -v test_cross_session
conda run -n ai-research-labs --no-capture-output python cross_session.py
```

See cross-session-results.json for all fixtures, different writer/reader IDs and policy outputs. Background: [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [MemResidue v2](https://arxiv.org/abs/2612.47006v2); this is not a replication of that paper.
