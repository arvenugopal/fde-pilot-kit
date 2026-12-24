"""Case 3: hospital tickets. All inputs are invented."""
from stats_tools import wilson, zero_fail_limit


def gain(human_error_easy: float) -> float:
    """Share of wrong tickets avoided if people already make only this
    error rate on the tickets where the model is sure."""
    now, easy = 38_000 * 0.14, 38_000 * 0.62
    hard_errors = now - easy * human_error_easy
    return 1 - (easy * 0.03 + hard_errors) / now


def results() -> dict[str, float]:
    tickets = 38_000
    hours = tickets * 2.5 / 60
    wrong_now = tickets * 0.14
    auto = tickets * 0.62
    wrong_auto = auto * 0.03
    wrong_human = (tickets - auto) * 0.14
    saved = auto * 2.5 / 60
    low, high = wilson(19, 620)
    cost_in = tickets * 1_200 / 1e6 * 1.0
    cost_out = tickets * 100 / 1e6 * 5.0
    return {
        "per_day": tickets / 30, "per_minute": tickets / 30 / 1_440,
        "hours": hours, "people": hours / 130,
        "wrong_now": wrong_now, "auto": auto, "wrong_auto": wrong_auto,
        "wrong_human": wrong_human, "wrong_new": wrong_auto + wrong_human,
        "gain_if_people_7pct": gain(0.07),
        "wrong_change": 1 - (wrong_auto + wrong_human) / wrong_now,
        "saved_hours": saved, "saved_people": saved / 130,
        "low": low, "high": high,
        "urgent_limit": zero_fail_limit(300),
        "cost": cost_in + cost_out,
        "tickets_two_years": tickets * 24,
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name}: {value:,.4f}")
