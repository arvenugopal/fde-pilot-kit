"""Runs the three SDK snippets against fake servers (no network)."""
import json

import pytest

httpx2 = pytest.importorskip("httpx2")
httpx = pytest.importorskip("httpx")
anthropic = pytest.importorskip("anthropic")
openai = pytest.importorskip("openai")
genai = pytest.importorskip("google.genai")

from ch06_vendor import with_claude, with_gemini, with_openai  # noqa

DATA = {"invoice_number": "A1", "invoice_date": None, "net": "1,00",
        "vat": "0,19", "gross": "1,19"}


def fake(lib, reply, log):
    def handler(request):
        log.append(json.loads(request.content))
        return lib.Response(200, json=reply)
    return lib.Client(transport=lib.MockTransport(handler))


CUT = '{"invoice_number": "A1", "inv'


def claude_reply(stop, text=json.dumps(DATA)):
    return {"id": "m", "type": "message", "role": "assistant",
            "model": "x", "stop_reason": stop, "stop_sequence": None,
            "content": [{"type": "text", "text": text}],
            "usage": {"input_tokens": 1, "output_tokens": 1}}


def test_claude():
    log = []
    client = anthropic.Anthropic(
        api_key="x", http_client=fake(httpx2, claude_reply("end_turn"),
                                      log))
    assert with_claude(client, "p").gross == "1,19"
    config = log[0]["output_config"]
    assert config["effort"] == "low"
    assert config["format"]["type"] == "json_schema"
    assert config["format"]["schema"]["additionalProperties"] is False


@pytest.mark.parametrize("stop,text", [
    ("max_tokens", CUT), ("refusal", "I cannot help with that."),
    ("schema_enforcement_failed", CUT), ("max_tokens", json.dumps(DATA))])
def test_claude_without_a_full_answer(stop, text):
    client = anthropic.Anthropic(
        api_key="x", http_client=fake(httpx2, claude_reply(stop, text),
                                      []))
    with pytest.raises(RuntimeError, match="no full answer"):
        with_claude(client, "p")


def openai_reply(status, part=None):
    part = part or {"type": "output_text", "text": json.dumps(DATA),
                    "annotations": []}
    return {"id": "r", "object": "response", "created_at": 1,
            "status": status, "model": "x", "tools": [],
            "tool_choice": "auto", "parallel_tool_calls": True,
            "output": [{"id": "a", "type": "message",
                        "role": "assistant", "status": "completed",
                        "content": [part]}]}


def test_openai():
    log = []
    client = openai.OpenAI(
        api_key="x", http_client=fake(httpx2, openai_reply("completed"),
                                      log))
    assert with_openai(client, "p").net == "1,00"
    sent = log[0]["text"]["format"]
    assert sent["type"] == "json_schema" and sent["strict"] is True
    assert set(sent["schema"]["required"]) == set(DATA)


@pytest.mark.parametrize("status,part", [
    ("incomplete", {"type": "output_text", "text": CUT,
                    "annotations": []}),
    ("incomplete", None),
    ("completed", {"type": "refusal", "refusal": "I cannot do that."})])
def test_openai_without_a_full_answer(status, part):
    client = openai.OpenAI(
        api_key="x", http_client=fake(httpx2,
                                      openai_reply(status, part), []))
    with pytest.raises(RuntimeError, match="no full answer"):
        with_openai(client, "p")


def test_gemini():
    from google.genai import types
    log = []
    reply = {"id": "i", "object": "interaction", "model": "x",
             "status": "completed", "created": "2026-12-23T00:00:00Z",
             "updated": "2026-12-23T00:00:00Z",
             "usage": {"total_tokens": 7},
             "steps": [{"type": "model_output", "content": [
                 {"type": "text", "text": json.dumps(DATA)}]}]}
    client = genai.Client(api_key="x", http_options=types.HttpOptions(
        httpx_client=fake(httpx, reply, log)))
    assert with_gemini(client, "p").vat == "0,19"
    assert log[0]["response_format"]["mime_type"] == "application/json"


def test_gemini_cut_answer():
    from google.genai import types
    reply = {"id": "i", "object": "interaction", "model": "x",
             "status": "incomplete", "created": "2026-12-23T00:00:00Z",
             "updated": "2026-12-23T00:00:00Z",
             "steps": [{"type": "model_output", "content": [
                 {"type": "text", "text": CUT}]}]}
    client = genai.Client(api_key="x", http_options=types.HttpOptions(
        httpx_client=fake(httpx, reply, [])))
    with pytest.raises(RuntimeError, match="no full answer"):
        with_gemini(client, "p")
