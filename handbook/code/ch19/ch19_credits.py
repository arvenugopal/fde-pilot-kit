"""Credits that expire: in order, out of order, with scopes."""
import bisect
import heapq
import math
from collections import defaultdict
from dataclasses import dataclass, field


# [region stage1]
@dataclass(order=True)
class Grant:
    expires_at: int                        # compared first
    seq: int                               # then this one
    left: int = field(compare=False)       # never compared


class CreditAccount:
    """Calls must come in time order."""

    def __init__(self) -> None:
        self._heap: list[Grant] = []       # soonest expiry on top
        self._total = 0
        self._now = -math.inf              # no call seen yet
        self._count = 0

    def add(self, amount: int, now: int, expires_at: int) -> None:
        if amount <= 0 or expires_at <= now:
            raise ValueError("bad amount or expiry")
        self._move_to(now)
        self._count += 1
        grant = Grant(expires_at, self._count, amount)
        heapq.heappush(self._heap, grant)
        self._total += amount

    def spend(self, amount: int, now: int) -> bool:
        """Take all of `amount`, or nothing and return False."""
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._move_to(now)
        if amount > self._total:
            return False
        self._total -= amount
        while amount > 0:
            grant = self._heap[0]
            used = min(amount, grant.left)
            grant.left -= used
            amount -= used
            if grant.left == 0:
                heapq.heappop(self._heap)
        return True

    def balance(self, now: int) -> int:
        self._move_to(now)
        return self._total

    def _move_to(self, now: int) -> None:
        if now < self._now:
            raise ValueError("time went backwards")
        self._now = now
        while self._heap and self._heap[0].expires_at <= now:
            self._total -= heapq.heappop(self._heap).left
# [end stage1]


# [region stage2]
ADD, SPEND = 0, 1                      # at the same time, ADD goes first


@dataclass(frozen=True, order=True)
class Event:
    at: int
    kind: int
    event_id: str                      # the last tie-breaker
    amount: int = field(compare=False)
    expires_at: int = field(default=0, compare=False)


class CreditLedger:
    """Events may arrive in any order. We keep them all."""

    def __init__(self) -> None:
        self._events: list[Event] = []            # sorted by time
        self._by_id: dict[str, Event] = {}

    def add(self, event_id: str, amount: int, at: int,
            expires_at: int) -> None:
        if amount <= 0 or expires_at <= at:
            raise ValueError("bad amount or expiry")
        self._store(Event(at, ADD, event_id, amount, expires_at))

    def spend(self, event_id: str, amount: int, at: int) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._store(Event(at, SPEND, event_id, amount))

    def balance(self, at: int) -> int:
        return self._replay(at)[0]

    def refused(self, at: int) -> list[str]:
        """Ids of the spends that were not covered, in time order."""
        return self._replay(at)[1]

    def _store(self, event: Event) -> None:
        known = self._by_id.get(event.event_id)
        if known is not None:
            if vars(known) != vars(event):
                raise ValueError("same id, but different content")
            return                                # sent twice, ignore
        self._by_id[event.event_id] = event
        bisect.insort(self._events, event)

    def _replay(self, at: int) -> tuple[int, list[str]]:
        """Run the stage 1 account over all events up to `at`."""
        account, refused = CreditAccount(), []
        for event in self._events:
            if event.at > at:
                break
            if event.kind == ADD:
                account.add(event.amount, event.at, event.expires_at)
            elif not account.spend(event.amount, event.at):
                refused.append(event.event_id)
        return account.balance(at), refused
# [end stage2]


ANY = "*"                              # a grant that pays for everything


class ScopedAccount:
    """Like CreditAccount, but a grant can belong to one scope."""

    def __init__(self) -> None:
        self._heaps: defaultdict[str, list[Grant]] = defaultdict(list)
        self._now = -math.inf
        self._count = 0

    def add(self, amount: int, now: int, expires_at: int,
            scope: str = ANY) -> None:
        if amount <= 0 or expires_at <= now:
            raise ValueError("bad amount or expiry")
        self._move_to(now)
        self._count += 1
        grant = Grant(expires_at, self._count, amount)
        heapq.heappush(self._heaps[scope], grant)

    # [region stage3]
    def balance(self, now: int, scope: str) -> int:
        """What a request in this scope could spend now."""
        self._move_to(now)
        return sum(g.left for heap in self._usable(scope) for g in heap)

    def spend(self, amount: int, now: int, scope: str) -> bool:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance(now, scope):
            return False
        while amount > 0:
            heaps = [h for h in self._usable(scope) if h]
            # On a tie, min() keeps the first one: the narrow scope.
            heap = min(heaps, key=lambda h: h[0].expires_at)
            used = min(amount, heap[0].left)
            heap[0].left -= used
            amount -= used
            if heap[0].left == 0:
                heapq.heappop(heap)
        return True

    def _usable(self, scope: str) -> list[list[Grant]]:
        if scope == ANY:
            raise ValueError("a request needs a real scope")
        return [self._heaps[scope], self._heaps[ANY]]
    # [end stage3]

    def _move_to(self, now: int) -> None:
        if now < self._now:
            raise ValueError("time went backwards")
        self._now = now
        for heap in self._heaps.values():
            while heap and heap[0].expires_at <= now:
                heapq.heappop(heap)


@dataclass(frozen=True, order=True)
class ScopedEvent:
    at: int
    kind: int
    event_id: str
    amount: int = field(compare=False)
    scope: str = field(compare=False)
    expires_at: int = field(default=0, compare=False)


class ScopedLedger:
    """Stage 2 and stage 3 together: replay with ScopedAccount."""

    def __init__(self) -> None:
        self._events: list[ScopedEvent] = []
        self._by_id: dict[str, ScopedEvent] = {}

    def add(self, event_id: str, amount: int, at: int, expires_at: int,
            scope: str = ANY) -> None:
        if amount <= 0 or expires_at <= at:
            raise ValueError("bad amount or expiry")
        self._store(ScopedEvent(at, ADD, event_id, amount, scope,
                                expires_at))

    def spend(self, event_id: str, amount: int, at: int,
              scope: str) -> None:
        if amount <= 0 or scope == ANY:
            raise ValueError("bad amount or scope")
        self._store(ScopedEvent(at, SPEND, event_id, amount, scope))

    def _store(self, event: ScopedEvent) -> None:
        known = self._by_id.get(event.event_id)
        if known is not None:
            if vars(known) != vars(event):
                raise ValueError("same id, but different content")
            return
        self._by_id[event.event_id] = event
        bisect.insort(self._events, event)

    def replay(self, at: int) -> tuple[ScopedAccount, list[str]]:
        account, refused = ScopedAccount(), []
        for e in self._events:
            if e.at > at:
                break
            if e.kind == ADD:
                account.add(e.amount, e.at, e.expires_at, e.scope)
            elif not account.spend(e.amount, e.at, e.scope):
                refused.append(e.event_id)
        return account, refused

    def balance(self, at: int, scope: str) -> int:
        return self.replay(at)[0].balance(at, scope)
