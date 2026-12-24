"""An append-only audit log with a hash chain (Chapter 13)."""
from __future__ import annotations

import hashlib
import json
import threading
from collections.abc import Callable
from typing import Any

Line = dict[str, Any]


def digest(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class AuditLog:
    """Each line holds the hash of the line before it.

    copy_to sends every line to a second system at once. Without a
    copy outside, nobody can see that the newest lines were cut off.
    """

    def __init__(self, copy_to: Callable[[Line], None] | None = None
                 ) -> None:
        self.lines: list[Line] = []
        self._copy_to = copy_to
        self._lock = threading.Lock()

    def add(self, **event: Any) -> None:
        with self._lock:
            prev = self.lines[-1]["hash"] if self.lines else "start"
            body = {**event, "nr": len(self.lines), "prev": prev}
            line = {**body, "hash": digest(body)}
            self.lines.append(line)
            if self._copy_to is not None:
                self._copy_to(dict(line))

    def is_intact(self, newest_hash: str | None = None) -> bool:
        """newest_hash comes from the copy in the second system."""
        prev = "start"
        for nr, line in enumerate(self.lines):
            body = {k: v for k, v in line.items() if k != "hash"}
            if body.get("nr") != nr or body.get("prev") != prev:
                return False
            if digest(body) != line.get("hash"):
                return False
            prev = line["hash"]
        return newest_hash is None or prev == newest_hash
