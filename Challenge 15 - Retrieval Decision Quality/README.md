# Retrieval rank is not permission to answer

**1 January 2027.** A free local experiment on a recent retrieval decision model; 24 constructed queries, 72 distinct query/document pairs. No employer/client material, external inference, or production claims.

## Why now
[Instinct-Reranker (Dec 1, revised Dec 22)](https://arxiv.org/abs/2612.00868v3) explicitly addresses the difference between ranking and deciding which documents to retain. [Official checkpoint card](https://huggingface.co/srpone/zoowork-instinct-reranker-0.8b) documents a pointwise yes/no score, a default 0.5 threshold, and warns it is calibrated to the training mixture. [DecisionRank](https://arxiv.org/abs/2610.42128) studies score-model training with on-policy distillation. These papers motivate the test; their reported benchmarks are not ours.

## Protocol
24 frozen, manually labeled synthetic questions, three candidate passages per question. Each asks for a fact with an explicit entity, time, approval status or scope. Relevance means a passage directly answers the question, not merely semantic relatedness. Development: eight queries (five with evidence, three with none). Test: 16 queries (nine with evidence, seven with none); 11 positive and 37 negative test pairs. All entities are different across splits. Questions and labels fixed before scoring. One exact instruction and identical scores for every selection policy.

Checkpoint: srpone/zoowork-instinct-reranker-0.8b, Apache 2.0, revision ca19763f16090ee680b66c0964e18c1bbed3659a; weights SHA256 3ea8b474c562e9786835eb63e442401f5d5ebe28ad173c656c07703a88438bf2 (1,746,942,632 bytes), tokenizer SHA256 5f9e4d4901a92b997e463c1f46055088b6cca5ca61a6522d1b9f64c4bb81cb42 verified. CPU float32 inference, 4 threads, PyTorch 2.13.0, Transformers 5.14.1, no remote code, local files only, safetensors. Model loaded Qwen3_5ForCausalLM with no missing, mismatched or unexpected keys. Used documented last-position yes/no token scoring, no generative answer. One forward batch per query (three pairs). Used the source's conditional token score P(yes | yes or no), not a guaranteed probability of evidence validity.

Threshold fitting: maximize micro document F1 over development score breakpoints, choosing higher threshold for ties. Dev threshold 0.9985384941101074, dev F1 1.0. This is a tiny calibration split, no confidence guarantee. No use of test labels for threshold selection.

## Actual test outcomes (16 held-out queries)

| Selection | True evidence selected | Invalid evidence selected | Missed true evidence | Correctly abstained (7 empty queries) | Answerable queries with support (9) | Document F1 |
|---|---:|---:|---:|---:|---:|---:|
| Forced top-1 | 9 | 7 | 2 | 0 | 9 | 0.667 |
| Fixed 0.5 | 11 | 35 | 0 | 0 | 9 | 0.386 |
| Dev-fitted cutoff | 7 | 2 | 4 | 5 | 6 | 0.700 |

All three selection rules use the same rankings. On the nine answerable test queries, the highest-scoring document was relevant 9/9; MRR 1.0. That metric excludes the seven queries without evidence, so it cannot diagnose answer eligibility. The dev-fitted cutoff still accepted two no-answer queries and lost support on three answerable queries. It is NOT a production threshold recommendation.

Case 3: asked for an approved 2027 Brazil shipping fee. A proposal explicitly marked unapproved received score 0.9995423555, whereas the other passages were a different country or old policy. All three are negative. Even the high dev cutoff admits the proposal. Likewise case 7 (east-region review period), a draft awaiting approval scored 0.9987688661 and passed the fitted cutoff. A different correct record was missed in case 1 (score 0.9955679774). This illustrates the gap between strong ordering and thresholding for authoritative evidence.

The first full scoring pass logged all 72 pairs but failed during result serialization of loader sets. After fixing only serialization, a second full pass saved results.json. All 72 scores matched the first pass exactly; 144 total pair evaluations across two repeated passes, only 72 distinct pairs, 24 batches per pass. The successful pass took 42.9 seconds including load; no latency comparison claimed. Four metric tests passed.

## Deployment lesson
If the product requires *applicable, approved evidence*, ranking should precede a separate eligibility policy. Prefer verified structured scope/version/approval checks or an independent evidence entailment step, plus an abstention/retrieval escalation branch. Check data availability and conflicts; don't assume a probability threshold repairs missing metadata. For ML evaluation, report actual relevant-document coverage, false evidence and abstention over all-negative sets as well as rank metrics. Calibrate on a held-out deployment-like distribution and monitor drift. The 16 toy test questions are not representative of actual enterprise RAG and cannot establish model quality or universally optimal cutoff. No end-to-end LLM answers or customer outcomes measured.

## Run
```bash
python3 -m unittest -v
conda run -n ai-research-labs-models --no-capture-output python score.py > new-results.json
```
Use the pinned checkpoint in the directory provided by AI_LABS_MODEL_ROOT (see the root README). No paid inference or dependency changes. Inspect fixtures.py, lab.py, score.py, results.json.

## 17:00 follow-up: stronger prompt and independent eligibility baselines

1. Same pinned reranker, same 72 distinct pairs, same scoring settings but source-card's generic instruction ("Given a web search query, retrieve relevant passages that answer the query"), independently fit threshold on the same dev split. On held-out test: top-1 still 9/9 among answerable; default 0.5 selected 11 true +37 false and abstained on 0/7. Dev cutoff 0.9985582 selected 7 true +4 false, abstained on 4/7, retained evidence on 6/9 answerable. The tailored instruction improved this constructed sample slightly but failed the approved-record distinction even at a high threshold. The generic/tailored retrospective comparison is not evidence of general prompt effectiveness.

2. Independent MiniCPM5-15B-A2.5B Q3_K_S verifier, temperature zero, thinking disabled, CPU, 16 calls (one per test group with three docs). It saw the question and raw candidate texts, not labels or reranker scores. Schema-constrained three boolean eligibility verdicts, one per document, all 16 valid. Prompt explicitly requests scope/approval and can reject all three. These are separate test calls with a substantially larger model and different task framing, NOT a controlled model-ranking comparison. This is a post-hoc architectural diagnostic on the same previously viewed test fixtures, not a new independently held-out evaluation. No client records or real answers produced.

| Held-out selection policy | True docs | False docs | Missed true docs | Correct abstentions (7) | Answerable with support (9) |
|---|---:|---:|---:|---:|---:|
| Generic reranker + fixed 0.5 | 11 | 37 | 0 | 0 | 9 |
| Tailored reranker + fixed 0.5 | 11 | 35 | 0 | 0 | 9 |
| Tailored reranker + dev-fitted cutoff | 7 | 2 | 4 | 5 | 6 |
| MiniCPM verifier all three | 11 | 0 | 0 | 7 | 9 |
| Tailored fixed 0.5 + verifier | 11 | 0 | 0 | 7 | 9 |
| Top-1 + verifier | 9 | 0 | 2 | 7 | 9 |
| Dev-fitted cutoff + verifier | 7 | 0 | 4 | 7 | 6 |

An independent verifier recovered the distinction in this small experiment, but it received all three candidates, not just the retained one. Intersection with stricter retrieval cutoffs lost some relevant evidence and cannot recover that evidence. The all-document verifier and fixed 0.5+verifier had identical results because the filter had retained all positives; no added benefit of the reranker established. No production guarantees, cost/latency superiority or real-world absence of errors. Use source metadata when available and verify held-out samples at real decision workload; compare against direct verification and measure recall before applying a cutoff. Counts: 72 distinct reranker pairs, three passes (216 pair evaluations; first two identical, third different instruction); 16 independent MiniCPM model calls. Four rank/decision tests and five verifier tests passed.

Reproduce:
```bash
RERANK_INSTRUCTION='Given a web search query, retrieve relevant passages that answer the query' conda run -n ai-research-labs-models --no-capture-output python score.py > new-default-results.json
conda run -n ai-research-labs --no-capture-output python eligibility_audit.py > new-eligibility-results.json
conda run -n ai-research-labs python -m unittest -v test_eligibility
```
See default-instruction-results.json and eligibility-results.json.
