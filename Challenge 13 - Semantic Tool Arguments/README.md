# Challenge 13 — Semantic tool-argument binding

**Question:** Why can a schema-valid tool call still be wrong, and can deterministic unit normalization help?

A synthetic local simulation of storage-quota argument generation with the current MiniCPM5-15B-A2.5B Q3_K_S community quant (pinned model and runtime from Challenge 11). No actual storage change, no client data, no native tool call or real application endpoint. Both policies get identical conversion factors and the same 16 hand-authored requests; temperature zero, reasoning disabled, constrained JSON, one call per policy per request (32 actual model calls). The direct policy asks for the canonical integer `quota_bytes`; the bound policy extracts one complete target literal, checks it occurs verbatim, and converts with Decimal arithmetic. Gold byte values frozen before execution.

| Metric | Direct integer | Literal binding + deterministic conversion |
|---|---:|---:|
| Accepted argument | 16/16 | 16/16 |
| Exact target bytes | 8/16 | 16/16 |
| Accepted wrong value | 8/16 | 0/16 |

Example: “Increase from 12 MiB to 12 MB.” Direct output 12,582,912, corresponding to the wrong unit. Bound extraction selected the target literal `12 MB`; adapter returned 12,000,000. Raw results.json preserves all outputs. Eight unit tests pass. Full run wall time 41.77 seconds including server startup and all calls, not a latency benchmark. No model weights or production service were changed.

**Value chain:** Input is natural language plus a schema and explicit unit rules; model binds the target evidence; deterministic adapter performs exact conversion; output is a validated integer or error. Customer is an enterprise developer who needs a safe argument before invoking a storage API. Value proposition: reduce avoidable semantic conversion errors, not a measured production savings or risk reduction.

**Limit:** This tiny hand-crafted set is not representative; conditions differ in both schema and prompt. Literal evidence does not prove its role is correct. The adapter will accept a wrong literal that really appears in the request (unit test documents that failure). Ambiguous units, locale forms, permissions, domain bounds, target identities and actual API outcomes require further validation. No evidence of general 100% accuracy or superiority of a model. A future stronger baseline is to test direct reasoning enabled, a parser-first strategy, or new unseen fixtures drawn independently.

## Current supporting sources (not our results)
- [Right Format, Wrong Value, 25 Dec 2026 preprint](https://arxiv.org/abs/2612.41743): separates structural failures from semantic value errors; authors report findings on their own benchmark, not ours.
- [Do Tool Schemas Fully Specify Argument Binding?](https://aclanthology.org/2026.realm-1.66/): schema structure alone need not encode evidence-to-value binding; the paper's tested field tags did not improve a fixed panel.
- [Silent Locale Corruption](https://aclanthology.org/2026.realm-1.3/): investigates unit/locale semantics and deterministic converters.
- [MiniCPM5 model](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B) and [used quant](https://huggingface.co/bartowski/MiniCPM5-15B-A2.5B-GGUF).

Run `python3 -m unittest -v` then `conda run -n ai-research-labs --no-capture-output python lab.py` with previously verified models in Model Runtime. Use a new output filename for a rerun to preserve results. No paid API.

## 13:00 follow-up — stronger direct baseline with native thinking enabled

Reused the exact same 16 fixtures, Q3_K_S checkpoint, temperature zero, CPU, direct conversion factors and JSON schema. Enabled native thinking, with a 384-token reasoning budget and a 512-token total output cap. These caps intentionally differ from the no-thinking direct configuration (80 total), so this compares practical modes, not independently isolates a latent reasoning effect. Verified that all 16 responses emitted reasoning and ended normally (stop), with valid integer output. No reasoning text retained in the report; only metadata and final integers. The run was separate, post-hoc after observing the original experiment, and should not be presented as pre-registered or a new holdout.

| Approach | Accepted | Exact | Accepted wrong |
|---|---:|---:|---:|
| Direct, thinking off | 16 | 8 | 8 |
| Direct, thinking on | 16 | 14 | 2 |
| Source literal + Decimal converter, thinking off | 16 | 16 | 0 |

Thinking mode used 4,127 completion tokens across its 16 requests, including emitted reasoning, and 247.82s complete script wall time (includes startup; no matched direct per-strategy token counts/timing, so do not claim a speedup). The whole original 32-call script took 41.77s; not an isolated timing baseline. In case 2, expected 7,471,104 bytes (7.125 MiB), direct non-thinking output 7,456,448; thinking produced 7,471,008, still wrong by 96 bytes; literal-converter returned 7,471,104. Case 14: expected 412,316,860,416, thinking returned 412,316,650,416. This reveals real improvement in our small sample but a residual error even with native reasoning. Source: the model card documents togglable thinking https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B. The adjudication rule only handles supported exact literals; other evidence and domain validation remains necessary. The result is not a general claim about thinking or tool-call accuracy.

`thinking_audit.py`, `thinking-results.json` are the run artifacts. Use a fresh output path if rerunning.
