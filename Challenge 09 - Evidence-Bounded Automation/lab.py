"""One-sided exact binomial bounds for pre-specified selection policies."""
from math import comb
import json


def upper_bound(errors, n, delta):
    if not (0 <= errors <= n and 0 < delta < 1):
        raise ValueError("invalid inputs")
    if n == 0 or errors == n:
        return 1.0
    if errors == 0:
        return 1 - delta ** (1 / n)
    # Solve P(Binomial(n,p) <= errors) = delta. Small illustrative samples only.
    lo, hi = 0., 1.
    for _ in range(64):
        p = (lo + hi) / 2
        cdf = sum(comb(n, i) * p ** i * (1 - p) ** (n - i)
                  for i in range(errors + 1))
        if cdf > delta:
            lo = p
        else:
            hi = p
    return hi


def select(rows, thresholds=(.95, .7), alpha=.01, delta=.05):
    if not thresholds:
        raise ValueError("pre-specify at least one threshold")
    result = []
    for threshold in thresholds:
        selected = [wrong for score, wrong in rows if score >= threshold]
        n = len(selected)
        errors = sum(selected)
        bound = upper_bound(errors, n, delta / len(thresholds))
        result.append(dict(threshold=threshold, accepted=n, errors=errors,
                           coverage=n / len(rows) if rows else 0,
                           upper_error_bound=bound, passes=n > 0 and bound <= alpha))
    return result


def fixture():
    # Deliberately clean high-score groups to illustrate finite-sample evidence.
    # Neither classifier calibration nor production accuracy is demonstrated.
    return [(0.98, 0)] * 30 + [(0.8, 0)] * 370 + [(0.5, i < 12) for i in range(100)]


if __name__ == "__main__":
    print(json.dumps(select(fixture()), indent=2))
