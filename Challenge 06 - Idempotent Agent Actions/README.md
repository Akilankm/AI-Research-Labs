# Durable agent actions: idempotency at the effect boundary

The interesting distinction is between **retrying execution** and **repeating a business effect**. A timeout is not proof that a transaction failed. Checkpointing alone cannot atomically commit an external effect and its receipt.

## Experiment
A Python standard-library SQLite receiver models 60 approved synthetic operations: 20 normal completions, 20 failures before commit, and 20 committed effects with missing responses. Compare blind retries, halting for reconciliation whenever an outcome is unknown, and retrying against an idempotent receiver. The same business-intent ID is reused across attempts. Receiver-side receipt and effect commit atomically; conflicting parameters with an already-used ID are rejected. Different legitimate intents with identical parameters must not be collapsed.

```bash
python3 -m unittest -v
python3 lab.py
```

Input: an approved intent ID, amount and failure condition. Process: transactional receiver, consistent replay, conflict rejection. Output: counts of actual effects, duplicates, missing effects and unresolved outcomes. Customer: teams deploying agents that create tickets, reservations or financial records. Value: safer recovery, less manual reconciliation, predictable effect cardinality rather than more successful-looking calls.

Results: blind retries make 80 effects (20 duplicates); stopping generates 40 effects, with 40 outcomes unresolved by caller and 20 missing effects; idempotent retries make exactly 60 effects, all confirmed, under these controlled conditions. See results.json.

Limits: synthetic workload, no network/GPU/LLM or actual payments, deliberately injected faults, one retry sufficient by design, persistent receiver simulated with SQLite transactions. No end-to-end exactly-once guarantee against arbitrary remote APIs, receipt expiry, concurrent system failures, fresh business-intent IDs, or multi-service side effects. A production caller must persist a stable intent key before dispatch, scope it to the authorized principal and operation, and distinguish legitimate new intentions from retransmissions. If the receiver does not offer a trustworthy key or lookup/reconciliation contract, retain unknown status and escalate/reconcile instead of blind retrying. Consider transactional outbox and compensation where appropriate. Reconciliation is not permission to create another effect.

Career leverage: demonstrate failure semantics, transaction boundaries and reproducible fault injection in an agent architecture review.

Sources:
- https://docs.temporal.io/activity-definition
- https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/
- https://docs.langchain.com/oss/python/langgraph/functional-api
