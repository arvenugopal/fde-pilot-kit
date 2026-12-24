"""A fake model that plays a script. No network and no key."""
import copy
from collections.abc import Callable, Sequence
from typing import Any

from agent_loop import Reply, Tool

# [region fake]
Step = Reply | Callable[[list[dict[str, Any]]], Reply]


class ScriptedModel:
    def __init__(self, *script: Step) -> None:
        self.script = list(script)
        self.seen: list[list[dict[str, Any]]] = []   # for the tests

    async def reply(self, messages: list[dict[str, Any]],
                    tools: Sequence[Tool]) -> Reply:
        self.seen.append(copy.deepcopy(messages))
        step = self.script.pop(0)
        return step(messages) if callable(step) else step
# [end fake]
