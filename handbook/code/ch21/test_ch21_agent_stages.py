import threading
import time

import pytest

from agent_stages import (ToolProblem, chat, chat_1, chat_given, run_all,
                          run_call)
from fake_llm import Call, FakeLlm, Reply, check_history


def get_stock(item):
    stock = {"lamp": 4, "Tür": 0}
    if item not in stock:
        raise ToolProblem(f"unknown item '{item}'")
    return {"item": item, "stock": stock[item]}


TOOLS = {"get_stock": get_stock}


def want(*items):
    calls = tuple(Call(f"c{i}", "get_stock", {"item": item})
                  for i, item in enumerate(items))
    return Reply(calls=calls, stop="tools")


def test_given():
    messages = []
    assert chat_given(FakeLlm("Hello"), messages, "Hi") == "Hello"
    assert [m["role"] for m in messages] == ["user", "assistant"]


def test_stage1_two_steps_then_a_second_question():
    llm, messages = FakeLlm(want("lamp"), want("Tür"), "4 and 0", "ok"), []
    assert chat_1(llm, TOOLS, messages, "Stock?") == "4 and 0"
    assert chat_1(llm, TOOLS, messages, "Thanks") == "ok"
    assert '"stock": 4' in llm.seen[1][-1]["results"][0]["content"]


def test_stage2_is_parallel_and_keeps_order():
    gate = threading.Barrier(3, timeout=2)      # all three must be inside

    def slow(n):
        gate.wait()
        time.sleep(0.02 * (3 - n))
        return n
    calls = tuple(Call(f"c{n}", "slow", {"n": n}) for n in range(3))
    results = run_all(calls, lambda c: run_call({"slow": slow}, c))
    assert [(r["id"], r["content"]) for r in results] == [
        ("c0", "0"), ("c1", "1"), ("c2", "2")]


@pytest.mark.parametrize("call,part", [
    (Call("x", "zap", {}), "no tool 'zap'"),
    (Call("x", "get_stock", {}), "missing"),
    (Call("x", "get_stock", {"item": "lamp", "b": 1}), "unexpected"),
    (Call("x", "get_stock", {"item": "sofa"}), "unknown item"),
    (Call("x", "bug", {"n": 0}), "the tool failed"),
    (Call("x", "type_bug", {}), "the tool failed"),
    (Call("x", "key_bug", {}), "the tool failed"),
    (Call("x", "not_json", {}), "the tool failed")])
def test_stage3_errors(call, part):
    tools = TOOLS | {"bug": lambda n: 1 / n, "not_json": lambda: {1, 2},
                     "type_bug": lambda: 1 + "secret",
                     "key_bug": lambda: {}["password"]}
    result = run_call(tools, call)
    assert result["id"] == "x" and result["is_error"]
    assert part in result["content"]
    assert "password" not in result["content"]


def test_stage3_the_model_can_repair():
    llm = FakeLlm(want("lamp", "sofa"), want("Tür"), "done")
    assert chat(llm, TOOLS, [], "Stock?") == "done"


def test_stage4_limit():
    llm, messages = FakeLlm(*[want("lamp")] * 2, "I found only a part."), []
    assert chat(llm, TOOLS, messages, "?", max_steps=3).startswith("I found")
    assert len(llm.seen) == 3
    check_history(messages + [{"role": "user", "content": "next"}])
    with pytest.raises(RuntimeError):
        chat(FakeLlm(want("lamp")), TOOLS, [], "?", max_steps=1)
    with pytest.raises(ValueError):
        chat(FakeLlm(), TOOLS, [], "?", max_steps=0)


def test_empty_answer_ends_the_loop():
    assert chat(FakeLlm(""), TOOLS, [], "?") == ""


@pytest.mark.parametrize("messages", [
    [], [{"role": "assistant", "content": "x"}],
    [{"role": "user", "content": "x"},
     {"role": "tool", "results": [{"id": "a"}]}],
    [{"role": "assistant", "content": "", "calls": [Call("a", "t", {})]},
     {"role": "user", "content": "x"}]])
def test_the_fake_is_strict(messages):
    with pytest.raises(ValueError, match="400"):
        check_history(messages)


@pytest.mark.parametrize("stop", ["length", "refused"])
@pytest.mark.parametrize("calls", [(), (Call("c", "write", {}),)])
def test_a_cut_reply_is_no_answer_and_runs_nothing(stop, calls):
    ran, messages = [], []
    with pytest.raises(RuntimeError, match=stop):
        chat(FakeLlm(Reply("The stock is 1", calls, stop)),
             {"write": lambda: ran.append(1)}, messages, "?")
    assert not ran
    check_history(messages)                      # still a valid history


def test_a_builtin_without_a_signature_gives_an_error_result():
    assert run_call({"max": max}, Call("x", "max", {}))["is_error"]


def test_stage_1_with_the_function_of_stage_2():
    tools = {"get_stock": get_stock}
    calls = want("lamp", "Tür").calls
    one_by_one = [run_call(tools, c) for c in calls]
    assert run_all(calls, lambda c: run_call(tools, c)) == one_by_one
