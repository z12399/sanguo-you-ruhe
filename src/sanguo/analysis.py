"""Statistical reporting for completed, independent experimental trials.

These helpers are mathematical tools, not assertions about game mechanics.
Incomplete/error runs stay visible and cannot become losses or draws.
"""

from math import isfinite, sqrt
from statistics import mean, stdev


def wilson_interval(wins: int, trials: int) -> dict:
    """Two-sided 95% Wilson score interval for a binomial success probability."""
    if type(wins) is not int or type(trials) is not int:
        raise ValueError("wins and trials must be integers")
    if trials < 0 or not 0 <= wins <= trials:
        raise ValueError("require 0 <= wins <= trials")
    if trials == 0:
        return {"estimate": None, "lower": None, "upper": None, "trials": 0}
    z = 1.959963984540054
    p = wins / trials
    denominator = 1 + z * z / trials
    center = (p + z * z / (2 * trials)) / denominator
    margin = z * sqrt(p * (1 - p) / trials + z * z / (4 * trials**2)) / denominator
    return {"estimate": p, "lower": max(0.0, center - margin),
            "upper": min(1.0, center + margin), "trials": trials}


def summarize_outcomes(outcomes: list[str]) -> dict:
    """Win rate treats a completed draw as non-win, reporting draw rate separately.

    If any run is incomplete/error, inference is blocked because completed-only
    samples may be biased. Descriptive completed-only fraction stays available.
    """
    counts = dict.fromkeys(("win", "loss", "draw", "incomplete", "error"), 0)
    for outcome in outcomes:
        if outcome not in counts:
            raise ValueError(f"unknown outcome: {outcome}")
        counts[outcome] += 1
    completed = counts["win"] + counts["loss"] + counts["draw"]
    usable = len(outcomes) > 0 and completed == len(outcomes)
    return {"counts": counts, "attempted": len(outcomes), "completed": completed,
            "inference_ready": usable,
            "completed_only_win_fraction": counts["win"] / completed if completed else None,
            "draw_fraction": counts["draw"] / completed if completed else None,
            "win_interval_95": wilson_interval(counts["win"], completed) if usable else None,
            "assumptions": ["independent identically distributed trials",
                            "fixed configuration and enemy distribution",
                            "mechanics validity assessed separately"],
            "limitation": "No statistical interval accounts for unknown game rules."}


def paired_score_difference(rows: list[dict]) -> dict:
    """Describe paired A/B scores. Caller aligns independent scenario/seed pairs.

    Only return standard error, not a small-sample normal confidence interval.
    Distinct pair IDs prevent accidentally treating replay copies as new trials.
    """
    seen = set()
    differences = []
    for row in rows:
        pair_id = row.get("pair_id")
        if not isinstance(pair_id, str) or not pair_id or pair_id in seen:
            raise ValueError("each pair needs a unique nonempty pair_id")
        seen.add(pair_id)
        values = (row.get("a"), row.get("b"))
        if any(type(v) not in (int, float) or not isfinite(v) for v in values):
            raise ValueError("paired scores must be finite numbers")
        difference = values[0] - values[1]
        if not isfinite(difference):
            raise ValueError("paired score difference must remain finite")
        differences.append(difference)
    n = len(differences)
    return {"pairs": n, "mean_a_minus_b": mean(differences) if n else None,
            "standard_error": stdev(differences) / sqrt(n) if n >= 2 else None,
            "confidence_interval": None,
            "limitation": "Pairs must be independently sampled; shared seeds alone do not guarantee aligned randomness."}
