"""The model behind an interface, and a strict fake for tests."""
import copy
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Protocol

# [region types]
Message = dict[str, Any]


@dataclass(frozen=True)
class Call:
    id: str
    name: str
    args: dict[str, Any]


@dataclass(frozen=True)
class Reply:
    text: str = ""
    calls: tuple[Call, ...] = ()
    stop: str = "end"               # or "tools", "length", "refused"


class Llm(Protocol):
    def chat(self, messages: list[Message], tools: Sequence[str] = (),
             may_call: bool = True) -> Reply: ...
# [end types]


# [region check]
def check_history(messages: list[Message]) -> None:
    """Refuse what a real API also refuses with an error 400."""
    open_ids: list[str] = []
    for m in messages:
        if m["role"] == "tool":
            ids = [r["id"] for r in m["results"]]
            if sorted(ids) != sorted(open_ids):
                raise ValueError(f"400: results {ids}, calls {open_ids}")
            open_ids = []
            continue
        if open_ids:
            raise ValueError(f"400: no result for {open_ids}")
        if m["role"] == "assistant":
            open_ids = [c.id for c in m.get("calls", ())]
    if open_ids or not messages or messages[-1]["role"] == "assistant":
        raise ValueError("400: the last message must be user or tool")
# [end check]


# [region fake]
class FakeLlm:
    def __init__(self, *script: Reply | str) -> None:
        self.script = list(script)
        self.seen: list[list[Message]] = []

    def chat(self, messages: list[Message], tools: Sequence[str] = (),
             may_call: bool = True) -> Reply:
        check_history(messages)
        self.seen.append(copy.deepcopy(messages))
        step = self.script.pop(0)
        return Reply(step) if isinstance(step, str) else step
# [end fake]
