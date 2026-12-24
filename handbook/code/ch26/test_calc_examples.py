import pytest
from calc_examples import hours_per_week, numbers, worst_miss_rate


def test_numbers_in_text():
    n = numbers()
    assert n["hours_saved"] == pytest.approx(52.5)
    assert n["hours_before"] - n["hours_after"] == pytest.approx(52.5)
    assert round(n["hours_saved_real"]) == 45
    assert round(n["rules_right"] * 100) == 62
    assert round(n["llm_right"] * 100) == 92
    assert round(n["llm_wrong"] * 100) == 8
    assert round(n["extra_wrong_week"]) == 49
    assert n["extra_euros_week"] == pytest.approx(1950)
    assert n["check_euros_week"] == pytest.approx(1125)
    assert 2 < n["miss_rate_118"] * 100 < 3
    assert round(n["fast_model_wrong"] * 100) == 14
    assert round(n["rule_of_three_31"] * 100) == 10
    assert round(n["miss_rate_31"] * 100) == 9
    assert n["hours_at_10x"] == pytest.approx(375)
    assert round(n["per_minute_10x"]) == 4
    assert round(n["lights_share"] * 100) == 3
    assert n["disagree_sample"] == 280
    assert n["story_seconds"] == 120


def test_miss_rate_really_fits_the_observation():
    p = worst_miss_rate(31)
    assert (1 - p) ** 31 == pytest.approx(0.05)


def test_zero_messages():
    assert hours_per_week(0, 6) == 0
