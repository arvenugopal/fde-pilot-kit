import asyncio
import json
import time

import pytest

import llm_bugs as b
from fake_llm import Call, FakeLlm, Reply, check_history

CALLS = [Call("c1", "stock", {"item": "lamp"}),
         Call("c2", "stock", {"item": "desk"})]


def run(call):
    return call.args["item"]


def test_ids():
    wrong = b.answer_calls_broken(CALLS, run)
    assert [r["content"] for r in wrong] == ["desk", "desk"]     # silent!
    right = b.answer_calls(CALLS, run)
    assert [(r["id"], r["content"]) for r in right] == [
        ("c1", "lamp"), ("c2", "desk")]


def test_order():
    def new():
        return (FakeLlm(Reply(calls=tuple(CALLS), stop="tools"), "ok"),
                [{"role": "user", "content": "?"}])
    llm, messages = new()
    with pytest.raises(ValueError, match="400: results"):
        b.tool_step_broken(llm, messages, run)
    llm, messages = new()
    assert b.tool_step(llm, messages, run).text == "ok"
    for step in (b.tool_step, b.tool_step_broken):      # without tools
        assert step(FakeLlm("hi"), [{"role": "user", "content": "?"}],
                    run).text == "hi"


def long_history(turns, tool_steps):
    messages = []
    for t in range(turns):
        messages.append({"role": "user", "content": f"q{t}"})
        for s in range(tool_steps):
            messages += [
                {"role": "assistant", "content": "",
                 "calls": (Call(f"{t}-{s}", "x", {}),)},
                {"role": "tool", "results": [{"id": f"{t}-{s}"}]}]
        messages.append({"role": "assistant", "content": f"a{t}"})
    return messages + [{"role": "user", "content": "now"}]


def test_history():
    with pytest.raises(ValueError, match="400"):
        check_history(b.shorten_broken(long_history(5, 2), 9))
    for turns in range(6):
        for steps in range(4):
            for keep in range(1, 30):
                full = long_history(turns, steps)
                short = b.shorten(full, keep)
                check_history(short)
                assert len(short) <= keep and short[-1]["content"] == "now"
    # inside one very long turn there is no safe cut: keep the whole turn
    turn = long_history(2, 4)[:-2]
    short = b.shorten(turn, 3)
    check_history(short)
    assert short[0]["content"] == "q1" and len(short) == 9
    assert b.shorten([], 3) == []


def test_cut_json():
    full = json.dumps([{"id": i} for i in range(40)])
    cut = Reply(full[:200], stop="length")
    assert 0 < len(b.read_items_broken(cut)) < 40       # items are lost
    with pytest.raises(b.CutAnswer):
        b.read_items(cut)
    assert len(b.read_items(Reply(full))) == 40


class SlowLlm:
    def chat(self, messages, tools=(), may_call=True):
        time.sleep(0.1)
        return Reply("ok")


def seconds_for_five(handler):
    async def five():
        return await asyncio.gather(
            *(handler(SlowLlm(), "?") for _ in range(5)))
    start = time.perf_counter()
    assert asyncio.run(five()) == ["ok"] * 5
    return time.perf_counter() - start


def test_blocking():
    broken = seconds_for_five(b.handle_broken)
    assert broken >= 0.5 and seconds_for_five(b.handle) < broken * 0.8


def test_history_limit_in_the_claude_format():
    """There, a tool result is also a user message. The text warns."""
    messages = [
        {"role": "user", "content": "q"},
        {"role": "assistant", "content": [{"type": "tool_use", "id": "a"}]},
        {"role": "user", "content": [{"type": "tool_result",
                                      "tool_use_id": "a"}]},
        {"role": "assistant", "content": "ok"},
        {"role": "user", "content": "next"}]
    first = b.shorten(messages, 3)[0]
    assert first["content"][0]["type"] == "tool_result"      # a 400
