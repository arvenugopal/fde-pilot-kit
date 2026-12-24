"""Case 5: claim summaries. Inputs and prices are invented."""
from stats_tools import zero_fail_limit

PRICE_IN, PRICE_OUT = 1.0, 5.0   # dollars per million tokens, assumed


def cost(claims: float, tokens_in: float, tokens_out: float) -> float:
    total = claims * tokens_in * PRICE_IN + claims * tokens_out * PRICE_OUT
    return total / 1e6


def results() -> dict[str, float]:
    claims, opened = 30_000_000, 1_200_000
    tokens = 40 * 800
    everything = cost(claims, tokens, 600)
    on_open = cost(opened, tokens, 600)
    hours = opened * 8 / 60
    return {
        "tokens_claim": tokens,
        "tokens_all_bn": claims * tokens / 1e9,
        "cost_all": everything, "cost_opened": on_open,
        "share_opened": opened / claims,
        "tokens_minute_90_days_m": claims * tokens / (90 * 1_440) / 1e6,
        "hours_saved": hours, "people": hours / 1_600,
        "bad_1_in_200": opened / 200,
        "limit_600": zero_fail_limit(600),
        "limit_3000": zero_fail_limit(3_000),
        "hours_3000_at_1_min": 3_000 / 60,
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.3f}")
