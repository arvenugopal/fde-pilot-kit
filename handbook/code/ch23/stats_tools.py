"""Small statistics helpers used by the calculation scripts."""
from math import ceil, sqrt
from statistics import NormalDist


def wilson(hits: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """Wilson interval for a share, for example 12 of 200."""
    z = NormalDist().inv_cdf(0.5 + level / 2)
    p = hits / n
    mid = p + z * z / (2 * n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    low = 1 + z * z / n
    return (mid - half) / low, (mid + half) / low


def zero_fail_limit(n: int, level: float = 0.95) -> float:
    """Exact upper limit of the failure rate after 0 failures in n."""
    return 1 - (1 - level) ** (1 / n)


def group_size(p1: float, p2: float, power: float = 0.8) -> int:
    """Items per group to see p1 change to p2 (two-sided, 5%)."""
    z = NormalDist().inv_cdf
    za, zb = z(0.975), z(power)
    pm = (p1 + p2) / 2
    top = za * sqrt(2 * pm * (1 - pm))
    top += zb * sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return ceil((top / (p1 - p2)) ** 2)
