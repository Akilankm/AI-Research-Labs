# AI Research Labs

A practical, reproducible collection of enterprise AI engineering experiments, maintained for Akilan K M. The focus is dependable agents, retrieval, model evaluation, workflow optimization and decision integrity.

**Evidence policy:** These are handcrafted synthetic learning fixtures and local experiments, not employer/client projects or production benchmarks. Labs 11, 13, 14 and 15 include real local model inference; other measurements are explicitly simulations. Results are not claims of general model superiority, production accuracy or business savings. All data is synthetic. No paid inference endpoint, credentials, private drafts, or model weights are distributed.

## Highlights

- **Judge validity:** 60 calls per model. On ten synthetic pairs: Qwen3-4B Q4_K_M 54/60 correct; MiniCPM5-15B-A2.5B Q3_K_S 57/60. Both were repeatable on identical prompts, yet both exhibited order sensitivity. Different quantizations, not a controlled model ranking.
- **Semantic tool arguments:** MiniCPM5, 16 requests per policy, 48 calls: direct conversion 8/16 correct, reasoning enabled 14/16, source-bound extraction plus deterministic conversion 16/16. No storage actions were executed.
- **Memory provenance:** 16 synthetic event sequences per policy: joint non-thinking memory 3/16 correct, joint thinking 12/16, separate memory 14/16. A correct answer does not guarantee a valid memory write.
- **Retrieval eligibility:** 72 distinct synthetic query/passage pairs. On held-out queries the reranker ranked relevant evidence first on 9/9 answerable queries but forced top-1 also selected invalid evidence on 7/7 unanswerable queries. A post-hoc independent verifier accepted 11/11 eligible documents and 0/37 distractors on those same fixtures. Small, constructed evaluation; not a production guarantee.

## Lab index

| Lab | Question | Evidence |
|---|---|---|
| [01 · Trace Reliability](Challenge%2001%20-%20Trace%20Reliability/README.md) | Trace-level failure attribution; repeated execution and outcome checks | Synthetic simulation |
| [02 · Evidence Paths](Challenge%2002%20-%20Evidence%20Paths/README.md) | Typed, identity-constrained GraphRAG evidence traversal | Synthetic graph |
| [03 · Prefix Cache Routing](Challenge%2003%20-%20Prefix%20Cache%20Routing/README.md) | Cache locality versus waiting time under burst load | Synthetic serving simulation |
| [04 · Routing State Freshness](Challenge%2004%20-%20Routing%20State%20Freshness/README.md) | Reservation-aware routing under stale telemetry | Synthetic simulation |
| [05 · Counterfactual Process Simulation](Challenge%2005%20-%20Counterfactual%20Process%20Simulation/README.md) | Throughput and bottleneck-aware AI workflow redesign | Synthetic process |
| [06 · Idempotent Agent Actions](Challenge%2006%20-%20Idempotent%20Agent%20Actions/README.md) | Ambiguous timeouts and exactly-once business effects | SQLite synthetic fault injection |
| [07 · Approval Binding](Challenge%2007%20-%20Approval%20Binding/README.md) | Effect-bound approval, expiry and revocation | SQLite synthetic fixtures |
| [08 · Object-Centric Event Logs](Challenge%2008%20-%20Object-Centric%20Event%20Logs/README.md) | Shared-event counting and misleading rework signals | Synthetic event logs |
| [09 · Evidence-Bounded Automation](Challenge%2009%20-%20Evidence-Bounded%20Automation/README.md) | Risk bounds for automated acceptance decisions | Synthetic labels |
| [10 · Constraint-Guided Workflow Search](Challenge%2010%20-%20Constraint-Guided%20Workflow%20Search/README.md) | Find valid workflows under prerequisites | Exhaustive toy search |
| [11 · Judge Validity](Challenge%2011%20-%20Judge%20Validity/README.md) | Position bias and repeatability with Qwen3 and MiniCPM5 | Real local model inference |
| [12 · Bitemporal Evidence](Challenge%2012%20-%20Bitemporal%20Evidence/README.md) | Decision-time versus effective-time evidence | SQLite synthetic fixtures |
| [13 · Semantic Tool Arguments](Challenge%2013%20-%20Semantic%20Tool%20Arguments/README.md) | Evidence extraction plus deterministic conversion | Real MiniCPM5 inference |
| [14 · Memory Write Provenance](Challenge%2014%20-%20Memory%20Write%20Provenance/README.md) | Separate answer validity from memory-state validity | Real MiniCPM5 + LangGraph |
| [15 · Retrieval Decision Quality](Challenge%2015%20-%20Retrieval%20Decision%20Quality/README.md) | Ranking versus eligible evidence and abstention | Real reranker + MiniCPM5 |

## Run the tests

```bash
conda env create -f environment.yml
conda activate ai-research-labs
python run_tests.py
```

Tests do not download or load model weights. For individual labs, set `PYTHONPATH` to the repository root before running their commands. Each folder has code, reference links, assumptions, outcomes and the saved JSON evidence. Use a new output filename for repeat runs. For Lab 11 MiniCPM5, set `AI_LABS_MINICPM_REPORT` to a new destination if rerunning.

## Reproduce actual inference runs

The original model audits ran locally on Linux CPU with llama.cpp build b13852 and the configurations documented in each lab. No real API keys or hosted inference are needed. Models are not included: download them from their official/pinned model cards and follow their licenses.

Set `AI_LABS_MODEL_ROOT` to an external model directory (default: `~/AI Project/Model Runtime`). Use the following layout:

```text
MODEL_ROOT/
  runtime/llama-b13852/llama-server
  models/Qwen3-4B-Q4_K_M.gguf
  models/MiniCPM5-15B-A2.5B-Q3_K_S.gguf
  models/Instinct-Reranker-0.8B-ca19763/
```

- [llama.cpp](https://github.com/ggml-org/llama.cpp): build/tag b13852, CPU-capable server.
- [Qwen3-4B GGUF](https://huggingface.co/Qwen/Qwen3-4B-GGUF): Q4_K_M.
- [MiniCPM5](https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B) / [GGUF revision](https://huggingface.co/bartowski/MiniCPM5-15B-A2.5B-GGUF/tree/8af4eab0f09d09d81cfcaaa5b6e6b85be3ee128a): Q3_K_S, SHA256 recorded in Lab 11.
- [Instinct reranker revision](https://huggingface.co/srpone/zoowork-instinct-reranker-0.8b/tree/ca19763f16090ee680b66c0964e18c1bbed3659a): safetensors, hashes recorded in Lab 15. Use `conda env create -f environment-models.yml` for scoring with PyTorch and Transformers; platform-dependent installation may require the official CPU wheels.

The portable repository uses the same local model experiment logic, with configurable model paths and the narrowly scoped local runtime helper. Saved results are from the original runs, not new inference runs after packaging. The test runner validates logic independently of model downloads. Model behavior may vary with quantization, runtime and hardware.

## Research integrity

No employer, patient, customer, proprietary or confidential data is used. Each lab distinguishes measured findings from hypotheses. Read the limitations before applying the design in an enterprise setting.

## License

Original lab code and documentation are released under the [MIT License](LICENSE). Third-party dependencies, models and checkpoints retain their respective licenses. Model weights are not distributed here.
