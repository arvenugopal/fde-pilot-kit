from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, TypedDict


class Message(TypedDict):
    role: str
    content: str


class LLMUnavailable(RuntimeError):
    """The provider cannot be reached or is not configured (no key, server down)."""


@dataclass
class Completion:
    text: str
    model: str
    provider: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0
    cost: float = 0.0
    raw: dict[str, Any] = field(default_factory=dict)


def estimate_tokens(text: str) -> int:
    """Rough count (about 4 characters a token) for providers that report nothing."""
    return max(1, len(text) // 4)


@dataclass
class LLM:
    provider: str
    name: str
    price_in_per_mtok: float = 0.0
    price_out_per_mtok: float = 0.0
    temperature: float = 0.0
    max_tokens: int = 800
    options: dict[str, Any] = field(default_factory=dict)

    @property
    def is_baseline(self) -> bool:
        return self.provider == "baseline"

    @property
    def label(self) -> str:
        return f"{self.provider}:{self.name}"

    def cost(self, input_tokens: int, output_tokens: int) -> float:
        return input_tokens / 1e6 * self.price_in_per_mtok + output_tokens / 1e6 * self.price_out_per_mtok

    def complete(self, system: str, messages: list[Message], *, json_mode: bool = False) -> Completion:
        raise NotImplementedError

    def check(self) -> None:
        """Raise LLMUnavailable if the provider is not usable right now."""


def parse_json(text: str) -> Any:
    """Models wrap JSON in prose or code fences more often than they should."""
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    for open_c, close_c in (("{", "}"), ("[", "]")):
        start, end = text.find(open_c), text.rfind(close_c)
        if start != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                continue
    raise ValueError("no JSON object in model output")
