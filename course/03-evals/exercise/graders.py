"""Module 03 exercise: deterministic graders."""

from __future__ import annotations


def number_close(text: str, expected: float, tolerance: float = 0.01) -> bool:
    """True when any number in `text` is within `tolerance` (fraction) of `expected`."""
    raise NotImplementedError("module 03: implement number_close()")


def bootstrap_ci(passes: list[bool], iters: int = 2000, seed: int = 0) -> tuple[float, float]:
    """Challenge: 95% bootstrap confidence interval for the pass rate."""
    raise NotImplementedError("module 03 challenge: implement bootstrap_ci()")
