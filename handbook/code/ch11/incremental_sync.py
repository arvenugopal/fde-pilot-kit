"""Incremental sync with a watermark (source API -> SQLite copy)."""
import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol


# [region types]
@dataclass(frozen=True)
class Row:
    id: str
    updated_at: int      # seconds since 1970, set by the source
    data: str


Cursor = tuple[int, str]        # (updated_at, id) of the last row


class Source(Protocol):
    def fetch(self, after: Cursor, limit: int) -> list[Row]:
        """Rows with (updated_at, id) > after, in that order."""


SCHEMA = """
CREATE TABLE IF NOT EXISTS copy (
  id TEXT PRIMARY KEY, updated_at INTEGER NOT NULL, data TEXT);
CREATE TABLE IF NOT EXISTS sync_state (
  name TEXT PRIMARY KEY, watermark INTEGER NOT NULL);
"""
# [end types]


# [region sync]
def sync(db: sqlite3.Connection, source: Source, now: int,
         overlap: int = 600, page_size: int = 500) -> int:
    """Copy new and changed rows. Return the number of rows read."""
    saved = db.execute("SELECT watermark FROM sync_state"
                       " WHERE name = 'orders'").fetchone()
    watermark = saved[0] if saved else 0
    # Start a little earlier than last time: this finds late rows.
    cursor: Cursor = (watermark - overlap, "")
    read = 0
    while page := source.fetch(cursor, page_size):
        last = page[-1]
        # A row from the "future" (wrong clock) must not move the mark.
        watermark = max(watermark, min(last.updated_at, now))
        with db:                  # page and watermark: one transaction
            db.executemany(
                "INSERT INTO copy VALUES (?, ?, ?)"
                " ON CONFLICT (id) DO UPDATE SET"
                " updated_at = excluded.updated_at,"
                " data = excluded.data",       # the source is right
                [(r.id, r.updated_at, r.data) for r in page])
            db.execute(
                "INSERT INTO sync_state VALUES ('orders', ?)"
                " ON CONFLICT (name) DO UPDATE"
                " SET watermark = excluded.watermark", (watermark,))
        cursor = (last.updated_at, last.id)
        read += len(page)
    return read
# [end sync]


# [region reconcile]
def reconcile(db: sqlite3.Connection,
              source_rows: Iterable[tuple[str, int]]) -> dict[str, set]:
    """Compare (id, updated_at) of all rows in source and copy."""
    there = dict(source_rows)
    here = dict(db.execute("SELECT id, updated_at FROM copy").fetchall())
    both = there.keys() & here.keys()
    return {"missing": there.keys() - here.keys(),
            "changed": {k for k in both if there[k] != here[k]},
            "deleted": here.keys() - there.keys()}
# [end reconcile]


# [region naive]
def naive_fetch_all(rows: list[Row], since: int, limit: int) -> list[Row]:
    """The common mistake: page by timestamp only, with '>'."""
    found: list[Row] = []
    while True:
        page = sorted((r for r in rows if r.updated_at > since),
                      key=lambda r: r.updated_at)[:limit]
        if not page:
            return found
        found += page
        since = page[-1].updated_at
# [end naive]


class FakeSource:
    """A source in memory, for the demo and the tests."""

    def __init__(self, rows: Iterable[Row] = ()) -> None:
        self.rows = {r.id: r for r in rows}

    def put(self, *rows: Row) -> None:
        self.rows |= {r.id: r for r in rows}

    def fetch(self, after: Cursor, limit: int) -> list[Row]:
        found = [r for r in self.rows.values()
                 if (r.updated_at, r.id) > after]
        return sorted(found, key=lambda r: (r.updated_at, r.id))[:limit]
