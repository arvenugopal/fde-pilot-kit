import sqlite3

import pytest

from outbox import SCHEMA, place_order, relay_once


@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    return conn


def test_order_and_message_are_saved_together(db):
    place_order(db, "A-1", 500)
    with pytest.raises(sqlite3.IntegrityError):
        place_order(db, "A-1", 500)
    assert db.execute("SELECT count(*) FROM outbox").fetchone() == (1,)


def test_no_message_when_second_insert_fails(db):
    db.execute("DROP TABLE outbox")
    with pytest.raises(sqlite3.OperationalError):
        place_order(db, "A-1", 500)
    n = db.execute("SELECT count(*) FROM sales_orders").fetchone()
    assert n == (0,)


def test_relay_sends_in_order_and_once(db):
    sent = []
    for i in range(3):
        place_order(db, f"A-{i}", i)
    assert relay_once(db, lambda *m: sent.append(m[2])) == 3
    assert relay_once(db, lambda *m: sent.append(m[2])) == 0
    assert sent == ["A-0", "A-1", "A-2"]


def test_crash_after_publish_sends_twice_with_same_id(db):
    sent = []

    def publish_then_crash(*message):
        sent.append(message[0])
        raise ConnectionError("process died")

    place_order(db, "A-1", 500)
    with pytest.raises(ConnectionError):
        relay_once(db, publish_then_crash)
    relay_once(db, lambda *m: sent.append(m[0]))
    assert sent == [1, 1]      # same id, so the inbox can drop one
