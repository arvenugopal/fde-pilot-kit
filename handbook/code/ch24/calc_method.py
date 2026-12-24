"""Numbers of the method section. Prices: price pages read 23 Dec 2026."""
from calc_tools import cost, per_second, show

SMALL, MIDDLE, LARGE = (0.10, 0.50), (2, 10), (4, 20)


def results() -> dict[str, float]:
    month_min = 30 * 24 * 60
    return {
        "rps_1m_per_day": per_second(1_000_000),
        "vector_1024_float_bytes": 1024 * 4,
        "vector_1024_bits_bytes": 1024 / 8,
        "million_vectors_gb": 1e6 * 1024 * 4 / 1e9,
        "graph_links_bytes_m16": 16 * 2 * 4 * 1.2,
        "down_min_999": month_min * 0.001,
        "down_min_9999": month_min * 0.0001,
        "five_services_999": 0.999 ** 5,
        "five_services_down_h": month_min * (1 - 0.999 ** 5) / 60,
        "call_small": cost(5_000, 500, *SMALL),
        "call_middle": cost(5_000, 500, *MIDDLE),
        "call_large": cost(5_000, 500, *LARGE),
        "example_rps": per_second(200_000, 5),
        "example_open": per_second(200_000, 5) * 8,
        "example_day_cost": 200_000 * cost(5_000, 500, *MIDDLE),
        "plan_45": 8 + 4 + 6 + 5 + 5 + 5 + 2 + 3 + 5 + 2,
        "plan_60": 10 + 5 + 8 + 7 + 7 + 7 + 3 + 4 + 6 + 3,
        "check_question_1": per_second(500_000, 6) * 5,
    }


if __name__ == "__main__":
    show(results())
