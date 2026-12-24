"""An event loop for tests: waiting takes no real time."""
import asyncio
import selectors
from collections.abc import Coroutine
from typing import Any


# [region jump]
class JumpSelector(selectors.DefaultSelector):
    """Instead of sleeping, move the clock forward."""

    def __init__(self) -> None:
        super().__init__()
        self.now = 0.0

    def select(self, timeout: float | None = None) -> list:
        events = super().select(0)
        if not events:
            if timeout is None:
                raise RuntimeError("everybody waits forever: deadlock")
            self.now += max(timeout, 0)
        return events


class JumpLoop(asyncio.SelectorEventLoop):
    def __init__(self) -> None:
        self.jump = JumpSelector()
        super().__init__(self.jump)

    def time(self) -> float:
        return self.jump.now


def run_fast(main: Coroutine[Any, Any, Any]) -> Any:
    with asyncio.Runner(loop_factory=JumpLoop) as runner:
        return runner.run(main)
# [end jump]
