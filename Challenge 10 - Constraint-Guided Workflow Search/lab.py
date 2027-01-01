"""Finite toy workflow: optimize makespan subject to required evidence and review."""
from itertools import permutations
import json

CHECKS = {"identity_check": 8, "evidence_check": 5, "policy_check": 3}
TASKS = (*CHECKS, "independent_review", "record_decision")


def valid_order(order):
    if len(order) != len(TASKS) or set(order) != set(TASKS):
        return False
    return all(order.index(c) < order.index("independent_review") for c in CHECKS) and (
        order.index("independent_review") < order.index("record_decision"))


def schedule(order, workers=2):
    if not valid_order(order) or workers not in (1, 2):
        raise ValueError("invalid plan or resources")
    free = [0] * workers
    intervals = {}
    for task in order[:3]:
        w = min(range(workers), key=lambda i: free[i])
        intervals[task] = [free[w], free[w] + CHECKS[task], w]
        free[w] += CHECKS[task]
    # Reviewer is independent from the check workers, and waits for every check.
    t = max(free)
    intervals["independent_review"] = [t, t + 2, "reviewer"]
    intervals["record_decision"] = [t + 2, t + 3, "recorder"]
    return {"plan": order, "finish": t + 3, "intervals": intervals}


def solve():
    orders = list(permutations(TASKS))
    valid = [o for o in orders if valid_order(o)]
    results = [schedule(o) for o in valid]
    fixed = schedule(TASKS, workers=1)
    return {"all_permutations": len(orders), "valid_permutations": len(valid),
            "fixed_serial": fixed, "best_parallel": min(results, key=lambda r: r["finish"]),
            "worst_parallel_finish": max(r["finish"] for r in results),
            "check_work_units": sum(CHECKS.values())}


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2))
