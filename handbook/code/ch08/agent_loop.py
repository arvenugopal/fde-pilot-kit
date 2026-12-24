"""An agent loop in plain Python. The model sits behind an interface."""
import asyncio
import json
import time
from collections import Counter
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol


# [region types]
@dataclass(frozen=True)
class ToolCall:
    id: str                          # the result must carry the same id
    name: str
    args: dict[str, Any]


@dataclass(frozen=True)
class Reply:                         # one answer of the model
    text: str = ""
    calls: tuple[ToolCall, ...] = ()
    stop: str = "end"                # "end", "tools", "length", "refused"
    cost: float = 0.0                # in dollars, from the usage numbers


class Model(Protocol):
    async def reply(self, messages: list[dict[str, Any]],
                    tools: Sequence["Tool"]) -> Reply: ...
# [end types]


# [region tool]
class ToolProblem(Exception):
    """An error text that is written for the model."""


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    schema: dict[str, Any]                  # JSON Schema of the arguments
    run: Callable[..., Awaitable[Any]]
    read_only: bool = False                 # safe default: it may write
    timeout_s: float = 10.0
    same_call: int | None = None            # more than Limits.same_call
    check_here: bool = True                 # False: the tool checks args
# [end tool]


# [region validate]
TYPES = {"string": str, "integer": int, "number": (int, float),
         "boolean": bool}


def check_args(schema: dict[str, Any], args: Any) -> None:
    """A small part of JSON Schema: flat fields, required, type, enum."""
    if not isinstance(args, dict):
        raise ToolProblem("The arguments must be one JSON object.")
    fields = schema.get("properties", {})
    for name in schema.get("required", []):
        if name not in args:
            raise ToolProblem(f"Field '{name}' is missing.")
    for name, value in args.items():
        if name not in fields:
            raise ToolProblem(f"Unknown field '{name}'. "
                              f"Use: {', '.join(fields)}.")
        rule = fields[name]
        wanted = TYPES.get(str(rule.get("type")))
        if wanted is None:
            continue                        # lists, objects: not here
        is_bool = isinstance(value, bool)   # in Python, True is an int
        if (not isinstance(value, wanted)
                or is_bool != (rule["type"] == "boolean")):
            raise ToolProblem(f"Field '{name}' must be {rule['type']}.")
        if "enum" in rule and value not in rule["enum"]:
            raise ToolProblem(f"Field '{name}' must be one of "
                              f"{rule['enum']}.")
# [end validate]


# [region limits]
@dataclass(frozen=True)
class Limits:
    steps: int = 8                   # calls to the model
    cost: float = 0.50               # dollars for the whole run
    seconds: float = 60.0            # for the whole run
    same_call: int = 3               # the third equal call stops the run
    result_chars: int = 4_000        # longer results are cut


@dataclass
class Run:
    status: str = "running"
    text: str = ""
    cost: float = 0.0
    messages: list[dict[str, Any]] = field(default_factory=list)
    trace: list[dict[str, Any]] = field(default_factory=list)
# [end limits]


# [region run_tool]
async def run_tool(tools: dict[str, Tool], call: ToolCall, limits: Limits,
                   trace: list[dict[str, Any]]) -> dict[str, Any]:
    """Always gives back one result. It never raises an error."""
    start, ok, tool = time.perf_counter(), False, tools.get(call.name)
    entry = {"kind": "tool", "name": call.name, "args": call.args,
             "ok": None, "note": "started"}
    trace.append(entry)                     # stays, even if we are cut off
    detail = ""
    try:
        if tool is None:
            raise ToolProblem(f"No tool '{call.name}'. "
                              f"You have: {', '.join(tools)}.")
        if tool.check_here:
            check_args(tool.schema, call.args)
        async with asyncio.timeout(tool.timeout_s):
            value = await tool.run(**call.args)
        text, ok = json.dumps(value, ensure_ascii=False, default=str), True
    except ToolProblem as error:
        text = f"Error: {error}"
    except TimeoutError:
        text = "Error: timeout."
        if not (tool and tool.read_only):
            text += " It may have worked. Check before you try again."
    except Exception as error:              # details only for the trace
        text, detail = "Error: the tool failed inside.", repr(error)
    if len(text) > limits.result_chars:
        text = text[:limits.result_chars] + " [cut. Ask for less data.]"
    entry |= {"ok": ok, "note": detail or text[:120],
              "ms": (time.perf_counter() - start) * 1000}
    return {"id": call.id, "text": text, "is_error": not ok}
# [end run_tool]


# [region loop]
async def run_agent(model: Model, tools: Sequence[Tool], task: str,
                    limits: Limits = Limits()) -> Run:
    run = Run(messages=[{"role": "user", "text": task}])
    try:
        async with asyncio.timeout(limits.seconds):
            await _loop(model, tools, limits, run)
    except TimeoutError:
        run.status = "time_limit"
    return run


async def _loop(model: Model, tools: Sequence[Tool], limits: Limits,
                run: Run) -> None:
    by_name = {tool.name: tool for tool in tools}
    seen: Counter[str] = Counter()
    for step in range(1, limits.steps + 1):
        if run.cost >= limits.cost:
            run.status = "cost_limit"
            return
        reply = await model.reply(run.messages, tools)
        run.cost += reply.cost
        run.trace.append({"kind": "model", "step": step,
                          "stop": reply.stop, "cost": reply.cost,
                          "calls": len(reply.calls)})
        if reply.stop in ("length", "refused"):
            run.status, run.text = reply.stop, reply.text
            return                          # do not run half a call
        answer = {"role": "assistant", "text": reply.text,
                  "calls": reply.calls}
        if not reply.calls:                 # no tool wanted: finished
            run.messages.append(answer)
            run.status, run.text = "done", reply.text
            return
        for call in reply.calls:
            key = json.dumps([call.name, call.args], sort_keys=True)
            seen[key] += 1
            tool = by_name.get(call.name)
            if seen[key] >= (tool and tool.same_call or limits.same_call):
                run.trace.append({"kind": "tool", "name": call.name,
                                  "args": call.args, "ok": None,
                                  "note": "not run: the same call again"})
                run.status = "stuck"
                return
        results = await run_batch(by_name, reply.calls, limits, run.trace)
        # Both or nothing: the history never has a call without a result.
        run.messages += [answer, {"role": "tool", "results": results}]
    run.status = "step_limit"
# [end loop]


# [region batch]
async def run_batch(tools: dict[str, Tool], calls: Sequence[ToolCall],
                    limits: Limits, trace: list[dict[str, Any]],
                    ) -> list[dict[str, Any]]:
    """Reads run together. If one call may write, all run in order."""
    if all(c.name in tools and tools[c.name].read_only for c in calls):
        return list(await asyncio.gather(
            *(run_tool(tools, c, limits, trace) for c in calls)))
    return [await run_tool(tools, c, limits, trace) for c in calls]
# [end batch]
