"""Problem 9: five broken pieces of LLM code, each with its fix."""
import asyncio
import json
from collections.abc import Callable
from typing import Any

from fake_llm import Call, Llm, Message, Reply


# [region ids_broken]
def answer_calls_broken(calls: list[Call],
                        run: Callable[[Call], str]) -> list[Message]:
    results = {call.name: run(call) for call in calls}
    return [{"id": call.id, "content": results[call.name]}
            for call in calls]
# [end ids_broken]


# [region ids_fixed]
def answer_calls(calls: list[Call],
                 run: Callable[[Call], str]) -> list[Message]:
    return [{"id": call.id, "content": run(call)} for call in calls]
# [end ids_fixed]


# [region order_broken]
def tool_step_broken(llm: Llm, messages: list[Message],
                     run: Callable[[Call], str]) -> Reply:
    reply = llm.chat(messages)
    if not reply.calls:
        return reply
    results = answer_calls(list(reply.calls), run)
    messages.append({"role": "tool", "results": results})
    messages.append({"role": "assistant", "content": reply.text,
                     "calls": reply.calls})
    return llm.chat(messages)
# [end order_broken]


# [region order_fixed]
def tool_step(llm: Llm, messages: list[Message],
              run: Callable[[Call], str]) -> Reply:
    reply = llm.chat(messages)
    if not reply.calls:
        return reply
    results = answer_calls(list(reply.calls), run)
    messages += [
        {"role": "assistant", "content": reply.text, "calls": reply.calls},
        {"role": "tool", "results": results}]
    return llm.chat(messages)
# [end order_fixed]


# [region history_broken]
def shorten_broken(messages: list[Message], keep: int) -> list[Message]:
    return messages[-keep:]
# [end history_broken]


# [region history_fixed]
def shorten(messages: list[Message], keep: int) -> list[Message]:
    """Keep about `keep` messages. Cut only before a user message."""
    starts = [i for i, m in enumerate(messages) if m["role"] == "user"]
    for start in starts:
        if len(messages) - start <= keep:
            return messages[start:]
    return messages[starts[-1]:] if starts else messages
# [end history_fixed]


# [region cut_broken]
def read_items_broken(reply: Reply) -> list[dict[str, Any]]:
    try:
        return json.loads(reply.text)
    except json.JSONDecodeError:            # "repair" the JSON
        return json.loads(reply.text[:reply.text.rfind("}") + 1] + "]")
# [end cut_broken]


# [region cut_fixed]
class CutAnswer(Exception):
    """Ask again with a higher limit, or with a smaller input."""


def read_items(reply: Reply) -> list[dict[str, Any]]:
    if reply.stop == "length":
        raise CutAnswer(f"the answer stopped after {len(reply.text)} "
                        "characters")
    return json.loads(reply.text)
# [end cut_fixed]


# [region block_broken]
async def handle_broken(llm: Llm, question: str) -> str:
    messages = [{"role": "user", "content": question}]
    return llm.chat(messages).text          # blocks the whole server
# [end block_broken]


# [region block_fixed]
async def handle(llm: Llm, question: str) -> str:
    messages = [{"role": "user", "content": question}]
    async with asyncio.timeout(60):
        reply = await asyncio.to_thread(llm.chat, messages)
    return reply.text
# [end block_fixed]
