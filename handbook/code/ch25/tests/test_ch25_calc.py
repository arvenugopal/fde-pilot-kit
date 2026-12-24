import calc_ch25 as calc
from calc_first_version import first_version


def test_plans_and_numbers():
    assert sum(calc.THREE_HOURS) == 180
    assert sum(calc.FIVE_HOURS) == 300
    assert sum(calc.WEEK) == 12
    assert round(calc.upper_bound(18), 2) == 0.15
    assert round(calc.cost(62_000, 6_000, 2, 10), 3) == 0.184


def test_the_first_proof_check_had_real_holes():
    score = first_version()
    assert score.too_loose == 4 and score.facts_wrong == 12
