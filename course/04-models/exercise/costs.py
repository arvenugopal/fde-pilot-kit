"""Module 04 exercise: model cost and latency maths."""

from __future__ import annotations

import math


def monthly_cost(
    avg_in: float, avg_out: float, price_in_per_mtok: float, price_out_per_mtok: float, requests: int
) -> float:
    per_request = avg_in / 1e6 * price_in_per_mtok + avg_out / 1e6 * price_out_per_mtok
    return per_request * requests


def p95(samples: list[float]) -> float:
    ordered = sorted(samples)
    rank = math.ceil(0.95 * len(ordered))  # nearest-rank method
    return ordered[max(rank, 1) - 1]


def _cost(row: dict, requests: int) -> float:
    return monthly_cost(row["avg_in"], row["avg_out"], row["price_in"], row["price_out"], requests)


def pick_within_budget(rows: list[dict], requests: int, budget: float, min_quality: float) -> str | None:
    ok = [r for r in rows if r["score"] >= min_quality and _cost(r, requests) <= budget]
    if not ok:
        return None
    return max(ok, key=lambda r: (r["score"], -_cost(r, requests)))["label"]


def cascade_cost(cheap: dict, strong: dict, requests: int, escalation_rate: float) -> float:
    """Every request hits the cheap model; a share of them also hits the strong one."""
    return _cost(cheap, requests) + escalation_rate * _cost(strong, requests)


# Break-even: cheap + r * strong = strong, so r = 1 - cheap / strong.
# With the rows in the checks (0.342 vs 9.6 per 1,000 requests) that is r = 0.964: the cascade is cheaper unless
# almost everything escalates. The real question is quality: measure the cheap model's refusals honestly.
