"""The numbers on the cheat sheets, compared with the text."""
import pytest

from calc_chA import NUMBERS, wilson


@pytest.mark.parametrize("name, printed, digits", [
    ("steps_log2_billion", 30, 0),
    ("answer_400_tokens_s", 8.58, 2),
    ("answer_100_tokens_s", 2.58, 2),
    ("kv_bytes_per_token", 327_680, 0),
    ("kv_gb_32_users", 84, 0),
    ("weights_gb_70b_8bit", 70, 0),
    ("cost_one_request", 0.01, 4),
    ("agent_input_tokens", 57_000, 0),
    ("agent_new_tokens", 5_800, 0),
    ("in_progress", 108, 0),
    ("vectors_gb_10m", 30.7, 1),
    ("vectors_gb_50m", 153.6, 1),
    ("ten_steps_95", 0.60, 2),
    ("twenty_steps_95", 0.36, 2),
    ("connections_without_mcp", 24, 0),
    ("connections_with_mcp", 10, 0),
    ("pass_all_five", 0.59, 2),
    ("recall", 0.80, 2),
    ("precision", 0.73, 2),
    ("specificity", 0.925, 3),
    ("kappa", 0.70, 2),
    ("per_second_1m_a_day", 11.6, 1),
    ("minutes_down_999", 43, 0),
    ("peak_open", 93, 0),
    ("hours_reading", 13_333, 0),
    ("burn_rate", 4, 0),
])
def test_number(name, printed, digits):
    assert round(NUMBERS[name], digits) == printed


@pytest.mark.parametrize("n, low, high", [
    (20, 70, 97), (100, 83, 94), (200, 85, 93), (1000, 88, 92)])
def test_ranges(n, low, high):
    found = wilson(round(0.9 * n), n)
    assert (round(found[0] * 100), round(found[1] * 100)) == (low, high)


@pytest.mark.parametrize("n, limit", [
    (20, 14), (100, 3), (200, 1.5), (1000, 0.3)])
def test_no_failure_seen(n, limit):
    assert (1 - 0.05 ** (1 / n)) * 100 == pytest.approx(limit, rel=0.02)


def test_both_lists_beat_one_list():
    assert NUMBERS["rrf_second_in_both"] > NUMBERS["rrf_first_in_one"]
    assert NUMBERS["clean_299"] < 0.05
