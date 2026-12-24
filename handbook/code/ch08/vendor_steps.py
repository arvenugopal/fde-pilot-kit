"""One tool step in three APIs. `run` calls your tool: (text, failed)."""
import json
from collections.abc import Callable
from typing import Any

Runner = Callable[[str, dict[str, Any]], tuple[str, bool]]


# [region claude]
def claude_step(client: Any, tools: list, messages: list,
                run: Runner) -> Any:
    r = client.messages.create(model="claude-opus-5-6", max_tokens=4096,
                               tools=tools, messages=messages)
    if r.stop_reason != "tool_use":
        return r                      # the caller checks the stop reason
    results = []
    for block in r.content:
        if block.type == "tool_use":
            text, failed = run(block.name, block.input)
            results.append({"type": "tool_result", "content": text,
                            "tool_use_id": block.id, "is_error": failed})
    messages += [{"role": "assistant", "content": r.content},
                 {"role": "user", "content": results}]
    return r
# [end claude]


# [region openai]
def openai_step(client: Any, tools: list, items: list,
                run: Runner) -> Any:
    r = client.responses.create(model="gpt-6.3-astra", tools=tools,
                                input=items)
    if r.status != "completed":
        return r                      # cut or failed: run nothing
    outputs = []
    for call in r.output:
        if call.type == "function_call":
            try:
                text, _ = run(call.name, json.loads(call.arguments))
            except json.JSONDecodeError:
                text = "Error: the arguments are not valid JSON."
            outputs.append({"type": "function_call_output",
                            "call_id": call.call_id, "output": text})
    items += [*r.output, *outputs]    # both or nothing, with reasoning
    return r                          # no function_call in it: finished
# [end openai]


# [region gemini]
def gemini_step(client: Any, tools: list, state: dict,
                run: Runner) -> Any:
    r = client.interactions.create(model="gemini-helium", tools=tools,
                                   **state)
    if r.status == "incomplete":
        return r                      # cut: run nothing
    results = []
    for step in r.steps:
        if step.type == "function_call":
            text, failed = run(step.name, step.arguments)
            results.append({
                "type": "function_result", "call_id": step.id,
                "name": step.name, "is_error": failed,
                "result": [{"type": "text", "text": text}]})
    state.clear()                     # the server keeps the history
    state |= {"previous_interaction_id": r.id, "input": results}
    return r                          # empty results: finished
# [end gemini]
