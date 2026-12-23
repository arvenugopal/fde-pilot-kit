"""Model providers behind one small interface.

Providers:
  baseline   no model at all; each app falls back to its deterministic path (retrieval +
             sentence extraction, label rules, keyword routing, NL-to-SQL patterns).
             It is the floor every model has to beat, and it keeps CI free.
  ollama     local models through the Ollama HTTP API (default for real runs, no spend).
  openai     any OpenAI-compatible endpoint: OpenAI, Azure OpenAI, vLLM, LiteLLM proxy,
             LM Studio. Set base_url and api_key_env.
  anthropic  Claude through the official SDK (pip install "fde-pilot-kit[anthropic]").
"""

from .base import LLM, Completion, LLMUnavailable, Message, estimate_tokens
from .factory import make_llm

__all__ = ["LLM", "Completion", "LLMUnavailable", "Message", "estimate_tokens", "make_llm"]
