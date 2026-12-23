from pathlib import Path

import pytest

from fdekit import discovery, handover
from fdekit.evals.runner import run_eval
from fdekit.picker import pick

INTAKE = Path(__file__).resolve().parents[1] / "src" / "fdekit" / "templates" / "intake.yaml"


def test_scoring_math_and_blockers():
    best = discovery.score_use_case({"name": "a", "value": 5, "data_readiness": 5, "risk": 1, "effort": 1})
    worst = discovery.score_use_case({"name": "b", "value": 1, "data_readiness": 1, "risk": 5, "effort": 5})
    assert best["score"] == 100.0 and worst["score"] == 0.0
    blocked = discovery.score_use_case(
        {"name": "c", "value": 5, "data_readiness": 5, "risk": 1, "effort": 1, "blockers": ["no data access"]}
    )
    assert blocked["verdict"] == "not for the first pilot"
    with pytest.raises(ValueError):
        discovery.score_use_case({"name": "d", "value": 6, "data_readiness": 1, "risk": 1, "effort": 1})


def test_intake_template_picks_hr_assistant():
    r = discovery.score_intake(INTAKE)
    assert r["pick"]["name"] == "HR policy assistant for staff" and r["pick"]["starter_app"] == "docqa"
    assert r["rows"][-1]["blockers"]  # blocked use case sorts last
    assert "fde new docqa" in discovery.markdown(r)


def test_handover_pack_numbers(demo):
    rd = demo.reports_dir
    (rd / "eval-latest.json").write_text(run_eval(demo).to_json())
    (rd / "model-pick.json").write_text(
        pick(demo, [{"provider": "baseline", "name": "extractive"}]).to_json()
    )
    files = handover.generate(demo)
    assert {f.name for f in files} == set(handover.FILES)
    econ = handover.economics(demo, None, None)
    b = demo["business"]
    hours = b["users"] * b["adoption_rate"] * b["tasks_per_user_per_month"] * b["minutes_saved_per_task"] / 60
    assert econ["hours"] == pytest.approx(hours)
    assert econ["run_monthly"] == pytest.approx(
        demo["deploy"]["infra_monthly_estimate"] + b["monthly_support_cost"]
    )
    roi = (demo.root / "handover" / "ROI.md").read_text()
    assert "Payback" in roi or "costs more" in roi
    arch = (demo.root / "handover" / "ARCHITECTURE.md").read_text()
    assert "mermaid" in arch and "Context screen" in arch
