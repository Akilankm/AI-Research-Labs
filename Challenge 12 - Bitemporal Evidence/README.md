# Bitemporal policy evidence for agent replay

An agent's answer may be grounded in a genuine document yet be historically wrong. Valid time is when the fact/policy applies; system (recorded) time is when that version was in the system. Both dimensions matter when replaying decisions, investigating discrepancies, or preventing hindsight leakage in training/evaluation.

Synthetic internal service policy: initial threshold 100 effective Jan 1; on Jan 20, a correction sets the Jan 1 threshold to 80; on Jan 25, a future threshold of 120 is recorded effective Feb 1. A service on Jan 10 has amount 90 and was examined on Jan 15. Latest-only retrieval returns 120 (not yet effective). Filtering only effective time returns 80 (not yet known on Jan 15). Bitemporal retrieval selects 100 as known on Jan 15; retrospective view as known Jan 30 returns 80. The two views answer different questions; neither establishes what a real adjudicator should legally do. Future policy 120 applies Feb 1 onward.

```bash
python3 -m unittest -v
python3 lab.py
```

Input: authoritative entity/scope keys, immutable policy revisions, separate valid and recorded intervals, event time and relevant knowledge cutoff. Process: filter both half-open periods, abstain when missing or ambiguous, pass exact revision ID and both time coordinates to reasoning/evidence layer; retain actual decision-time retrieval/trace as separate evidence. Output: historical and retrospective views with version-specific citations. Customer: operations, auditors, model evaluation teams. Value: reconstruct the evidence universe, avoid training leakage and unjustified comparisons, distinguish historical from hindsight error. Career leverage: time-aware RAG/GraphRAG, data lineage and governed replay.

Limitations: SQLite toy with handcrafted version rectangles, no RAG/LLM/real policy, no actual timezone or multi-source backfill handling. Recorded time is the system's observation timestamp, not proof that a user or agent saw the fact. A production history must maintain immutable provenance, enforce non-overlap where required, handle late arrivals and corrections, preserve policy hierarchy/jurisdiction and distinguish exposure from availability. Fresh authorization and legal/domain guidance are necessary for any real decision. Not an implementation of full SQL temporal standards.

Sources:
- https://docs.xtdb.com/about/time-in-xtdb
- https://docs.xtdb.com/intro/what-is-xtdb.html
- https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/advanced-feature-engineering
