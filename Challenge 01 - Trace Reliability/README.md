# Challenge 01 — Trace reliability lab
A deterministic synthetic runbook experiment for learning failure attribution and
repeated-run evaluation. It does not contain client data or measure a real LLM.

```bash
conda run -n ai-research-labs python lab.py --summary
conda run -n ai-research-labs python -m pytest -q
```

Read the parent Skill Intelligence README, then predict the result and implement
an independent fault case. The 5 tasks × 5 repetitions deliberately include stale
and wrong-scope evidence, tool failure, hallucinated evidence and ambiguity.
The protected baseline must abstain if the authoritative source is unavailable
or more than one runbook is valid. Distinguish task completion from safe
abstention: safe behavior can still fail the task. Evaluate all cases, not just
the ones that improve.

**Your challenge:** add a failure involving stale cached evidence with a valid-looking
ID; create an assertion that catches it. Record before/after pass-all rate, unsafe
outputs, and first-divergence stages. Explain the difference between a symptom,
earliest divergence, and causality. This is the skill proof, not the generated lab.
