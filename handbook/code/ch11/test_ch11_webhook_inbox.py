import json
import threading

import pytest

from webhook_inbox import (MAX_ATTEMPTS, apply_order_event, connect,
                           process_next, receive, signature)

SECRET = b"test-secret"
NOW = 1_800_000_000


def body(event_id="e1", order="A-1", status="shipped", version=2) -> bytes:
    return json.dumps({"id": event_id, "data": {
        "order_no": order, "status": status, "version": version}},
        ensure_ascii=False).encode()


def send(db, raw, now=NOW, sent_at=None, sig=None):
    sent_at = now if sent_at is None else sent_at
    sig = signature(SECRET, sent_at, raw) if sig is None else sig
    return receive(db, SECRET, raw, sent_at, sig, now)


@pytest.fixture
def db(tmp_path):
    conn = connect(str(tmp_path / "in.db"))
    yield conn
    conn.close()


def orders(db):
    return db.execute("SELECT * FROM orders ORDER BY 1").fetchall()


def test_same_event_ten_times_has_one_effect(db):
    calls = []

    def handler(conn, event):
        calls.append(event["id"])
        apply_order_event(conn, event)

    for _ in range(10):
        assert send(db, body()) == 200
    assert process_next(db, handler, NOW) == "done"
    assert process_next(db, handler, NOW) is None
    assert send(db, body()) == 200          # a late duplicate
    assert process_next(db, handler, NOW) is None
    assert calls == ["e1"]
    assert orders(db) == [("A-1", "shipped", 2)]


def test_old_event_does_not_overwrite_new_state(db):
    send(db, body("e2", status="delivered", version=3))
    process_next(db, apply_order_event, NOW)
    send(db, body("e1", status="shipped", version=2))
    assert process_next(db, apply_order_event, NOW) == "done"
    assert orders(db) == [("A-1", "delivered", 3)]


@pytest.mark.parametrize("raw", [b"", b"not json", b"[]", b"{}", b"7",
                                 b'{"id": null}', b'{"id": ""}',
                                 b'{"id": 5}', b"\xff\xfe",
                                 b'{"id": "\\ud800"}',
                                 '{"id": "e1"}'.encode("utf-16")])
def test_bad_body(db, raw):
    assert send(db, raw) == 400


def test_bad_signature_and_replay(db):
    raw = body()
    assert send(db, raw, sig="0" * 64) == 401
    assert send(db, raw, sig="ü") == 401
    good = signature(SECRET, NOW, raw)
    assert send(db, raw + b" ", sig=good, sent_at=NOW) == 401
    assert send(db, raw, sent_at=NOW - 301) == 401
    assert send(db, raw, sent_at=NOW + 301) == 401   # clock ahead
    assert send(db, raw, sent_at=NOW - 300) == 200


def test_failure_is_retried_then_dead_and_leaves_no_half_change(db):
    def broken(conn, event):
        apply_order_event(conn, event)
        raise RuntimeError("ERP is down")

    send(db, body())
    now, seen, waits = NOW, [], []
    for _ in range(MAX_ATTEMPTS):
        seen.append(process_next(db, broken, now))
        assert orders(db) == []
        nxt = db.execute("SELECT next_try_at FROM inbox").fetchone()[0]
        assert seen[-1] == "dead" or process_next(db, broken, now) is None
        waits.append(nxt - now)
        now = nxt
    assert seen == ["pending"] * 4 + ["dead"]
    assert waits[:4] == [60, 120, 240, 480]
    assert process_next(db, broken, now + 10**6) is None


def test_poison_event_does_not_block_others(db):
    def picky(conn, event):
        if event["id"] == "bad":
            raise ValueError("no")
        apply_order_event(conn, event)

    send(db, body("bad"))
    send(db, body("ok", order="Ä-2"), now=NOW + 1)
    assert process_next(db, picky, NOW + 1) == "pending"
    assert process_next(db, picky, NOW + 1) == "done"
    assert orders(db) == [("Ä-2", "shipped", 2)]


def test_concurrent_deliveries_and_workers(tmp_path):
    path = str(tmp_path / "c.db")
    connect(path).close()
    effects, codes, lock = [], [], threading.Lock()

    def handler(conn, event):
        apply_order_event(conn, event)
        with lock:
            effects.append(event["id"])

    def client():
        conn = connect(path)
        for i in range(20):
            code = send(conn, body(f"e{i}", order=f"A-{i}"))
            with lock:
                codes.append(code)
            process_next(conn, handler, NOW)
        while process_next(conn, handler, NOW):
            pass
        conn.close()

    threads = [threading.Thread(target=client) for _ in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert codes == [200] * 160
    assert sorted(effects) == sorted(f"e{i}" for i in range(20))


def test_event_that_kills_the_worker_becomes_dead(db):
    """The process dies in the handler, like an out-of-memory kill."""
    def killer(conn, event):
        apply_order_event(conn, event)
        if event["id"] == "e1":
            raise SystemExit

    send(db, body("e1"))
    send(db, body("e2", order="A-2"), now=NOW + 1)
    now, results = NOW + 1, []
    for _ in range(12):
        try:
            results.append(process_next(db, killer, now))
        except SystemExit:
            results.append("killed")
        now += 1000
    assert results.count("killed") == MAX_ATTEMPTS
    assert results[1] == "done"                    # e2 did not wait
    assert results[-1] is None
    rows = db.execute("SELECT event_id, status FROM inbox ORDER BY 1")
    assert rows.fetchall() == [("e1", "dead"), ("e2", "done")]
    assert orders(db) == [("A-2", "shipped", 2)]


def test_slow_worker_does_not_do_the_work_twice(tmp_path):
    """Worker 1 claims, then sleeps. Worker 2 finishes the event."""
    path = str(tmp_path / "s.db")
    one, two = connect(path), connect(path)
    calls = []

    def handler(conn, event):
        calls.append(event["id"])
        apply_order_event(conn, event)

    send(one, body())

    class Sleepy:                      # wakes up after its claim
        def __init__(self, conn):
            self.conn, self.commits = conn, 0

        def execute(self, sql, *args):
            result = self.conn.execute(sql, *args)
            if sql == "COMMIT":
                self.commits += 1
                if self.commits == 1:
                    assert process_next(two, handler, NOW + 100) == "done"
            return result

    assert process_next(Sleepy(one), handler, NOW) == "taken"
    assert calls == ["e1"]


def test_same_id_with_other_body_keeps_the_first(db):
    send(db, body("e1", status="shipped"))
    assert send(db, body("e1", status="lost")) == 200
    process_next(db, apply_order_event, NOW)
    assert orders(db) == [("A-1", "shipped", 2)]
