"""Problem 1: a chat loop learns to use tools, one stage at a time."""
import inspect
import json
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from fake_llm import Call, Llm, Message

Tools = dict[str, Callable[..., Any]]


# [region given]
def chat_given(llm: Llm, messages: list[Message], text: str) -> str:
    messages.append({"role": "user", "content": text})
    reply = llm.chat(messages)
    messages.append({"role": "assistant", "content": reply.text})
    return reply.text
# [end given]


# [region stage1]
def chat_1(llm: Llm, tools: Tools, messages: list[Message],
           text: str) -> str:
    messages.append({"role": "user", "content": text})
    while True:
        reply = llm.chat(messages, list(tools))
        messages.append({"role": "assistant", "content": reply.text,
                         "calls": reply.calls})
        if not reply.calls:
            return reply.text
        results = [{"id": call.id, "content": json.dumps(
                        tools[call.name](**call.args))}
                   for call in reply.calls]
        messages.append({"role": "tool", "results": results})
# [end stage1]


# [region stage2]
def run_all(calls: tuple[Call, ...],
            run_one: Callable[[Call], Message]) -> list[Message]:
    with ThreadPoolExecutor(max_workers=8) as pool:
        # map gives the results in the order of the calls
        return list(pool.map(run_one, calls))
# [end stage2]


# [region stage3]
class ToolProblem(Exception):
    """A tool raises this when the model should read the text."""


def run_call(tools: Tools, call: Call) -> Message:
    """Always one result with the id of the call. Never an exception."""
    def failed(text: str) -> Message:
        return {"id": call.id, "content": f"Error: {text}",
                "is_error": True}

    tool = tools.get(call.name)
    if tool is None:
        return failed(f"no tool '{call.name}'. Use: {', '.join(tools)}.")
    try:
        inspect.signature(tool).bind(**call.args)   # only a check
    except (TypeError, ValueError) as error:
        return failed(f"wrong arguments: {error}.")
    try:
        return {"id": call.id, "content": json.dumps(tool(**call.args))}
    except ToolProblem as error:
        return failed(str(error))
    except Exception:                               # log it, hide it
        return failed("the tool failed. Do not try the same call again.")
# [end stage3]


# [region stage4]
def chat(llm: Llm, tools: Tools, messages: list[Message], text: str,
         max_steps: int = 6) -> str:
    if max_steps < 1:
        raise ValueError("max_steps must be at least 1")
    messages.append({"role": "user", "content": text})
    for step in range(1, max_steps + 1):
        last = step == max_steps
        reply = llm.chat(messages, list(tools), may_call=not last)
        if reply.stop in ("length", "refused"):     # not a full answer
            raise RuntimeError(f"the reply ended with: {reply.stop}")
        if last and reply.calls:
            raise RuntimeError("the model called a tool, but may not")
        messages.append({"role": "assistant", "content": reply.text,
                         "calls": reply.calls})
        if not reply.calls:
            return reply.text
        messages.append({"role": "tool", "results": run_all(
            reply.calls, lambda call: run_call(tools, call))})
    raise AssertionError("not reachable")
# [end stage4]
