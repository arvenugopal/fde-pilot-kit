"""Settings from environment variables, checked once at start."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ROLES = ("guest", "employee", "helpdesk", "lead")


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Principal:
    user: str
    role: str


@dataclass(frozen=True)
class Settings:
    api_keys: dict[str, Principal]
    data_dir: Path = DATA
    max_steps: int = 6
    max_tool_calls: int = 8
    max_tokens: int = 6000
    max_seconds: float = 30.0
    tool_timeout_s: float = 2.0
    tool_retries: int = 2
    breaker_threshold: int = 3
    breaker_reset_s: float = 30.0
    approval_ttl_s: float = 3600.0
    rate_per_min: int = 30
    max_message_chars: int = 1000
    max_body_bytes: int = 8192
    model: str = "fake"
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    audit_path: str = ""
    seed: int = 7
    log_level: str = "INFO"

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

        keys = parse_keys(env.get("AGENT_API_KEYS", ""), errors)
        model = env.get("AGENT_MODEL", "fake")
        if model not in ("fake", "ollama"):
            errors.append("AGENT_MODEL must be 'fake' or 'ollama'")
        s = cls(
            api_keys=keys,
            data_dir=Path(env.get("AGENT_DATA_DIR", str(DATA))),
            max_steps=num("AGENT_MAX_STEPS", 6, int, 1, 50),
            max_tool_calls=num("AGENT_MAX_TOOL_CALLS", 8, int, 1, 100),
            max_tokens=num("AGENT_MAX_TOKENS", 6000, int, 100, 1_000_000),
            max_seconds=num("AGENT_MAX_SECONDS", 30.0, float, 0.1, 600),
            tool_timeout_s=num("AGENT_TOOL_TIMEOUT_S", 2.0, float,
                               0.01, 60),
            tool_retries=num("AGENT_TOOL_RETRIES", 2, int, 0, 5),
            breaker_threshold=num("AGENT_BREAKER_THRESHOLD", 3, int, 1, 50),
            breaker_reset_s=num("AGENT_BREAKER_RESET_S", 30.0, float,
                                0.1, 3600),
            approval_ttl_s=num("AGENT_APPROVAL_TTL_S", 3600.0, float,
                               10, 86400 * 7),
            rate_per_min=num("AGENT_RATE_PER_MIN", 30, int, 1, 10_000),
            max_message_chars=num("AGENT_MAX_MESSAGE_CHARS", 1000, int,
                                  10, 8000),
            model=model,
            ollama_url=env.get("AGENT_OLLAMA_URL", cls.ollama_url),
            ollama_model=env.get("OLLAMA_MODEL", cls.ollama_model),
            audit_path=env.get("AGENT_AUDIT_PATH", ""),
            seed=num("AGENT_SEED", 7, int, 0, 2**31),
            log_level=env.get("AGENT_LOG_LEVEL", "INFO").upper(),
        )
        if errors:
            raise ConfigError("; ".join(errors))
        return s


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def parse_keys(raw: str, errors: list[str]) -> dict[str, Principal]:
    """AGENT_API_KEYS is JSON: {"<key>": {"user": "..", "role": ".."}}."""
    if not raw:
        errors.append("AGENT_API_KEYS is required")
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        errors.append("AGENT_API_KEYS is not valid JSON")
        return {}
    out = {}
    for key, who in data.items():
        role = who.get("role", "")
        if len(key) < 16:
            errors.append("an API key is shorter than 16 characters")
        elif role not in ROLES:
            errors.append(f"unknown role {role!r}; use one of {ROLES}")
        else:
            out[hash_key(key)] = Principal(str(who.get("user", "?")), role)
    return out
