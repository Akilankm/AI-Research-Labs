"""Generic process capacity simulation; no real customers, no LLM decisions."""
from dataclasses import dataclass
from math import ceil
import json

@dataclass(frozen=True)
class Workflow:
    prep_workers: int
    prep_time: float
    review_workers: int
    review_time: float = 5.0

BASELINE = Workflow(2, 6, 1)
AUTOMATE = Workflow(2, 2, 1)
REDEPLOY = Workflow(1, 2, 2)

def allocate(ready, servers, service):
    available = [0.0] * servers
    result = {}
    for case, at in sorted(ready.items(), key=lambda x: (x[1], x[0])):
        j = min(range(servers), key=lambda i: (available[i], i))
        start = max(at, available[j])
        end = start + service
        available[j] = end
        result[case] = (start, end)
    return result

def simulate(config, arrival_interval, horizon=300):
    if min(config.prep_workers, config.review_workers, config.prep_time,
           config.review_time, arrival_interval, horizon) <= 0:
        raise ValueError("positive service/capacity/horizon required")
    arrival = {i: i * arrival_interval for i in range(ceil(horizon/arrival_interval))}
    prep = allocate(arrival, config.prep_workers, config.prep_time)
    review = allocate({i: t[1] for i,t in prep.items()}, config.review_workers, config.review_time)
    completed = [i for i,t in review.items() if t[1] <= horizon]
    cycle = sorted(review[i][1]-arrival[i] for i in arrival)
    return {
        "arrivals": len(arrival),
        "completed_by_horizon": len(completed),
        "remaining_at_horizon": len(arrival)-len(completed),
        "p95_cycle_all_arrivals_units": cycle[ceil(.95*len(cycle))-1],
        "last_completion_units": max(t[1] for t in review.values()),
        "reviewed_all_after_drain": set(review) == set(arrival),
        "review_never_before_prep": all(review[i][0] >= prep[i][1] for i in arrival),
        "staff_count": config.prep_workers+config.review_workers,
        "nominal_capacity_per_unit": min(config.prep_workers/config.prep_time, config.review_workers/config.review_time),
    }

def run():
    return {"synthetic": True,"real_customer_data":False,"LLM_used":False,
            "scenarios": {demand:{k:simulate(c, inter) for k,c in
                         (("baseline",BASELINE),("task_automation",AUTOMATE),("redeploy_capacity",REDEPLOY))}
                         for demand,inter in (("high_demand",3),("low_demand",8))}}

if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
