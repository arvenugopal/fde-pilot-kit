from __future__ import annotations

import os
import time
from dataclasses import dataclass

import httpx

from .base import LLM, Completion, LLMUnavailable, Message, estimate_tokens


@dataclass
class BaselineLLM(LLM):
    def complete(self, system: str, messages: list[Message], *, json_mode: bool = False) -> Completion:
        raise LLMUnavailable("the baseline provider has no model; apps use their deterministic path")


@dataclass
class OllamaLLM(LLM):
    def _base(self) -> str:
        return self.options.get("base_url") or os.environ.get("OLLAMA_HOST", "http://localhost:11434")

    def check(self) -> None:
        try:
            r = httpx.get(f"{self._base()}/api/tags", timeout=3)
            r.raise_for_status()
        except httpx.HTTPError as e:
            raise LLMUnavailable(f"Ollama not reachable at {self._base()} ({e.__class__.__name__})") from e
        names = {m.get("name", "") for m in r.json().get("models", [])}
        if self.name not in names and f"{self.name}:latest" not in names:
            raise LLMUnavailable(f"model {self.name} not pulled; run: ollama pull {self.name}")

    def complete(self, system: str, messages: list[Message], *, json_mode: bool = False) -> Completion:
        body = {
            "model": self.name,
            "messages": [{"role": "system", "content": system}, *messages],
            "stream": False,
            "options": {"temperature": self.temperature, "num_predict": self.max_tokens},
        }
        if json_mode:
            body["format"] = "json"
        t0 = time.perf_counter()
        try:
            r = httpx.post(f"{self._base()}/api/chat", json=body, timeout=self.options.get("timeout", 120))
            r.raise_for_status()
        except httpx.HTTPError as e:
            raise LLMUnavailable(f"Ollama call failed: {e}") from e
        ms = (time.perf_counter() - t0) * 1000
        data = r.json()
        text = data.get("message", {}).get("content", "")
        tin = data.get("prompt_eval_count") or estimate_tokens(
            system + "".join(m["content"] for m in messages)
        )
        tout = data.get("eval_count") or estimate_tokens(text)
        return Completion(text, self.name, "ollama", tin, tout, ms, self.cost(tin, tout))


@dataclass
class OpenAICompatLLM(LLM):
    """OpenAI-compatible chat completions (OpenAI, Azure OpenAI v1, vLLM, LiteLLM, LM Studio)."""

    def _key(self) -> str | None:
        env = self.options.get("api_key_env", "OPENAI_API_KEY")
        return os.environ.get(env)

    def _base(self) -> str:
        return (
            self.options.get("base_url") or os.environ.get("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        ).rstrip("/")

    def check(self) -> None:
        if not self._key() and not self.options.get("no_auth"):
            raise LLMUnavailable(
                f"set {self.options.get('api_key_env', 'OPENAI_API_KEY')} to use {self.label}"
            )

    def complete(self, system: str, messages: list[Message], *, json_mode: bool = False) -> Completion:
        self.check()
        body = {
            "model": self.name,
            "messages": [{"role": "system", "content": system}, *messages],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {self._key()}"} if self._key() else {}
        t0 = time.perf_counter()
        try:
            r = httpx.post(
                f"{self._base()}/chat/completions",
                json=body,
                headers=headers,
                timeout=self.options.get("timeout", 120),
            )
            r.raise_for_status()
        except httpx.HTTPError as e:
            raise LLMUnavailable(f"{self.label} call failed: {e}") from e
        ms = (time.perf_counter() - t0) * 1000
        data = r.json()
        text = data["choices"][0]["message"].get("content") or ""
        usage = data.get("usage") or {}
        tin = usage.get("prompt_tokens") or estimate_tokens(system + "".join(m["content"] for m in messages))
        tout = usage.get("completion_tokens") or estimate_tokens(text)
        return Completion(text, self.name, "openai", tin, tout, ms, self.cost(tin, tout))


# Models that take the server-side refusal fallback (routes a declined request to another model).
_FALLBACK_MODELS = {
    "claude-fable-5-2",
    "claude-fable-5-1",
    "claude-opus-5-6",
    "claude-opus-5-5",
    "claude-opus-5",
    "claude-sonnet-5-6",
    "claude-sonnet-5-5",
}


@dataclass
class AnthropicLLM(LLM):
    """Claude through the official SDK. Auth: `ant auth login` or ANTHROPIC_API_KEY."""

    def _client(self):
        try:
            import anthropic
        except ImportError as e:
            raise LLMUnavailable('install the extra: pip install "fde-pilot-kit[anthropic]"') from e
        return anthropic.Anthropic(max_retries=self.options.get("max_retries", 2))

    def check(self) -> None:
        try:
            self._client()
        except LLMUnavailable:
            raise
        except Exception as e:  # missing credentials surface here
            raise LLMUnavailable(f"Anthropic client not usable: {e}") from e

    def complete(self, system: str, messages: list[Message], *, json_mode: bool = False) -> Completion:
        client = self._client()
        if json_mode:
            system = system + "\nReply with one JSON object and nothing else."
        kwargs = {
            "model": self.name,
            "max_tokens": max(self.max_tokens, 1024),
            "system": system,
            "messages": list(messages),
        }
        if self.options.get("effort"):
            kwargs["output_config"] = {"effort": self.options["effort"]}
        t0 = time.perf_counter()
        try:
            if self.name in _FALLBACK_MODELS:
                resp = client.beta.messages.create(
                    betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs
                )
            else:
                resp = client.messages.create(**kwargs)
        except Exception as e:
            raise LLMUnavailable(f"{self.label} call failed: {e.__class__.__name__}: {e}") from e
        ms = (time.perf_counter() - t0) * 1000
        if resp.stop_reason == "refusal":
            text = ""
        else:
            text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        tin, tout = resp.usage.input_tokens, resp.usage.output_tokens
        return Completion(
            text,
            resp.model,
            "anthropic",
            tin,
            tout,
            ms,
            self.cost(tin, tout),
            {"stop_reason": resp.stop_reason},
        )
