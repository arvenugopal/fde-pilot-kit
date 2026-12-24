"""Outbox pattern: save the change and the message in one transaction."""
import json
import sqlite3
from collections.abc import Callable

SCHEMA = """
CREATE TABLE IF NOT EXISTS sales_orders (
  order_no TEXT PRIMARY KEY, amount_cents INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS outbox (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic TEXT NOT NULL, key TEXT NOT NULL, payload TEXT NOT NULL,
  sent INTEGER NOT NULL DEFAULT 0);
"""


# [region outbox]
def place_order(db: sqlite3.Connection, order_no: str,
                amount_cents: int) -> None:
    with db:      # one transaction: both rows are saved, or none
        db.execute("INSERT INTO sales_orders VALUES (?, ?)",
                   (order_no, amount_cents))
        payload = {"order_no": order_no, "amount_cents": amount_cents}
        db.execute(
            "INSERT INTO outbox (topic, key, payload) VALUES (?, ?, ?)",
            ("order.placed", order_no, json.dumps(payload)))


def relay_once(db: sqlite3.Connection,
               publish: Callable[[int, str, str, str], None]) -> int:
    """Send unsent messages in order. Return how many were sent."""
    rows = db.execute("SELECT id, topic, key, payload FROM outbox"
                      " WHERE sent = 0 ORDER BY id LIMIT 100").fetchall()
    for row in rows:
        publish(*row)            # a crash after this line means ...
        with db:                 # ... this mark is lost: sent twice
            db.execute("UPDATE outbox SET sent = 1 WHERE id = ?",
                       (row[0],))
    return len(rows)
# [end outbox]
