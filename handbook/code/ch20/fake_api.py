"""A small fake server that behaves badly in a controlled way."""
import asyncio
import itertools
from typing import Any

from api_client import Response


# [region fake]
class FakeApi:
    """Plays a script of problems first, then answers correctly."""

    def __init__(self, script: list[Any] = (), work: float = 0.1) -> None:
        self.script, self.work = list(script), work
        self.times: list[float] = []          # when each request arrived
        self.active = self.max_active = 0
        self.orders: list[Any] = []
        self.by_key: dict[str, Any] = {}

    async def send(self, method: str, path: str, *, params: dict,
                   body: Any, headers: dict[str, str]) -> Response:
        self.times.append(asyncio.get_running_loop().time())
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        try:
            await asyncio.sleep(self.work)
            step = self.script.pop(0) if self.script else None
            if isinstance(step, Response):
                return step                   # refused, no work done
            answer = self.handle(method, path, params, body, headers)
            if step == "lost":                # work done, answer lost
                raise ConnectionError("connection closed")
            if step == "hang":
                await asyncio.sleep(10_000)
            return answer
        finally:
            self.active -= 1

    def handle(self, method: str, path: str, params: dict, body: Any,
               headers: dict[str, str]) -> Response:
        if method == "POST":
            key = headers.get("idempotency-key")
            if key not in self.by_key:
                self.orders.append(body)
                order = {"id": len(self.orders)}
                if key is None:
                    return Response(201, order)
                self.by_key[key] = order
            return Response(201, self.by_key[key])
        if path == "/orders":                 # 7 items, 3 per page
            start = int(params.get("cursor", 0))
            more = str(start + 3) if start + 3 < 7 else None
            page = list(itertools.islice(range(7), start, start + 3))
            return Response(200, {"items": page, "next_cursor": more})
        return Response(200, {"path": path})
# [end fake]
