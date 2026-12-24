"""Lab 6: a model registry in one JSON file.

Each version has a stage: staging, production, archived, rejected or
rolled_back.
Only one version is in production. Promotion runs the eval gate.
Rollback is a change in this file, not a new build.
"""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from pathlib import Path

from .evaluate import DEFAULT_GATE, gate

STAGES = {"staging", "production", "archived", "rejected",
          "rolled_back"}


class RegistryError(ValueError):
    pass


class Registry:
    def __init__(self, path: Path, clock=time.time):
        self.path = Path(path)
        self.clock = clock
        if self.path.exists():
            self.data = json.loads(self.path.read_text())
        else:
            self.data = {"model": "ticket-tagger", "canary_percent": 0,
                         "versions": []}

    # -- reading --------------------------------------------------------
    def get(self, version: str) -> dict:
        for v in self.data["versions"]:
            if v["version"] == version:
                return v
        raise RegistryError(f"unknown version {version}")

    def in_stage(self, stage: str) -> dict | None:
        found = [v for v in self.data["versions"] if v["stage"] == stage]
        return found[-1] if found else None

    def folder(self, entry: dict, root: Path | None = None) -> Path:
        """Paths are relative to the registry file, or to root."""
        return ((root or self.path.parent) / entry["path"]).resolve()

    # -- writing --------------------------------------------------------
    def save(self) -> None:
        """Write to a temp file, then rename: never a half-written file."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump(self.data, f, indent=2, sort_keys=True)
            f.write("\n")
        os.replace(tmp, self.path)

    def _event(self, entry: dict, what: str) -> None:
        entry.setdefault("events", []).append(
            {"at": int(self.clock()), "what": what})

    def register(self, version: str, folder: Path, metrics: dict,
                 notes: str = "") -> dict:
        if any(v["version"] == version for v in self.data["versions"]):
            raise RegistryError(f"{version} exists; versions are final")
        manifest = (Path(folder) / "manifest.json").read_bytes()
        entry = {
            "version": version,
            "path": os.path.relpath(folder, self.path.parent),
            "manifest_sha256": hashlib.sha256(manifest).hexdigest(),
            "metrics": {k: round(metrics[k], 4) for k in DEFAULT_GATE},
            "stage": "staging", "notes": notes,
        }
        self._event(entry, "registered")
        self.data["versions"].append(entry)
        return entry

    # [region promote]
    def promote(self, version: str) -> tuple[bool, list[str]]:
        """Staging to production, only if the gate passes."""
        entry = self.get(version)
        current = self.in_stage("production")
        ok, why = gate(entry["metrics"], DEFAULT_GATE,
                       current["metrics"] if current else None)
        if not ok:
            entry["stage"] = "rejected"
            self._event(entry, "promotion refused: " + "; ".join(why))
            return False, why
        if current:
            current["stage"] = "archived"
            self._event(current, f"archived by {version}")
            self.data["previous"] = current["version"]
        entry["stage"] = "production"
        self.data["canary_percent"] = 0
        self._event(entry, "promoted to production")
        return True, []

    def rollback(self) -> str:
        """Put the last archived version back into production."""
        current = self.in_stage("production")
        prev = self.data.get("previous")
        if not prev:
            raise RegistryError("nothing to roll back to")
        previous = self.get(prev)
        self.data["previous"] = None
        if current:
            current["stage"] = "rolled_back"
            self._event(current, "rolled back")
        previous["stage"] = "production"
        self.data["canary_percent"] = 0
        self._event(previous, "restored by rollback")
        return previous["version"]
    # [end promote]

    def set_canary(self, percent: int) -> None:
        if not 0 <= percent <= 100:
            raise RegistryError("canary percent must be 0..100")
        if percent and not self.in_stage("staging"):
            raise RegistryError("no staging version for a canary")
        self.data["canary_percent"] = percent

    def summary(self) -> list[str]:
        lines = [f"canary_percent={self.data['canary_percent']}"]
        for v in self.data["versions"]:
            m = v["metrics"]
            lines.append(f"{v['version']:<4} {v['stage']:<12} "
                         f"f1={m['category_macro_f1']:.3f} "
                         f"prio={m['priority_exact']:.3f}  {v['notes']}")
        return lines


# [region canary]
def canary_bucket(key: str, salt: str = "ticket-tagger") -> int:
    """0..99, the same for the same key every time."""
    digest = hashlib.sha256(f"{salt}:{key}".encode()).hexdigest()
    return int(digest[:8], 16) % 100


def pick_route(key: str, canary_percent: int) -> str:
    return "canary" if canary_bucket(key) < canary_percent \
        else "production"
# [end canary]
