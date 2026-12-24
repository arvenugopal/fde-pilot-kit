import asyncio
import contextvars
import json
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter)

from agent_demo import run_agent
from otel_demo import make_tracer, traced_chat
from tracelog import (CONTENT_KEYS, Price, Tracer, cost_usd, pseudonym,
                      tree)


def test_parent_child_and_one_trace_id():
    lines = []
    tracer = Tracer(lines.append)
    with tracer.span("outer"):
        with tracer.span("inner"):
            pass
    inner, outer = map(json.loads, lines)
    assert inner["trace_id"] == outer["trace_id"]
    assert inner["parent_id"] == outer["span_id"]
    assert outer["parent_id"] is None
    with tracer.span("next request"):
        pass
    assert json.loads(lines[-1])["trace_id"] != outer["trace_id"]


def test_error_is_logged_and_raised_again():
    lines = []
    tracer = Tracer(lines.append)
    with pytest.raises(ValueError):
        with tracer.span("tool"):
            raise ValueError("secret text")
    span = json.loads(lines[0])
    assert span["status"] == "error"
    assert span["attributes"] == {"error.type": "ValueError"}
    assert "secret text" not in lines[0]


def test_content_is_removed_unless_asked():
    facts = {"gen_ai.input.messages": "my IBAN is ...", "app.steps": 1}
    for keep, expected in ((False, "[not logged]"), (True, "my IBAN is ...")):
        lines = []
        with Tracer(lines.append, keep_content=keep).span("chat", facts):
            pass
        found = json.loads(lines[0])["attributes"]
        assert found == {"gen_ai.input.messages": expected, "app.steps": 1}
    assert facts["gen_ai.input.messages"] == "my IBAN is ..."


def test_parallel_requests_do_not_mix():
    lines = []
    tracer = Tracer(lines.append)

    async def request(name):
        with tracer.span(f"root {name}"):
            await asyncio.sleep(0)
            with tracer.span(f"child {name}"):
                await asyncio.sleep(0)

    async def main():
        await asyncio.gather(*(request(i) for i in range(50)))
    asyncio.run(main())
    threads = [threading.Thread(target=lambda i=i: asyncio.run(request(i)))
               for i in range(50, 60)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    spans = [json.loads(line) for line in lines]
    roots = {s["name"].split()[1]: s for s in spans if not s["parent_id"]}
    children = [s for s in spans if s["parent_id"]]
    assert len(roots) == len(children) == 60
    for child in children:
        root = roots[child["name"].split()[1]]
        assert child["parent_id"] == root["span_id"]
        assert child["trace_id"] == root["trace_id"]


def spans_from_a_thread_pool(keep_context):
    lines = []
    tracer = Tracer(lines.append)

    def tool(number):
        with tracer.span(f"tool {number}"):
            pass
    with ThreadPoolExecutor() as pool, tracer.span("root"):
        for number in range(3):
            if keep_context:
                pool.submit(contextvars.copy_context().run, tool, number)
            else:
                pool.submit(tool, number)
        pool.shutdown(wait=True)
    *tools, root = map(json.loads, lines)
    return [span["parent_id"] == root["span_id"] for span in tools]


def test_thread_pool_needs_the_context():
    assert spans_from_a_thread_pool(keep_context=False) == [False] * 3
    assert spans_from_a_thread_pool(keep_context=True) == [True] * 3


def test_stream_closed_by_another_task():
    lines = []
    tracer = Tracer(lines.append)

    async def stream():
        with tracer.span("stream"):
            yield "a"
            yield "b"

    async def main():
        parts = stream()
        await asyncio.create_task(anext(parts))
        await asyncio.create_task(parts.aclose())
    asyncio.run(main())
    assert json.loads(lines[0])["name"] == "stream"


def test_every_standard_content_field_is_removed():
    lines = []
    with Tracer(lines.append).span("x", dict.fromkeys(CONTENT_KEYS, "IBAN")):
        pass
    assert "IBAN" not in lines[0] and len(CONTENT_KEYS) == 10


def test_limit_other_names_are_not_removed():
    lines = []
    with Tracer(lines.append).span("x", {"my.prompt": "IBAN"}):
        pass
    assert "IBAN" in lines[0]  # so never put user text there


def test_cost():
    price = Price(input=2.0, cached_input=0.2, output=10.0)
    assert cost_usd(price, 6200, 5000, 180) == pytest.approx(0.0052)
    assert cost_usd(price, 0, 0, 0) == 0
    with pytest.raises(ValueError):
        cost_usd(price, 10, 20, 0)


def test_pseudonym():
    one = pseudonym("lena@example.com", b"a")
    assert one == pseudonym("lena@example.com", b"a") and len(one) == 16
    assert one != pseudonym("lena@example.com", b"b")
    assert "lena" not in one


def test_demo_trace():
    lines = []
    run_agent(lines.append)
    assert len(lines) == 6
    assert len({json.loads(line)["trace_id"] for line in lines}) == 1
    assert "Lena" not in "".join(lines) and "lena" not in "".join(lines)
    assert "TimeoutError" in tree(lines)


def test_opentelemetry_version():
    exporter = InMemorySpanExporter()
    traced_chat(make_tracer(exporter))
    span, = exporter.get_finished_spans()
    assert span.name == "chat model-a"
    assert span.attributes["gen_ai.prompt.version"] == "v7"
