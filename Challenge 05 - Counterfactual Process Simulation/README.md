# Counterfactual process simulation — enterprise workflow discovery

## Why this is worth learning
Research thesis: distinguish using AI to execute established processes from using AI and human expertise to identify better ways to achieve valid business outcomes. The established technical bridge is business process simulation and prescriptive process analytics. This is a durable capability adjacent to agent architecture, not a new framework or an invention of a research field.

Scope: a bounded experiment in process-level optimization, not a claim about labor-market demand.

## Primary evidence
- [Automated generation of process simulation scenarios from declarative control-flow changes](https://pmc.ncbi.nlm.nih.gov/articles/PMC11636972/): process discovery from event logs and what-if control-flow adaptation with safeguards.
- [Discovering and optimizing business processes with differentiated resources](https://doi.org/10.1016/j.is.2023.102289): individual resource efficiency/availability and calendar optimization affect the accuracy of simulation and cost/time trade-offs.
- [Short-term business process simulation: current-state initialization and uncertainty quantification](https://link.springer.com/article/10.1007/s44311-026-00045-9): ongoing process state and uncertainty matter.
- [Measuring the quality of business process simulation models](https://doi.org/10.1016/j.is.2024.102447): evaluate whether the simulated performance reflects the baseline accurately.

## What was actually built
A deterministic two-stage queue model (preparation and independent mandatory review), no domain-specific eligibility decision, no actual claims, no real customer data, no LLM. AI assistance is modeled as an assumed acceleration of preparation from 6 to 2 units; it was not achieved in a measured deployment. One cross-trained, qualified preparation employee is hypothetically moved to review. All scenarios keep three staff and every case goes through mandatory review after preparation. No shortcuts.

Input: synthetic deterministic arrivals, service durations, worker counts. Process: FCFS allocation by stage; simulate baseline, task acceleration, and redeployment with a fixed horizon of 300 units. Output: completions, backlog, cycle-time p95 across **all** arrivals including those finishing after the horizon, staffing, nominal throughput. Customer: process owner and enterprise AI delivery lead. Value: identify which intervention can actually improve end-to-end throughput and expose demand-limited cases before committing to a rollout.

## Results
| Demand | Strategy | Completed by horizon | Remaining | p95 cycle, all arrivals |
|---|---|---:|---:|---:|
| High (100 arrivals) | Baseline | 58 | 42 | 199 |
| High | Accelerate prep only | 59 | 41 | 195 |
| High | Accelerate + redeploy qualified worker | 98 | 2 | 7 |
| Low (38 arrivals) | Baseline | 37 | 1 | 11 |
| Low | Accelerate prep only | 37 | 1 | 7 |
| Low | Accelerate + redeploy qualified worker | 37 | 1 | 7 |

All numbers are synthetic. A 3x faster step did not improve the bottleneck's nominal capacity (0.2 cases per unit); redeployment doubled nominal review capacity, increased completed cases from 59 to 98 under high demand (66% relative to acceleration only), and did not increase horizon throughput under low demand. The low-demand case illustrates the queue's effects and finite-horizon boundary; there is no claim that every business has this opportunity.

Run: `python3 -m unittest -v && python3 lab.py`; five tests passed. Exact output in results.json.

## Path to a real deployment
1. Ingest event logs (case ID, activity, timestamps, resource, policy/evidence versions; remove sensitive content).
2. Discover actual pathways and calibrate service, arrivals, queues, dependencies and capacity; validate baseline against held-out observed events and review with domain experts.
3. Let AI propose bounded alternatives. Use a simulator to evaluate the counterfactual, not an LLM's confidence or invented predictions.
4. Constrain candidate pathways with required reviews, permissions and policy conformance. Validate cost, quality, p95 completion time, backlog and customer value.
5. Run a controlled pilot with matched cases and monitor for changed outcomes; keep human decision rights; measure actual realized benefit.

Limitations: fixed homogeneous service times, no randomness, no training cost, no evidence quality/accuracy modeling, no wages or AI operating cost, no real process-mining implementation, no multi-resource scheduling or rare exceptions. The model assumes cross-training permits reassignment; validate capacity, qualifications, controls, service quality and economics before changing a real process. Process mining describes observed paths; simulation evaluates counterfactuals only as accurately as its assumptions.

Career conversion: say "Designed a deterministic counterfactual capacity simulation comparing task acceleration and bottleneck redeployment under two demand regimes" (not production impact). In interviews, discuss bottleneck constraints, model calibration, outcome equivalence, intervention validation and operational cost.
