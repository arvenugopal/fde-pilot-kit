"""Statistics for evaluations. Standard library only."""
import random
from collections.abc import Sequence
from math import ceil, comb, log, sqrt


# [region wilson]
def wilson(passed: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Two-sided 95% range for a pass rate, for example 90 of 100.
    With z = 1.645, each end alone is a one-sided 95% limit."""
    if n <= 0 or not 0 <= passed <= n:
        raise ValueError("need 0 <= passed <= n and n > 0")
    p = passed / n
    middle = p + z * z / (2 * n)
    spread = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    size = 1 + z * z / n
    low = (middle - spread) / size
    high = (middle + spread) / size
    return max(0.0, low), min(1.0, high)
# [end wilson]


# [region mcnemar]
def mcnemar(old: Sequence[bool], new: Sequence[bool]) -> dict:
    """Compare two versions on the same cases, in the same order."""
    if len(old) != len(new):
        raise ValueError("both versions need the same cases")
    lost = sum(o and not n for o, n in zip(old, new))
    won = sum(n and not o for o, n in zip(old, new))
    changed = lost + won
    # If both versions are equally good, each changed case is a coin
    # flip. How likely is a split at least as uneven as this one?
    tail = sum(comb(changed, k) for k in range(min(lost, won) + 1))
    p_value = min(1.0, 2 * tail / 2**changed)
    return {"won": won, "lost": lost, "p_value": p_value}
# [end mcnemar]


# [region bootstrap]
def paired_bootstrap(
    old: Sequence[float], new: Sequence[float],
    rounds: int = 10_000, seed: int = 7,
) -> tuple[float, float]:
    """95% interval for mean(new) - mean(old) on the same cases."""
    if len(old) != len(new) or not old:
        raise ValueError("both versions need the same cases")
    rng = random.Random(seed)
    diffs = [n - o for o, n in zip(old, new)]
    means = sorted(
        sum(rng.choices(diffs, k=len(diffs))) / len(diffs)
        for _ in range(rounds)
    )
    return means[int(0.025 * rounds)], means[int(0.975 * rounds) - 1]
# [end bootstrap]


# [region zero]
def chance_at_most(bad: int, n: int, rate: float) -> float:
    """Chance to see at most `bad` failures in n cases."""
    return sum(
        comb(n, k) * rate**k * (1 - rate) ** (n - k)
        for k in range(bad + 1)
    )


def cases_needed(max_rate: float, allowed: int = 0) -> int:
    """Fewest cases that show 'failure rate is below max_rate' with
    95% confidence (one-sided), with at most `allowed` failures."""
    if not 0 < max_rate < 1:
        raise ValueError("max_rate must be between 0 and 1")
    n = allowed + 1
    while chance_at_most(allowed, n, max_rate) > 0.05:
        n += 1
    return n
# [end zero]


def upper_limit_zero_failures(n: int) -> float:
    """One-sided 95% limit of the failure rate after 0 failures in n."""
    return 1 - 0.05 ** (1 / n)


def plan_with_power(max_rate: float, true_rate: float,
                    power: float = 0.8) -> tuple[int, int]:
    """Smallest (n, allowed) that proves max_rate and that a system with
    true_rate passes with at least the given chance."""
    allowed = 0
    while True:
        n = cases_needed(max_rate, allowed)
        if chance_at_most(allowed, n, true_rate) >= power:
            return n, allowed
        allowed += 1


def mcnemar_power(n: int, win: float, lose: float) -> float:
    """Exact chance that the test above gives p < 0.05."""
    total = 0.0
    share = win / (win + lose)
    moved = win + lose
    for m in range(n + 1):
        p_m = comb(n, m) * moved**m * (1 - moved) ** (n - m)
        if p_m < 1e-12:
            continue
        # largest small side that is still significant
        cum, limit = 0, -1
        for k in range(m // 2 + 1):
            cum += comb(m, k)
            if min(1.0, 2 * cum / 2**m) < 0.05:
                limit = k
            else:
                break
        if limit < 0:
            continue
        hit = sum(comb(m, k) * share**k * (1 - share) ** (m - k)
                  for k in list(range(limit + 1))
                  + list(range(m - limit, m + 1)))
        total += p_m * hit
    return total


def effective_cases(n: int, per_group: float, alike: float) -> float:
    """How many independent cases n grouped cases are worth.
    alike: 0 = cases of one group have nothing in common, 1 = same."""
    return n / (1 + (per_group - 1) * alike)


def ab_group_size(p1: float, p2: float) -> int:
    """Users per group to see p1 become p2 (80% power, two-sided 5%)."""
    z = (1.96 + 0.8416) ** 2
    return ceil(z * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2)


def rule_of_three(n: int) -> float:
    return -log(0.05) / n
