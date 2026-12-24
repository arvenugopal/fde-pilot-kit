import pytest

from calc_projects import minutes, wilson


def test_wilson_ranges_in_text():
    low, high = wilson(17, 20)
    assert (round(low, 2), round(high, 2)) == (0.64, 0.95)
    low, high = wilson(170, 200)
    assert (round(low, 2), round(high, 2)) == (0.79, 0.89)


def test_other_numbers_in_text():
    assert 1 - 100 / 150 == pytest.approx(0.333, abs=0.001)
    assert 0.98 ** 6 == pytest.approx(0.886, abs=0.001)
    assert 10 / 18 == pytest.approx(0.556, abs=0.001)
    assert 1 - 82 / 93 == pytest.approx(0.118, abs=0.001)
    assert 570 / 163 == pytest.approx(3.5, abs=0.01)
    assert 650.88 + 36.14 + 125 == pytest.approx(812.02)


def test_nhs_and_bank_numbers():
    assert 78 / 118 == pytest.approx(0.661, abs=0.001)
    assert 40 / 89 == pytest.approx(0.449, abs=0.001)
    bot_line = (9_000 - 10_000) / 10_000
    other_line = (4_600 - 5_000) / 5_000
    assert bot_line - other_line == pytest.approx(-0.02)


def test_copilot_times():
    assert round(minutes(12, 37)) == 13
    assert round(minutes(41, 34)) == 42
    assert round(minutes(25, 1)) == 25
    assert round(minutes(20, 33)) == 21
    assert minutes(18, 30) - minutes(10, 47) > 7
