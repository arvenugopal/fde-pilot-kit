import httpx
import pytest

from fdekit.llm import LLMUnavailable, make_llm
from fdekit.llm.base import parse_json


class FakeResp:
    def __init__(self, data, status=200):
        self._d, self.status_code = data, status

    def json(self):
        return self._d

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("bad", request=None, response=None)


def test_parse_json_variants():
    assert parse_json('{"a": 1}') == {"a": 1}
    assert parse_json('Here you go:\n```json\n{"a": 2}\n```') == {"a": 2}
    assert parse_json('Sure! {"a": 3} hope that helps') == {"a": 3}
    with pytest.raises(ValueError):
        parse_json("no json here")


def test_ollama_request_and_usage(monkeypatch):
    seen = {}

    def post(url, json, timeout):
        seen.update(url=url, body=json)
        return FakeResp({"message": {"content": "hi"}, "prompt_eval_count": 12, "eval_count": 3})

    monkeypatch.setattr(httpx, "post", post)
    llm = make_llm({"provider": "ollama", "name": "llama3.2:3b", "base_url": "http://box:11434"})
    c = llm.complete("sys", [{"role": "user", "content": "q"}], json_mode=True)
    assert seen["url"] == "http://box:11434/api/chat" and seen["body"]["format"] == "json"
    assert (c.text, c.input_tokens, c.output_tokens, c.cost) == ("hi", 12, 3, 0.0)


def test_openai_compatible_costs_and_auth(monkeypatch):
    monkeypatch.setenv("MY_KEY", "sk-test")
    seen = {}

    def post(url, json, headers, timeout):
        seen.update(url=url, headers=headers, body=json)
        return FakeResp(
            {
                "choices": [{"message": {"content": "ok"}}],
                "usage": {"prompt_tokens": 1000, "completion_tokens": 500},
            }
        )

    monkeypatch.setattr(httpx, "post", post)
    llm = make_llm(
        {
            "provider": "openai",
            "name": "m",
            "api_key_env": "MY_KEY",
            "base_url": "http://litellm:4000/v1",
            "price_in_per_mtok": 2.0,
            "price_out_per_mtok": 8.0,
        }
    )
    c = llm.complete("s", [{"role": "user", "content": "q"}])
    assert (
        seen["url"] == "http://litellm:4000/v1/chat/completions"
        and seen["headers"]["Authorization"] == "Bearer sk-test"
    )
    assert c.cost == pytest.approx(1000 / 1e6 * 2 + 500 / 1e6 * 8)


def test_missing_key_and_unknown_provider(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(LLMUnavailable):
        make_llm({"provider": "openai", "name": "m"}).check()
    with pytest.raises(ValueError):
        make_llm({"provider": "nope", "name": "m"})


def test_ollama_down_is_unavailable():
    with pytest.raises(LLMUnavailable):
        make_llm({"provider": "ollama", "name": "x", "base_url": "http://127.0.0.1:9"}).check()


def test_baseline_has_no_model():
    llm = make_llm({"provider": "baseline"})
    assert llm.is_baseline and llm.name == "extractive"
    with pytest.raises(LLMUnavailable):
        llm.complete("s", [])
