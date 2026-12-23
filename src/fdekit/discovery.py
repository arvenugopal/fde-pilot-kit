"""Discovery: score the customer's candidate use cases and pick the first pilot.

Fill in discovery/intake.yaml with the customer in the first workshop (one entry per use
case). Each use case is rated 1 to 5 on value, data readiness, risk and effort. Higher
risk and effort count against it. Any blocker (no data access, a fully automated
regulated decision, no business owner) takes it out of the running, whatever the score.
"""

from __future__ import annotations

from pathlib import Path

import yaml

DEFAULT_WEIGHTS = {"value": 0.35, "data_readiness": 0.25, "risk": 0.2, "effort": 0.2}
PATTERN_TO_APP = {
    "question answering": "docqa",
    "search": "docqa",
    "knowledge": "docqa",
    "qa": "docqa",
    "extraction": "extractor",
    "forms": "extractor",
    "documents to data": "extractor",
    "support": "support",
    "customer service": "support",
    "triage": "support",
    "analytics": "analyst",
    "reporting": "analyst",
    "data questions": "analyst",
}


def score_use_case(uc: dict, weights: dict | None = None) -> dict:
    w = weights or DEFAULT_WEIGHTS
    for k in ("value", "data_readiness", "risk", "effort"):
        v = uc.get(k)
        if not isinstance(v, (int, float)) or not 1 <= v <= 5:
            raise ValueError(f"use case {uc.get('name')!r}: {k} must be a number from 1 to 5")
    raw = (
        w["value"] * uc["value"]
        + w["data_readiness"] * uc["data_readiness"]
        + w["risk"] * (6 - uc["risk"])
        + w["effort"] * (6 - uc["effort"])
    )
    score = round((raw - 1) / 4 * 100, 1)  # 1..5 scale to 0..100
    blockers = [b for b in uc.get("blockers", []) if b]
    pattern = str(uc.get("pattern", "")).lower()
    app = next((a for p, a in PATTERN_TO_APP.items() if p in pattern), None)
    if blockers:
        verdict = "not for the first pilot"
    elif score >= 70:
        verdict = "strong first pilot"
    elif score >= 50:
        verdict = "possible, fix the weakest rating first"
    else:
        verdict = "park it"
    return {
        "name": uc["name"],
        "score": score,
        "verdict": verdict,
        "blockers": blockers,
        "starter_app": app,
        "owner": uc.get("owner", ""),
        "value": uc["value"],
        "data_readiness": uc["data_readiness"],
        "risk": uc["risk"],
        "effort": uc["effort"],
        "success_metric": uc.get("success_metric", ""),
    }


def score_intake(path: Path) -> dict:
    data = yaml.safe_load(Path(path).read_text())
    weights = {**DEFAULT_WEIGHTS, **(data.get("weights") or {})}
    rows = [score_use_case(uc, weights) for uc in data["use_cases"]]
    rows.sort(key=lambda r: (bool(r["blockers"]), -r["score"]))
    pick = next((r for r in rows if not r["blockers"] and r["starter_app"]), None)
    return {"customer": data.get("customer", ""), "weights": weights, "rows": rows, "pick": pick}


def markdown(result: dict) -> str:
    out = [
        f"# Use case shortlist{(': ' + result['customer']) if result['customer'] else ''}",
        "",
        "Ratings are 1 to 5. Risk and effort count against a use case. Score is out of 100.",
        "",
        "| Use case | Value | Data | Risk | Effort | Score | Verdict | Starter app |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in result["rows"]:
        verdict = r["verdict"] + (f" ({'; '.join(r['blockers'])})" if r["blockers"] else "")
        out.append(
            f"| {r['name']} | {r['value']} | {r['data_readiness']} | {r['risk']} | {r['effort']} | "
            f"{r['score']} | {verdict} | {r['starter_app'] or 'custom'} |"
        )
    p = result["pick"]
    out.append("")
    if p:
        out.append(
            f"**First pilot:** {p['name']} (score {p['score']}). Start with `fde new {p['starter_app']}`. "
            f"Success metric agreed with {p['owner'] or 'the business owner'}: {p['success_metric'] or 'to be agreed'}."
        )
    else:
        out.append("**First pilot:** none yet. Every use case has a blocker or no matching starter app.")
    return "\n".join(out) + "\n"
