# GraphRAG: proximity is not proof

## Decision
Invest in typed, directed, identity-constrained evidence retrieval. This is a
bounded example for a known schema, not a universal GraphRAG algorithm.

## Reproduce (no install, no paid service)
```bash
python3 lab.py
python3 -m unittest -v
```

The eight hand-designed synthetic ticket scenarios share a known seed. Ground
truth is explicit in each fixture. The baseline is all reachable runbooks in
three undirected hops; the second method requires the correct directed path;
the third additionally verifies the runbook describes the very same service.

| Method | Relevant | Irrelevant | Precision | Recall | Exact case sets |
|---|---:|---:|---:|---:|---:|
| Broad 3-hop | 7 | 106 | 6.19% | 100% | 1/8 |
| Typed path | 7 | 104 | 6.31% | 100% | 3/8 |
| Typed + service join | 7 | 0 | 100% | 100% | 8/8 |

One owner hub has 101 books, only one about the affected service. A typed
ownership path alone still returns all 101. Adding the ABOUT identity join
returns one. Missing evidence results in no selection. The two-service ticket
returns both appropriate books. Five unit tests passed.

## Architecture
Ticket ID (or verified seed from hybrid retrieval) → typed graph traversal →
identity join → evidence path and source IDs → answer model or abstention.
The customer is a support engineer who needs the applicable procedure, not a
plausibly related document. In production, attach provenance IDs and effective
dates to the graph edges, enforce deduplicated identities and access control
before retrieval, and profile query latency, memory, evidence completeness
and failure under high-degree hubs. LIMIT bounds returned rows, not necessarily
work performed; use a query timeout and EXPLAIN/PROFILE on representative data.

`retrieval.cypher` is a parameterized reference query; no Neo4j server was
installed or exercised. Python simulates structure with adjacency indexes.
No embeddings, LLM or real client data are involved. The 100% fixture result
follows the designed ground-truth contract, not a claim of real-world accuracy.
The 100-decoy stress case dominates micro precision; exact set match gives
every case equal weight. If ABOUT relationships are incomplete or wrong, the
strict query can lose recall or surface incorrect evidence; don't interpret
an absent match as proof that no runbook exists. A validated fallback or human
review may be necessary. Compare this against structured SQL joins where the
schema is simple; a graph database is not inherently better.

## Primary sources
- Neo4j GraphRAG Python user guide (retrieved 2026-12-31):
  https://neo4j.com/docs/neo4j-graphrag-python/current/user_guide_rag.html
  Documents hybrid seed retrieval followed by a specified Cypher traversal.
- G-Retriever, 2024: https://arxiv.org/abs/2402.07630
  Explores selecting compact useful subgraphs via a different, optimization-based
  approach. This lab is not a reproduction of their benchmark or algorithm.

## Career value
Explain why the retrieval contract must encode the business relationship, how
the path is auditable, which failure metrics are checked, and when a different
retrieval architecture is appropriate. Demonstrates retrieval architecture and
evaluation rather than just using a graph database.
