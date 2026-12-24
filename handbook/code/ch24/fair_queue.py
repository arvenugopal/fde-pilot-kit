"""Case 3: share one model fairly between tenants (deficit round robin)."""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    id: str
    tenant: str
    tokens: int              # expected work: input + expected output


class FairQueue:
    """Each turn gives a tenant some credit. Work costs credit."""

    def __init__(self, credit_per_turn: int, max_waiting: int,
                 max_total: int = 1_000_000):
        if min(credit_per_turn, max_waiting, max_total) < 1:
            raise ValueError("all limits must be at least 1")
        self.credit_per_turn = credit_per_turn
        self.max_waiting = max_waiting       # per tenant: 429
        self.max_total = max_total           # all tenants together: 503
        self.total = 0
        self.waiting: dict[str, deque[Request]] = {}
        self.credit: dict[str, int] = {}
        self.turn: deque[str] = deque()

    def add(self, request: Request) -> int:
        """Return the HTTP status: 202 taken, 429 or 503 refused."""
        if request.tokens < 1:
            raise ValueError("a request needs at least 1 token")
        if self.total >= self.max_total:
            return 503
        queue = self.waiting.get(request.tenant)
        if queue is None:
            queue = self.waiting[request.tenant] = deque()
            self.credit[request.tenant] = 0
            self.turn.append(request.tenant)
        if len(queue) >= self.max_waiting:
            return 429
        queue.append(request)
        self.total += 1
        return 202

    # [region next]
    def next(self) -> Request | None:
        while self.turn:
            tenant = self.turn[0]
            queue = self.waiting[tenant]
            if queue[0].tokens <= self.credit[tenant]:
                request = queue.popleft()
                self.total -= 1
                self.credit[tenant] -= request.tokens
                if not queue:                # no credit for idle tenants
                    self.turn.popleft()
                    del self.waiting[tenant], self.credit[tenant]
                return request
            self.credit[tenant] += self.credit_per_turn
            self.turn.rotate(-1)
        return None
    # [end next]


def demo() -> str:
    """Loud sends 1,000 requests, then Quiet sends 5."""
    items = [Request(f"L{i}", "loud", 2_000) for i in range(1_000)]
    items += [Request(f"Q{i}", "quiet", 2_000) for i in range(5)]
    fair = FairQueue(credit_per_turn=2_000, max_waiting=1_000)
    for item in items:
        assert fair.add(item) == 202
    order = []
    while (item := fair.next()) is not None:
        order.append(item.id)
    first_in = [item.id for item in items]
    rows = ["last request of Quiet is served at position"]
    rows.append(f"  first in, first out: {first_in.index('Q4') + 1:>5}")
    rows.append(f"  fair queue:          {order.index('Q4') + 1:>5}")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    print(demo(), end="")
