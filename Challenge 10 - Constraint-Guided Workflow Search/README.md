# Constraint-guided workflow search

An agent can explore valid alternatives if the workflow contract specifies what must be preserved, rather than prescribing every incidental sequence.

Toy service request: three independent checks (8,5,3 synthetic work units), independent review (2), decision record (1). Every activity is required exactly once, review must follow all checks, and recording must follow independent review. Of 120 permutations, 6 satisfy these constraints. The reference serial route completes in 19 units. With two available qualified check workers, exhaustive permutation search plus earliest-free-worker assignment finds an 11-unit makespan; the worst parallel ordering takes 14. The sum of check workload remains 16 units. Lower bound for the checks is max(longest check, total work/2)=8, and the best achieves it. These are single-request timings, not throughput/ROI benchmarks.

Input: domain-validated activities, preconditions, business outcomes, resource capabilities, durations. Process: compile immutable constraints, generate candidate orders, validate all constraints, assign resources, choose a feasible schedule according to makespan. Output: valid alternatives with predicted latency. Customer: enterprise workflow owners, architects and business analysts. Value: recover opportunities hidden by a fixed SOP without relaxing declared checks. Career leverage: explain how agentic ideation can be bounded by a separate, testable policy and optimization layer.

```bash
python3 -m unittest -v
python3 lab.py
```

Limits: deliberately tiny synthetic problem, one request, no actual LLM, no clinical claims or data, identical assumed check outcomes; all validations mandatory; no side effects or real resource availability. Two qualified workers must actually be available; parallelism changes capacity for other requests, so queueing/simulation and actual cost are needed before changing a business process. Real workflows require outcome semantics, evidence integrity, domain signoff, policy constraints, feasibility, resource contention and exceptions, not just task names. This is a small precedence-constraint illustration, not the DECLARE runtime or generic constraint solver.

Sources:
- https://link.springer.com/article/10.1007/s00450-009-0057-9 (original declarative workflow approach)
- https://link.springer.com/chapter/10.1007/978-3-031-08848-3_4 (declarative specification, reasoning and monitoring)
