"""Settings from environment variables, checked once at start."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CORPUS = HERE.parent / "data" / "corpus"


class ConfigError(ValueError):
    """Raised with every problem found, not only the first one."""


@dataclass(frozen=True)
class Principal:
    user: str
    groups: frozenset[str]


# [region settings]
@dataclass(frozen=True)
class Settings:
    api_keys: dict[str, Principal]      # sha256(key) -> who it is
    corpus_dir: Path = DEFAULT_CORPUS
    top_k: int = 5
    min_support: float = 0.6
    rate_per_min: int = 60
    max_question_chars: int = 500
    max_body_bytes: int = 8192
    model: str = "fake"                 # fake or ollama
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    model_timeout_s: float = 20.0
    cache_size: int = 256
    audit_path: str = ""                # empty: keep in memory
    screen_injection: bool = True
    log_level: str = "INFO"
    extra: dict = field(default_factory=dict)

    @classmethod
    def from_env(cls, env: dict | None = None) -> Settings:
        env = dict(os.environ if env is None else env)
        errors: list[str] = []

        def num(name, default, kind, lo, hi):
            raw = env.get(name, str(default))
            try:
                value = kind(raw)
            except ValueError:
                errors.append(f"{name}={raw!r} is not a {kind.__name__}")
                return default
            if not lo <= value <= hi:
                errors.append(f"{name}={value} must be in {lo}..{hi}")
            return value

        keys = parse_api_keys(env.get("RAG_API_KEYS", ""), errors)
        model = env.get("RAG_MODEL", "fake")
        if model not in ("fake", "ollama"):
            errors.append("RAG_MODEL must be 'fake' or 'ollama'")
        corpus = Path(env.get("RAG_CORPUS_DIR", str(DEFAULT_CORPUS)))
        if not corpus.is_dir():
            errors.append(f"RAG_CORPUS_DIR {corpus} is not a folder")
        settings = cls(
            api_keys=keys,
            corpus_dir=corpus,
            top_k=num("RAG_TOP_K", 5, int, 1, 20),
            min_support=num("RAG_MIN_SUPPORT", 0.6, float, 0.0, 1.0),
            rate_per_min=num("RAG_RATE_PER_MIN", 60, int, 1, 10_000),
            max_question_chars=num("RAG_MAX_QUESTION_CHARS", 500, int,
                                   10, 4000),
            model=model,
            ollama_url=env.get("RAG_OLLAMA_URL", cls.ollama_url),
            ollama_model=env.get("OLLAMA_MODEL", cls.ollama_model),
            model_timeout_s=num("RAG_MODEL_TIMEOUT_S", 20.0, float,
                                0.1, 120.0),
            cache_size=num("RAG_CACHE_SIZE", 256, int, 0, 100_000),
            audit_path=env.get("RAG_AUDIT_PATH", ""),
            screen_injection=env.get("RAG_SCREEN_INJECTION", "1") != "0",
            log_level=env.get("RAG_LOG_LEVEL", "INFO").upper(),
        )
        if errors:
            raise ConfigError("; ".join(errors))
        return settings
# [end settings]


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def parse_api_keys(raw: str, errors: list[str]) -> dict[str, Principal]:
    """RAG_API_KEYS is JSON: {"<key>": {"user": "..", "groups": [..]}}."""
    if not raw:
        errors.append("RAG_API_KEYS is required")
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        errors.append("RAG_API_KEYS is not valid JSON")
        return {}
    out: dict[str, Principal] = {}
    for key, who in data.items():
        if len(key) < 16:
            errors.append("an API key is shorter than 16 characters")
            continue
        groups = frozenset(who.get("groups", [])) | {"all"}
        out[hash_key(key)] = Principal(str(who.get("user", "?")), groups)
    return out
