"""Settings from environment variables, checked once at start-up.

The service refuses to start with a bad setting. A crash at start is
cheap. A wrong limit found by a customer at night is not.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ConfigError(ValueError):
    """Raised with every problem found, not only the first one."""


# [region settings]
@dataclass(frozen=True)
class Settings:
    registry_path: Path
    api_key_sha256: frozenset[str]   # hashes only, never the keys
    model_root: Path | None = None   # default: next to the registry
    model_name: str = "ticket-tagger"
    max_input_chars: int = 2000
    timeout_s: float = 2.0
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

        reg = env.get("TICKET_REGISTRY", "")
        if not reg:
            errors.append("TICKET_REGISTRY is required")
        elif not Path(reg).is_file():
            errors.append(f"TICKET_REGISTRY file not found: {reg}")
        keys = {k.strip().lower() for k in
                env.get("TICKET_API_KEY_SHA256", "").split(",")
                if k.strip()}
        if not keys:
            errors.append("TICKET_API_KEY_SHA256 needs at least one hash")
        bad = [k[:8] for k in keys if not HEX64.match(k)]
        if bad:
            errors.append(f"not a sha256 hex value: {bad}")
        root = env.get("TICKET_MODEL_ROOT", "")
        if root and not Path(root).is_dir():
            errors.append(f"TICKET_MODEL_ROOT is not a folder: {root}")
        level = env.get("TICKET_LOG_LEVEL", "INFO").upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
            errors.append(f"TICKET_LOG_LEVEL={level} is unknown")
        settings = cls(
            registry_path=Path(reg),
            api_key_sha256=frozenset(keys),
            model_root=Path(root) if root else None,
            model_name=env.get("TICKET_MODEL_NAME", "ticket-tagger"),
            max_input_chars=num("TICKET_MAX_INPUT_CHARS", 2000, int,
                                10, 20000),
            timeout_s=num("TICKET_TIMEOUT_S", 2.0, float, 0.05, 30.0),
            log_level=level,
        )
        if errors:
            raise ConfigError("; ".join(errors))
        return settings
# [end settings]
