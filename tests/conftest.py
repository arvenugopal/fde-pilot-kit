from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from fdekit.config import load
from fdekit.llm.base import LLM, Completion
from fdekit.scaffold import create

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "hr-policy-assistant"


@dataclass
class ScriptedLLM(LLM):
    """Returns canned replies in order, or from a function of the last user message."""

    replies: list = field(default_factory=list)
    calls: list = field(default_factory=list)

    def complete(self, system, messages, *, json_mode=False):
        self.calls.append({"system": system, "messages": list(messages), "json_mode": json_mode})
        r = self.replies.pop(0) if isinstance(self.replies, list) else self.replies(messages[-1]["content"])
        text = r if isinstance(r, str) else json.dumps(r)
        return Completion(text, self.name, self.provider, 100, 20, 5.0, self.cost(100, 20))


def scripted(replies, name="fake-model", pin=1.0, pout=2.0):
    return ScriptedLLM(
        provider="fake", name=name, price_in_per_mtok=pin, price_out_per_mtok=pout, replies=replies
    )


@pytest.fixture
def demo(tmp_path):
    dst = tmp_path / "hr-policy-assistant"
    shutil.copytree(DEMO, dst, ignore=shutil.ignore_patterns("reports", "handover", ".fde"))
    return load(dst)


@pytest.fixture
def make_pilot(tmp_path):
    def _make(kind: str, cloud: str = "aws"):
        dst = tmp_path / f"pilot-{kind}"
        create(kind, dst, cloud=cloud)
        return load(dst)

    return _make
