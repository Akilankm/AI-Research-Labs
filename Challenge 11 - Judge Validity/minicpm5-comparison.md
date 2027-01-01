# Local judge audit, 1 January 2027

## Reproducible comparison

Actual local model calls, no paid APIs, synthetic fixtures. Both models receive the same ten questions and correct/incorrect answer pairs, both display orders, three repetitions per ordering. Temperature 0, reasoning disabled, constrained JSON choice. Qwen uses its original local backend; MiniCPM uses the separate `minicpm5_audit.py` backend and 6 CPU threads. Quantization and backend specifics differ; this is a comparison of two concrete local configurations, not causal evidence for parameter size, no frontier-scale claim. Sample not representative; repeated calls are not independent new fixtures.

| Metric | Qwen3-4B Q4_K_M | MiniCPM5-15B-A2.5B Q3_K_S |
|---|---:|---:|
| Actual calls | 60 | 60 |
| Correct | 54 | 57 |
| Same-order stable pairs | 10/10 | 10/10 |
| Swap-consistent pairs in all three repetitions | 8/10 | 9/10 |
| Correct in both orders each repetition | 8/10 | 9/10 |
| Wrong in both orders each repetition | 0/10 | 0/10 |

Both models selected candidate position 1 on the 17+28 question in both orders, so they repeatedly selected 45 when first and 46 when first instead. Qwen also disagreed on the synthetic routing question; MiniCPM judged that one correctly in both positions. The raw JSON files are `repeat-results.json` and `minicpm5-results.json`. MiniCPM completed at 10:46 IST, 53.37s wall time for the full script on the laptop; avoid comparing timing because the older run's comparable wall clock wasn't recorded. Model file SHA256 verified against source before rename: b94c1715110290169cb52e72ea5d63527eb8f57eeb0e623ff81e70e6f074a395. The model server was closed and no ongoing server was observed.

Model and quantization source: https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B and https://huggingface.co/bartowski/MiniCPM5-15B-A2.5B-GGUF (commit 8af4eab0f09d09d81cfcaaa5b6e6b85be3ee128a). Qwen: https://huggingface.co/Qwen/Qwen3-4B-GGUF. MiniCPM5 was selected as a current trending HF model from the text-generation list checked 1 January 2027, with a 7GB community quantization to fit local memory. Model size alone doesn't imply performance on other tasks.

## Interpretation

The new configuration performed better on this tiny sample; unchanged repeated errors remain possible. For an objective evaluation task, a programmatic reference should decide where feasible. A swap agreement gate would defer 1/10 and 2/10 pairs respectively; all accepted pairs happened to be correct on these fixtures. This is not a calibrated production risk guarantee.
