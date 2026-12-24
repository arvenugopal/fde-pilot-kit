"""The small loop where the model may choose its own next look-up."""
from __future__ import annotations

from council.model import Model, Turn
from council.prompts import WORK
from council.schema import Draft
from council.tools import SPECS, ToolBox


# [region loop]
def investigate(model: Model, box: ToolBox, task: str,
                accepted: list[Draft], max_steps: int = 10) -> None:
    """Run until a draft is accepted, or no steps or calls are left."""
    turns: list[Turn] = [task]
    for _ in range(max_steps):
        reply = model.step(WORK, turns, SPECS)
        turns.append(reply)
        results = []
        for call in reply.calls:
            results.append(box.call(call))
            if accepted or box.calls > box.max_calls:
                return
        turns.append(results or "Please call submit_draft now.")
# [end loop]
