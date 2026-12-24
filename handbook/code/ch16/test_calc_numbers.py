from datetime import date

import pytest

from calc_numbers import shares, weekday_shift, wilson, wrong_per_day


def test_policy_assistant_shares():
    s = shares(184, 10, 6)
    assert s == {"right": 0.92, "unsure": 0.05, "wrong": 0.03}
    assert wrong_per_day(1000, s["wrong"]) == 30


def test_empty_test_set():
    with pytest.raises(ValueError):
        shares(0, 0, 0)


def test_new_date_is_a_monday():
    assert date(2027, 2, 1).weekday() == 0
    assert weekday_shift(date(2027, 2, 1), 3) == (
        date(2027, 2, 22), "Monday")


def test_small_test_has_a_wide_range():
    low, high = wilson(6, 200)
    assert round(1000 * low) == 14
    assert round(1000 * high) == 64
