"""Module 03 exercise: deterministic graders."""

from __future__ import annotations

import random
import re

_NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def number_close(text: str, expected: float, tolerance: float = 0.01) -> bool:
    """True when any number in `text` is within `tolerance` (fraction) of `expected`."""
    allowed = abs(expected) * tolerance
    for m in _NUM.finditer(text):
        try:
            value = float(m.group(0).replace(",", ""))
        except ValueError:
            continue
        if abs(value - expected) <= allowed + 1e-9:
            return True
    return False


def bootstrap_ci(passes: list[bool], iters: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% bootstrap confidence interval for the pass rate."""
    rng = random.Random(seed)
    n = len(passes)
    rates = sorted(sum(rng.choice(passes) for _ in range(n)) / n for _ in range(iters))
    return rates[int(0.025 * iters)], rates[min(iters - 1, int(0.975 * iters))]


# What 24 out of 24 tells the customer: the bootstrap gives (1.0, 1.0) because it can only resample what it saw,
# which is exactly why it misleads at 100%. The rule of three gives a better bound for zero failures: the true
# failure rate is below about 3/n = 12.5% with 95% confidence. So "24 of 24" means "probably at least 87% on
# questions like these". Say that, and grow the set.
