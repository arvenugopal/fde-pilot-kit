"""Case 1: returns agent. All business numbers are invented."""
from calc_tools import cost, show


def results() -> dict[str, float]:
    contacts, calls = 6_000, 6
    start_rate = contacts * 3 * 0.12 / 3_600
    tok_in, tok_out = contacts * calls * 4_000, contacts * calls * 250
    day = cost(tok_in, tok_out, 2, 10, cached_share=0.8, price_cached=0.10)
    minutes = contacts * 0.50 * 9 + contacts * 0.15 * (9 - 1.5)
    return {
        "human_hours_today": contacts * 9 / 60,
        "start_per_second_peak": start_rate,
        "open_chats_peak": start_rate * 6 * 60,
        "model_calls_per_min_peak": start_rate * calls * 60,
        "tokens_in_m": tok_in / 1e6, "tokens_out_m": tok_out / 1e6,
        "model_cost_day": day,
        "model_cost_chat_cents": day / contacts * 100,
        "no_cache_day": cost(tok_in, tok_out, 2, 10),
        "human_cost_contact": 9 / 60 * 32,
        "hours_saved_day": minutes / 60,
        "money_saved_day": minutes / 60 * 32,
        "chats_per_wrong_refund": 62 / (day / contacts),
        "tests_for_0_2_percent": 3 / 0.002,
        "test_run_cost": 1_500 * day / contacts,
    }


if __name__ == "__main__":
    show(results())
