"""Checks every number that Chapter 23 prints."""
import os
import random
from pathlib import Path

import pytest

import calc_case1, calc_case2, calc_case3, calc_case4, calc_case5
import calc_case6, calc_case7, calc_case8, calc_case9, calc_method
from control_chart import first_alarm
from stats_tools import group_size, wilson, zero_fail_limit


def near(value: float, printed: float, digits: int = 0) -> bool:
    return round(value, digits) == pytest.approx(printed)


def test_method():
    r = calc_method.results()
    assert r["plan60"] == 60 and r["plan45"] == 45
    assert near(r["per_second_1m_day"], 12)
    assert near(r["hours_month_from_1600"], 133)
    assert near(r["tokens_page_low"], 667)
    assert near(r["tokens_page_high"], 901)
    assert near(r["mail_hours"], 13_333)
    assert near(r["mail_people"], 103) and near(r["mail_people_60pct"], 62)
    assert r["mail_tokens_m"] == 600 and r["in_progress"] == 45


def test_case1():
    r = calc_case1.results()
    assert r["mean_total"] == pytest.approx(10.5)
    assert near(r["share_before_wheels"], 0.51, 2)
    assert near(r["jobs_hour"], 10.3, 1) and near(r["peak_hour"], 18.5, 1)
    assert near(r["busy_now"], 20) and near(r["busy_better"], 17)
    assert near(r["load_now"], 0.83, 2) and near(r["load_better"], 0.71, 2)
    assert near(r["free_now"], 4) and near(r["free_better"], 7)
    assert r["closer_unit_calls"] == pytest.approx(1_620)
    assert near(r["km_in_2_min_at_40"], 1.3, 1)


def test_case2():
    r = calc_case2.results()
    assert r["rate_a"] == pytest.approx(0.00025)
    assert r["rate_b"] == pytest.approx(0.0006)
    assert r["rate_c_label"] == pytest.approx(0.008)
    assert r["c_vs_a"] == pytest.approx(32)
    assert near(r["low"], 0.035, 3) and near(r["high"], 0.102, 3)
    assert near(r["rate_c_true"], 0.0005, 4)
    assert r["hours"] == 4_000 and near(r["people"], 31)


def test_case3():
    r = calc_case3.results()
    assert near(r["per_day"], 1_267) and r["per_minute"] < 1
    assert near(r["hours"], 1_583) and near(r["people"], 12)
    assert near(r["wrong_now"], 5_320) and near(r["auto"], 23_560)
    assert near(r["wrong_auto"], 707) and near(r["wrong_human"], 2_022)
    assert near(r["wrong_new"], 2_728) and near(r["wrong_change"], 0.49, 2)
    assert near(r["saved_hours"], 982) and near(r["saved_people"], 7.6, 1)
    assert near(r["low"], 0.02, 3) and near(r["high"], 0.047, 3)
    assert near(r["urgent_limit"], 0.01, 3) and near(r["cost"], 65)
    assert round(r["tickets_two_years"], -5) == 900_000
    # review R2: the gain shrinks if people are good at easy tickets
    assert near(calc_case3.gain(0.14), 0.49, 2)
    assert near(calc_case3.gain(0.07), 0.18, 2)
    assert calc_case3.gain(0.03) == pytest.approx(0)


def test_case4():
    r = calc_case4.results()
    assert r["cause_sum"] == pytest.approx(1)
    assert r["late_rate"] == pytest.approx(0.18)
    assert near(r["papers"], 2_232) and near(r["avoided"], 937)
    assert near(r["late_rate_new"], 0.157, 3)
    assert round(r["money"], -2) == 37_500
    assert near(r["cross_rate_new"], 0.221, 3)
    assert 800 < r["group"] < 900 and near(r["cross_per_week"], 3_733)
    # review R5: more weeks do not replace more customers
    assert round(r["worth_4_weeks"], -1) == 470
    assert round(r["worth_12_weeks"], -1) == 490
    assert calc_case4.effective_size(50, 1e9, 0.1) <= 500


def test_case5():
    r = calc_case5.results()
    assert r["tokens_claim"] == 32_000 and r["tokens_all_bn"] == 960
    assert r["cost_all"] == 1_050_000 and r["cost_opened"] == 42_000
    assert r["limit_600"] < 0.005 and r["limit_3000"] < 0.001
    assert near(r["limit_600"], 0.005, 4)   # review R3: same rate
    assert r["hours_3000_at_1_min"] == 50
    assert r["share_opened"] == 0.04
    assert near(r["tokens_minute_90_days_m"], 7.4, 1)
    assert r["hours_saved"] == 160_000 and r["people"] == 100
    assert r["bad_1_in_200"] == 6_000


def test_case6():
    r = calc_case6.results()
    assert r["question_sum"] == pytest.approx(1)
    assert r["restricted"] == pytest.approx(288_000)
    assert r["all_chunks"] == 24_000_000 and near(r["all_gb"], 98)
    assert r["few_chunks"] == 180_000 and near(r["few_gb"], 0.7, 1)
    assert r["saved_hours"] == 1_000 and near(r["leak_limit"], 0.0075, 4)


def test_case7():
    r = calc_case7.results()
    assert near(r["bts_late"], 19.5, 1)
    assert near(r["bts_late_aircraft_share"], 0.42, 2)
    assert (r["chain40"], r["chain30"], r["saved"]) == (100, 60, 40)
    assert r["late15_40"] == 3 and r["late15_30"] == 2
    assert calc_case7.delay_chain(0, [10, 10]) == [0, 0, 0]
    assert calc_case7.delay_chain(25, []) == [25]
    assert calc_case7.delay_chain(25, [0, 30]) == [25, 25, 0]
    with pytest.raises(ValueError):
        calc_case7.delay_chain(-1, [10])


def test_case8():
    r = calc_case8.results()
    assert r["mix_sum"] == pytest.approx(1)
    assert near(r["search_minutes"], 3.2, 1)
    assert near(r["share_of_contact"], 0.38, 2)
    assert near(r["search_hours_day"], 487)
    assert r["order_hours_day"] == pytest.approx(90)
    assert r["product_hours_day"] == pytest.approx(90)
    assert r["order_hours_used"] == pytest.approx(54)
    assert r["order_contacts"] == 3_600
    assert near(r["product_share_low"], 0.2, 1)
    assert near(r["product_share_high"], 0.43, 2)
    assert r["hours_year"] == pytest.approx(13_500)
    assert r["money_year"] == pytest.approx(432_000)


def test_case9():
    r = calc_case9.results()
    assert r["per_hour"] == 375 and r["lag_hours"] == 4
    assert r["bad_now"] == 300 and r["bad_new"] == 75
    assert r["saved_month"] == 1_350 and r["money_month"] == 24_300
    assert r["saved_2_hours"] == 900 and r["money_2_hours"] == 16_200
    assert near(r["few_per_week_5_days"], 1.3, 1)
    assert r["test_drifts"] == 24
    # review R4: slow drifts are found late
    assert near(r["drift1_mean_h"], 2.8, 1) and r["drift1_in_1h"] < 0.1
    assert near(r["drift3_mean_h"], 1.2, 1) and r["drift3_in_1h"] < 0.7
    assert r["run8_points"] == 255 and near(r["run8_days"], 2.7, 1)
    assert near(r["scrap_month"], 3_024) and near(r["drift_share"], 0.6, 1)
    assert near(r["many_day"], 6.2, 1) and near(r["few_days_between"], 3.9, 1)


def test_control_chart():
    normal = [700, 702, 699, 701, 698, 700, 703, 697]
    assert first_alarm([], 700, 3) is None
    assert first_alarm(normal, 700, 3) is None
    assert first_alarm(normal + [701, 712], 700, 3) == (9, 1)
    drift = [701, 702, 703, 703, 704, 705, 706, 707]
    assert first_alarm(drift, 700, 3) == (7, 2)
    assert first_alarm([709], 700, 3) is None      # exactly 3 sigma
    assert first_alarm([700] * 20, 700, 3) is None
    gap = float("nan")                             # review R15
    assert first_alarm(normal + [gap] * 3, 700, 3) == (8, 0)
    with pytest.raises(ValueError):
        first_alarm([1.0], 1.0, 0)


def test_false_alarms_by_simulation():
    """Healthy process: rule 1 about 1 in 370, rule 2 after 255."""
    rng = random.Random(23)
    waits = []
    for _ in range(3_000):
        side, run, n = 0, 0, 0
        while run < 8:
            new = 1 if rng.random() < 0.5 else -1
            run = run + 1 if new == side else 1
            side, n = new, n + 1
        waits.append(n)
    assert sum(waits) / len(waits) == pytest.approx(255, rel=0.06)
    # review R11: neighbours with correlation 0.5 give far more runs
    waits = []
    for _ in range(1_500):
        x, side, run, n = rng.gauss(0, 1), 0, 0, 0
        while run < 8:
            x = 0.5 * x + 0.75 ** 0.5 * rng.gauss(0, 1)
            new = 1 if x > 0 else -1
            run = run + 1 if new == side else 1
            side, n = new, n + 1
        waits.append(n)
    assert sum(waits) / len(waits) < 60
    hits = sum(abs(rng.gauss(0, 1)) > 3 for _ in range(400_000))
    assert hits / 400_000 == pytest.approx(0.0027, rel=0.12)


def test_statistics():
    low, high = wilson(12, 200)
    assert low < 0.06 < high
    assert zero_fail_limit(300) < 3 / 300
    # cross-check with the arcsine formula
    from math import asin, sqrt
    h = 2 * asin(sqrt(0.28)) - 2 * asin(sqrt(0.221))
    other = 2 * ((1.95996 + 0.84162) / h) ** 2
    assert group_size(0.28, 0.221) == pytest.approx(other, rel=0.01)


DSN = os.environ.get("CH23_PG", "host=/tmp/pg23 port=5523 user=postgres")


def test_segments_sql():
    psycopg = pytest.importorskip("psycopg")
    try:
        con = psycopg.connect(DSN, connect_timeout=2)
    except psycopg.OperationalError:
        pytest.skip("no PostgreSQL server for this test")
    sql = (Path(__file__).parent / "response_segments.sql").read_text()
    with con, con.cursor() as cur:
        cur.execute("""CREATE TEMP TABLE emergency_calls (
            district text, priority int, received_at timestamptz,
            sent_at timestamptz, moving_at timestamptz,
            arrived_at timestamptz)""")
        t = "2026-10-01 10:00+00"
        rows = [("north", 1, 4, 6, 6 + d) for d in range(1, 11)]
        rows += [("south", 1, 2, 3, 8), ("south", 1, 2, 3, None),
                 ("south", 2, 50, 60, 90), ("empty", 1, 2, 3, None),
                 ("clock", 1, 2, 3, 10), ("clock", 1, 2, 9, 7)]
        for name, prio, sent, moving, arrived in rows:
            cur.execute(
                """INSERT INTO emergency_calls
                   SELECT %s, %s, t0, t0 + %s * interval '1 min',
                          t0 + %s * interval '1 min',
                          t0 + %s::int * interval '1 min'
                   FROM (SELECT %s::timestamptz AS t0) AS x""",
                (name, prio, sent, moving, arrived, t))
        cur.execute(sql)
        got = [tuple(None if v is None else
                     (v if isinstance(v, str) else float(v)) for v in row)
               for row in cur.fetchall()]
        # district, calls, no_arrival, bad_clock, send, leave, drive,
        # slow_send, slow_drive, p90
        assert got == [
            ("north", 10, 0, 0, 4.0, 2.0, 5.5, 4.0, 8.5, 15.1),
            ("clock", 2, 0, 1, 2.0, 4.0, 2.5, None, None, 9.7),
            ("south", 2, 1, 0, 2.0, 1.0, 5.0, None, None, 8.0),
            ("empty", 1, 1, 0, 2.0, 1.0, None, None, None, None)]
        con.rollback()
