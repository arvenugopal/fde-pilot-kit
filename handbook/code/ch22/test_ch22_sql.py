"""Runs every SQL region of the chapter on a real PostgreSQL server."""
import random
from datetime import date, datetime, timedelta, timezone

import psycopg
import pytest

from make_outputs import results, slow_query_plans
from pgtools import HERE, as_table, fresh, query, region


def rows(pg, file, name="solution"):
    fresh(pg, file)
    return query(pg, file, name)[1]


def test_printed_outputs_are_current(pg):
    for name, text in results(pg).items():
        assert (HERE / name).read_text() == text, name


def test_p01_repeat_buyers(pg):
    assert rows(pg, "p01_repeat_buyers.sql") == [(7, 2)]
    assert rows(pg, "p01_repeat_buyers.sql", "trap") == [
        (7, 2), (8, 2), (9, 2), (None, 2)]


def test_p02_nulls(pg):
    assert rows(pg, "p02_nulls.sql") == [(2, 3, 10, 5)]
    assert rows(pg, "p02_nulls.sql", "trap") == []
    assert rows(pg, "p02_nulls.sql", "anti") == [(12,)]


def test_p03_latest(pg):
    a = rows(pg, "p03_latest.sql")
    assert a == rows(pg, "p03_latest.sql", "distinct_on")
    assert [r[:2] for r in a] == [("S-1", "in transit"),
                                  ("S-2", "in transit"),
                                  ("S-3", "in transit")]
    trap = rows(pg, "p03_latest.sql", "trap")
    assert [r[0] for r in trap] == ["S-1", "S-2", "S-2", "S-3"]
    sql = region("p03_latest.sql", "solution")
    bad = pg.execute(sql.replace(" NULLS LAST", "")).fetchall()
    assert bad[2] == ("S-3", "packed", None)     # NULL counts as newest


def test_p04_duplicates(pg):
    file = "p04_duplicates.sql"
    assert rows(pg, file, "find") == [("ana@acme.example", 2, [2, 1])]
    fresh(pg, file)
    with pytest.raises(psycopg.errors.UniqueViolation):
        pg.execute(region(file, "prevent"))
    assert query(pg, file, "delete")[1] == [(1, "Ana K.")]
    left = pg.execute("SELECT id FROM contacts ORDER BY id").fetchall()
    assert [r[0] for r in left] == [2, 3, 4, 5, 6, 7]
    pg.execute(region(file, "prevent"))
    with pytest.raises(psycopg.errors.UniqueViolation):
        pg.execute("INSERT INTO contacts VALUES (9, ' BO@acme.example')")
    assert query(pg, file, "delete")[1] == []       # safe to repeat


def test_p04_without_the_filter_real_people_are_deleted(pg):
    file = "p04_duplicates.sql"
    names = {}
    for case, line in (("none", ""), ("null", "WHERE email IS NOT NULL")):
        fresh(pg, file)
        sql = region(file, "delete")
        bad = sql.replace("WHERE trim(email) <> ''", line)
        assert bad != sql
        names[case] = {r[1] for r in pg.execute(bad).fetchall()}
    assert names["none"] == {"Ana K.", "Chen", "Emil"}
    assert names["null"] == {"Ana K.", "Emil"}      # '' is not NULL


def test_p05_running_total(pg):
    got = rows(pg, "p05_running_total.sql")
    assert [r[3] for r in got] == [100, 150, 120, 200]
    assert [r[4] for r in got] == [100, 120, 120, 200]
    assert [r[5] for r in got] == [100, 120, 120, 80]


def test_p06_top_n(pg):
    got = rows(pg, "p06_top_n.sql")
    assert [(r[1], r[4], r[5]) for r in got] == [
        ("drill", 1, 1), ("hammer", 2, 2), ("saw", 2, 2),
        ("paint", 1, 1), ("brush", 2, 2)]


def test_p06_qualify_runs_in_duckdb_but_not_in_postgresql(pg):
    duckdb = pytest.importorskip("duckdb")
    db = duckdb.connect()
    db.execute(region("p06_top_n.sql", "setup"))
    got = db.execute(region("p06_top_n.sql", "qualify")).fetchall()
    assert [r[1] for r in got] == ["drill", "hammer", "saw", "paint",
                                   "brush"]
    fresh(pg, "p06_top_n.sql")
    with pytest.raises(psycopg.errors.SyntaxError):
        query(pg, "p06_top_n.sql", "qualify")


def test_p06_three_meanings_of_top_two(pg):
    fresh(pg, "p06_top_n.sql")
    pg.execute("TRUNCATE sales")
    pg.execute("INSERT INTO sales VALUES ('x', 'a', 900), ('x', 'b', 900),"
               " ('x', 'c', 700), ('x', 'd', 300)")
    sql = region("p06_top_n.sql", "solution")
    n = {k: len(pg.execute(sql.replace("WHERE rank <=", f"WHERE {k} <="))
                .fetchall()) for k in ("row_number", "rank", "dense_rank")}
    assert n == {"row_number": 2, "rank": 2, "dense_rank": 3}


def test_p07_fan_out(pg):
    assert rows(pg, "p07_fan_out.sql", "trap") == [
        (1, 220, 200), (2, 100, 100), (3, None, None)]
    assert rows(pg, "p07_fan_out.sql") == [
        (1, 100, 100), (2, 100, 100), (3, 10, 0)]


def test_p08_return_rate(pg):
    file = "p08_return_rate.sql"
    got = rows(pg, file)
    assert [(r[0], r[1], r[2], r[4]) for r in got] == [
        (1, 10, 4, False), (5, 5, 2, False), (3, 1, 1, True)]
    assert [r[0] for r in rows(pg, file, "trap")] == [3]
    assert [r[0] for r in rows(pg, file, "trap2")] == [1, 3, 4, 5]
    # exactly 30 % (customer 2) is not "over 30 %"
    n = pg.execute("SELECT count(*), count(r.order_id) FROM orders o"
                   " LEFT JOIN returns r USING (order_id)"
                   " WHERE customer_id = 2").fetchone()
    assert n == (10, 3)


def test_p08_live_form_and_the_now_trap(pg):
    """now() is a timestamptz: the border moves without an error."""
    file = "p08_return_rate.sql"
    sql = region(file, "solution")
    fixed = "timestamp '2026-12-23'"
    now = "timestamptz '2026-12-23 09:00+00'"          # stands for now()
    assert sql.count(fixed) == 1 and "live: VALUES (now()" in sql
    fresh(pg, file)
    good = pg.execute(sql.replace(
        fixed, f"{now} AT TIME ZONE 'Europe/Berlin'")).fetchall()
    assert [r[0] for r in good] == [1, 5, 3]
    for wrong in (now, "DATE '2026-12-23'"):    # like current_date
        trap = pg.execute(sql.replace(fixed, wrong)).fetchall()
        assert sorted(r[0] for r in trap) == [1, 3, 6]
        assert [r[3] for r in trap if r[0] == 6] == [100]
    live = sql.replace(fixed, "now() AT TIME ZONE 'Europe/Berlin'")
    pg.execute(live)                                    # it runs


@pytest.mark.parametrize("zone", ["UTC", "Europe/Berlin", "Asia/Tokyo",
                                  "America/Los_Angeles"])
def test_p08_solution_does_not_depend_on_the_session_zone(pg, zone):
    fresh(pg, "p08_return_rate.sql")
    pg.execute(f"SET TIME ZONE '{zone}'")
    got = query(pg, "p08_return_rate.sql", "solution")[1]
    assert [r[0] for r in got] == [1, 5, 3]


def test_p08_empty_tables(pg):
    fresh(pg, "p08_return_rate.sql")
    pg.execute("TRUNCATE orders, returns")
    assert query(pg, "p08_return_rate.sql", "solution")[1] == []


def test_p09_streaks(pg):
    assert rows(pg, "p09_streaks.sql") == [
        (1, date(2026, 12, 1), date(2026, 12, 3), 3),
        (2, date(2026, 12, 30), date(2027, 1, 2), 4)]


def test_p09_without_distinct_the_streak_jumps_the_gap(pg):
    fresh(pg, "p09_streaks.sql")
    sql = region("p09_streaks.sql", "solution")
    bad = pg.execute(sql.replace("SELECT DISTINCT user_id, login_at",
                                 "SELECT user_id, login_at")).fetchall()
    assert bad[0][:3] == (1, date(2026, 12, 1), date(2026, 12, 5))


def sessions_in_python(clicks):
    """Slow reference: sort, then cut where the gap is too long."""
    found = {}
    for user in sorted({u for u, _ in clicks}):
        number, last = 0, None
        for at in sorted(a for u, a in clicks if u == user):
            if last is None or at - last > timedelta(minutes=30):
                number += 1
            last = at
            found[user, number] = found.get((user, number), 0) + 1
    return [(u, n, c) for (u, n), c in found.items()]


def test_p10_equal_times_in_postgresql_and_duckdb(pg):
    duckdb = pytest.importorskip("duckdb")
    duck = duckdb.connect()
    sql = region("p10_sessions.sql", "solution")
    rnd, start = random.Random(5), datetime(2026, 12, 1, tzinfo=timezone.utc)
    fresh(pg, "p10_sessions.sql")
    duck.execute("CREATE TABLE clicks (user_id int, clicked_at timestamptz)")
    for _ in range(15):
        clicks = [(rnd.randint(1, 60), start + timedelta(
            minutes=10 * rnd.randint(0, 60))) for _ in range(900)]
        want = sessions_in_python(clicks)
        for db in (pg, duck):
            db.execute("DELETE FROM clicks")
        with pg.cursor() as cur:
            cur.executemany("INSERT INTO clicks VALUES (%s, %s)", clicks)
        values = ", ".join(f"({u}, '{at.isoformat()}')" for u, at in clicks)
        duck.execute(f"INSERT INTO clicks VALUES {values}")
        for db in (pg, duck):
            got = db.execute(sql).fetchall()
            assert [(r[0], r[1], r[4]) for r in got] == want


def test_p10_sessions(pg):
    got = rows(pg, "p10_sessions.sql")
    assert [(r[0], r[1], r[4]) for r in got] == [
        (1, 1, 3), (1, 2, 1), (2, 1, 2)]


def test_p11_funnel(pg):
    assert rows(pg, "p11_funnel.sql", "trap") == [(5, 3, 3)]
    assert [r[:2] for r in rows(pg, "p11_funnel.sql")] == [
        ("visit", 5), ("cart", 3), ("buy", 1)]
    pg.execute("TRUNCATE events")
    assert query(pg, "p11_funnel.sql", "solution")[1][2] == (
        "buy", 0, None, None)


def test_p12_retention(pg):
    got = {(r[0], r[2]): r[3] for r in rows(pg, "p12_retention.sql")}
    assert got[("2026-09", 1)] == 67 and got[("2026-09", 2)] == 33
    assert got[("2026-10", 1)] == 50 and got[("2026-10", 2)] is None
    assert got[("2026-11", 1)] is None and len(got) == 9


def test_p13_time_zones(pg):
    file = "p13_time_zones.sql"
    assert [r[2] for r in rows(pg, file)] == [[1], [2, 3, 4], [5]]
    assert [r[0] for r in rows(pg, file, "range")] == [2, 3, 4]
    assert rows(pg, file, "length") == [(25,)]
    assert [r[2] for r in rows(pg, file, "trap")] == [[1, 2], [3, 4, 5]]
    fresh(pg, file)                       # result must not depend on
    pg.execute("SET TIME ZONE 'Asia/Tokyo'")       # the session zone
    assert [r[2] for r in query(pg, file, "solution")[1]] == [
        [1], [2, 3, 4], [5]]


def test_p13_abbreviation_ignores_summer_time(pg):
    row = pg.execute(
        "SELECT x AT TIME ZONE 'Europe/Berlin' - x AT TIME ZONE 'CET'"
        " FROM (VALUES (timestamptz '2026-07-01 12:00+00')) t (x)")
    assert row.fetchone()[0].total_seconds() == 3600


def test_p13_cet_is_also_a_full_zone_name(pg):
    pg.execute("SET TIME ZONE 'CET'")
    row = pg.execute("SELECT (timestamptz '2026-07-01 12:00+00')::text")
    assert row.fetchone()[0] == "2026-07-01 14:00:00+02"
    pg.execute("SET TIME ZONE 'UTC'")


def test_p08_table_in_the_text(pg):
    fresh(pg, "p08_return_rate.sql")
    got = pg.execute(
        "SELECT customer_id, count(*) FILTER (WHERE inside),"
        " count(*) FILTER (WHERE inside AND back) FROM ("
        " SELECT customer_id,"
        " ordered_at >= '2026-07-01 00:00 Europe/Berlin'"
        " AND ordered_at < '2026-10-01 00:00 Europe/Berlin' AS inside,"
        " order_id IN (SELECT order_id FROM returns) AS back"
        " FROM orders) t GROUP BY 1 ORDER BY 1").fetchall()
    assert got == [(1, 10, 4), (2, 10, 3), (3, 1, 1), (4, 6, 1),
                   (5, 5, 2), (6, 0, 0)]


def test_p14_percentiles(pg):
    got = {r[0]: r[1:] for r in rows(pg, "p14_percentiles.sql")}
    assert float(got["busy"][3]) == 285.25 and got["busy"][4] == 195
    assert float(got["ALL"][3]) == 1909.75
    average_of_p95 = (float(got["busy"][3]) + float(got["quiet"][3])) / 2
    assert average_of_p95 == 2044.875      # not the real 1909.75


def test_p15_pivot(pg):
    assert rows(pg, "p15_pivot.sql") == [
        ("2026-10", 1, 2, 0, 3), ("2026-11", 0, 1, 1, 2)]
    assert rows(pg, "p15_pivot.sql", "portable") == [
        ("2026-10", 1, 2, 0, 3), ("2026-11", 0, 1, 1, 2)]


def test_p16_plans(pg):
    plans = slow_query_plans(pg)
    before, index_only, fast = plans.values()
    assert before.startswith("Seq Scan on big_orders")
    assert "created_at) = '2026-10-05'" in index_only
    assert "Rows Removed by Filter: 49861" in index_only
    assert fast.startswith("Index Scan using orders_status_created")
    assert "Filter" not in fast
    file = "p16_slow_query.sql"
    a, b = query(pg, file, "slow")[1], query(pg, file, "fast")[1]
    assert sorted(a) == sorted(b) and len(a) == 139


def test_p16_expression_index_without_changing_the_query(pg):
    file = "p16_slow_query.sql"
    fresh(pg, file)
    pg.execute(region(file, "expression"))
    pg.execute("ANALYZE big_orders")
    plan = "\n".join(r[0] for r in pg.execute(
        "EXPLAIN " + region(file, "slow")).fetchall())
    assert "Index Cond" in plan and "date(created_at) =" in plan
    assert "Filter" not in plan and "Seq Scan" not in plan
    pg.execute("CREATE TABLE z (status text, created_at timestamptz)")
    with pytest.raises(psycopg.errors.InvalidObjectDefinition,
                       match="IMMUTABLE"):
        pg.execute("CREATE INDEX ON z (status, date(created_at))")


def test_p16_explain_analyze_delete_with_rollback(pg):
    pg.execute("CREATE TABLE t AS SELECT 1 AS id")
    pg.execute("BEGIN")
    pg.execute("EXPLAIN ANALYZE DELETE FROM t")
    pg.execute("ROLLBACK")
    assert pg.execute("SELECT count(*) FROM t").fetchone() == (1,)
    pg.execute("EXPLAIN ANALYZE DELETE FROM t")
    assert pg.execute("SELECT count(*) FROM t").fetchone() == (0,)


def test_p17_between_matches_two_versions(pg):
    file = "p17_model.sql"
    fresh(pg, file)
    bad = region(file, "rows").replace(
        "o.day >= d.valid_from AND o.day < d.valid_to",
        "o.day BETWEEN d.valid_from AND d.valid_to")
    with pytest.raises(psycopg.errors.UniqueViolation):
        pg.execute(bad)
    fresh(pg, file)
    pg.execute(region(file, "rows"))
    n = pg.execute(
        "SELECT f.order_id, count(*) FROM fact_order_line f"
        " JOIN dim_customer d ON d.customer_id = 'C-7'"
        " AND f.order_day BETWEEN d.valid_from AND d.valid_to"
        " GROUP BY 1 ORDER BY 1").fetchall()
    assert n == [(501, 1), (502, 2)]


def test_p17_model(pg):
    fresh(pg, "p17_model.sql")
    pg.execute(region("p17_model.sql", "rows"))
    got = query(pg, "p17_model.sql", "solution")[1]
    assert [(r[0], float(r[2])) for r in got] == [
        ("Dresden", 25.0), ("Mannheim", 40.0)]


def test_as_table_empty():
    assert as_table(["a"], []) == "a\n-\n(no rows)\n"
