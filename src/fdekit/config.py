"""Pilot configuration (pilot.yaml).

Every command works off one pilot folder. The folder holds pilot.yaml, the customer's
documents or data, the eval set and the generated reports. Defaults live here so a
pilot.yaml only has to say what differs.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import APP_KINDS

DEFAULTS: dict[str, Any] = {
    "pilot": {"name": "pilot", "customer": "", "app": "docqa", "owner": "", "description": ""},
    "data": {"path": "data", "chunk_size": 900, "chunk_overlap": 150},
    "model": {"provider": "baseline", "name": "extractive", "temperature": 0.0, "max_tokens": 800},
    "candidates": [],
    "retrieval": {"top_k": 4, "min_score": 1.0, "min_coverage": 0.5},
    "guardrails": {
        "pii_masking": True,
        "injection_check": True,
        "block_on_injection": True,
        "injection_threshold": 3,
        "screen_context": True,
        "audit_log": ".fde/audit.jsonl",
    },
    "evals": {
        "dataset": "evals/golden.yaml",
        "baseline": "evals/baseline.json",
        "min_score": 0.7,
        "max_drop": 0.03,
    },
    "picker": {
        "weights": {"quality": 0.6, "latency": 0.15, "cost": 0.25},
        "min_quality": 0.7,
        "max_p95_latency_ms": 10000,
        "local_only": False,
    },
    "business": {
        "currency": "USD",
        "users": 100,
        "tasks_per_user_per_month": 10,
        "minutes_saved_per_task": 5,
        "loaded_hourly_cost": 40,
        "adoption_rate": 0.6,
        "build_cost": 0,
        "monthly_support_cost": 0,
    },
    "deploy": {
        "cloud": "aws",
        "region": "ap-southeast-1",
        "infra_monthly_estimate": 0,
        "infra_estimate_note": "",
    },
    "extractor": {"fields": []},
    "support": {"kb_path": "kb", "orders_file": "orders.json", "refund_handoff_above": 200},
    "analyst": {"tables": {}, "row_limit": 200},
}


def _merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


class ConfigError(ValueError):
    pass


@dataclass
class Pilot:
    root: Path
    raw: dict[str, Any] = field(default_factory=dict)

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    @property
    def name(self) -> str:
        return self.raw["pilot"]["name"]

    @property
    def app(self) -> str:
        return self.raw["pilot"]["app"]

    def path(self, rel: str | Path) -> Path:
        p = Path(rel)
        return p if p.is_absolute() else self.root / p

    @property
    def reports_dir(self) -> Path:
        d = self.root / "reports"
        d.mkdir(parents=True, exist_ok=True)
        return d


def validate(raw: dict[str, Any]) -> None:
    app = raw["pilot"].get("app")
    if app not in APP_KINDS:
        raise ConfigError(f"pilot.app must be one of {', '.join(APP_KINDS)}, got {app!r}")
    if raw["data"]["chunk_overlap"] >= raw["data"]["chunk_size"]:
        raise ConfigError("data.chunk_overlap must be smaller than data.chunk_size")
    for c in raw.get("candidates") or []:
        if "provider" not in c or "name" not in c:
            raise ConfigError("every candidate needs provider and name")
    w = raw["picker"]["weights"]
    if abs(sum(w.values()) - 1.0) > 1e-6:
        raise ConfigError("picker.weights must add up to 1.0")
    if app == "extractor" and not raw["extractor"]["fields"]:
        raise ConfigError("extractor.fields must list at least one field")


def load(path: str | Path) -> Pilot:
    p = Path(path)
    file = p / "pilot.yaml" if p.is_dir() else p
    if not file.exists():
        raise ConfigError(f"no pilot.yaml at {file}")
    raw = yaml.safe_load(file.read_text()) or {}
    merged = _merge(DEFAULTS, raw)
    validate(merged)
    return Pilot(root=file.parent.resolve(), raw=merged)
