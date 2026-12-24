"""Do our requests have the right shape? A fake HTTP server answers.

This proves names and formats of the installed SDKs. It does not prove what
a real model or a real API does."""
import json

import pytest

from council.adapters import ClaudeModel, GeminiModel, OpenAIModel
from council.model import ModelError, ToolResult
from council.prompts import READ, WORK
from council.schema import DocRead, flat_schema
from council.tools import SPECS

READ_JSON = json.dumps({"doc_type": "site_plan", "found": [],
                        "other_requests": []})


def claude(replies, sent):
    anthropic = pytest.importorskip("anthropic")
    httpx = pytest.importorskip("httpx2")

    def handler(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json=replies.pop(0))
    return ClaudeModel(anthropic.Anthropic(
        api_key="test", http_client=httpx.Client(
            transport=httpx.MockTransport(handler))))


def claude_reply(content, stop="end_turn"):
    return {"id": "m", "type": "message", "role": "assistant",
            "model": "claude-opus-5-6", "stop_reason": stop,
            "stop_sequence": None, "content": content,
            "usage": {"input_tokens": 1, "output_tokens": 1}}


def openai_model(replies, sent):
    openai = pytest.importorskip("openai")
    httpx = pytest.importorskip("httpx2")

    def handler(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json=replies.pop(0))
    return OpenAIModel(openai.OpenAI(
        api_key="test", http_client=httpx.Client(
            transport=httpx.MockTransport(handler))))


def openai_reply(output, status="completed"):
    return {"id": "r", "object": "response", "created_at": 0,
            "model": "gpt-6.2-sol", "status": status, "output": output,
            "parallel_tool_calls": True, "tool_choice": "auto", "tools": []}


def openai_text(text):
    return {"type": "message", "id": "x", "role": "assistant",
            "status": "completed", "content": [
                {"type": "output_text", "text": text, "annotations": []}]}


def gemini(replies, sent):
    genai = pytest.importorskip("google.genai")
    httpx = pytest.importorskip("httpx")

    def handler(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json=replies.pop(0))
    return GeminiModel(genai.Client(
        api_key="test", http_options=genai.types.HttpOptions(
            httpx_client=httpx.Client(
                transport=httpx.MockTransport(handler)))))


def gemini_reply(steps, status="completed"):
    return {"id": "i", "object": "interaction", "model": "gemini-helium",
            "status": status, "steps": steps,
            "created": "2026-12-23T00:00:00Z",
            "updated": "2026-12-23T00:00:00Z",
            "usage": {"total_input_tokens": 1, "total_output_tokens": 1,
                      "total_tokens": 2}}


def gemini_text(text):
    return {"type": "model_output",
            "content": [{"type": "text", "text": text}]}


def test_schema_has_no_references_and_closes_every_object():
    for spec in SPECS:
        text = json.dumps(flat_schema(spec.args))
        assert "$ref" not in text and "$defs" not in text
        assert text.count('"type": "object"') == text.count(
            '"additionalProperties": false')


def test_claude_parse_and_tool_turn():
    sent = []
    model = claude([
        claude_reply([{"type": "text", "text": READ_JSON}]),
        claude_reply([{"type": "thinking", "thinking": "", "signature": "s"},
                      {"type": "tool_use", "id": "t1", "name": "get_rule",
                       "input": {"rule_id": "S5"}}], "tool_use"),
        claude_reply([{"type": "text", "text": "done"}])], sent)
    assert model.parse(READ, "x", DocRead).doc_type == "site_plan"
    assert sent[0]["output_config"]["format"]["type"] == "json_schema"
    reply = model.step(WORK, ["task"], SPECS)
    assert reply.calls[0].args == {"rule_id": "S5"}
    result = ToolResult(reply.calls[0], "no", is_error=True)
    assert model.step(WORK, ["task", reply, [result]], SPECS).text == "done"
    roles = [m["role"] for m in sent[2]["messages"]]
    assert roles == ["user", "assistant", "user"]
    assert sent[2]["messages"][1]["content"][0]["signature"] == "s"
    assert sent[2]["messages"][2]["content"][0]["is_error"] is True


def test_openai_parse_and_tool_turn():
    sent = []
    call = {"type": "function_call", "id": "f", "call_id": "c1",
            "name": "get_rule", "arguments": '{"rule_id": "S5"}',
            "status": "completed"}
    thought = {"type": "reasoning", "id": "rs", "summary": [],
               "encrypted_content": "secret"}
    model = openai_model([openai_reply([openai_text(READ_JSON)]),
                          openai_reply([thought, call]),
                          openai_reply([openai_text("done")])], sent)
    assert model.parse(READ, "x", DocRead).doc_type == "site_plan"
    assert sent[0]["store"] is False
    assert sent[0]["text"]["format"]["strict"] is True
    reply = model.step(WORK, ["task"], SPECS)
    result = ToolResult(reply.calls[0], "text")
    assert model.step(WORK, ["task", reply, [result]], SPECS).text == "done"
    kinds = [item.get("type", item.get("role"))
             for item in sent[2]["input"]]
    assert kinds == ["developer", "user", "reasoning", "function_call",
                     "function_call_output"]
    assert sent[2]["input"][2]["encrypted_content"] == "secret"
    assert sent[2]["input"][4]["call_id"] == "c1"


def test_gemini_parse_and_tool_turn():
    sent = []
    call = {"type": "function_call", "id": "g1", "name": "get_rule",
            "arguments": {"rule_id": "S5"}}
    model = gemini([gemini_reply([gemini_text(READ_JSON)]),
                    gemini_reply([call], "requires_action"),
                    gemini_reply([gemini_text("done")])], sent)
    assert model.parse(READ, "x", DocRead).doc_type == "site_plan"
    assert sent[0]["store"] is False
    reply = model.step(WORK, ["task"], SPECS)
    assert reply.calls[0].args == {"rule_id": "S5"}
    result = ToolResult(reply.calls[0], "text")
    assert model.step(WORK, ["task", reply, [result]], SPECS).text == "done"
    kinds = [step["type"] for step in sent[2]["input"]]
    assert kinds == ["user_input", "function_call", "function_result"]


def test_cut_and_broken_answers_become_model_errors():
    cut = claude([claude_reply([{"type": "text", "text": "{"}],
                               "max_tokens")], [])
    with pytest.raises(ModelError, match="max_tokens"):
        cut.parse(READ, "x", DocRead)
    refused = openai_model([openai_reply([openai_text("No.")])], [])
    with pytest.raises(ModelError, match="shape"):
        refused.parse(READ, "x", DocRead)
    empty = gemini([gemini_reply([])], [])
    with pytest.raises(ModelError, match="shape"):
        empty.parse(READ, "x", DocRead)
