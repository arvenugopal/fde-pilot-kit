"""Module 04 exercise: model cost and latency maths."""

from __future__ import annotations


def monthly_cost(
    avg_in: float, avg_out: float, price_in_per_mtok: float, price_out_per_mtok: float, requests: int
) -> float:
    raise NotImplementedError("module 04: implement monthly_cost()")


def p95(samples: list[float]) -> float:
    raise NotImplementedError("module 04: implement p95()")


def pick_within_budget(rows: list[dict], requests: int, budget: float, min_quality: float) -> str | None:
    raise NotImplementedError("module 04: implement pick_within_budget()")


def cascade_cost(cheap: dict, strong: dict, requests: int, escalation_rate: float) -> float:
    """Challenge. cheap and strong are rows like those in pick_within_budget."""
    raise NotImplementedError("module 04 challenge: implement cascade_cost()")
