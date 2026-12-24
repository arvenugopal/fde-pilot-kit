"""Problem 6: one door for all model calls."""
import asyncio
import hashlib
import json
import math
import random
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any


# [region types]
@dataclass(frozen=True)
class Answer:
    text: str
    tokens_in: int
    tokens_out: int
    stop: str = "end"                # or "length": it was cut


class TryLater(Exception):
    """429, 5xx or no connection. All other errors are not repeated."""

    def __init__(self, after_s: float = 0.0) -> None:
        super().__init__("try later")
        self.after_s = after_s       # from the Retry-After header


class OverBudget(Exception):
    pass


Send = Callable[[str, str, int], Awaitable[Answer]]
# [end types]


# [region gateway]
@dataclass
class Gateway:
    send: Send                       # (model, prompt, max_out) -> answer
    prices: dict[str, tuple[float, float]]   # dollars per million tokens
    budget: int                      # in millionths of a dollar
    tries: int = 3
    timeout_s: float = 30.0
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep
    spent: int = 0
    reserved: int = 0                # calls that are running now
    cache: dict[str, Answer] = field(default_factory=dict)
    trace: list[dict[str, Any]] = field(default_factory=list)

    def cost(self, model: str, tokens_in: int, tokens_out: int) -> int:
        """Whole millionths of a dollar, so sums have no float errors."""
        price_in, price_out = self.prices[model]
        return math.ceil(tokens_in * price_in + tokens_out * price_out)

    async def ask(self, tenant: str, model: str, prompt: str,
                  max_out: int = 1000) -> Answer:
        key = hashlib.sha256(json.dumps(
            [tenant, model, prompt, max_out]).encode()).hexdigest()
        if key in self.cache:
            self.note(key, "cache")
            return self.cache[key]
        # A token is at least one byte. 50 more for the message frame.
        worst = self.cost(model, len(prompt.encode()) + 50, max_out)
        for attempt in range(1, self.tries + 1):
            if self.spent + self.reserved + worst > self.budget:
                self.note(key, "over budget")
                raise OverBudget(f"{self.spent} of {self.budget}")
            start, wait = time.monotonic(), 0.0
            self.reserved += worst
            try:
                async with asyncio.timeout(self.timeout_s):
                    answer = await self.send(model, prompt, max_out)
            except TimeoutError:
                self.spent += worst          # it may still cost money
                self.note(key, "timeout", attempt, start)
            except TryLater as error:
                wait = error.after_s
                self.note(key, "try later", attempt, start)
            else:
                cost = self.cost(model, answer.tokens_in, answer.tokens_out)
                self.spent += cost
                self.note(key, answer.stop, attempt, start, cost)
                if answer.stop == "end":     # never keep half an answer
                    self.cache[key] = answer
                return answer
            finally:
                self.reserved -= worst
            if attempt < self.tries:         # 0.5 s, 1 s, 2 s, ... mixed
                await self.sleep(
                    wait + random.uniform(0, 0.5 * 2 ** (attempt - 1)))
        raise TryLater()

    def note(self, key: str, status: str, attempt: int = 0,
             start: float | None = None, cost: int = 0) -> None:
        ms = 0.0 if start is None else (time.monotonic() - start) * 1000
        self.trace.append({"call": key[:8], "status": status, "cost": cost,
                           "attempt": attempt, "ms": round(ms, 1)})
# [end gateway]
