from itertools import product

import pytest

import fee_new
import fee_old
import fee_step1

# [region grid]
GRID = [
    ({"country": country, "kg": kg, "express": express, "total": total},
     {"tier": tier})
    for country, kg, express, total, tier in product(
        ["DE", "AT", "FR", "", None],
        [-1, 0, 0.1, 5, 5.01, 30, 30.01, 500, float("nan")],
        [True, False],
        [0, 4999, 5000, 9999, 10000, 10001, -1, float("nan")],
        ["gold", "standard", "", None])]

@pytest.mark.parametrize("version", [fee_step1, fee_new])
def test_refactoring_changes_nothing(version):
    for order, customer in GRID:
        assert (version.fee(order, customer)
                == fee_old.fee(order, customer)), (order, customer)
# [end grid]


# [region rules]
def quote(country="CH", kg=2, express=False, total=0, tier="standard"):
    order = {"country": country, "kg": kg, "express": express,
             "total": total}
    return fee_new.fee(order, {"tier": tier})


def test_new_rules():
    assert quote() == 490 + 990
    assert quote(kg=31) == 4900 + 4000
    assert quote(express=True) == -1
    assert quote(total=19999) == 1480 and quote(total=20000) == 0
    assert quote("DE", express=True, total=5000, tier="platinum") == 0
    assert quote("DE", express=True, total=4999, tier="platinum") == 880
# [end rules]


def test_the_grid_reaches_every_answer_of_the_old_code():
    answers = {fee_old.fee(order, customer) for order, customer in GRID}
    assert len(GRID) == 5 * 9 * 2 * 8 * 4 == 2880
    assert answers == {-1, 0, 390, 490, 890, 990, 980, 1980, 880, 1880,
                       1490, 1390, 4900, 6900}


def test_old_code_does_not_know_the_new_rules():
    order = {"country": "CH", "kg": 2, "express": False, "total": 0}
    assert fee_old.fee(order, {"tier": "standard"}) == -1


@pytest.mark.parametrize("version", [fee_old, fee_step1, fee_new])
def test_freight_works_without_a_customer_level(version):
    assert version.fee({"country": "DE", "kg": 40}, {}) == 4900
    assert version.fee({"country": "DE", "kg": 0}, {}) == -1
    assert version.fee({"country": "FR"}, {}) == -1
    order = {"country": "AT", "kg": 1, "express": True}
    assert version.fee(order, {}) == -1


def test_missing_field_fails_in_both_versions():
    for version in (fee_old, fee_step1, fee_new):
        with pytest.raises(KeyError):
            version.fee({"country": "DE"}, {"tier": "gold"})
