"""Deterministic FIFO experiment: queue telemetry freshness, not GPU performance."""
from dataclasses import dataclass
from math import ceil
import json

@dataclass(frozen=True)
class Request:
    arrival: float
    prefix: str

# Fixed cache residency is intentional: isolate queue-estimation error.
WARM = (frozenset({"A"}), frozenset({"A"}), frozenset({"B"}), frozenset({"B"}))

def prefill(worker, prefix):
    return 0.25 if prefix in WARM[worker] else 8.25

def workload():
    # 20 bursts, 6 simultaneous arrivals each; 4 A, 2 B per burst.
    return [Request(b * 5.0, p) for b in range(20) for p in ("A","A","B","A","A","B")]

def simulate(requests, interval, predict_dispatch, stall=False):
    if interval <= 0:
        raise ValueError("positive poll interval required")
    actual = [0.0] * 4
    estimated = actual.copy()
    last_poll = -interval
    observed_stall = False
    rows = []
    for req in requests:
        t = req.arrival
        # Exogenous capacity loss not visible until the next authoritative poll.
        if stall and not observed_stall and t >= 35:
            actual[0] = max(actual[0], t) + 30.0
            observed_stall = True
        if t >= last_poll + interval:
            estimated = actual.copy()
            last_poll = t
        queue = [max(0, free - t) for free in estimated]
        j = min(range(4), key=lambda k: (queue[k] + prefill(k, req.prefix), queue[k], k))
        actual_start = max(actual[j], t)
        p = prefill(j, req.prefix)
        ttft = actual_start - t + p
        service = p + 2.0  # fixed decode duration, simulated units
        error = actual_start - t - queue[j]
        actual[j] = actual_start + service
        if predict_dispatch:
            estimated[j] = max(t, estimated[j]) + service
        rows.append((ttft, abs(error), j, p < 1))
    latency = sorted(row[0] for row in rows)
    return {
        "requests": len(rows),
        "p95_ttft_proxy_units": round(latency[ceil(.95*len(rows))-1], 3),
        "max_ttft_proxy_units": round(max(latency), 3),
        "mean_abs_selected_queue_error_units": round(sum(row[1] for row in rows)/len(rows),3),
        "cache_hit_rate": round(sum(row[3] for row in rows)/len(rows),4),
        "assignments_by_worker": [sum(row[2] == j for row in rows) for j in range(4)],
    }

def run():
    out = {"synthetic": True, "GPU_benchmark": False, "fixed_cache_residency": True, "scenarios": {}}
    for stall in (False, True):
        name = "hidden_worker_stall" if stall else "no_stall"
        out["scenarios"][name] = {}
        for cadence in (1, 5, 10, 20):
            out["scenarios"][name][str(cadence)] = {
                "poll_only": simulate(workload(), cadence, False, stall),
                "dispatch_reservation": simulate(workload(), cadence, True, stall),
            }
    return out

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
