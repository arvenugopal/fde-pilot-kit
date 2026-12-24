"""Async client for an API that is slow, limited and sometimes broken."""
import asyncio
import itertools
import random
import time
from collections.abc import AsyncIterator, Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC
from email.utils import parsedate_to_datetime
from typing import Any, Protocol

import httpx


# [region rules]
RETRY_STATUS = {408, 429, 500, 502, 503, 504}
REPEATABLE = {"GET", "HEAD", "PUT", "DELETE"}   # same effect if sent twice

def backoff(attempt: int, base: float, cap: float,
            chance: Callable[[], float] = random.random) -> float:
    """Full jitter: a random wait between 0 and the exponential limit."""
    return chance() * min(cap, base * 2 ** attempt)

def retry_after_seconds(value: str | None, now: float) -> float | None:
    """The header holds seconds ('120') or a date. None if unusable."""
    if value is None:
        return None
    value = value.strip()
    if value.isascii() and value.isdigit():
        return float(value)
    try:
        when = parsedate_to_datetime(value)
    except ValueError:
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=UTC)
    return max(0.0, when.timestamp() - now)

def may_retry(method: str, key: str | None, status: int | None) -> bool:
    """status None means: no answer (time-out or broken connection)."""
    if status is not None and status not in RETRY_STATUS:
        return False                  # 400, 401, 404: same answer again
    if status == 429:
        return True                   # refused before any work was done
    return method in REPEATABLE or key is not None
# [end rules]


# [region types]
@dataclass
class Response:
    status: int
    body: Any = None
    headers: Mapping[str, str] = field(default_factory=dict)

class Transport(Protocol):
    async def send(self, method: str, path: str, *, params: dict,
                   body: Any, headers: dict[str, str]) -> Response: ...

class ApiError(Exception):
    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status
# [end types]


# [region client]
class ApiClient:
    def __init__(self, transport: Transport, *, parallel: int = 5,
                 attempts: int = 5, base: float = 0.5, cap: float = 20.0,
                 one_try: float = 10.0,
                 chance: Callable[[], float] = random.random) -> None:
        self.transport, self.attempts = transport, attempts
        self.base, self.cap, self.one_try = base, cap, one_try
        self.chance = chance
        self.slots = asyncio.Semaphore(parallel)
        self.quiet_until = 0.0        # shared by all calls after a 429

    async def call(self, method: str, path: str, *,
                   params: dict | None = None, body: Any = None,
                   key: str | None = None, deadline: float = 60.0) -> Any:
        """Return the body, or raise ApiError before the deadline."""
        end = asyncio.get_running_loop().time() + deadline
        try:
            async with asyncio.timeout_at(end):
                return await self._call(method, path, params or {}, body,
                                        key, end)
        except TimeoutError:
            raise ApiError(f"deadline of {deadline} s is over") from None

    async def _call(self, method: str, path: str, params: dict, body: Any,
                    key: str | None, end: float) -> Any:
        clock = asyncio.get_running_loop().time
        headers = {"idempotency-key": key} if key else {}
        for attempt in range(self.attempts):
            if self.quiet_until >= end:
                raise ApiError("the server wants a pause that is too long",
                               429)
            answer = await self._try_once(method, path, params, body,
                                          headers)
            if answer and 200 <= answer.status < 300:
                return answer.body
            status = answer.status if answer else None
            problem = f"{method} {path}: {status or 'no answer'}"
            if not may_retry(method, key, status):
                raise ApiError(problem, status)
            wait = backoff(attempt, self.base, self.cap, self.chance)
            asked = None
            if answer:                # header names ignore case
                names = {k.lower(): v for k, v in answer.headers.items()}
                asked = retry_after_seconds(
                    names.get("retry-after"), time.time())
            if asked is not None:     # at least so long, plus a little
                wait = asked + self.chance() * self.base
                if status == 429:
                    self.quiet_until = max(self.quiet_until, clock() + asked)
            if attempt + 1 == self.attempts or clock() + wait >= end:
                raise ApiError(f"gave up after {attempt + 1} tries, "
                               f"last: {problem}", status)
            await asyncio.sleep(wait)
        raise AssertionError("attempts must be at least 1")

    async def _try_once(self, method: str, path: str, params: dict,
                        body: Any, headers: dict) -> Response | None:
        clock = asyncio.get_running_loop().time
        async with self.slots:        # not held during the backoff sleep
            while (pause := self.quiet_until - clock()) > 0:
                await asyncio.sleep(pause)
            try:
                async with asyncio.timeout(self.one_try):
                    return await self.transport.send(
                        method, path, params=params, body=body,
                        headers=headers)
            except (TimeoutError, ConnectionError):
                return None
# [end client]

    # [region pages]
    async def items(self, path: str, **params: Any) -> AsyncIterator[Any]:
        """Yield the items of all pages, one by one."""
        seen: set[str] = set()
        while True:
            page = await self.call("GET", path, params=params)
            for item in page["items"]:
                yield item
            cursor = page.get("next_cursor")
            if not cursor:
                return
            if cursor in seen:
                raise ApiError(f"server repeats cursor {cursor!r}")
            seen.add(cursor)
            params = {**params, "cursor": cursor}

    async def numbered(self, path: str, size: int = 100
                       ) -> AsyncIterator[Any]:
        """For APIs that use page numbers and a total page count."""
        seen: set[Any] = set()
        for number in itertools.count(1):
            page = await self.call("GET", path,
                                   params={"page": number, "size": size})
            for item in page["items"]:
                if item["id"] not in seen:    # rows moved to a new page
                    seen.add(item["id"])
                    yield item
            if not page["items"] or number >= page["total_pages"]:
                return                        # always the newest total
    # [end pages]

    async def get_many(self, paths: list[str],
                       deadline: float) -> dict[str, Any]:
        """Load many paths. A failed path gives an ApiError as value.

        The deadline is for the whole batch: every call also spends
        time waiting for a free slot.
        """
        async def one(path: str) -> Any:
            try:
                return await self.call("GET", path, deadline=deadline)
            except ApiError as error:
                return error
        found = await asyncio.gather(*(one(path) for path in paths))
        return dict(zip(paths, found))


# [region httpx]
class HttpxTransport:
    """The real network. All tests above use a fake instead."""

    def __init__(self, http: httpx.AsyncClient) -> None:
        self.http = http

    async def send(self, method: str, path: str, *, params: dict,
                   body: Any, headers: dict[str, str]) -> Response:
        try:
            r = await self.http.request(method, path, params=params,
                                        json=body, headers=headers)
            data = r.json() if r.content and r.is_success else r.text
        except (httpx.TransportError, ValueError) as error:
            raise ConnectionError(str(error)) from error
        return Response(r.status_code, data, r.headers)
# [end httpx]
