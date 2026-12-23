from __future__ import annotations

from ..config import Pilot
from ..llm import LLM
from .analyst import Analyst
from .base import App, Result
from .docqa import DocQA
from .extractor import Extractor
from .support import SupportAgent

APPS: dict[str, type[App]] = {
    "docqa": DocQA,
    "extractor": Extractor,
    "support": SupportAgent,
    "analyst": Analyst,
}


def build_app(pilot: Pilot, llm: LLM | None = None, audit_target: str | None = None) -> App:
    return APPS[pilot.app](pilot, llm=llm, audit_target=audit_target)


__all__ = ["APPS", "App", "Result", "build_app", "DocQA", "Extractor", "SupportAgent", "Analyst"]
