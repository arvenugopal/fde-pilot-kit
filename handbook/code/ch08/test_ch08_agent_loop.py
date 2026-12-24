import asyncio
import json
import time

import pytest

from agent_loop import (Limits, Reply, Tool, ToolCall, ToolProblem,
                        check_args, run_agent, run_tool)
from scripted_model import ScriptedModel
from shop_demo import GET_ORDER, SCRIPT, show

SCHEMA = {"type": "object", "required": ["n"],
          "properties": {"n": {"type": "integer"},
                         "mode": {"type": "string", "enum": ["a", "ü"]},
                         "dry": {"type": "boolean"},
                         "rate": {"type": "number"}}}


def tool(run, name="t", read_only=True, timeout_s=1.0):
    return Tool(name, "test", SCHEMA, run, read_only, timeout_s)


async def echo(**args):
    return args


def go(script, tools, limits=Limits()):
    model = ScriptedModel(*script)
    return asyncio.run(run_agent(model, tools, "task", limits)), model


def c(n, id="x", name="t", **more):
    return ToolCall(id, name, {"n": n, **more})


def assert_history_valid(messages):
    """Every call has its result in the next message, and only there."""
    for i, m in enumerate(messages):
        if m["role"] == "assistant" and m["calls"]:
            ids = [r["id"] for r in messages[i + 1]["results"]]
            assert ids == [call.id for call in m["calls"]]


@pytest.mark.parametrize("args,part", [
    ({}, "missing"), ({"n": "1"}, "integer"), ({"n": True}, "integer"),
    ({"n": 1, "x": 2}, "Unknown"), ({"n": 1, "mode": "b"}, "one of"),
    ({"n": 1, "dry": 1}, "boolean"), ({"n": None}, "integer"),
    ({"n": 1, "rate": True}, "number"), ([1], "object"), (None, "object")])
def test_bad_args(args, part):
    with pytest.raises(ToolProblem, match=part):
        check_args(SCHEMA, args)


def test_good_args():
    check_args(SCHEMA, {"n": 1, "mode": "ü", "dry": False, "rate": 2})


def test_demo_and_saved_output():
    run, model = go(SCRIPT, [GET_ORDER])
    assert run.status == "done" and run.cost == pytest.approx(0.015)
    assert_history_valid(run.messages)
    error = model.seen[1][-1]["results"][1]
    assert error["is_error"] and "A-1001" in error["text"]
    from pathlib import Path
    saved = Path(__file__).with_name("out_shop_demo.txt").read_text()
    assert show(run) == saved.strip()


def test_reads_run_together_and_keep_their_order():
    gate = asyncio.Barrier(3)               # opens when all three wait

    async def slow(n):
        await gate.wait()
        await asyncio.sleep(0.01 * (4 - n))     # the first is the slowest
        return n
    run, model = go([Reply(calls=(c(1, "a"), c(2, "b"), c(3, "c"))),
                     Reply("ok")], [tool(slow)])
    results = model.seen[1][-1]["results"]
    assert [(r["id"], r["text"]) for r in results] == [
        ("a", "1"), ("b", "2"), ("c", "3")]


def test_a_write_makes_the_batch_run_in_order():
    log = []

    async def write(n):
        log.append(("start", n))
        await asyncio.sleep(0.01)
        log.append(("end", n))
    go([Reply(calls=(c(1, "a"), c(2, "b"))), Reply("ok")],
       [tool(write, read_only=False)])
    assert log == [("start", 1), ("end", 1), ("start", 2), ("end", 2)]


def test_errors_go_back_to_the_model_without_secrets():
    async def broken(n):
        raise RuntimeError("password=hunter2")
    run, model = go([Reply(calls=(c(1, "a"), c(1, "b", name="zap"))),
                     Reply("ok")], [tool(broken)])
    a, b = model.seen[1][-1]["results"]
    assert a["is_error"] and "hunter2" not in a["text"]
    assert "hunter2" in run.trace[1]["note"]
    assert b["is_error"] and "No tool 'zap'" in b["text"]


@pytest.mark.parametrize("read_only", [True, False])
def test_tool_timeout(read_only):
    async def hangs(n):
        await asyncio.sleep(60)
    run, model = go([Reply(calls=(c(1),)), Reply("ok")],
                    [tool(hangs, read_only=read_only, timeout_s=0.01)])
    text = model.seen[1][-1]["results"][0]["text"]
    assert run.status == "done"
    assert ("may have worked" in text) is (not read_only)


def test_step_limit_stops_and_history_is_valid():
    script = [Reply(calls=(c(i),)) for i in range(99)]
    run, model = go(script, [tool(echo)], Limits(steps=5))
    assert run.status == "step_limit" and len(model.seen) == 5
    assert_history_valid(run.messages)


def test_cost_limit():
    script = [Reply(calls=(c(i),), cost=0.2) for i in range(99)]
    run, model = go(script, [tool(echo)], Limits(cost=0.5))
    assert run.status == "cost_limit" and len(model.seen) == 3
    assert run.cost == pytest.approx(0.6)       # over by a part of one call


def test_same_call_three_times_is_stuck():
    run, model = go([Reply(calls=(c(1),)) for _ in range(9)], [tool(echo)])
    assert run.status == "stuck" and len(model.seen) == 3
    assert_history_valid(run.messages)
    assert run.messages[-1]["role"] == "tool"


def test_time_limit_for_the_whole_run_keeps_the_trace():
    async def hangs(n):
        await asyncio.sleep(60)
    run, _ = go([Reply(calls=(c(1),))],
                [tool(hangs, read_only=False, timeout_s=30)],
                Limits(seconds=0.05))
    assert run.status == "time_limit"
    assert len(run.messages) == 1               # no half step in history
    assert run.trace[-1]["ok"] is None          # but we see it was started


def test_long_results_are_cut():
    async def big(n):
        return "ü" * 10_000
    run, model = go([Reply(calls=(c(1),)), Reply("ok")], [tool(big)])
    text = model.seen[1][-1]["results"][0]["text"]
    assert len(text) < 4_100 and "ü" in text and "cut" in text


def test_no_tool_call_is_done_at_once():
    run, _ = go([Reply("Hello")], [])
    assert (run.status, run.text) == ("done", "Hello")
    assert json.dumps(run.trace)


@pytest.mark.parametrize("stop", ["length", "refused"])
@pytest.mark.parametrize("with_call", [False, True])
def test_half_an_answer_is_not_done(stop, with_call):
    ran = []

    async def write(n):
        ran.append(n)
    calls = (c(1),) if with_call else ()
    run, model = go([Reply("It arrives on 28 Dec and the sec", calls, stop)],
                    [tool(write, read_only=False)])
    assert run.status == stop and run.text.startswith("It arrives")
    assert not ran and len(run.messages) == 1


@pytest.mark.parametrize("schema,args", [
    ({"type": "object"}, {}),
    ({"properties": {"ids": {"type": "array"}}}, {"ids": ["a"]}),
    ({"properties": {"n": {"type": ["integer", "null"]}}}, {"n": None}),
    ({"properties": {"n": {"anyOf": [{"type": "integer"},
                                     {"type": "null"}]}}}, {"n": 3})])
def test_fields_that_are_not_flat_are_left_to_the_tool(schema, args):
    check_args(schema, args)


def test_equal_calls_count_over_the_whole_run():
    script = [Reply(calls=(c(n),)) for n in (1, 2, 1, 3, 1)]
    run, model = go(script, [tool(echo)])
    assert run.status == "stuck" and len(model.seen) == 5
    assert "not run" in run.trace[-1]["note"]


def test_a_tool_can_have_its_own_limit_for_equal_calls():
    poll = Tool("t", "test", SCHEMA, echo, True, same_call=6)
    run, model = go([Reply(calls=(c(1),)) for _ in range(5)]
                    + [Reply("ready")], [poll])
    assert run.status == "done" and len(model.seen) == 6


def test_a_blocking_tool_is_cut_only_in_a_thread():
    """asyncio can cut only at an await. The text warns about this."""
    async def blocks(n):
        time.sleep(0.3)
        return "late"

    async def in_a_thread(n):
        return await asyncio.to_thread(time.sleep, 0.3)

    async def result_and_seconds(run):
        start = time.perf_counter()
        r = await run_tool({"t": tool(run, timeout_s=0.02)}, c(1),
                           Limits(), [])
        return r["text"], time.perf_counter() - start
    text, seconds = asyncio.run(result_and_seconds(blocks))
    assert text == '"late"' and seconds >= 0.3
    text, seconds = asyncio.run(result_and_seconds(in_a_thread))
    assert text == "Error: timeout." and seconds < 0.3


def test_four_calls_one_good_one_broken_one_slow_one_unknown():
    async def boom(n):
        raise ValueError("secret /etc/passwd")

    async def hangs(n):
        await asyncio.sleep(9)
    run, model = go([
        Reply(calls=(c(1, "a", "ok"), c(2, "b", "boom"), c(3, "c", "slow"),
                     c(4, "d", "zap"))), Reply("fin")],
        [tool(echo, "ok"), tool(boom, "boom"),
         tool(hangs, "slow", timeout_s=0.02)])
    results = model.seen[1][-1]["results"]
    assert [(r["id"], r["is_error"]) for r in results] == [
        ("a", False), ("b", True), ("c", True), ("d", True)]
    assert "passwd" not in str(results)
