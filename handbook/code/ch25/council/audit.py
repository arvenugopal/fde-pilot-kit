"""An audit trail: one JSON line per event, each with the hash before it."""
from __future__ import annotations

import hashlib
import json
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def digest(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, default=str,
                     ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# [region audit]
def chain_ok(lines: list[dict[str, Any]], nr: int = 0,
             prev: str = "") -> bool:
    for line in lines:
        body = {k: v for k, v in line.items() if k != "hash"}
        if (body["nr"], body["prev"]) != (nr, prev):
            return False
        if digest(body) != line["hash"]:
            return False
        nr, prev = nr + 1, line["hash"]
    return True


def read_log(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in
            path.read_text("utf-8").splitlines()]


def verify(path: Path) -> bool:
    """Check the whole file, over all runs. A cut-off end is not seen, so
    send a copy of the last hash to another system."""
    return chain_ok(read_log(path))


class Audit:
    """Write names, versions and hashes. Never write document text.
    One program writes to one file."""

    def __init__(self, path: Path | None = None,
                 clock: Callable[[], datetime] = lambda: datetime.now(UTC)
                 ) -> None:
        self.path, self.clock = path, clock
        self.lines: list[dict[str, Any]] = []       # of this run
        self._lock = threading.Lock()
        old = read_log(path) if path and path.exists() else []
        if not chain_ok(old):
            raise ValueError("the audit file was changed")
        self.first_nr = len(old)
        self.first_prev = old[-1]["hash"] if old else ""

    def add(self, case_id: str, event: str, **info: Any) -> None:
        with self._lock:
            body = {"nr": self.first_nr + len(self.lines), "case": case_id,
                    "event": event,
                    "at": self.clock().isoformat(timespec="seconds"),
                    **info, "prev": self.lines[-1]["hash"] if self.lines
                    else self.first_prev}
            self.lines.append({**body, "hash": digest(body)})
            if self.path:
                with self.path.open("a", encoding="utf-8") as out:
                    out.write(json.dumps(self.lines[-1]) + "\n")

    def is_intact(self) -> bool:
        return chain_ok(self.lines, self.first_nr, self.first_prev)
# [end audit]
