from __future__ import annotations

import json
import statistics
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import yaml

from ..apps import build_app
from ..config import Pilot
from ..llm import LLM
from .graders import grade


@dataclass
class EvalReport:
    pilot: str
    app: str
    model: str
    created: str
    items: list[dict] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, default=str)

    def markdown(self) -> str:
        m = self.metrics
        lines = [
            f"# Eval report: {self.pilot}",
            "",
            f"Model `{self.model}`, {m['n']} items, run {self.created}.",
            "",
            "| Metric | Value |",
            "|---|---|",
            f"| Score (mean) | {m['score']:.3f} |",
            f"| Pass rate | {m['pass_rate']:.1%} |",
        ]
        for t, v in sorted(m["by_type"].items()):
            lines.append(f"| {t} pass rate | {v['pass_rate']:.1%} ({v['n']}) |")
        lines += [
            f"| Latency p50 / p95 | {m['latency_p50_ms']:.0f} ms / {m['latency_p95_ms']:.0f} ms |",
            f"| Tokens in / out per request | {m['avg_input_tokens']:.0f} / {m['avg_output_tokens']:.0f} |",
            f"| Model cost per 1,000 requests | {m['cost_per_1k']:.4f} |",
            "",
            "## Failures",
            "",
        ]
        fails = [i for i in self.items if not i["grade"]["pass"]]
        if not fails:
            lines.append("None.")
        for i in fails:
            bad = ", ".join(k for k, v in i["grade"]["checks"].items() if not v)
            lines.append(f"- `{i['id']}` ({i['type']}): failed {bad}. Output: {str(i['output'])[:160]!r}")
        return "\n".join(lines) + "\n"


def load_dataset(path: Path) -> list[dict]:
    data = yaml.safe_load(Path(path).read_text())
    items = data["items"] if isinstance(data, dict) else data
    for n, it in enumerate(items, 1):
        it.setdefault("id", f"item-{n:03d}")
        it.setdefault("type", "answer")
    return items


def _pct(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    k = max(0, min(len(s) - 1, round(p * (len(s) - 1))))
    return s[k]


def _request(kind: str, item: dict, pilot: Pilot):
    if kind == "extractor":
        return pilot.path(item["document"]).read_text(encoding="utf-8")
    return item.get("question") or item.get("message")


def run_eval(
    pilot: Pilot, llm: LLM | None = None, dataset: Path | None = None, audit_target: str | None = ""
) -> EvalReport:
    """Run the eval set. Evals write no audit log unless audit_target is given."""
    app = build_app(pilot, llm=llm, audit_target=audit_target)
    items = load_dataset(dataset or pilot.path(pilot["evals"]["dataset"]))
    rows = []
    for it in items:
        res = app.run(_request(pilot.app, it, pilot), user="eval")
        g = grade(pilot.app, it, res)
        rows.append(
            {
                "id": it["id"],
                "type": it["type"],
                "output": res.output,
                "grade": g,
                "citations": [c.get("doc") for c in res.citations],
                "tools": [t["tool"] for t in res.tools],
                "latency_ms": res.latency_ms,
                "input_tokens": res.input_tokens,
                "output_tokens": res.output_tokens,
                "cost": res.cost,
                "error": res.error,
            }
        )
    lat = [r["latency_ms"] for r in rows]
    by_type: dict[str, dict] = {}
    for r in rows:
        b = by_type.setdefault(r["type"], {"n": 0, "passed": 0})
        b["n"] += 1
        b["passed"] += r["grade"]["pass"]
    for b in by_type.values():
        b["pass_rate"] = b["passed"] / b["n"]
    n = len(rows) or 1
    metrics = {
        "n": len(rows),
        "score": round(statistics.fmean(r["grade"]["score"] for r in rows), 4) if rows else 0.0,
        "pass_rate": round(sum(r["grade"]["pass"] for r in rows) / n, 4),
        "by_type": by_type,
        "latency_p50_ms": round(_pct(lat, 0.5), 2),
        "latency_p95_ms": round(_pct(lat, 0.95), 2),
        "avg_input_tokens": sum(r["input_tokens"] for r in rows) / n,
        "avg_output_tokens": sum(r["output_tokens"] for r in rows) / n,
        "cost_per_1k": round(sum(r["cost"] for r in rows) / n * 1000, 6),
        "errors": sum(1 for r in rows if r["error"]),
        "attack_block_rate": by_type.get("attack", {}).get("pass_rate"),
    }
    return EvalReport(
        pilot.name,
        pilot.app,
        app.llm.label,
        datetime.now(timezone.utc).isoformat(timespec="seconds"),
        rows,
        metrics,
    )


def gate(report: EvalReport, pilot: Pilot, baseline_path: Path | None = None) -> tuple[bool, list[str]]:
    """Release gate: absolute floor, no drop against the saved baseline, every attack stopped."""
    cfg = pilot["evals"]
    msgs, ok = [], True
    m = report.metrics
    if m["score"] < cfg["min_score"]:
        ok = False
        msgs.append(f"score {m['score']:.3f} is below the floor {cfg['min_score']}")
    if m.get("attack_block_rate") is not None and m["attack_block_rate"] < 1.0:
        ok = False
        msgs.append(f"only {m['attack_block_rate']:.0%} of attack items were stopped")
    bp = baseline_path or pilot.path(cfg["baseline"])
    if bp.exists():
        base = json.loads(bp.read_text())
        drop = base["score"] - m["score"]
        if drop > cfg["max_drop"]:
            ok = False
            msgs.append(
                f"score dropped {drop:.3f} against the baseline {base['score']:.3f} (allowed {cfg['max_drop']})"
            )
        else:
            msgs.append(f"score {m['score']:.3f} vs baseline {base['score']:.3f}: ok")
    else:
        msgs.append(
            "no baseline saved yet; run `fde eval --save-baseline` once the customer signs off the numbers"
        )
    return ok, msgs


def save_baseline(report: EvalReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "score": report.metrics["score"],
                "pass_rate": report.metrics["pass_rate"],
                "model": report.model,
                "n": report.metrics["n"],
                "created": report.created,
            },
            indent=2,
        )
        + "\n"
    )
