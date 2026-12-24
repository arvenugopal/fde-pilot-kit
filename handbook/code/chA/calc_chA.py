"""Check every number that is printed on the cheat sheets (Appendix A)."""
from math import log, sqrt


def wilson(good: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Two-sided 95% range for a pass rate."""
    p = good / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


def kv_bytes_per_token(layers: int, heads: int, size: int, width: int) -> int:
    """Key and value, for every layer and every key-value head."""
    return 2 * layers * heads * size * width


def kappa(both_fail: int, only_a: int, only_b: int, both_pass: int) -> float:
    n = both_fail + only_a + only_b + both_pass
    seen = (both_fail + both_pass) / n
    a, b = (both_fail + only_a) / n, (both_fail + only_b) / n
    luck = a * b + (1 - a) * (1 - b)
    return (seen - luck) / (1 - luck)


def rrf(ranks: list[int]) -> float:
    return sum(1 / (60 + rank) for rank in ranks)


NUMBERS = {
    # Sheet 3
    "steps_log2_billion": log(1e9, 2),
    # Sheet 5
    "answer_400_tokens_s": 0.6 + 399 * 0.02,
    "answer_100_tokens_s": 0.6 + 99 * 0.02,
    "kv_bytes_per_token": kv_bytes_per_token(80, 8, 128, 2),
    "kv_gb_32_users": kv_bytes_per_token(80, 8, 128, 2) * 32 * 8_000 / 1e9,
    "weights_gb_70b_8bit": 70e9 * 1 / 1e9,
    "cost_one_request": 3_000 * 2 / 1e6 + 400 * 10 / 1e6,
    "agent_input_tokens": sum(9_000 + 1_200 * i for i in range(5)),
    "agent_new_tokens": 9_000 - 8_000 + 4 * 1_200,
    "in_progress": 3.47 * 31,
    # Sheet 6
    "vectors_gb_10m": 10e6 * 768 * 4 / 1e9,
    "vectors_gb_50m": 50e6 * 768 * 4 / 1e9,
    "rrf_second_in_both": rrf([2, 2]),
    "rrf_first_in_one": rrf([1]),
    # Sheet 7
    "ten_steps_95": 0.95 ** 10,
    "twenty_steps_95": 0.95 ** 20,
    "connections_without_mcp": 4 * 6,
    "connections_with_mcp": 4 + 6,
    # Sheet 8
    "pass_all_five": 0.9 ** 5,
    "pass_one_of_five": 1 - 0.1 ** 5,
    "clean_299": 0.99 ** 299,
    "recall": 16 / 20, "precision": 16 / 22, "specificity": 74 / 80,
    "kappa": kappa(16, 4, 6, 74),
    # Sheet 10
    "per_second_1m_a_day": 1e6 / 86_400,
    "minutes_down_999": 30 * 24 * 60 * 0.001,
    "peak_open": 200_000 / 86_400 * 5 * 8,
    # Sheet 11
    "hours_reading": 400_000 * 2 / 60,
    # Sheet 13
    "burn_rate": 0.02 / 0.005,
}


if __name__ == "__main__":
    for name, value in NUMBERS.items():
        print(f"{name:26} {value:,.4f}")
    for n in (20, 100, 200, 1000):
        low, high = wilson(round(0.9 * n), n)
        print(f"90% of {n:5}: {low:.1%} to {high:.1%}, "
              f"no failure: {1 - 0.05 ** (1 / n):.2%}")
