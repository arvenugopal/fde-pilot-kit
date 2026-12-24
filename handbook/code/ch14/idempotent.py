"""Run a tool with a side effect once per key, with clear limits."""
import secrets
import sqlite3
import time
from collections.abc import Callable


# [region runner]
class StillRunning(Exception):
    """Another worker has this step now. Try again later."""


class LeaseLost(Exception):
    """We were too slow, and another worker took the step.
    Both may have acted: a person must check."""


class ToolRunner:
    def __init__(self, db: sqlite3.Connection, lease_s: float = 120,
                 clock: Callable[[], float] = time.time) -> None:
        self._db, self._lease_s, self._clock = db, lease_s, clock
        db.execute("CREATE TABLE IF NOT EXISTS steps (key TEXT PRIMARY "
                   "KEY, owner TEXT, busy_until REAL, result TEXT)")

    def run(self, key: str, action: Callable[[str], str],
            lookup: Callable[[str], str | None]) -> str:
        """action(key) does the work and returns a text, for example a
        ticket number. lookup(key) asks the other system for this key."""
        me, now = secrets.token_hex(8), self._clock()
        new = self._write(
            "INSERT OR IGNORE INTO steps VALUES (?, ?, ?, NULL)",
            key, me, now + self._lease_s)
        if not new:
            result, = self._db.execute(
                "SELECT result FROM steps WHERE key = ?", (key,)).fetchone()
            if result is not None:
                return result  # done before: no second side effect
            if not self._write(
                    "UPDATE steps SET owner = ?, busy_until = ? WHERE key = ?"
                    " AND result IS NULL AND busy_until <= ?",
                    me, now + self._lease_s, key, now):
                raise StillRunning(key)
        try:
            # After a crash or a timeout: look before we act again.
            result = None if new else lookup(key)
            if result is None:
                result = action(key)
        except Exception:
            self._write("UPDATE steps SET busy_until = ? "
                        "WHERE key = ? AND owner = ? AND result IS NULL",
                        now, key, me)  # the next run may start at once
            raise
        if not self._write("UPDATE steps SET result = ? "
                           "WHERE key = ? AND owner = ? AND result IS NULL",
                           result, key, me):
            raise LeaseLost(key)
        return result

    def _write(self, sql: str, *values: object) -> bool:
        """One short transaction. True if it changed a row."""
        with self._db:
            return self._db.execute(sql, values).rowcount == 1
# [end runner]
