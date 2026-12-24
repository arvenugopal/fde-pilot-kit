import asyncio
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx
import pytest

from api_client import (ApiClient, ApiError, HttpxTransport, Response,
                        backoff, may_retry, retry_after_seconds)
from fake_api import FakeApi
from jump_loop import run_fast

BUSY = Response(503)


def client(api, **options) -> ApiClient:
    """A client without luck: the random part is always 1.0."""
    return ApiClient(api, chance=lambda: 1.0, **options)


# [region test]
def test_retry_until_it_works():
    api = FakeApi([BUSY, "lost", "hang"])
    assert run_fast(client(api).call("GET", "/a")) == {"path": "/a"}
    # tries start after waits of 0.5, 1 and 2 s; "hang" costs 10 s
    assert api.times == pytest.approx([0.0, 0.6, 1.7, 13.7])


# [region lost]
def test_lost_answer_does_not_create_two_orders():
    api = FakeApi(["lost"])
    order = {"product": "drill"}
    call = client(api).call("POST", "/orders", body=order, key="cart-77")
    assert run_fast(call) == {"id": 1}
    assert api.orders == [order] and len(api.times) == 2

    api = FakeApi(["lost"])                   # no key: do not try again
    with pytest.raises(ApiError):
        run_fast(client(api).call("POST", "/orders", body=order))
    assert len(api.times) == 1
# [end lost]


# [region pause]
def test_retry_after_pauses_all_calls():
    api = FakeApi([Response(429, headers={"retry-after": "30"})])
    paths = [f"/p{n}" for n in range(20)]
    found = run_fast(client(api, parallel=5).get_many(paths, 100))
    assert all(found[path] == {"path": path} for path in paths)
    assert api.times[:5] == [0] * 5           # already on their way
    assert min(api.times[5:]) >= 30           # everybody else waits
# [end pause]


def test_never_more_than_the_limit_in_parallel():
    api = FakeApi()
    paths = [f"/{n}" for n in range(50)]
    run_fast(client(api, parallel=4).get_many(paths, 100))
    assert api.max_active == 4 and len(api.times) == 50


def test_deadline_wins():
    api = FakeApi([BUSY] * 100)
    with pytest.raises(ApiError, match="gave up"):
        run_fast(client(api, attempts=100).call("GET", "/a", deadline=9))
    assert api.times[-1] < 9
# [end test]


def test_client_errors_are_not_retried():
    for status in (301, 400, 401, 403, 404, 409, 422, 501):
        api = FakeApi([Response(status)] * 3)
        with pytest.raises(ApiError) as caught:
            run_fast(client(api).call("GET", "/a"))
        assert caught.value.status == status and len(api.times) == 1


def test_gives_up_after_all_attempts():
    api = FakeApi([BUSY] * 10)
    with pytest.raises(ApiError, match="after 3 tries") as caught:
        run_fast(client(api, attempts=3).call("GET", "/a"))
    assert caught.value.status == 503 and len(api.times) == 3


def test_deadline_also_ends_a_hanging_request():
    async def main() -> float:
        api = FakeApi(["hang"])
        with pytest.raises(ApiError, match="deadline"):
            await client(api, one_try=100).call("GET", "/a", deadline=5)
        return asyncio.get_running_loop().time()
    assert run_fast(main()) == pytest.approx(5)


def test_too_long_pause_fails_at_once():
    async def main() -> float:
        api = FakeApi([Response(429, headers={"retry-after": "3600"})])
        one = client(api)
        for _ in range(3):
            with pytest.raises(ApiError):
                await one.call("GET", "/a")
        assert len(api.times) == 1
        return asyncio.get_running_loop().time()
    assert run_fast(main()) < 1


def test_429_for_post_without_key_is_retried():
    api = FakeApi([Response(429)])
    run_fast(client(api).call("POST", "/orders", body=1))
    assert api.orders == [1]


async def collect(stream) -> list:
    return [item async for item in stream]


def test_pages():
    api = FakeApi([BUSY, None, "lost"])
    assert run_fast(collect(client(api).items("/orders"))) == list(range(7))


class Numbered:
    """Page numbers. 'grow' adds a row at the front while we read."""

    def __init__(self, rows: int, grow: bool = False, most: int = 99):
        self.rows = list(range(rows, 0, -1))      # the newest row is first
        self.grow, self.most, self.requests = grow, most, 0

    async def send(self, method, path, *, params, body, headers):
        self.requests += 1
        size = min(params["size"], self.most)
        start = (params["page"] - 1) * size
        items = [{"id": n, "total": n} for n in self.rows[start:start + size]]
        pages = -(-len(self.rows) // size)
        if self.grow and len(self.rows) < 60:
            self.rows.insert(0, len(self.rows) + 1)
        return Response(200, {"items": items, "total_pages": pages})


@pytest.mark.parametrize("rows, size", [
    (0, 10), (1, 10), (9, 10), (10, 10), (11, 10), (40, 7)])
def test_page_numbers(rows, size):
    api = Numbered(rows)
    found = run_fast(collect(client(api).numbered("/orders", size)))
    assert sum(row["total"] for row in found) == rows * (rows + 1) // 2
    assert api.requests == max(1, -(-rows // size))


def test_page_numbers_when_the_server_gives_fewer_rows_than_asked():
    found = run_fast(collect(client(Numbered(25, most=5)).numbered("/o")))
    assert len(found) == 25


def test_page_numbers_while_new_rows_arrive():
    api = Numbered(40, grow=True)
    found = run_fast(collect(client(api).numbered("/orders", 10)))
    ids = [row["id"] for row in found]
    assert sorted(ids) == list(range(1, 41))      # all old rows, once each


def test_repeated_cursor_is_an_error():
    page = Response(200, {"items": [1], "next_cursor": "x"})
    api = FakeApi([page] * 50)
    with pytest.raises(ApiError, match="repeats"):
        run_fast(collect(client(api).items("/orders")))
    assert len(api.times) == 2


def test_get_many_reports_single_failures():
    api = FakeApi([Response(404)])
    found = run_fast(client(api).get_many(["/a", "/b"], 9))
    assert isinstance(found["/a"], ApiError) and found["/b"]
    assert run_fast(client(api).get_many([], 9)) == {}


def test_header_names_ignore_case():
    api = FakeApi([Response(503, headers={"Retry-After": "7"})])
    run_fast(client(api).call("GET", "/a"))
    assert api.times[1] >= 7


def test_deadline_of_a_batch_includes_the_time_in_the_line():
    paths = [f"/{n}" for n in range(100)]     # 5 slots, 1 s: needs 20 s
    found = run_fast(client(FakeApi(work=1)).get_many(paths, 10.5))
    failed = [a for a in found.values() if isinstance(a, ApiError)]
    assert len(failed) == 50
    found = run_fast(client(FakeApi(work=1)).get_many(paths, 21))
    assert not any(isinstance(a, ApiError) for a in found.values())


def test_second_delete_gives_404_as_an_error():
    class Shop(FakeApi):
        def handle(self, method, path, *rest):
            self.orders.append(path)
            return Response(204 if len(self.orders) == 1 else 404)

    api = Shop(["lost"])
    with pytest.raises(ApiError) as caught:
        run_fast(client(api).call("DELETE", "/orders/7"))
    assert caught.value.status == 404 and len(api.times) == 2


def test_retry_after_values():
    now = 1_000_000_000.0          # Sun, 09 Sep 2001 01:46:40 GMT
    good = {"120": 120, " 0 ": 0, "Sun, 09 Sep 2001 01:47:10 GMT": 30,
            "Sun, 09 Sep 2001 01:00:00 GMT": 0,
            "Sun Sep  9 01:47:10 2001": 30}
    for value, seconds in good.items():
        assert retry_after_seconds(value, now) == seconds, value
    for bad in (None, "", "soon", "-5", "1.5", "²", "1e9"):
        assert retry_after_seconds(bad, now) is None, bad


def test_backoff_limits():
    limits = [backoff(n, 0.5, 20, lambda: 1.0) for n in range(8)]
    assert limits == [0.5, 1, 2, 4, 8, 16, 20, 20]
    waits = [backoff(3, 0.5, 20) for _ in range(500)]
    assert min(waits) >= 0 and max(waits) <= 4 and len(set(waits)) > 100


def test_may_retry_table():
    assert may_retry("GET", None, None) and may_retry("GET", None, 500)
    assert not may_retry("POST", None, None)
    assert not may_retry("POST", None, 503)
    assert may_retry("POST", "k", 503) and may_retry("POST", None, 429)
    assert not may_retry("GET", None, 404)


def test_real_http_server():
    """The httpx adapter against a real server on this machine."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            size = int(self.headers["content-length"])
            seen.append((self.headers["idempotency-key"],
                         json.loads(self.rfile.read(size))))
            ok = len(seen) > 1
            data = b'{"id": 1}' if ok else b"busy"
            self.send_response(201 if ok else 503)
            self.send_header("Retry-After", "0")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"

    async def main():
        async with httpx.AsyncClient(base_url=base, trust_env=False) as http:
            api = ApiClient(HttpxTransport(http), base=0.01)
            return await api.call("POST", "/orders", body={"a": 1}, key="k")

    started = time.monotonic()
    try:
        assert asyncio.run(main()) == {"id": 1}
    finally:
        server.shutdown()
        server.server_close()
    assert seen == [("k", {"a": 1})] * 2
    assert time.monotonic() - started < 5


def test_connection_refused_becomes_api_error():
    async def main():
        async with httpx.AsyncClient(base_url="http://127.0.0.1:9",
                                     trust_env=False) as http:
            api = ApiClient(HttpxTransport(http), base=0.001, attempts=2)
            await api.call("GET", "/x")
    with pytest.raises(ApiError, match="no answer"):
        asyncio.run(main())
