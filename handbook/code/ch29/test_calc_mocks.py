import pytest

from calc_mocks import (MOCK3, MOCK4, MOCK4_CREWS, MOCK5, crews, wilson,
                        zone_checks)


def test_mock3():
    assert MOCK3["second visits"] == 7_540
    assert MOCK3["because of the part"] == 3_393
    assert MOCK3["avoided at 30%"] == 1_018
    assert MOCK3["saved euros a month"] == 244_320
    assert MOCK3["model dollars per visit"] == 0.144


def test_mock4():
    assert MOCK4["lost"] == 13_200 and MOCK4["lost share"] == 0.22
    assert MOCK4["parts add up"] and MOCK4["days add up"]
    assert MOCK4["open leaks"] == 225 and MOCK4["leak water"] == 9_000
    assert MOCK4["mean wait, calendar days"] == 42
    assert MOCK4["saved water a day"] == 2_475
    assert MOCK4["new lost share"] == 0.179


def test_mock4_needs_more_crews():
    """The checker's attack: the list uses up the time of two crews."""
    assert MOCK4_CREWS["checks a week, two crews"] == 10
    assert MOCK4_CREWS["weeks for one round"] == 12
    assert zone_checks(0) == (0, 10) and crews(0) == 2    # today
    assert zone_checks(20) == pytest.approx((6.56, 8.33), abs=0.01)
    assert crews(20) == 3                                 # the test
    assert zone_checks(40) == pytest.approx((13.125, 6.67), abs=0.01)
    assert zone_checks(40)[0] > 10    # the list alone is too much
    assert crews(40) == 4                                 # full version
    assert MOCK4_CREWS["cost of more crews a year"] == 360_000
    assert 180_000 < MOCK4_CREWS["left a year"] < 185_000
    assert MOCK4_CREWS["days longer there that eat the gain"] == 33


def test_mock5():
    assert MOCK5["hours before"] == 780
    assert MOCK5["hours now"] == 350 and MOCK5["saved hours"] == 430
    assert wilson(291, 300)[0] > 0.94
