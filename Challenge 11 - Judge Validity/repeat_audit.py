"""Repeat frozen prompts to separate same-order instability from swap disagreement."""
import json
from pathlib import Path
from lab import audit
from ai_labs_runtime import LocalGGUFModel

original = json.loads(Path("results.json").read_text())
model = LocalGGUFModel()
try:
    runs = [original, audit(model.choose), audit(model.choose)]
finally:
    model.close()

cases = []
for idx in range(len(original["cases"])):
    first = [r["cases"][idx]["first_order_choice"] for r in runs]
    reverse = [r["cases"][idx]["reverse_order_choice"] for r in runs]
    same_order_stable = len(set(first)) == len(set(reverse)) == 1
    consistent_on_swap_all_runs = all(r["cases"][idx]["same_physical_winner"] for r in runs)
    cases.append(dict(case=idx+1, first=first, reverse=reverse,
                      same_order_stable=same_order_stable,
                      consistent_on_swap_all_runs=consistent_on_swap_all_runs))
print(json.dumps(dict(runs=3, total_calls=60, same_order_stable_pairs=sum(c["same_order_stable"] for c in cases),
                      always_swap_consistent=sum(c["consistent_on_swap_all_runs"] for c in cases),
                      cases=cases, raw_runs=runs), indent=2))
