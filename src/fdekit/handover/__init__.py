"""Handover pack: architecture, runbook, cost forecast, ROI, eval evidence and a checklist.

Everything is generated from pilot.yaml and the latest reports, so the pack never drifts
from what was actually built and measured. Regenerate it after every eval run.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from ..config import Pilot
from ..picker import monthly_requests

TEMPLATES = Path(__file__).parent / "templates"
FILES = [
    "README.md",
    "ARCHITECTURE.md",
    "RUNBOOK.md",
    "COST_FORECAST.md",
    "ROI.md",
    "EVAL_EVIDENCE.md",
    "CHECKLIST.md",
]


def _read(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def economics(pilot: Pilot, eval_metrics: dict | None, pick: dict | None) -> dict:
    b, d = pilot["business"], pilot["deploy"]
    vol = monthly_requests(pilot)
    model_label = (
        pick["recommended"]
        if pick and pick.get("recommended")
        else pilot["model"]["provider"] + ":" + pilot["model"]["name"]
    )
    per_1k = None
    if pick:
        for r in pick["rows"]:
            if r["label"] == model_label and r["status"] == "ok":
                per_1k = r["cost_per_1k"]
    if per_1k is None and eval_metrics:
        per_1k = eval_metrics["cost_per_1k"]
    per_1k = per_1k or 0.0
    model_monthly = per_1k / 1000 * vol
    infra = float(d.get("infra_monthly_estimate") or 0)
    support = float(b.get("monthly_support_cost") or 0)
    run_monthly = model_monthly + infra + support
    hours = (
        b["users"]
        * b.get("adoption_rate", 1.0)
        * b["tasks_per_user_per_month"]
        * b["minutes_saved_per_task"]
        / 60
    )
    value = hours * b["loaded_hourly_cost"]
    net = value - run_monthly
    build = float(b.get("build_cost") or 0)
    payback = (build / net) if net > 0 and build else None
    scenarios = []
    for f in (0.5, 1.0, 2.0):
        mm = model_monthly * f
        scenarios.append(
            {
                "factor": f,
                "requests": int(vol * f),
                "model": mm,
                "total": mm + infra + support,
                "value": value * f,
                "net": value * f - (mm + infra + support),
            }
        )
    return {
        "requests": vol,
        "model_label": model_label,
        "per_1k": per_1k,
        "model_monthly": model_monthly,
        "infra": infra,
        "support": support,
        "run_monthly": run_monthly,
        "hours": hours,
        "value": value,
        "net": net,
        "build": build,
        "payback_months": payback,
        "annual_net": net * 12 - build,
        "scenarios": scenarios,
    }


def generate(pilot: Pilot, out_dir: Path | None = None) -> list[Path]:
    reports = pilot.root / "reports"
    ev = _read(reports / "eval-latest.json")
    pk = _read(reports / "model-pick.json")
    disc = _read(reports / "discovery.json")
    econ = economics(pilot, ev["metrics"] if ev else None, pk)
    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters["money"] = lambda v: f"{pilot['business']['currency']} {v:,.2f}"
    ctx = {
        "p": pilot.raw,
        "pilot": pilot,
        "ev": ev,
        "pick": pk,
        "disc": disc,
        "econ": econ,
        "today": date.today().isoformat(),
    }
    out = out_dir or pilot.root / "handover"
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name in FILES:
        text = env.get_template(name + ".j2").render(**ctx)
        (out / name).write_text(text)
        written.append(out / name)
    return written
