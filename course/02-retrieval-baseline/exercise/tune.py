"""Module 02 exercise: tune retrieval on the golden set, report the holdout."""

from __future__ import annotations

from pathlib import Path

from fdekit.config import load
from fdekit.evals.runner import run_eval


def grid(pilot_dir: str | Path, chunk_sizes: list[int], top_ks: list[int]) -> list[dict]:
    """One row per (chunk_size, top_k): {"chunk_size", "top_k", "golden", "holdout"}."""
    rows = []
    for size in chunk_sizes:
        for k in top_ks:
            pilot = load(pilot_dir)  # fresh copy each time; nothing is written back to pilot.yaml
            pilot.raw["data"]["chunk_size"] = size
            pilot.raw["data"]["chunk_overlap"] = min(pilot.raw["data"]["chunk_overlap"], size // 4)
            pilot.raw["retrieval"]["top_k"] = k
            golden = run_eval(pilot, dataset=pilot.path("evals/golden.yaml")).metrics["score"]
            holdout = run_eval(pilot, dataset=pilot.path("evals/holdout.yaml")).metrics["score"]
            rows.append({"chunk_size": size, "top_k": k, "golden": golden, "holdout": holdout})
    return rows


def pick_best(rows: list[dict]) -> dict:
    """Highest golden score; holdout breaks exact ties only."""
    return max(rows, key=lambda r: (r["golden"], r["holdout"]))
