import pytest

from calc_industry import (WEEKEND_HOURS, bank_margin, combined_ratio,
                           gross_margin, lost_revenue,
                           net_revenue_retention, oee)


def test_numbers_in_text():
    assert bank_margin(100_000, 0.04, 0.015) == pytest.approx(2_500)
    assert combined_ratio(70, 25, 100) == pytest.approx(0.95)
    assert oee(0.90, 0.95, 0.98) == pytest.approx(0.838, abs=0.001)
    assert gross_margin(50, 30) == pytest.approx(0.40)
    assert lost_revenue(1_000_000, 0.015, 20) == pytest.approx(300_000)
    assert net_revenue_retention(10, 1.5, 0.5, 0.4) == pytest.approx(1.06)
    assert sum(WEEKEND_HOURS) == 12
