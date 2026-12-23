from __future__ import annotations

from typing import Any

from .base import LLM
from .providers import AnthropicLLM, BaselineLLM, OllamaLLM, OpenAICompatLLM

PROVIDERS: dict[str, type[LLM]] = {
    "baseline": BaselineLLM,
    "ollama": OllamaLLM,
    "openai": OpenAICompatLLM,
    "anthropic": AnthropicLLM,
}

_FIELDS = {"provider", "name", "price_in_per_mtok", "price_out_per_mtok", "temperature", "max_tokens"}


def make_llm(spec: dict[str, Any]) -> LLM:
    provider = spec.get("provider", "baseline")
    cls = PROVIDERS.get(provider)
    if cls is None:
        raise ValueError(f"unknown provider {provider!r}; use one of {', '.join(PROVIDERS)}")
    kwargs = {k: spec[k] for k in _FIELDS if k in spec}
    kwargs.setdefault("name", "extractive" if provider == "baseline" else "")
    options = {k: v for k, v in spec.items() if k not in _FIELDS}
    return cls(options=options, **kwargs)
