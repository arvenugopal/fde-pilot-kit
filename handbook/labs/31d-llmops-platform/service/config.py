"""Settings: environment for the process, YAML for teams and routes.

Both are checked at start-up. Every problem is listed at once, so one
fix-and-restart round is enough.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE / "gateway.yaml"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ConfigError(ValueError):
    """Raised with every problem found, not only the first one."""


@dataclass(frozen=True)
class Provider:
    name: str
    kind: str                     # fake or ollama
    usd_in: float                 # per 1M input tokens (invented)
    usd_out: float
    latency_ms: int = 100
    jitter_pct: int = 0
    failure_pct: int = 0
    answer_tokens: int = 0        # fake only: 0 means the echo length
    enabled: bool = True
    model: str = ""
    url: str = ""


@dataclass(frozen=True)
class Route:
    name: str
    chain: tuple[str, ...]
    timeout_ms: int
    retries: int


@dataclass(frozen=True)
class Team:
    name: str
    key_sha256: str
    models: frozenset[str]
    rate_per_s: float
    burst: int
    tokens_per_day: int
    usd_per_day: float


# [region settings]
@dataclass(frozen=True)
class Settings:
    admin_key_sha256: str
    providers: dict[str, Provider]
    routes: dict[str, Route]
    teams: dict[str, Team]
    log_prompts: bool = False          # never on in production
    log_level: str = "INFO"
    max_body_chars: int = 20_000
    cache_ttl_s: float = 300
    cache_max_entries: int = 1000
    breaker_failures: int = 5
    breaker_open_s: float = 30
    retry_base_ms: int = 200
    retry_max_ms: int = 2000
    extra: dict = field(default_factory=dict)

    def team_by_key_hash(self, digest: str) -> Team | None:
        for team in self.teams.values():
            if team.key_sha256 == digest:
                return team
        return None
# [end settings]

    @classmethod
    def from_env(cls, env: dict | None = None) -> Settings:
        env = dict(os.environ if env is None else env)
        errors: list[str] = []
        path = Path(env.get("GATEWAY_CONFIG", DEFAULT_CONFIG))
        try:
            raw = yaml.safe_load(path.read_text()) or {}
        except (OSError, yaml.YAMLError) as exc:
            raise ConfigError(f"cannot read {path}: {exc}") from exc
        admin = env.get("GATEWAY_ADMIN_KEY_SHA256", "").strip().lower()
        if not HEX64.match(admin):
            errors.append("GATEWAY_ADMIN_KEY_SHA256 must be 64 hex chars")
        level = env.get("GATEWAY_LOG_LEVEL", "INFO").upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
            errors.append(f"GATEWAY_LOG_LEVEL={level} is unknown")
        flag = env.get("GATEWAY_LOG_PROMPTS", "false").lower()
        if flag not in {"true", "false"}:
            errors.append("GATEWAY_LOG_PROMPTS must be true or false")
        try:
            body = int(env.get("GATEWAY_MAX_BODY_CHARS", "20000"))
            if not 100 <= body <= 1_000_000:
                errors.append("GATEWAY_MAX_BODY_CHARS must be 100..1e6")
        except ValueError:
            errors.append("GATEWAY_MAX_BODY_CHARS is not an int")
            body = 20000
        providers, routes, teams = parse(raw, errors)
        if env.get("GATEWAY_ENABLE_OLLAMA", "").lower() == "true":
            providers = {n: replace(p, enabled=True)
                         if p.kind == "ollama" else p
                         for n, p in providers.items()}
        opts = raw.get("settings", {}) or {}
        if errors:
            raise ConfigError("; ".join(errors))
        return cls(admin_key_sha256=admin, providers=providers,
                   routes=routes, teams=teams,
                   log_prompts=flag == "true", log_level=level,
                   max_body_chars=body,
                   **{k: opts[k] for k in (
                       "cache_ttl_s", "cache_max_entries",
                       "breaker_failures", "breaker_open_s",
                       "retry_base_ms", "retry_max_ms") if k in opts})


def parse(raw: dict, errors: list[str]):
    """Turn the YAML into typed objects. Append each problem found."""
    providers: dict[str, Provider] = {}
    for name, p in (raw.get("providers") or {}).items():
        if p.get("kind") not in {"fake", "ollama"}:
            errors.append(f"provider {name}: kind must be fake or ollama")
            continue
        if not 0 <= p.get("failure_pct", 0) <= 100:
            errors.append(f"provider {name}: failure_pct 0..100")
        if p.get("usd_in", -1) < 0 or p.get("usd_out", -1) < 0:
            errors.append(f"provider {name}: usd_in/usd_out needed, >= 0")
        try:
            providers[name] = Provider(name=name, **p)
        except TypeError as exc:
            errors.append(f"provider {name}: {exc}")
    routes: dict[str, Route] = {}
    for name, r in (raw.get("routes") or {}).items():
        chain = tuple(r.get("chain") or ())
        missing = [c for c in chain if c not in providers]
        if not chain or missing:
            errors.append(f"route {name}: unknown providers {missing}")
        if not 50 <= r.get("timeout_ms", 0) <= 120_000:
            errors.append(f"route {name}: timeout_ms 50..120000")
        if not 0 <= r.get("retries", 0) <= 5:
            errors.append(f"route {name}: retries 0..5")
        routes[name] = Route(name, chain, r.get("timeout_ms", 1000),
                             r.get("retries", 0))
    teams: dict[str, Team] = {}
    seen_keys: set[str] = set()
    for name, t in (raw.get("teams") or {}).items():
        key = str(t.get("key_sha256", "")).lower()
        if not HEX64.match(key):
            errors.append(f"team {name}: key_sha256 must be 64 hex chars")
        if key in seen_keys:
            errors.append(f"team {name}: key_sha256 used twice")
        seen_keys.add(key)
        models = frozenset(t.get("models") or ())
        unknown = sorted(models - set(routes))
        if not models or unknown:
            errors.append(f"team {name}: unknown models {unknown}")
        for limit in ("rate_per_s", "burst", "tokens_per_day",
                      "usd_per_day"):
            if not (isinstance(t.get(limit), (int, float))
                    and t[limit] > 0):
                errors.append(f"team {name}: {limit} must be > 0")
        teams[name] = Team(name, key, models, t.get("rate_per_s", 1),
                           t.get("burst", 1), t.get("tokens_per_day", 1),
                           t.get("usd_per_day", 0.01))
    if not teams:
        errors.append("no teams configured")
    return providers, routes, teams
