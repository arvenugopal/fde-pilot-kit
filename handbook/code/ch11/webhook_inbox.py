"""Idempotent webhook receiver with an inbox table (SQLite)."""
import hashlib
import hmac
import json
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager

MAX_AGE_S = 300
MAX_ATTEMPTS = 5

# [region schema]
SCHEMA = """
CREATE TABLE IF NOT EXISTS inbox (
  event_id    TEXT PRIMARY KEY,      -- the duplicate guard
  body        TEXT NOT NULL,
  received_at INTEGER NOT NULL,
  status      TEXT NOT NULL DEFAULT 'pending',  -- done, dead
  attempts    INTEGER NOT NULL DEFAULT 0,
  next_try_at INTEGER NOT NULL,
  last_error  TEXT
);
CREATE TABLE IF NOT EXISTS orders (
  order_no TEXT PRIMARY KEY,
  status   TEXT NOT NULL,
  version  INTEGER NOT NULL          -- set by the source system
);
"""
# [end schema]


def connect(path: str) -> sqlite3.Connection:
    # isolation_level=None: we write BEGIN and COMMIT ourselves.
    db = sqlite3.connect(path, isolation_level=None, timeout=30)
    db.executescript(SCHEMA)
    return db


# [region receive]
def signature(secret: bytes, sent_at: int, body: bytes) -> str:
    message = str(sent_at).encode() + b"." + body
    return hmac.new(secret, message, hashlib.sha256).hexdigest()


def receive(db: sqlite3.Connection, secret: bytes, body: bytes,
            sent_at: int, sig: str, now: int) -> int:
    """Check and store one delivery. Return the HTTP status code."""
    expected = signature(secret, sent_at, body)
    if not hmac.compare_digest(expected.encode(), sig.encode()):
        return 401
    if abs(now - sent_at) > MAX_AGE_S:
        return 401
    try:
        text = body.decode("utf-8")
        event_id = json.loads(text)["id"]
        event_id.encode("utf-8")         # refuses broken Unicode
    except (ValueError, KeyError, TypeError, AttributeError,
            RecursionError):
        return 400
    if not event_id:
        return 400
    db.execute(
        "INSERT INTO inbox (event_id, body, received_at, next_try_at)"
        " VALUES (?, ?, ?, ?) ON CONFLICT (event_id) DO NOTHING",
        (event_id, text, now, now))
    return 200        # also for a duplicate: we already have it
# [end receive]


# [region apply]
def apply_order_event(db: sqlite3.Connection, event: dict) -> None:
    """Write the new order state, unless we already have a newer one."""
    db.execute(
        "INSERT INTO orders (order_no, status, version)"
        " VALUES (:order_no, :status, :version)"
        " ON CONFLICT (order_no) DO UPDATE"
        " SET status = excluded.status, version = excluded.version"
        " WHERE excluded.version > orders.version",
        event["data"])
# [end apply]


# [region work]
@contextmanager
def transaction(db: sqlite3.Connection) -> Iterator[None]:
    db.execute("BEGIN IMMEDIATE")          # one writer at a time
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK")
        raise
    db.execute("COMMIT")


Handler = Callable[[sqlite3.Connection, dict], None]


def process_next(db: sqlite3.Connection, handler: Handler,
                 now: int) -> str | None:
    """Handle one event. Return its new status, or None if idle."""
    with transaction(db):            # step 1: claim it, save the count
        row = db.execute(
            "SELECT event_id, body, attempts FROM inbox"
            " WHERE status = 'pending' AND next_try_at <= ?"
            " ORDER BY next_try_at, received_at LIMIT 1",
            (now,)).fetchone()
        if row is None:
            return None
        event_id, body, attempts = row
        if attempts >= MAX_ATTEMPTS:       # every try killed a worker
            db.execute("UPDATE inbox SET status = 'dead'"
                       " WHERE event_id = ?", (event_id,))
            return "dead"
        attempts += 1
        db.execute("UPDATE inbox SET attempts = ?, next_try_at = ?"
                   " WHERE event_id = ?",     # wait 60 s, 120 s, ...
                   (attempts, now + 30 * 2 ** attempts, event_id))
    try:
        with transaction(db):        # step 2: "done" and the work
            mine = db.execute(
                "UPDATE inbox SET status = 'done' WHERE event_id = ?"
                " AND status = 'pending' AND attempts = ?",
                (event_id, attempts)).rowcount
            if not mine:             # we were slow, another took over
                return "taken"
            handler(db, json.loads(body))
        return "done"
    except Exception as exc:         # step 2 was undone completely
        status = "dead" if attempts >= MAX_ATTEMPTS else "pending"
        db.execute("UPDATE inbox SET status = ?, last_error = ?"
                   " WHERE event_id = ? AND attempts = ?",
                   (status, repr(exc), event_id, attempts))
        return status
# [end work]
