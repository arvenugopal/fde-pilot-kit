"""pass@k and pass^k from repeated trials."""
from math import comb

# [region passk]
def pass_at_k(passed: int, trials: int, k: int) -> float:
    """Chance that at least one of k tries passes, for one task."""
    if not 0 <= passed <= trials or not 1 <= k <= trials:
        raise ValueError("need 0 <= passed <= trials and k <= trials")
    return 1 - comb(trials - passed, k) / comb(trials, k)


def pass_all_k(passed: int, trials: int, k: int) -> float:
    """pass^k: chance that all k tries pass, for one task."""
    if not 0 <= passed <= trials or not 1 <= k <= trials:
        raise ValueError("need 0 <= passed <= trials and k <= trials")
    return comb(passed, k) / comb(trials, k)
# [end passk]


RESULTS = {"track an order": 5, "return in time": 5,
           "refund, two items": 4, "angry, no order id": 2}

if __name__ == "__main__":
    n, k = 5, 3
    print(f"{'task':<22}{'passed':>8}{'pass@3':>9}{'pass^3':>9}")
    for task, c in RESULTS.items():
        print(f"{task:<22}{c:>5}/{n}{pass_at_k(c, n, k):>9.0%}"
              f"{pass_all_k(c, n, k):>9.0%}")
    m = len(RESULTS)
    print(f"{'mean':<22}{sum(RESULTS.values()) / m / n:>8.0%}"
          f"{sum(pass_at_k(c, n, k) for c in RESULTS.values()) / m:>9.0%}"
          f"{sum(pass_all_k(c, n, k) for c in RESULTS.values()) / m:>9.0%}")
