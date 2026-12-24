import threading
import uuid
from datetime import date, datetime, timezone

import psycopg
import pytest

from ch24_pg import region, server


@pytest.fixture(scope="module")
def dsn():
    with server() as value:
        yield value


@pytest.fixture
def pg(dsn):
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS jobs, refund, decision, order_line,"
                     " promo_plan, chunks, treats CASCADE")
        yield conn


def sql(conn, name, **values):
    return conn.execute(region("job_queue.sql", name), values)


@pytest.fixture
def jobs(pg):
    pg.execute(region("job_queue.sql", "table"))
    return pg


def add(conn, key, priority=1, tenant="t"):
    row = sql(conn, "add", tenant=tenant, key=key, input="s3://p",
              hash="h1", priority=priority).fetchone()
    return row and row[0]


def claim(conn):
    return sql(conn, "claim").fetchone()


def finish(conn, job, attempt):
    return sql(conn, "finish", id=job, attempt=attempt,
               result="r").fetchone()


def fail(conn, job, attempt, permanent=False, wait_s=0):
    return sql(conn, "fail", id=job, attempt=attempt, permanent=permanent,
               wait_s=wait_s, error="x").fetchone()


def wake_all(conn):
    conn.execute("UPDATE jobs SET run_after = now() - interval '1 s'"
                 " WHERE state = 'delayed'")
    sql(conn, "wake")


def silent(conn, job):
    conn.execute("UPDATE jobs SET lease_until = now() - interval '1 s'"
                 " WHERE id = %s", (job,))
    sql(conn, "rescue")


def state(conn, job):
    return conn.execute("SELECT state, attempts FROM jobs WHERE id = %s",
                        (job,)).fetchone()


def test_empty_queue(jobs):
    assert claim(jobs) is None


def test_same_request_key_makes_one_job(jobs):
    assert add(jobs, "a") is not None
    assert add(jobs, "a") is None
    assert add(jobs, "a", tenant="other") is not None
    assert jobs.execute("SELECT count(*) FROM jobs").fetchone() == (2,)


def test_repeated_key_finds_old_job_or_conflict(jobs):
    job = add(jobs, "a")
    assert add(jobs, "a") is None
    find = sql(jobs, "find", tenant="t", key="a", hash="h1").fetchone()
    assert find == (job, True)
    other = sql(jobs, "find", tenant="t", key="a", hash="h2").fetchone()
    assert other == (job, False)                     # the API says 409
    assert sql(jobs, "find", tenant="x", key="a",
               hash="h1").fetchone() is None


def test_happy_path_and_double_finish(jobs):
    job = add(jobs, "a")
    assert claim(jobs)[:2] == (job, 1)
    assert claim(jobs) is None
    assert finish(jobs, job, 1) == (job,)
    assert finish(jobs, job, 1) is None


def test_old_worker_cannot_write_after_takeover(jobs):
    job = add(jobs, "a")
    claim(jobs)
    silent(jobs, job)
    assert claim(jobs) is None                       # a short wait first
    wake_all(jobs)
    assert claim(jobs)[:2] == (job, 2)
    assert finish(jobs, job, 1) is None              # the old worker
    assert fail(jobs, job, 1) is None
    assert sql(jobs, "heartbeat", id=job, attempt=1).fetchone() is None
    assert sql(jobs, "heartbeat", id=job, attempt=2).fetchone() == (job,)
    assert finish(jobs, job, 2) == (job,)


def test_priority_with_ageing(jobs):
    bulk_old, bulk_new = add(jobs, "old", 2), add(jobs, "new", 2)
    urgent = add(jobs, "urgent", 0)
    jobs.execute("UPDATE jobs SET sort_at = sort_at - interval '241 min'"
                 " WHERE id = %s", (bulk_old,))
    assert [claim(jobs)[0] for _ in range(3)] == [bulk_old, urgent,
                                                  bulk_new]


def test_urgent_passes_bulk_that_waited_three_hours(jobs):
    bulk = add(jobs, "bulk", 2)
    jobs.execute("UPDATE jobs SET sort_at = sort_at - interval '3 h'")
    urgent = add(jobs, "urgent", 0)
    assert [claim(jobs)[0], claim(jobs)[0]] == [urgent, bulk]


def test_cancel_reaches_the_worker_at_the_next_heartbeat(jobs):
    job = add(jobs, "a")
    claim(jobs)
    jobs.execute("UPDATE jobs SET state = 'cancelled'")
    assert sql(jobs, "heartbeat", id=job, attempt=1).fetchone() is None
    assert finish(jobs, job, 1) is None


def test_retry_waits_then_dead(jobs):
    job = add(jobs, "a")
    claim(jobs)
    assert fail(jobs, job, 1, wait_s=60) == ("delayed",)
    sql(jobs, "wake")
    assert claim(jobs) is None                       # must wait
    for attempt in range(2, 6):
        wake_all(jobs)
        assert claim(jobs)[1] == attempt
        wanted = "dead" if attempt == 5 else "delayed"
        assert fail(jobs, job, attempt, wait_s=60) == (wanted,)
    assert claim(jobs) is None


def test_permanent_error_is_dead_at_once(jobs):
    job = add(jobs, "a")
    claim(jobs)
    assert fail(jobs, job, 1, permanent=True) == ("dead",)


def test_job_that_kills_every_worker_ends_as_dead(jobs):
    job = add(jobs, "a")
    for _ in range(5):
        assert claim(jobs) is not None
        silent(jobs, job)
        wake_all(jobs)
    assert state(jobs, job) == ("dead", 5)


def test_delayed_jobs_do_not_slow_down_the_claim(jobs):
    jobs.execute("""
        INSERT INTO jobs (tenant, request_key, input_hash, input_ref,
                          state, sort_at, run_after)
        SELECT 't', g::text, 'h', 'x',
               CASE WHEN g <= 20000 THEN 'delayed' ELSE 'waiting' END,
               now() + g * interval '1 ms',
               CASE WHEN g <= 20000 THEN now() + interval '1 h' END
        FROM generate_series(1, 21000) g""")
    jobs.execute("ANALYZE jobs")
    plan = jobs.execute("EXPLAIN (ANALYZE) "
                        + region("job_queue.sql", "claim")).fetchall()
    text = "\n".join(row[0] for row in plan)
    assert "jobs_waiting" in text
    assert "Rows Removed by Filter" not in text


def test_rescue_leaves_healthy_jobs_alone(jobs):
    job = add(jobs, "a")
    claim(jobs)
    sql(jobs, "rescue")
    assert state(jobs, job) == ("running", 1)


def test_many_workers_never_share_a_job(jobs, dsn):
    for i in range(200):
        add(jobs, f"k{i}")
    seen, lock = [], threading.Lock()

    def work():
        with psycopg.connect(dsn, autocommit=True) as conn:
            while (got := claim(conn)) is not None:
                with lock:
                    seen.append(got[0])
                assert finish(conn, got[0], got[1])

    threads = [threading.Thread(target=work) for _ in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    left = jobs.execute("SELECT count(*) FROM jobs WHERE state <> 'done'")
    assert left.fetchone() == (0,)
    assert len(seen) == len(set(seen)) == 200


# ---------- case 1: refunds ----------
@pytest.fixture
def shop(pg):
    pg.execute(region("refund.sql", "tables"))
    pg.execute("INSERT INTO order_line VALUES ('L1', 'anna', 6200)")
    return pg


def decision(conn, cents, result="allow", rules="v2", minutes=60):
    new = uuid.uuid4()
    conn.execute("INSERT INTO decision VALUES (%s, 'L1', %s, %s, %s,"
                 " now() + %s * interval '1 min')",
                 (new, result, cents, rules, minutes))
    return new


def refund(conn, chosen, customer="anna"):
    return conn.execute(region("refund.sql", "refund"), {
        "decision": chosen, "customer_from_login": customer,
        "rules_today": "v2"}).fetchone()


def refund_rows(conn):
    return conn.execute("SELECT count(*) FROM refund").fetchone()[0]


def test_same_decision_pays_once(shop):
    chosen = decision(shop, 6200)
    assert refund(shop, chosen) == (6200,)
    assert refund(shop, chosen) is None
    assert refund_rows(shop) == 1


def test_only_own_fresh_allowed_decisions_count(shop):
    assert refund(shop, decision(shop, 6200), "ben") is None
    assert refund(shop, decision(shop, 6200, result="person")) is None
    assert refund(shop, decision(shop, 6200, result="refuse")) is None
    assert refund(shop, decision(shop, 6200, rules="v1")) is None
    assert refund(shop, decision(shop, 6200, minutes=-1)) is None
    assert refund(shop, uuid.uuid4()) is None
    assert refund_rows(shop) == 0


def test_two_decisions_cannot_pay_too_much(shop):
    assert refund(shop, decision(shop, 4000)) == (4000,)
    with pytest.raises(psycopg.errors.CheckViolation):
        refund(shop, decision(shop, 4000))
    assert refund_rows(shop) == 1
    assert refund(shop, decision(shop, 2200)) == (6200,)


def test_failed_payment_gives_the_amount_back_once(shop):
    chosen = decision(shop, 6200)
    refund(shop, chosen)
    back = region("refund.sql", "give_back")
    assert shop.execute(back, {"decision": chosen}).fetchone() == (0,)
    assert shop.execute(back, {"decision": chosen}).fetchone() is None
    assert refund(shop, decision(shop, 6200)) == (6200,)
    shop.execute("UPDATE refund SET state = 'paid' WHERE state = 'created'")
    paid = shop.execute("SELECT decision_id FROM refund WHERE state = 'paid'")
    assert shop.execute(back, {"decision": paid.fetchone()[0]}
                        ).fetchone() is None


def test_parallel_refunds_cannot_pay_too_much(shop, dsn):
    results = []
    chosen = [decision(shop, 6200) for _ in range(6)]

    def pay(one):
        with psycopg.connect(dsn, autocommit=True) as conn:
            try:
                results.append(refund(conn, one))
            except psycopg.errors.CheckViolation:
                results.append("blocked")

    threads = [threading.Thread(target=pay, args=(c,)) for c in chosen]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sorted(map(str, results)) == ["(6200,)"] + ["blocked"] * 5


# ---------- case 5: what did we know then? ----------
def test_asof_uses_only_old_versions(pg):
    pg.execute(region("asof.sql", "setup"))
    day = date(2026, 12, 12)
    rows = [("drill", day, 10, "2026-11-20"), ("drill", day, 25,
            "2026-12-01"), ("drill", day, 40, "2026-12-11"),
            ("paint", day, 15, "2026-12-11")]
    for row in rows:
        pg.execute("INSERT INTO promo_plan (item, day, discount, known_at)"
                   " VALUES (%s,%s,%s,%s)", row)

    def known(when):
        return pg.execute(region("asof.sql", "asof"),
                          {"forecast_time": when}).fetchall()

    utc = timezone.utc
    assert known(datetime(2026, 12, 5, tzinfo=utc)) == [("drill", day, 25)]
    assert known(datetime(2026, 12, 20, tzinfo=utc)) == [
        ("drill", day, 40), ("paint", day, 15)]
    assert known(datetime(2026, 1, 1, tzinfo=utc)) == []
    # two versions at the same moment: the one that was loaded later wins
    for discount in (30, 0):
        pg.execute("INSERT INTO promo_plan (item, day, discount, known_at)"
                   " VALUES ('drill', %s, %s, '2026-12-12')",
                   (day, discount))
    assert known(datetime(2026, 12, 20, tzinfo=utc))[0] == ("drill", day, 0)


# ---------- case 2: only patients that this doctor treats now ----------
def test_rights_are_checked_live(pg):
    pg.execute(region("rights.sql", "setup"))
    pg.execute("INSERT INTO chunks VALUES"
               " (1, 'd1', 7, '2026-12-01', 'a', false),"
               " (2, 'd2', 7, '2026-12-20', 'b', false),"
               " (3, 'd3', 8, '2026-12-20', 'c', false),"
               " (4, 'd4', 7, '2026-12-21', 'secret', true)")

    def read(user, patient, sensitive=False):
        return [r[2] for r in pg.execute(
            region("rights.sql", "rights"),
            {"user_from_login": user, "open_patient": patient,
             "may_see_sensitive": sensitive})]

    assert read("anna", 7) == []                     # no treatment at all
    now = "INSERT INTO treats VALUES (%s, %s, now() + %s, now() + %s)"
    pg.execute(now, ("anna", 7, "-2 h", "8 h"))
    pg.execute(now, ("anna", 7, "-1 h", "9 h"))      # two entries, one row
    pg.execute(now, ("ben", 7, "-9 h", "-1 min"))    # ended a minute ago
    pg.execute(now, ("eva", 7, "1 h", None))         # starts in an hour
    pg.execute(now, ("carl", 7, "-1 h", None))       # in the ward, no end
    assert read("anna", 7) == read("carl", 7) == ["b", "a"]
    assert read("carl", 7, sensitive=True) == ["secret", "b", "a"]
    assert read("anna", 8) == [] and read("ben", 7) == []
    assert read("eva", 7) == []
    pg.execute("DELETE FROM treats WHERE user_id = 'anna'")
    assert read("anna", 7) == []
