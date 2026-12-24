"""Lab 3: an exact-match response cache with a time limit.

The key includes the team. Two teams never share an answer, even for
the same question: one team's data must not leak to another.
"""

from __future__ import annotations

import hashlib
import json
import threading
from collections import OrderedDict


# [region cachekey]
def cache_key(team: str, model: str, messages: list[dict],
              temperature: float | None, max_tokens: int) -> str:
    """Same team, model, messages and settings: same key."""
    blob = json.dumps({"t": team, "m": model, "msgs": messages,
                       "temp": temperature, "max": max_tokens},
                      sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()
# [end cachekey]


class TTLCache:
    def __init__(self, max_entries: int, ttl_s: float, clock):
        self.max, self.ttl, self.clock = max_entries, ttl_s, clock
        self.data: OrderedDict[str, tuple[float, dict]] = OrderedDict()
        self.lock = threading.Lock()

    def get(self, key: str) -> dict | None:
        with self.lock:
            item = self.data.get(key)
            if item is None:
                return None
            stored, value = item
            if self.clock.now() - stored > self.ttl:
                del self.data[key]
                return None
            self.data.move_to_end(key)
            return value

    def put(self, key: str, value: dict) -> None:
        with self.lock:
            self.data[key] = (self.clock.now(), value)
            self.data.move_to_end(key)
            while len(self.data) > self.max:
                self.data.popitem(last=False)    # drop the oldest
