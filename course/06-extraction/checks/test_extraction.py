import shutil
from pathlib import Path

import pytest
from conftest import load_module, load_yaml

from fdekit.config import load
from fdekit.evals.runner import run_eval

HERE = Path(__file__).resolve().parents[1]


@pytest.fixture
def pilot(tmp_path):
    load_yaml(HERE / "exercise" / "pilot.yaml")
    dst = tmp_path / "module06"
    shutil.copytree(HERE, dst, ignore=shutil.ignore_patterns("reports", ".fde", "checks"))
    return load(dst / "exercise")


def test_schema_covers_every_field(pilot):
    names = {f["name"] for f in pilot["extractor"]["fields"]}
    assert {
        "claim_ref",
        "policy_number",
        "insured_name",
        "vehicle_reg",
        "accident_date",
        "repair_cost",
        "police_report",
    } <= names
    types = {f["name"]: f.get("type", "string") for f in pilot["extractor"]["fields"]}
    assert types["accident_date"] == "date" and types["repair_cost"] == "number"
    assert pilot["model"]["provider"] == "baseline"


def test_field_accuracy(pilot):
    rep = run_eval(pilot)
    assert rep.metrics["n"] == 10
    assert rep.metrics["score"] >= 0.9, (
        f"mean field accuracy {rep.metrics['score']:.2f}; read reports/eval-latest.md"
    )
    for item in rep.items:
        checks = item["grade"]["checks"]
        assert checks.get("accident_date") and checks.get("repair_cost"), (
            f"{item['id']}: date or amount wrong"
        )


def test_challenge_normalise_if_present(pilot):
    if not (HERE / "exercise" / "normalise.py").exists():
        pytest.skip("challenge not attempted")
    norm = load_module(HERE, "normalise")
    out = norm.normalise({"police_report": "Yes", "vehicle_reg": "wxy 1234", "repair_cost": 10.0})
    assert out["police_report"] is True and out["vehicle_reg"] == "WXY1234" and out["repair_cost"] == 10.0
    assert norm.normalise({"police_report": "no", "vehicle_reg": None})["police_report"] is False
    assert norm.normalise({"police_report": None, "vehicle_reg": None})["police_report"] is None
