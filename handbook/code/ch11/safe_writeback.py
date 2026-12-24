"""Safe write-back for an agent: propose, approve, execute, undo."""
import sqlite3
from datetime import date, datetime, timedelta, timezone
from typing import Protocol


# [region contract]
class Erp(Protocol):
    def customer(self, order_no: str) -> str | None:
        """Return our customer key, or None if there is no such order."""

    def read(self, order_no: str, field: str) -> tuple[str, int]:
        """Return (value, version). The version grows on each change."""

    def write(self, order_no: str, field: str, value: str,
              if_version: int) -> None:
        """Write only if the version is still if_version."""


class VersionConflict(Exception):
    pass


SCHEMA = """
CREATE TABLE change (
  id INTEGER PRIMARY KEY, order_no TEXT NOT NULL, field TEXT NOT NULL,
  old_value TEXT NOT NULL, old_version INTEGER NOT NULL,
  new_value TEXT NOT NULL, reason TEXT NOT NULL,
  proposed_by TEXT NOT NULL, approved_by TEXT,
  status TEXT NOT NULL DEFAULT 'proposed');
CREATE TABLE audit (                -- only ever INSERT into this table
  at INTEGER NOT NULL, change_id INTEGER NOT NULL,
  actor TEXT NOT NULL, event TEXT NOT NULL);
"""
# [end contract]


# [region checks]
def check_date(value: str, today: date) -> str | None:
    """Return what is wrong with the new value, or None."""
    try:
        day = date.fromisoformat(value)
    except ValueError:
        return "not a date"
    if day.isoformat() != value:
        return "use the form 2026-12-31"
    if not today <= day <= today + timedelta(days=180):
        return "must be between today and 180 days from now"
    return None


def check_note(value: str, today: date) -> str | None:
    return None if len(value) <= 200 else "longer than 200 characters"


# The allowlist: only these fields, each with its own check. No price.
CHECKS = {"requested_date": check_date, "delivery_note": check_note}
# [end checks]


class ChangeService:
    def __init__(self, db: sqlite3.Connection, erp: Erp, clock) -> None:
        self.db, self.erp, self.clock = db, erp, clock

    def today(self) -> date:
        return datetime.fromtimestamp(self.clock(), timezone.utc).date()

    def _log(self, change_id: int, actor: str, event: str) -> None:
        self.db.execute("INSERT INTO audit VALUES (?, ?, ?, ?)",
                        (self.clock(), change_id, actor, event))

    def _get(self, change_id: int) -> dict:
        cur = self.db.execute("SELECT * FROM change WHERE id = ?",
                              (change_id,))
        row = cur.fetchone()
        if row is None:
            raise KeyError(change_id)
        return dict(zip([c[0] for c in cur.description], row))

    def _set(self, change_id: int, old: str, new: str, actor: str,
             approved_by: str | None = None) -> bool:
        with self.db:
            n = self.db.execute(
                "UPDATE change SET status = ?,"
                " approved_by = coalesce(?, approved_by)"
                " WHERE id = ? AND status = ?",
                (new, approved_by, change_id, old)).rowcount
            if n:
                self._log(change_id, actor, new)
        return n == 1

    # [region propose]
    def _visible(self, order_no: str, allowed: set[str]) -> bool:
        customer = self.erp.customer(order_no)
        return customer is not None and customer in allowed

    def propose(self, order_no: str, field: str, value: str,
                reason: str, actor: str, allowed: set[str]) -> dict:
        """The only write tool of the agent. It changes nothing in SAP.

        `actor` and `allowed` come from the login, as in get_order.
        """
        if not self._visible(order_no, allowed):
            return {"status": "not_found"}
        if field not in CHECKS:
            raise PermissionError(f"field not allowed: {field}")
        if problem := CHECKS[field](value, self.today()):
            return {"status": "invalid", "problem": problem}
        return self._save(order_no, field, value, reason, actor)

    def _save(self, order_no: str, field: str, value: str,
              reason: str, actor: str) -> dict:
        old, version = self.erp.read(order_no, field)     # read first
        if old == value:
            return {"status": "no_change", "value": old}
        with self.db:
            change_id = self.db.execute(
                "INSERT INTO change (order_no, field, old_value,"
                " old_version, new_value, reason, proposed_by)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (order_no, field, old, version, value, reason,
                 actor)).lastrowid
            self._log(change_id, actor, "proposed")
        return {"status": "proposed", "change_id": change_id,
                "preview": f"{order_no} {field}: {old!r} -> {value!r}"}

    def approve(self, change_id: int, person: str) -> None:
        """Called by the approval screen. `person` is its login."""
        if not person or person == self._get(change_id)["proposed_by"]:
            raise PermissionError("a second person must approve")
        if not self._set(change_id, "proposed", "approved", person, person):
            raise ValueError("change is not waiting for approval")
    # [end propose]

    # [region execute]
    def execute(self, change_id: int) -> str:
        """Run an approved change. Safe to call again after a crash."""
        c = self._get(change_id)
        if c["status"] not in ("approved", "running"):
            return c["status"]              # done, conflict, proposed ...
        if c["status"] == "approved" and not self._set(
                change_id, "approved", "running", "system"):
            return "running"                # another worker was faster
        value, version = self.erp.read(c["order_no"], c["field"])
        if version != c["old_version"]:
            if c["status"] == "approved":
                return self._finish(change_id, "conflict")  # not sent yet
            # We tried before. Our value is there, or somebody was later.
            ours = value == c["new_value"]
            return self._finish(change_id, "done" if ours else "unknown")
        try:
            self.erp.write(c["order_no"], c["field"], c["new_value"],
                           if_version=c["old_version"])
        except VersionConflict:
            return self.execute(change_id)  # version moved: look again
        except TimeoutError:
            return "running"        # no answer: call execute again later
        return self._finish(change_id, "done")

    def _finish(self, change_id: int, status: str) -> str:
        self._set(change_id, "running", status, "system")
        return status
    # [end execute]

    # [region undo]
    def undo(self, change_id: int, actor: str, allowed: set[str]) -> dict:
        """An undo is a new proposal with the old value."""
        c = self._get(change_id)
        if not self._visible(c["order_no"], allowed):
            return {"status": "not_found"}
        value, _ = self.erp.read(c["order_no"], c["field"])
        if c["status"] != "done" or value != c["new_value"]:
            raise ValueError("cannot undo: value was changed since")
        return self._save(c["order_no"], c["field"], c["old_value"],
                          f"undo of change {change_id}", actor)
    # [end undo]


class FakeErp:
    """Keeps values in memory. Can lose the answer after a write."""

    def __init__(self) -> None:
        self.data = {("0004500123", "requested_date"): ("2026-12-18", 1),
                     ("0004500123", "delivery_note"): ("", 1)}
        self.writes = 0
        self.lose_answer = self.lose_request = False

    def customer(self, order_no):
        return {"0004500123": "C-1", "0004500124": "C-2"}.get(order_no)

    def read(self, order_no, field):
        return self.data[order_no, field]

    def write(self, order_no, field, value, if_version):
        if self.lose_request:
            self.lose_request = False
            raise TimeoutError
        if self.data[order_no, field][1] != if_version:
            raise VersionConflict
        self.data[order_no, field] = (value, if_version + 1)
        self.writes += 1
        if self.lose_answer:
            self.lose_answer = False
            raise TimeoutError
