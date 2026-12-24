"""Lab 5: a prompt and model registry with an eval gate and canary.

A release is (prompt text, model) with a version number. Stages:
draft -> canary -> production -> retired, or canary -> rolled_back.
"""

from __future__ import annotations

import hashlib
import threading
from dataclasses import dataclass, field
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent


class PromptError(ValueError):
    pass


@dataclass
class Version:
    version: int
    model: str
    template: str
    stage: str = "draft"
    ok: int = 0
    errors: int = 0
    events: list = field(default_factory=list)

    @property
    def error_rate(self) -> float:
        n = self.ok + self.errors
        return self.errors / n if n else 0.0


@dataclass
class Prompt:
    prompt_id: str
    versions: dict[int, Version]
    cases: list[dict]
    min_score: float
    canary_percent: int = 0

    def in_stage(self, stage: str) -> Version | None:
        found = [v for v in self.versions.values() if v.stage == stage]
        return found[-1] if found else None


# [region rollback]
@dataclass(frozen=True)
class CanaryLimits:
    min_requests: int = 20       # do not judge on 3 requests
    max_error_rate: float = 0.05
    max_extra_vs_prod: float = 0.03


def should_rollback(canary: Version, prod: Version | None,
                    limits: CanaryLimits) -> str | None:
    """A reason to roll back, or None to keep going."""
    n = canary.ok + canary.errors
    if n < limits.min_requests:
        return None
    if canary.error_rate > limits.max_error_rate:
        return (f"error rate {canary.error_rate:.0%} over "
                f"{limits.max_error_rate:.0%} after {n} requests")
    if prod and prod.ok + prod.errors >= limits.min_requests and \
            canary.error_rate > prod.error_rate + limits.max_extra_vs_prod:
        return (f"error rate {canary.error_rate:.0%} vs production "
                f"{prod.error_rate:.0%}")
    return None
# [end rollback]


class PromptRegistry:
    def __init__(self, path: Path | None = None,
                 limits: CanaryLimits | None = None):
        raw = yaml.safe_load(Path(path or HERE / "prompts.yaml")
                             .read_text())
        self.limits = limits or CanaryLimits()
        self.prompts: dict[str, Prompt] = {}
        self.lock = threading.Lock()
        for pid, p in raw["prompts"].items():
            versions = {v["version"]: Version(
                v["version"], v["model"], v["template"],
                v.get("stage", "draft")) for v in p["versions"]}
            self.prompts[pid] = Prompt(pid, versions, p["eval"]["cases"],
                                       p["eval"]["min_score"])

    def get(self, pid: str) -> Prompt:
        if pid not in self.prompts:
            raise PromptError(f"unknown prompt {pid}")
        return self.prompts[pid]

    # [region pick]
    def pick(self, pid: str, key: str) -> Version:
        """Production, or the canary for a sticky share of keys."""
        p = self.get(pid)
        prod, canary = p.in_stage("production"), p.in_stage("canary")
        if canary and p.canary_percent:
            h = hashlib.sha256(f"{pid}:{key}".encode()).hexdigest()
            if int(h[:8], 16) % 100 < p.canary_percent:
                return canary
        if prod is None:
            raise PromptError(f"{pid} has no production version")
        return prod
    # [end pick]

    @staticmethod
    def render(v: Version, variables: dict) -> str:
        try:
            return v.template.format(**variables)
        except KeyError as exc:
            raise PromptError(f"missing variable {exc}") from exc

    def evaluate(self, pid: str, version: int, run) -> float:
        """Share of eval cases whose answer has every required phrase.

        `run(model, messages)` returns the answer text or raises.
        """
        p, v = self.get(pid), self.get(pid).versions[version]
        passed = 0
        for case in p.cases:
            msgs = [{"role": "system",
                     "content": self.render(v, {"tone": "plain"})},
                    {"role": "user", "content": case["user"]}]
            try:
                answer = run(v.model, msgs).lower()
            except Exception:
                continue
            passed += all(m.lower() in answer for m in case["must_include"])
        return passed / len(p.cases)

    def start_canary(self, pid: str, version: int, percent: int,
                     run) -> tuple[bool, float]:
        """The eval gate: no canary for a version that fails it."""
        p = self.get(pid)
        v = p.versions[version]
        score = self.evaluate(pid, version, run)
        if score < p.min_score:
            v.events.append(f"canary refused, eval {score:.2f}")
            return False, score
        with self.lock:
            old = p.in_stage("canary")
            if old:
                old.stage = "draft"
            v.stage, v.ok, v.errors = "canary", 0, 0
            p.canary_percent = percent
            v.events.append(f"canary {percent}%, eval {score:.2f}")
        return True, score

    def record(self, pid: str, version: int, ok: bool) -> str | None:
        """Count the outcome. Roll back the canary when it breaks."""
        with self.lock:
            p = self.get(pid)
            v = p.versions[version]
            if ok:
                v.ok += 1
            else:
                v.errors += 1
            if v.stage != "canary":
                return None
            reason = should_rollback(v, p.in_stage("production"),
                                     self.limits)
            if reason:
                v.stage, p.canary_percent = "rolled_back", 0
                v.events.append("automatic rollback: " + reason)
            return reason

    def promote(self, pid: str) -> int:
        with self.lock:
            p = self.get(pid)
            canary = p.in_stage("canary")
            if canary is None:
                raise PromptError("no canary to promote")
            n = canary.ok + canary.errors
            if n < self.limits.min_requests:
                raise PromptError(f"canary has only {n} requests")
            prod = p.in_stage("production")
            if prod:
                prod.stage = "retired"
            canary.stage, p.canary_percent = "production", 0
            canary.events.append("promoted")
            return canary.version

    def summary(self, pid: str) -> list[str]:
        p = self.get(pid)
        out = [f"{pid}: canary_percent={p.canary_percent}"]
        for v in p.versions.values():
            out.append(f"  v{v.version} {v.stage:<11} {v.model:<10} "
                       f"ok={v.ok} errors={v.errors}")
        return out
