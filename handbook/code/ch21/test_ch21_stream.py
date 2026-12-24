import asyncio
import io
import json
import socket
import threading
import time

import httpx
import pytest
import uvicorn

from stream_answer import make_app, print_stream, sse


def parts(*items):
    for item in items:
        if isinstance(item, BaseException):
            raise item
        yield item


@pytest.mark.parametrize("end,status", [
    (None, "done"), (KeyboardInterrupt(), "stopped"),
    (ConnectionError(), "broken"), (TimeoutError(), "broken")])
def test_terminal(end, status):
    out = io.StringIO()
    items = ["Guten ", "Täg"] + ([end] if end else [])
    assert print_stream(parts(*items), out) == ("Guten Täg", status)
    assert ("not complete" in out.getvalue()) is (status != "done")


def test_line_breaks_stay_inside_one_event():
    text = sse("delta", {"text": "a\n\nb"})
    assert text.count("\n") == 3 and text.endswith("\n\n")


class SlowModel:
    """Sends numbers. Remembers if it was closed."""

    def __init__(self, fail_at=None, count=500):
        self.fail_at, self.count = fail_at, count
        self.sent, self.closed = 0, threading.Event()

    async def __call__(self, question):
        try:
            for i in range(self.count):
                if i == self.fail_at:
                    raise RuntimeError("model is gone: key=123")
                self.sent += 1
                yield f"{i} "
                await asyncio.sleep(0.01)
        finally:
            self.closed.set()


@pytest.fixture
def serve():
    servers = []

    def start(model):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        server = uvicorn.Server(uvicorn.Config(
            make_app(model), port=port, log_level="error"))
        thread = threading.Thread(target=server.run)
        thread.start()
        while not server.started:
            time.sleep(0.01)
        servers.append((server, thread))
        return f"http://127.0.0.1:{port}/chat"
    yield start
    for server, thread in servers:
        server.should_exit = True
        thread.join(5)


def read(url, stop_after=None):
    seen = []
    with httpx.stream("POST", url, json={"question": "count"},
                      trust_env=False) as response:
        assert response.headers["content-type"].startswith(
            "text/event-stream")
        for line in response.iter_lines():
            if line:
                seen.append(line)
            if stop_after and len(seen) >= stop_after:
                break
    return seen


def test_full_answer(serve):
    model = SlowModel(count=3)
    lines = read(serve(model))
    assert lines[0] == "event: delta"
    assert json.loads(lines[1].removeprefix("data: ")) == {"text": "0 "}
    assert lines[-2] == "event: done" and len(lines) == 8


def test_error_in_the_middle_is_an_event_without_details(serve):
    lines = read(serve(SlowModel(fail_at=2)))
    assert lines[-2] == "event: error" and "key=123" not in lines[-1]
    assert "event: done" not in lines


def test_the_model_stops_when_the_browser_goes_away(serve):
    model = SlowModel(count=500)            # would need five seconds
    read(serve(model), stop_after=4)
    assert model.closed.wait(2)
    assert model.sent < 100                 # less than one second


def test_bad_requests(serve):
    url = serve(SlowModel())
    for body in ({}, [], {"question": " "}, {"question": 5}):
        assert httpx.post(url, json=body, trust_env=False
                          ).status_code == 400
    assert httpx.post(url, content=b"{", trust_env=False).status_code == 400


def test_the_model_stops_also_while_it_is_silent(serve):
    closed = threading.Event()

    async def silent(question):
        try:
            yield "one"
            await asyncio.sleep(60)
        finally:
            closed.set()
    read(serve(silent), stop_after=2)
    assert closed.wait(2)
