"""Real model clients behind the same interface. One class per vendor.

Request shapes are tested against a fake HTTP server (tests/). They were
never sent to a real API here. Keys come from the environment."""
from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from council.model import (ModelError, Reply, ToolCall, ToolResult, ToolSpec,
                           Turn)
from council.schema import flat_schema

T = TypeVar("T", bound=BaseModel)


# [region safe]
def safe(call: Callable[[], Any]) -> Any:
    """The SDK retries short errors itself. What is left becomes ours."""
    try:
        return call()
    except Exception as error:      # each SDK has its own error classes
        raise ModelError(type(error).__name__) from error


def fill(shape: type[T], text: str) -> T:
    try:
        return shape.model_validate_json(text)
    except ValidationError as error:
        raise ModelError("the answer does not fit the shape") from error
# [end safe]


# [region claude]
class ClaudeModel:
    def __init__(self, client: Any = None,
                 name: str = "claude-sonnet-5-6") -> None:
        import anthropic
        self.client, self.name = client or anthropic.Anthropic(), name

    def parse(self, system: str, text: str, shape: type[T]) -> T:
        reply = safe(lambda: self.client.messages.create(
            model=self.name, max_tokens=8000, system=system,
            messages=[{"role": "user", "content": text}],
            output_config={"format": {"type": "json_schema",
                                      "schema": flat_schema(shape)}}))
        if reply.stop_reason != "end_turn":
            raise ModelError(f"stopped: {reply.stop_reason}")
        return fill(shape, "".join(
            b.text for b in reply.content if b.type == "text"))

    def step(self, system: str, turns: list[Turn],
             tools: list[ToolSpec]) -> Reply:
        messages: list[dict[str, Any]] = []
        for turn in turns:
            if isinstance(turn, Reply):
                messages.append({"role": "assistant", "content": turn.raw})
            elif isinstance(turn, str):
                messages.append({"role": "user", "content": turn})
            else:
                messages.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": r.call.id,
                     "content": r.text, "is_error": r.is_error}
                    for r in turn]})
        reply = safe(lambda: self.client.messages.create(
            model=self.name, max_tokens=8000, system=system,
            messages=messages, tools=[
                {"name": t.name, "description": t.description,
                 "strict": True, "input_schema": flat_schema(t.args)}
                for t in tools]))
        if reply.stop_reason not in ("end_turn", "tool_use"):
            raise ModelError(f"stopped: {reply.stop_reason}")
        return Reply(
            [ToolCall(b.id, b.name, b.input) for b in reply.content
             if b.type == "tool_use"],
            "".join(b.text for b in reply.content if b.type == "text"),
            raw=reply.content)
# [end claude]


# [region openai]
class OpenAIModel:
    def __init__(self, client: Any = None,
                 name: str = "gpt-6.2-sol") -> None:
        import openai
        self.client, self.name = client or openai.OpenAI(), name

    def _create(self, system: str, items: list[Any], **more: Any) -> Any:
        reply = safe(lambda: self.client.responses.create(
            model=self.name, store=False,       # keep nothing at the vendor
            include=["reasoning.encrypted_content"],
            input=[{"role": "developer", "content": system}, *items],
            **more))
        if reply.status != "completed":
            raise ModelError(f"stopped: {reply.status}")
        return reply

    def parse(self, system: str, text: str, shape: type[T]) -> T:
        reply = self._create(
            system, [{"role": "user", "content": text}],
            text={"format": {"type": "json_schema", "strict": True,
                             "name": shape.__name__,
                             "schema": flat_schema(shape)}})
        return fill(shape, reply.output_text)   # a refusal does not fit

    # [region openai_step]
    def step(self, system: str, turns: list[Turn],
             tools: list[ToolSpec]) -> Reply:
        items: list[Any] = []
        for turn in turns:
            if isinstance(turn, Reply):
                items += turn.raw
            elif isinstance(turn, str):
                items.append({"role": "user", "content": turn})
            else:
                items += [{"type": "function_call_output",
                           "call_id": r.call.id, "output": r.text}
                          for r in turn]
        reply = self._create(system, items, tools=[
            {"type": "function", "name": t.name, "strict": True,
             "description": t.description,
             "parameters": flat_schema(t.args)} for t in tools])
        return Reply(
            [ToolCall(o.call_id, o.name,
                      safe(lambda o=o: json.loads(o.arguments)))
             for o in reply.output if o.type == "function_call"],
            reply.output_text, raw=reply.output)
    # [end openai_step]
# [end openai]


# [region gemini]
class GeminiModel:
    def __init__(self, client: Any = None,
                 name: str = "gemini-helium") -> None:
        from google import genai
        self.client, self.name = client or genai.Client(), name

    def _create(self, system: str, steps: Any, **more: Any) -> Any:
        reply = safe(lambda: self.client.interactions.create(
            model=self.name, store=False,       # keep nothing at the vendor
            system_instruction=system, input=steps, **more))
        if reply.status not in ("completed", "requires_action"):
            raise ModelError(f"stopped: {reply.status}")
        return reply

    def parse(self, system: str, text: str, shape: type[T]) -> T:
        reply = self._create(system, text, response_format={
            "type": "text", "mime_type": "application/json",
            "schema": flat_schema(shape)})
        return fill(shape, reply.output_text or "")

    # [region gemini_step]
    def step(self, system: str, turns: list[Turn],
             tools: list[ToolSpec]) -> Reply:
        steps: list[Any] = []
        for turn in turns:
            if isinstance(turn, Reply):
                steps += turn.raw
            elif isinstance(turn, str):
                steps.append({"type": "user_input", "content": [
                    {"type": "text", "text": turn}]})
            else:
                steps += [{"type": "function_result", "name": r.call.name,
                           "call_id": r.call.id, "is_error": r.is_error,
                           "result": [{"type": "text", "text": r.text}]}
                          for r in turn]
        reply = self._create(system, steps, tools=[
            {"type": "function", "name": t.name,
             "description": t.description,
             "parameters": flat_schema(t.args)} for t in tools])
        return Reply(
            [ToolCall(s.id, s.name, s.arguments) for s in reply.steps
             if s.type == "function_call"],
            reply.output_text or "", raw=reply.steps)
    # [end gemini_step]
# [end gemini]


VENDORS = {"claude": ClaudeModel, "openai": OpenAIModel,
           "gemini": GeminiModel}
