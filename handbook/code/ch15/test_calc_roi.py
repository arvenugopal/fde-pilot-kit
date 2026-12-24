from dataclasses import replace

import pytest

from calc_misc import (SCORES, TASKS, at_least, at_most, three_point,
                       total_score, wilson)
from calc_roi import (GO_LIMITS, Case, break_even, payback_months,
                      result_after, roi, sensitivity_report,
                      yearly_extra_errors, yearly_net, yearly_saving)

BASE = Case()


def test_saving_matches_hand_calculation():
    # 40 h a day today, 14.5 h with the tool, 25.5 h saved
    assert yearly_saving(BASE) == pytest.approx(25.5 * 250 * 45)
    assert yearly_saving(BASE) == pytest.approx(286_875)


def test_extra_errors_match_hand_calculation():
    # 510 messages a day, 0.5 points more errors, 40 EUR each
    assert yearly_extra_errors(BASE) == pytest.approx(2.55 * 250 * 40)


def test_net_payback_and_roi():
    assert yearly_net(BASE) == pytest.approx(161_100)
    from_use = replace(BASE, weeks_to_full_use=0)
    assert payback_months(from_use) == pytest.approx(11.17, abs=0.01)
    assert payback_months(BASE) == pytest.approx(15.79, abs=0.01)
    # 32 of 52 weeks of full use in the first year
    first_year = 161_100 * 32 / 52 - 150_000
    assert result_after(BASE, 12) == pytest.approx(first_year)
    assert roi(BASE, 36) == pytest.approx(0.985, abs=0.001)


def test_no_benefit_before_full_use():
    assert result_after(BASE, 0) == -150_000
    assert result_after(BASE, 4) == -150_000


def test_payback_month_is_really_zero():
    months = payback_months(BASE)
    assert result_after(BASE, months) == pytest.approx(0, abs=0.01)


def test_go_limits_still_make_sense():
    assert yearly_net(GO_LIMITS) == pytest.approx(83_644, abs=1)
    assert payback_months(GO_LIMITS) == pytest.approx(26.1, abs=0.1)


def test_tool_that_never_pays_back():
    c = replace(BASE, review_min=4.0)
    assert yearly_net(c) < 0
    assert payback_months(c) is None


def test_no_messages_means_only_cost():
    assert yearly_net(replace(BASE, messages_per_day=0)) == -48_000


def test_break_even_is_really_zero():
    x = break_even("review_min", 0, 4, BASE)
    assert yearly_net(replace(BASE, review_min=x)) == pytest.approx(
        0, abs=0.01)
    assert x == pytest.approx(3.11, abs=0.01)
    assert break_even("adoption", 0, 1, BASE) == pytest.approx(
        0.184, abs=0.001)


def test_break_even_without_sign_change():
    with pytest.raises(ValueError):
        break_even("review_min", 0, 1, BASE)


def test_worse_values_are_worse():
    text = sensitivity_report(BASE)
    assert "never" not in text
    assert "56 months" in text


def test_scores_and_estimate():
    assert [total_score(s) for s in SCORES.values()] == [41, 27, 29]
    total = sum(three_point(*v) for v in TASKS.values())
    assert total == pytest.approx(42.5)


def test_wilson_range():
    lo, hi = wilson(388, 400)
    assert (round(lo, 3), round(hi, 3)) == (0.948, 0.983)


def test_lines_for_acceptance_and_pilot():
    # a tool that is exactly on target should normally pass
    assert at_least(384, 400, 0.97) == pytest.approx(0.90, abs=0.01)
    assert at_least(388, 400, 0.97) == pytest.approx(0.58, abs=0.01)
    assert at_least(384, 400, 0.94) == pytest.approx(0.05, abs=0.01)
    assert at_most(84, 470, 0.15) == pytest.approx(0.96, abs=0.01)
    assert at_most(12, 800, 0.01) == pytest.approx(0.94, abs=0.01)
    assert at_most(12, 800, 0.03) < 0.01
