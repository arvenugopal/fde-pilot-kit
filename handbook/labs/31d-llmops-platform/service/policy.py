"""Lab 2: who may do what, how often, and for how much money."""

from __future__ import annotations

import re
import threading
from collections import Counter

from .config import Team


# [region bucket]
class TokenBucket:
    """Holds up to `burst` tokens and refills `rate` tokens a second.

    Each request takes one token. No token left: answer 429 and say
    when the next token arrives.
    """

    def __init__(self, rate: float, burst: int, clock):
        self.rate, self.burst, self.clock = rate, burst, clock
        self.tokens = float(burst)
        self.last = clock.now()
        self.lock = threading.Lock()

    def take(self, n: float = 1.0) -> tuple[bool, float]:
        with self.lock:
            now = self.clock.now()
            self.tokens = min(self.burst,
                              self.tokens + (now - self.last) * self.rate)
            self.last = now
            if self.tokens >= n:
                self.tokens -= n
                return True, 0.0
            return False, (n - self.tokens) / self.rate
# [end bucket]


class RateLimiter:
    """One bucket per team, made on first use."""

    def __init__(self, clock):
        self.clock, self.buckets = clock, {}
        self.lock = threading.Lock()

    def take(self, team: Team) -> tuple[bool, float]:
        with self.lock:
            bucket = self.buckets.get(team.name)
            if bucket is None:
                bucket = TokenBucket(team.rate_per_s, team.burst,
                                     self.clock)
                self.buckets[team.name] = bucket
        return bucket.take()


# [region ledger]
class Ledger:
    """Tokens and dollars per team per day. Checked before each call."""

    def __init__(self, clock):
        self.clock = clock
        self.used: dict[tuple, list[float]] = {}
        self.lock = threading.Lock()

    def _row(self, team: str) -> list[float]:
        return self.used.setdefault((team, self.clock.day()), [0, 0.0])

    def check(self, team: Team, est_tokens: int, est_usd: float):
        """None if fine, else (error code, message)."""
        with self.lock:
            tokens, usd = self._row(team.name)
        if tokens + est_tokens > team.tokens_per_day:
            return ("quota_exceeded",
                    f"daily token quota {team.tokens_per_day} reached")
        if usd + est_usd > team.usd_per_day:
            return ("budget_exceeded",
                    f"daily budget USD {team.usd_per_day:.2f} reached")
        return None

    def record(self, team: str, tokens: int, usd: float) -> None:
        with self.lock:
            row = self._row(team)
            row[0] += tokens
            row[1] += usd

    def usage(self, team: Team) -> dict:
        with self.lock:
            tokens, usd = self._row(team.name)
        return {"tokens": int(tokens), "usd": round(usd, 6),
                "tokens_ratio": tokens / team.tokens_per_day,
                "usd_ratio": usd / team.usd_per_day}
# [end ledger]


# [region pii]
def luhn_ok(digits: str) -> bool:
    """The check digit every payment card number has."""
    total, odd = 0, True
    for ch in reversed(digits):
        d = int(ch)
        if not odd:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
        odd = not odd
    return total % 10 == 0


EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")
NRIC = re.compile(r"\b[STFGM]\d{7}[A-Z]\b")
PHONE = re.compile(r"(?<![\d-])(?<!\d )"        # not inside a number
                   r"(?:\+65[ -]?)?[689]\d{3}[ -]?\d{4}"
                   r"(?![ -]?\d)")


def mask_pii(text: str) -> tuple[str, Counter]:
    """Mask e-mail, card (Luhn checked), Singapore NRIC and phone."""
    found: Counter = Counter()

    def card(m):
        digits = re.sub(r"\D", "", m.group())
        if luhn_ok(digits):
            found["card"] += 1
            return "[CARD]"
        return m.group()            # an order number, not a card

    text, n = EMAIL.subn("[EMAIL]", text)
    found["email"] += n
    text = CARD.sub(card, text)
    text, n = NRIC.subn("[NRIC]", text)
    found["nric"] += n
    text, n = PHONE.subn("[PHONE]", text)
    found["phone"] += n
    return text, +found
# [end pii]
