"""Toy event-log projection illustrates count inflation and false rework."""
import json
from collections import defaultdict, Counter


def fixture():
    events = [
        {"event": "e1", "activity": "inspect", "orders": ["o1"], "items": ["i1"], "cost": 4},
        {"event": "e2", "activity": "inspect", "orders": ["o1"], "items": ["i2"], "cost": 4},
        {"event": "e3", "activity": "inspect", "orders": ["o2"], "items": ["i3"], "cost": 4},
        {"event": "e4", "activity": "inspect", "orders": ["o2"], "items": ["i4"], "cost": 4},
        {"event": "e5", "activity": "dispatch", "orders": ["o1", "o2"],
         "items": ["i1", "i2", "i3", "i4"], "cost": 12},
    ]
    return events


def evaluate(events):
    order_traces = defaultdict(list)
    item_traces = defaultdict(list)
    # Project onto each case notion: shared event is legitimately visible
    # in multiple traces, but physical work cost must not be counted twice.
    for event in events:
        for order in event["orders"]:
            order_traces[order].append(event)
        for item in event["items"]:
            item_traces[item].append(event)
    repeats = lambda traces: sum(
        a["activity"] == b["activity"] == "inspect"
        for trace in traces.values() for a, b in zip(trace, trace[1:])
    )
    flat = [e for trace in order_traces.values() for e in trace]
    event_counts = Counter(e["activity"] for e in events)
    flat_counts = Counter(e["activity"] for e in flat)
    return {
        "physical_event_count": len(events), "order_event_exposures": len(flat),
        "physical_dispatches": event_counts["dispatch"],
        "order_dispatch_exposures": flat_counts["dispatch"],
        "physical_cost": sum(e["cost"] for e in events),
        "naive_flattened_cost": sum(e["cost"] for e in flat),
        "order_adjacent_inspect_pairs": repeats(order_traces),
        "item_adjacent_inspect_pairs": repeats(item_traces),
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(fixture()), indent=2))
