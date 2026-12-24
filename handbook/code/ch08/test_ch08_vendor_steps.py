"""The real SDKs talk to a fake server here. No key, no network."""
import json

import httpx
import httpx2
import pytest

from vendor_steps import claude_step, gemini_step, openai_step

anthropic = pytest.importorskip("anthropic")
openai = pytest.importorskip("openai")
genai = pytest.importorskip("google.genai")
SCHEMA = {"type": "object", "properties": {"city": {"type": "string"}},
          "required": ["city"], "additionalProperties": False}
ABOUT = {"name": "get_weather", "description": "Weather in one city."}


def run(name, args):
    assert name == "get_weather"
    if args["city"] == "Nowhere":
        return "Error: unknown city", True
    return '{"temp_c": 3}', False


def fake(lib, replies, sent):
    left = iter(replies)

    def handle(request):
        sent.append(json.loads(request.content))
        return lib.Response(200, json=next(left))
    return lib.Client(transport=lib.MockTransport(handle))


def test_claude():
    base = {"id": "m", "type": "message", "role": "assistant",
            "model": "claude-opus-5-6", "stop_sequence": None,
            "usage": {"input_tokens": 5, "output_tokens": 2}}
    calls = [{"type": "tool_use", "id": "t1", "name": "get_weather",
              "input": {"city": "Dresden"}},
             {"type": "tool_use", "id": "t2", "name": "get_weather",
              "input": {"city": "Nowhere"}}]
    sent = []
    client = anthropic.Anthropic(api_key="x", http_client=fake(httpx2, [
        base | {"stop_reason": "tool_use", "content": calls},
        base | {"stop_reason": "end_turn",
                "content": [{"type": "text", "text": "3"}]}], sent))
    tools = [ABOUT | {"strict": True, "input_schema": SCHEMA}]
    messages = [{"role": "user", "content": "Weather?"}]
    assert claude_step(client, tools, messages, run).stop_reason == "tool_use"
    assert claude_step(client, tools, messages, run).stop_reason == "end_turn"
    _, assistant, results = sent[1]["messages"]
    assert assistant["role"] == "assistant" and results["role"] == "user"
    assert [(b["tool_use_id"], b["is_error"]) for b in results["content"]
            ] == [("t1", False), ("t2", True)]


def test_openai():
    def reply(output):
        return {"id": "r", "object": "response", "created_at": 1,
                "status": "completed", "model": "gpt-6.3-astra",
                "output": output, "parallel_tool_calls": True,
                "tool_choice": "auto", "tools": []}
    sent = []
    client = openai.OpenAI(api_key="x", http_client=fake(httpx2, [
        reply([{"id": "rs", "type": "reasoning", "summary": []},
               {"id": "f1", "type": "function_call", "call_id": "c1",
                "name": "get_weather", "arguments": '{"city":"Dresden"}',
                "status": "completed"}]),
        reply([{"id": "a", "type": "message", "role": "assistant",
                "status": "completed", "content": [
                    {"type": "output_text", "text": "3",
                     "annotations": []}]}])], sent))
    tools = [ABOUT | {"type": "function", "strict": True,
                      "parameters": SCHEMA}]
    items = [{"role": "user", "content": "Weather?"}]
    openai_step(client, tools, items, run)
    assert openai_step(client, tools, items, run).output_text == "3"
    kinds = [i.get("type", "message") for i in sent[1]["input"]]
    assert kinds == ["message", "reasoning", "function_call",
                     "function_call_output"]
    assert sent[1]["input"][-1]["call_id"] == "c1"


def test_gemini():
    def reply(id, status, steps):
        return {"id": id, "object": "interaction", "status": status,
                "model": "gemini-helium", "steps": steps,
                "created": "2026-12-23T00:00:00Z",
                "updated": "2026-12-23T00:00:00Z"}
    sent = []
    http = fake(httpx, [
        reply("i1", "requires_action", [
            {"type": "function_call", "id": "f1", "name": "get_weather",
             "arguments": {"city": "Nowhere"}}]),
        reply("i2", "completed", [{"type": "model_output", "content": [
            {"type": "text", "text": "?"}]}])], sent)
    client = genai.Client(api_key="x", http_options=genai.types.HttpOptions(
        httpx_client=http))
    tools = [ABOUT | {"type": "function", "parameters": SCHEMA}]
    state = {"input": "Weather?"}
    gemini_step(client, tools, state, run)
    r = gemini_step(client, tools, state, run)
    assert r.output_text == "?" and state["input"] == []
    assert sent[1]["previous_interaction_id"] == "i1"
    assert sent[1]["input"][0]["call_id"] == "f1"
    assert sent[1]["input"][0]["is_error"] is True


def openai_client(output, status="completed"):
    return openai.OpenAI(api_key="x", http_client=fake(httpx2, [
        {"id": "r", "object": "response", "created_at": 1,
         "status": status, "model": "gpt-6.3-astra", "output": output,
         "parallel_tool_calls": True, "tool_choice": "auto",
         "tools": []}], []))


def half_call(arguments, call_id="c1", name="get_weather"):
    return {"id": "f" + call_id, "type": "function_call",
            "call_id": call_id, "name": name, "arguments": arguments,
            "status": "completed"}


def test_openai_cut_response_runs_nothing():
    items = [{"role": "user", "content": "Weather?"}]
    client = openai_client([half_call('{"city":"Dres')], "incomplete")
    r = openai_step(client, [], items, lambda *a: pytest.fail("ran"))
    assert r.status == "incomplete" and len(items) == 1


def test_openai_bad_json_goes_back_to_the_model():
    items = [{"role": "user", "content": "Weather?"}]
    client = openai_client([half_call('{"city":"Dres'),
                            half_call('{"city":"Dresden"}', "c2")])
    openai_step(client, [], items, run)
    assert [i["call_id"] for i in items[-2:]] == ["c1", "c2"]
    assert "not valid JSON" in items[-2]["output"]
    assert "temp_c" in items[-1]["output"]


def test_openai_crash_in_the_runner_leaves_the_history_alone():
    def broken(name, args):
        if name == "b":
            raise RuntimeError("db down")
        return "ok", False
    items = [{"role": "user", "content": "?"}]
    client = openai_client([half_call("{}", "c1", "a"),
                            half_call("{}", "c2", "b")])
    with pytest.raises(RuntimeError):
        openai_step(client, [], items, broken)
    assert len(items) == 1


def test_claude_cut_response_runs_nothing():
    client = anthropic.Anthropic(api_key="x", http_client=fake(httpx2, [
        {"id": "m", "type": "message", "role": "assistant",
         "model": "claude-opus-5-6", "stop_sequence": None,
         "stop_reason": "max_tokens",
         "usage": {"input_tokens": 5, "output_tokens": 2},
         "content": [{"type": "tool_use", "id": "t1",
                      "name": "get_weather", "input": {}}]}], []))
    messages = [{"role": "user", "content": "?"}]
    claude_step(client, [], messages, lambda *a: pytest.fail("ran"))
    assert len(messages) == 1


def test_gemini_cut_response_runs_nothing():
    http = fake(httpx, [
        {"id": "i1", "object": "interaction", "status": "incomplete",
         "model": "gemini-helium", "created": "2026-12-23T00:00:00Z",
         "updated": "2026-12-23T00:00:00Z",
         "steps": [{"type": "function_call", "id": "f1",
                    "name": "get_weather", "arguments": {}}]}], [])
    client = genai.Client(api_key="x", http_options=genai.types.HttpOptions(
        httpx_client=http))
    state = {"input": "Weather?"}
    r = gemini_step(client, [], state, lambda *a: pytest.fail("ran"))
    assert r.status == "incomplete" and state == {"input": "Weather?"}
