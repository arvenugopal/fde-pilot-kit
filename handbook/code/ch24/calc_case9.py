"""Case 9: from 1.5 s to 100 ms. The stage times are invented."""
from calc_tools import show
from latency_sim import NEW, NEW_PARALLEL, RERANK_10, RERANK_20, TODAY


def results() -> dict[str, float]:
    fibre_km_per_ms = 200
    new_typical = sum(t for _, t, _ in NEW) + 14
    return {
        "today_typical": sum(t for _, t, _ in TODAY),
        "today_search_typical": sum(t for _, t, _ in TODAY[:-1]),
        "today_sum_p95": sum(p for _, _, p in TODAY),
        "new_typical_20": new_typical + RERANK_20[1],
        "new_typical_10": new_typical + RERANK_10[1],
        "new_sum_p95_10": sum(p for _, _, p in NEW) + 26 + RERANK_10[2],
        "both_searches_one_after_other": sum(t for _, t, _ in NEW_PARALLEL),
        "tokens_per_s_needed": 150 / 0.1,
        "far_user_ms": 2 * 6_500 / fibre_km_per_ms,
        "slow_with_20_shards": 1 - 0.99 ** 20,
        "slow_with_100_shards": 1 - 0.99 ** 100,
        "dims_256_int8_share": 256 / (1_024 * 4),
    }


if __name__ == "__main__":
    show(results())
