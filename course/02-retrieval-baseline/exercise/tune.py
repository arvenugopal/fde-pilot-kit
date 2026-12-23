"""Module 02 exercise: tune retrieval on the golden set, report the holdout."""

from __future__ import annotations

from pathlib import Path


def grid(pilot_dir: str | Path, chunk_sizes: list[int], top_ks: list[int]) -> list[dict]:
    """One row per (chunk_size, top_k): {"chunk_size", "top_k", "golden", "holdout"}."""
    raise NotImplementedError("module 02: implement grid()")


def pick_best(rows: list[dict]) -> dict:
    """Highest golden score; holdout breaks exact ties only."""
    raise NotImplementedError("module 02: implement pick_best()")
