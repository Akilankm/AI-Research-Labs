# Judge validity: a paired-order audit

LLM-based judges can give a stable-looking aggregate while changing which candidate wins when the order changes. Test correctness and position consistency together. This local run uses real Qwen3-4B-Q4_K_M GGUF inference via installed llama.cpp b13852, temperature zero, no reasoning, JSON-constrained selection and a short-lived loopback-only authenticated server. It uses 10 deliberately small, objectively labeled synthetic pairs; no external API or real user/client data.

```bash
python3 -m unittest -v
conda run -n ai-research-labs --no-capture-output python lab.py
```

3 audit-logic tests passed. The actual local run made 20 calls: first ordering 9/10 correct, reversed 9/10 correct, only 8/10 physical winners consistent. In 2 cases the selected answer changed (arithmetic and queue+prefill comparison). Both-orders agreement retains 8/10 and all 8 match supplied labels in this run, at double judge calls; two disagreements remain unresolved. Stable winner is not automatically correct: a deterministic wrong mock judge has perfect order consistency and zero validity.

Input: fixed labeled pairs, frozen rubric/prompt, local judge, two presentation orders. Process: swap candidate order, map output to underlying candidate, measure correctness, position consistency, accepted coverage and accuracy after abstention. Output: auditable pair-level result, escalation subset. Customer: ML/AI platform teams comparing model/workflow changes. Value: false conclusions about model improvement can drive flawed release decisions; verify evaluator reliability and validity separately. Career leverage: judge design, evaluation methodology and robust release gates.

Limitations: 10 handcrafted easy pairs, one judge/quantization/prompt and one judgment per order. Not a benchmark or general estimate of Qwen performance, no repeated identical-order trials so observed swap disagreement is not proof of position as sole causal factor. Forced choice, no ties; realistic policy ambiguity and domain expert reference judgments need separate evaluation. An individual judge call can generate an invalid output; this harness fails rather than silently treating invalid as a choice. No assertion of confidence bounds from these small results. Use human/domain adjudication and independently labeled representative samples; more calls have latency and compute cost.

Primary sources:
- https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html
- https://arxiv.org/abs/2406.07791
- https://huggingface.co/Qwen/Qwen3-4B-GGUF

## Follow-up: repeated identical-order prompts (1 Jan 2027, 07:00 IST)

The initial 20-call run was repeated twice using the same model, rubric and order, in a new local runtime session. All 20 ordered prompts had identical selections across the three runs (60 calls total), while the same two pairs consistently changed physical winner when order was swapped. This strengthens the diagnosis of order sensitivity for these particular fixtures; not evidence of frequency beyond this hand-built sample. Repetition at temperature zero is not independent replication across models, prompts or real tasks. Full per-order selections are in `repeat-results.json`.

Reproduce: `conda run -n ai-research-labs --no-capture-output python repeat_audit.py > repeat-results.json` after running lab.py.
