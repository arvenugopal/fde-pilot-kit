"""Append-only audit log with a hash chain.

Each line carries the hash of the line before it, so an edited or deleted line shows up
in `fde audit verify`. Only masked text is written. In the cloud, set audit_log to
"stdout" and let the platform's log service (CloudWatch, Cloud Logging, Log Analytics)
keep it.
"""

from __future__ import annotations

import hashlib
import json
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "0" * 64


def _digest(prev: str, record: dict) -> str:
    body = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256((prev + body).encode()).hexdigest()


class AuditLog:
    def __init__(self, target: str | Path | None):
        self.target = target
        self._lock = threading.Lock()
        self._prev = GENESIS
        if target and str(target) != "stdout":
            self.path = Path(target)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                lines = self.path.read_text().strip().splitlines()
                if lines:
                    self._prev = json.loads(lines[-1])["hash"]
        else:
            self.path = None

    def write(self, event: str, **fields) -> dict:
        if not self.target:
            return {}
        with self._lock:
            record = {
                "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                "event": event,
                **fields,
            }
            record["prev"] = self._prev
            record["hash"] = _digest(self._prev, {k: v for k, v in record.items() if k != "hash"})
            line = json.dumps(record, ensure_ascii=False)
            if self.path:
                with self.path.open("a", encoding="utf-8") as fh:
                    fh.write(line + "\n")
            else:
                sys.stdout.write(line + "\n")
            self._prev = record["hash"]
            return record


def verify(path: str | Path) -> tuple[bool, int, str]:
    """Return (ok, lines_checked, message)."""
    prev = GENESIS
    lines = Path(path).read_text().strip().splitlines() if Path(path).exists() else []
    for i, line in enumerate(lines, 1):
        rec = json.loads(line)
        if rec.get("prev") != prev:
            return False, i, f"line {i}: chain broken (prev hash does not match line {i - 1})"
        expected = _digest(prev, {k: v for k, v in rec.items() if k != "hash"})
        if rec.get("hash") != expected:
            return False, i, f"line {i}: content changed after it was written"
        prev = rec["hash"]
    return True, len(lines), f"{len(lines)} records, chain intact"
