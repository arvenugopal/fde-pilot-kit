"""The only door to a language model. Everything else is normal code."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


# [region interface]
class ModelError(Exception):
    """No usable answer: timeout, refusal, broken or cut output."""


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    args: dict[str, Any]


@dataclass(frozen=True)
class Reply:
    calls: list[ToolCall]
    text: str = ""
    raw: Any = None     # vendor format, goes back unchanged


@dataclass(frozen=True)
class ToolResult:
    call: ToolCall
    text: str
    is_error: bool = False


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    args: type[BaseModel]


Turn = str | Reply | list[ToolResult]


# [region door]
class Model(Protocol):
    name: str

    def parse(self, system: str, text: str, shape: type[T]) -> T:
        """Return one filled shape or raise ModelError."""

    def step(self, system: str, turns: list[Turn],
             tools: list[ToolSpec]) -> Reply:
        """Return text, tool calls, or both."""
# [end door]
# [end interface]


@dataclass
class SpyModel:
    """Wraps a model and keeps what was sent. For tests and evaluation."""
    inner: Any
    sent: list[str] = field(default_factory=list)
    answers: list[Any] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def name(self) -> str:
        return self.inner.name

    def parse(self, system: str, text: str, shape: type[T]) -> T:
        self.sent.append(system + "\n" + text)
        try:
            self.answers.append(self.inner.parse(system, text, shape))
        except Exception as error:
            self.errors.append(str(error) or type(error).__name__)
            raise
        return self.answers[-1]

    def step(self, system: str, turns: list[Turn],
             tools: list[ToolSpec]) -> Reply:
        parts = [system]
        for turn in turns:
            if isinstance(turn, str):
                parts.append(turn)
            elif isinstance(turn, list):
                parts += [result.text for result in turn]
        self.sent.append("\n".join(parts))
        return self.inner.step(system, turns, tools)
