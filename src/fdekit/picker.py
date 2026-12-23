"""Model picker: run the same eval set across candidate models and recommend one.

The ranking uses the customer's own weights for quality, latency and cost, after hard
limits (minimum quality, maximum p95 latency, local-only). A candidate that cannot be
reached is listed as unavailable with the reason, not silently dropped.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from .config import Pilot
from .evals.runner import run_eval
from .llm import LLMUnavailable, make_llm


@dataclass
class Row:
    label: str
    status: str
    score: float = 0.0
    pass_rate: float = 0.0
    p95_ms: float = 0.0
    cost_per_1k: float = 0.0
    monthly_cost: float = 0.0
    errors: int = 0
    rank_score: float = 0.0
    note: str = ""
    local: bool = False


@dataclass
class Pick:
    rows: list[Row] = field(default_factory=list)
    recommended: str | None = None
    reason: str = ""
    monthly_requests: int = 0

    def to_json(self) -> str:
        return json.dumps(
            {
                "recommended": self.recommended,
                "reason": self.reason,
                "monthly_requests": self.monthly_requests,
                "rows": [r.__dict__ for r in self.rows],
            },
            indent=2,
        )

    def markdown(self, currency: str = "USD") -> str:
        out = [
            "# Model comparison",
            "",
            f"Same eval set for every model. Monthly cost assumes {self.monthly_requests:,} requests a month "
            "and covers model usage only (hosting is in the cost forecast).",
            "",
            "| Model | Status | Score | Pass rate | p95 latency | Cost per 1k requests | Monthly model cost | Rank |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for r in self.rows:
            if r.status != "ok":
                out.append(f"| `{r.label}` | {r.status}: {r.note} | | | | | | |")
                continue
            out.append(
                f"| `{r.label}` | ok{(' (' + r.note + ')') if r.note else ''} | {r.score:.3f} | {r.pass_rate:.0%} | "
                f"{r.p95_ms:,.0f} ms | {currency} {r.cost_per_1k:,.4f} | {currency} {r.monthly_cost:,.2f} | {r.rank_score:.3f} |"
            )
        out += [
            "",
            f"**Recommendation:** {('`' + self.recommended + '`') if self.recommended else 'none'}. {self.reason}",
            "",
        ]
        return "\n".join(out)


def monthly_requests(pilot: Pilot) -> int:
    b = pilot["business"]
    return int(b["users"] * b["tasks_per_user_per_month"] * b.get("adoption_rate", 1.0))


def pick(pilot: Pilot, candidates: list[dict] | None = None) -> Pick:
    cfg = pilot["picker"]
    cands = candidates if candidates is not None else (pilot["candidates"] or [pilot["model"]])
    vol = monthly_requests(pilot)
    rows: list[Row] = []
    for spec in cands:
        llm = make_llm(spec)
        row = Row(label=llm.label, status="ok", local=llm.provider in {"baseline", "ollama"})
        if cfg.get("local_only") and not row.local:
            row.status, row.note = "excluded", "local_only is set"
            rows.append(row)
            continue
        try:
            llm.check()
            rep = run_eval(pilot, llm=llm)
        except LLMUnavailable as e:
            row.status, row.note = "unavailable", str(e)
            rows.append(row)
            continue
        m = rep.metrics
        row.score, row.pass_rate, row.p95_ms = m["score"], m["pass_rate"], m["latency_p95_ms"]
        row.cost_per_1k, row.errors = m["cost_per_1k"], m["errors"]
        row.monthly_cost = round(m["cost_per_1k"] / 1000 * vol, 2)
        if m["errors"]:
            row.note = f"{m['errors']} call errors"
        rows.append(row)

    ok = [r for r in rows if r.status == "ok"]
    eligible = [
        r
        for r in ok
        if r.score >= cfg["min_quality"] and r.p95_ms <= cfg["max_p95_latency_ms"] and not r.errors
    ]
    w = cfg["weights"]
    if eligible:
        best_score = max(r.score for r in eligible) or 1
        min_lat = min(r.p95_ms for r in eligible) or 1
        min_cost = min(r.cost_per_1k for r in eligible)
        for r in eligible:
            q = r.score / best_score
            lat = min_lat / r.p95_ms if r.p95_ms else 1
            cost = 1.0 if r.cost_per_1k <= min_cost else (min_cost + 0.01) / (r.cost_per_1k + 0.01)
            r.rank_score = round(w["quality"] * q + w["latency"] * lat + w["cost"] * cost, 4)
        eligible.sort(key=lambda r: -r.rank_score)
        top = eligible[0]
        others = [r for r in ok if r is not top]
        reason = (
            f"Highest weighted rank ({top.rank_score:.3f}) with score {top.score:.3f}, p95 {top.p95_ms:,.0f} ms "
            f"and about {pilot['business']['currency']} {top.monthly_cost:,.2f} a month in model cost."
        )
        stronger = [r for r in others if r.score > top.score]
        if stronger:
            s = max(stronger, key=lambda r: r.score)
            reason += f" `{s.label}` scores higher ({s.score:.3f}) but loses on the cost or latency weights."
        rec = top.label
    else:
        rec = None
        reason = (
            f"No candidate met the limits (quality >= {cfg['min_quality']}, p95 <= {cfg['max_p95_latency_ms']} ms, "
            "no call errors). Improve retrieval or prompts, or try a stronger model."
        )
    rows.sort(key=lambda r: (r.status != "ok", -r.rank_score, -r.score))
    return Pick(rows, rec, reason, vol)
