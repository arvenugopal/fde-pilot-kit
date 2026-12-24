"""Check every number in Chapter 26. Mara and her numbers are invented."""

MESSAGES_PER_WEEK = 900


def hours_per_week(messages: int, minutes_each: float) -> float:
    return messages * minutes_each / 60


def share(part: int, whole: int) -> float:
    return part / whole


def worst_miss_rate(cases: int, confidence: float = 0.95) -> float:
    """Highest miss rate that still fits 'found all cases'."""
    return 1 - (1 - confidence) ** (1 / cases)


def numbers() -> dict[str, float]:
    wrong = share(240 - 221, 240)
    # tool alone (19 of 240 wrong) against clerk with draft (6 of 240)
    extra_wrong = share(19 - 6, 240) * MESSAGES_PER_WEEK
    return {
        "hours_before": hours_per_week(MESSAGES_PER_WEEK, 6),
        "hours_after": hours_per_week(MESSAGES_PER_WEEK, 2.5),
        "hours_saved": hours_per_week(MESSAGES_PER_WEEK, 6 - 2.5),
        "hours_saved_real": 52.5 * share(19, 22),
        "rule_of_three_31": 3 / 31,
        "rules_right": share(148, 240),
        "llm_right": share(221, 240),
        "llm_wrong": wrong,
        "clerks_wrong": share(14, 240),
        "together_wrong": share(6, 240),
        "extra_wrong_week": extra_wrong,
        "extra_euros_week": extra_wrong / 2 * 80,
        "check_euros_week": hours_per_week(MESSAGES_PER_WEEK, 2.5) * 30,
        "miss_rate_118": worst_miss_rate(118),
        "fast_model_wrong": share(240 - 207, 240),
        "adoption_week2": share(9, 22),
        "adoption_week6": share(19, 22),
        "miss_rate_31": worst_miss_rate(31),
        "hours_at_10x": hours_per_week(10 * MESSAGES_PER_WEEK, 2.5),
        "per_minute_10x": 10 * MESSAGES_PER_WEEK / 40 / 60,
        "lights_share": share(118, 4 * MESSAGES_PER_WEEK),
        "disagree_sample": 14 * 20,
        "export_hours": 2 * 8,
        "model_cost_week": MESSAGES_PER_WEEK * 0.01,
        "story_seconds": 20 + 10 + 60 + 20 + 10,
    }


if __name__ == "__main__":
    for name, value in numbers().items():
        print(f"{name:20} {value:10.3f}")
