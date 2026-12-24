import asyncio

import pytest

from llm_gateway import Answer, Gateway, OverBudget, TryLater

PRICES = {"small": (1.0, 10.0)}


def gate(send, budget=1_000_000, **more):
    waits = []

    async def sleep(seconds):
        waits.append(seconds)
    return Gateway(send, PRICES, budget, sleep=sleep, **more), waits


def script(*steps):
    left = list(steps)

    async def send(model, prompt, max_out):
        step = left.pop(0)
        if isinstance(step, Exception):
            raise step
        if step == "hang":
            await asyncio.sleep(60)
        return step if isinstance(step, Answer) else Answer(step, 100, 20)
    return send, left


def run(coroutine):
    return asyncio.run(coroutine)


def text(coroutine):
    return run(coroutine).text


def statuses(g):
    return [t["status"] for t in g.trace]


def test_cost_and_cache_per_tenant():
    send, left = script("a", "b")
    g, _ = gate(send)
    assert text(g.ask("t1", "small", "hi")) == "a"
    assert g.spent == 100 * 1 + 20 * 10          # 300 millionths
    assert text(g.ask("t1", "small", "hi")) == "a"       # no second call
    assert text(g.ask("t2", "small", "hi")) == "b"       # other customer
    assert statuses(g) == ["end", "cache", "end"] and not left
    assert g.reserved == 0


def test_retry_waits_as_the_server_asks():
    send, _ = script(TryLater(7), TryLater(), "ok")
    g, waits = gate(send)
    assert text(g.ask("t", "small", "hi")) == "ok"
    assert 7 <= waits[0] <= 7.5 and 0 <= waits[1] <= 1
    assert [t["attempt"] for t in g.trace] == [1, 2, 3]


def test_gives_up_without_a_last_wait():
    send, _ = script(TryLater(), TryLater(), TryLater())
    g, waits = gate(send)
    with pytest.raises(TryLater):
        run(g.ask("t", "small", "hi"))
    assert len(waits) == 2 and g.reserved == 0


def test_a_wrong_request_is_not_repeated():
    send, left = script(ValueError("400"), "never")
    g, _ = gate(send)
    with pytest.raises(ValueError):
        run(g.ask("t", "small", "hi"))
    assert left == ["never"] and g.reserved == 0


def test_timeout_counts_the_worst_cost():
    send, _ = script("hang", "ok")
    g, _ = gate(send, timeout_s=0.01)
    assert text(g.ask("t", "small", "hi", max_out=1000)) == "ok"
    worst = (2 + 50) * 1 + 1000 * 10
    assert g.spent == worst + 300
    assert statuses(g) == ["timeout", "end"]


def test_budget_also_for_calls_at_the_same_time():
    async def send(model, prompt, max_out):
        await asyncio.sleep(0.01)
        return Answer(prompt, 51, 1000)          # uses everything
    g, _ = gate(send, budget=3 * (51 + 10_000))  # exactly three calls

    async def many():
        return await asyncio.gather(
            *(g.ask("t", "small", str(i), 1000) for i in range(9)),
            return_exceptions=True)
    results = run(many())
    assert sum(isinstance(r, Answer) for r in results) == 3
    assert sum(isinstance(r, OverBudget) for r in results) == 6
    assert g.spent == g.budget and g.reserved == 0


def test_whole_numbers_let_the_third_call_in():
    """As floats, 0.1 + 0.1 + 0.1 is more than 0.3."""
    async def send(model, prompt, max_out):
        await asyncio.sleep(0.01)
        return Answer(prompt, 1, 1)
    g, _ = gate(send, budget=300_000)
    g.prices = {"m": (0.0, 0.1)}

    async def three():
        return await asyncio.gather(*(
            g.ask("t", "m", str(i), 1_000_000) for i in range(3)))
    assert len(run(three())) == 3


def test_message_frame_fits_into_the_estimate():
    script_send, _ = script(Answer("ok", 2 + 9, 100))
    g, _ = gate(script_send, budget=52 + 1000)
    run(g.ask("t", "small", "Hi", max_out=100))
    assert g.spent == 11 + 1000 <= g.budget


def test_a_cut_answer_is_not_cached():
    cut = Answer('{"items": [1, 2', 5, 5, stop="length")
    send, left = script(cut, "full")
    g, _ = gate(send)
    assert run(g.ask("t", "small", "hi")).stop == "length"
    assert text(g.ask("t", "small", "hi")) == "full" and not left
    assert statuses(g) == ["length", "end"]
