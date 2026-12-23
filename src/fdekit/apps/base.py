from __future__ import annotations

import os
import time
from dataclasses import asdict, dataclass, field
from typing import Any

from ..config import Pilot
from ..guardrails import Guardrails
from ..llm import LLM, make_llm


@dataclass
class Result:
    """What every app returns, so evals, the API and the audit log treat them the same."""

    output: Any
    citations: list[dict] = field(default_factory=list)
    refused: bool = False
    blocked: bool = False
    tools: list[dict] = field(default_factory=list)
    handoff: bool = False
    model: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0
    latency_ms: float = 0.0
    guard: dict = field(default_factory=dict)
    error: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class App:
    kind = "base"

    def __init__(self, pilot: Pilot, llm: LLM | None = None, audit_target: str | None = None):
        self.pilot = pilot
        self.llm = llm or make_llm(pilot["model"])
        if audit_target is None:
            # FDE_AUDIT_LOG wins so a container can send the log to stdout without editing pilot.yaml
            log = os.environ.get("FDE_AUDIT_LOG") or pilot["guardrails"].get("audit_log")
            audit_target = log if log in (None, "", "stdout") else str(pilot.path(log))
        self.guard = Guardrails(pilot["guardrails"], audit_target=audit_target)

    def run(self, request: Any, user: str = "anonymous") -> Result:
        t0 = time.perf_counter()
        res = self._run(request)
        res.latency_ms = round((time.perf_counter() - t0) * 1000, 2)
        res.model = res.model or self.llm.label
        self.guard.audit.write(
            self.kind,
            user=user,
            request=self._audit_text(request, res),
            output=res.output if isinstance(res.output, str) else res.output,
            citations=[c.get("id") for c in res.citations],
            tools=[t.get("tool") for t in res.tools],
            refused=res.refused,
            blocked=res.blocked,
            handoff=res.handoff,
            model=res.model,
            tokens=[res.input_tokens, res.output_tokens],
            cost=round(res.cost, 6),
            latency_ms=res.latency_ms,
            guard=res.guard,
        )
        return res

    def _audit_text(self, request: Any, res: Result) -> Any:
        return res.guard.get("masked_input", "")

    def _run(self, request: Any) -> Result:
        raise NotImplementedError
