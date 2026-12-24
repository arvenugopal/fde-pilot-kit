"""Lab 6: an audit trail where each record holds the hash of the last."""

from __future__ import annotations

import hashlib
import json
import threading
import time
from pathlib import Path

GENESIS = "0" * 64


# [region chain]
def record_hash(prev_hash: str, body: dict) -> str:
    raw = prev_hash + json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def verify_chain(records: list[dict]) -> int:
    """Return -1 if the chain is intact, else the index of the first bad
    record. A changed, deleted or inserted record breaks the chain."""
    prev = GENESIS
    for i, rec in enumerate(records):
        body = {k: v for k, v in rec.items() if k not in ("hash", "prev")}
        if rec.get("prev") != prev or rec.get("hash") != record_hash(prev,
                                                                    body):
            return i
        prev = rec["hash"]
    return -1
# [end chain]


class AuditTrail:
    def __init__(self, path: str = "", clock=time.time) -> None:
        self.path = Path(path) if path else None
        self.clock = clock
        self.records: list[dict] = []
        self.last = GENESIS
        self.lock = threading.Lock()

    def write(self, **body) -> dict:
        with self.lock:
            body = {"seq": len(self.records), "ts": round(self.clock(), 3),
                    **body}
            rec = {**body, "prev": self.last,
                   "hash": record_hash(self.last, body)}
            self.records.append(rec)
            self.last = rec["hash"]
            if self.path:
                with self.path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, sort_keys=True) + "\n")
            return rec
