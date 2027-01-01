# Object-centric event logs: measure the correct grain before optimizing

An AI agent asked to improve a workflow needs an accurate event data model. A single case ID per event can be limiting in processes containing related orders, line items, shipments, documents or reviews. OCEL represents events linked to multiple objects, optionally qualifying their roles.

Toy fixture: 2 orders, 4 distinct items, 4 inspections (4 arbitrary cost units each), 1 shared dispatch (12 units). Project onto order cases. One physical dispatch becomes 2 order dispatch exposures. Charging each exposure the full cost overstates physical workload cost (40 instead of 28 units). Two adjacent inspection pairs in order traces are actually inspections of distinct items; projecting to item traces yields zero pairs. Adding a consecutive second inspection for one item yields one item-level adjacent pair. Neither adjacency nor a repeated activity alone proves rework.

```bash
python3 -m unittest -v
python3 lab.py
```

Source: original OC-PM paper https://link.springer.com/article/10.1007/S10009-022-00668-W and https://ocel-standard.org/ (OCEL specification). Input: reliable source event IDs, timestamps, event attributes, object IDs/types and qualified links. Process: preserve each event, project according to the metric's object type, count effects at event grain; attribute shared costs using a justified allocation method. Output: workload versus exposure counts and candidate process patterns. Customer: business operations and AI system designers who seek throughput and reliable cost estimates. Value: avoid prioritizing automation of fictitious repeat work or inflated expenses. Career leverage: combine data modeling, process mining, and business process redesign.

Limitations: small synthetic fixture; no full OCEL serialization, process discovery, causal inference, cost attribution engine, LLM or real customer data. The list order stands in for timestamps. Item-level repeated inspections need domain interpretation (required recheck vs rework); event IDs must be deduplicated and cross-system object relationships trustworthy in real data. Order-level event exposure is legitimate when measuring order coverage and waiting time. The issue is applying event-cost metrics at the wrong grain, not projecting traces per se.
