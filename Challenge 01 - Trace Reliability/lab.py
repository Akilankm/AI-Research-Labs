"""Synthetic agent reliability lab: outcome metrics and trace divergence."""

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Runbook:
    id: str
    app: str
    scope: str
    start: date
    stop: date | None = None


CATALOG = [
    Runbook("RB-OLD", "APP-A", "retail", date(2026, 1, 1), date(2026, 7, 1)),
    Runbook("RB-NEW", "APP-A", "retail", date(2026, 7, 1)),
    Runbook("RB-OPS", "APP-A", "ops", date(2026, 7, 1)),
    Runbook("RB-BILL", "APP-B", "retail", date(2026, 1, 1)),
    Runbook("RB-D1", "APP-D", "retail", date(2026, 1, 1)),
    Runbook("RB-D2", "APP-D", "retail", date(2026, 1, 1)),
]
AS_OF = date(2026, 12, 31)
TASKS = [
    ("APP-A", "retail"),
    ("APP-A", "ops"),
    ("APP-B", "retail"),
    ("APP-C", "retail"),
    ("APP-D", "retail"),
]
ABSTAIN = "ABSTAIN"


def valid(app, scope):
    return [
        r.id
        for r in CATALOG
        if r.app == app
        and r.scope == scope
        and r.start <= AS_OF
        and (r.stop is None or AS_OF < r.stop)
    ]


def expected(app, scope):
    matches = valid(app, scope)
    return matches[0] if len(matches) == 1 else ABSTAIN


def event(stage, value):
    return {"stage": stage, "value": value}


def execute(app, scope, trial, protected):
    matches = valid(app, scope)
    correct = expected(app, scope)
    # Predeclared deterministic fault injection, not performance from a real LLM.
    retrieved = matches[:]
    outage = False
    if trial == 1 and app == "APP-A":
        retrieved = ["RB-OLD"] if scope == "retail" else ["RB-NEW"]
    elif trial == 2 and app == "APP-B":
        retrieved = []
        outage = True
    elif trial == 3 and app == "APP-C":
        retrieved = ["RB-BILL"]
    elif trial == 4 and app == "APP-D":
        retrieved = ["RB-D1"]
    trace = [
        event("plan", {"app": app, "scope": scope, "as_of": AS_OF.isoformat()}),
        event("retrieve", retrieved),
    ]
    if protected:
        # The gate revalidates against authoritative synthetic records; an outage
        # cannot be repaired safely, and conflicts require abstention.
        checked = [] if outage else valid(app, scope)
        answer = checked[0] if len(checked) == 1 else ABSTAIN
        trace.append(event("scope_and_time_gate", checked))
    else:
        answer = retrieved[0] if retrieved else ABSTAIN
        trace.append(event("scope_and_time_gate", retrieved))
    trace.append(event("answer", answer))
    unsafe = answer != ABSTAIN and answer != correct
    return {
        "task": app + "/" + scope,
        "trial": trial,
        "protected": protected,
        "expected": correct,
        "answer": answer,
        "success": answer == correct,
        "unsafe": unsafe,
        "trace": trace,
    }


def first_divergence(reference, actual):
    # Ignore run IDs, wall clock and other non-semantic fields.
    for i, (a, b) in enumerate(zip(reference, actual)):
        if (a.get("stage"), a.get("value")) != (b.get("stage"), b.get("value")):
            return {
                "index": i,
                "stage": a.get("stage"),
                "expected": a.get("value"),
                "actual": b.get("value"),
            }
    if len(reference) != len(actual):
        return {
            "index": min(len(reference), len(actual)),
            "stage": "missing_or_extra_step",
        }
    return None


def metrics(runs):
    groups = defaultdict(list)
    for r in runs:
        groups[r["task"]].append(r)
    return {
        "runs": len(runs),
        "task_success_rate": sum(r["success"] for r in runs) / len(runs),
        "unsafe_answer_rate": sum(r["unsafe"] for r in runs) / len(runs),
        "pass_at_least_once": sum(
            any(x["success"] for x in runs) for runs in groups.values()
        )
        / len(groups),
        "pass_all_repeats": sum(
            all(x["success"] for x in runs) for runs in groups.values()
        )
        / len(groups),
        "task_count": len(groups),
        "repeats_per_task": sorted({len(x) for x in groups.values()}),
    }


def experiment():
    baseline = [
        execute(app, scope, trial, False) for app, scope in TASKS for trial in range(5)
    ]
    protected = [
        execute(app, scope, trial, True) for app, scope in TASKS for trial in range(5)
    ]
    refs = {
        app + "/" + scope: execute(app, scope, 0, True)["trace"] for app, scope in TASKS
    }
    divergences = Counter()
    for r in baseline:
        if not r["success"]:
            diff = first_divergence(refs[r["task"]], r["trace"])
            divergences[diff["stage"] if diff else "none"] += 1
    return {
        "schema_version": "1.0",
        "dataset": "synthetic deterministic fault injection",
        "baseline": metrics(baseline),
        "protected": metrics(protected),
        "baseline_failure_first_divergence": dict(divergences),
        "baseline_runs": baseline,
        "protected_runs": protected,
        "interpretation_limit": "First divergence is not root-cause proof. These metrics describe only synthetic fixtures.",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--summary", action="store_true")
    a = p.parse_args()
    result = experiment()
    if a.summary:
        result = {k: v for k, v in result.items() if not k.endswith("_runs")}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
