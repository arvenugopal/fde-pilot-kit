import json
import re
import shutil
from pathlib import Path

import pytest
from conftest import load_yaml

from fdekit import handover
from fdekit.config import load
from fdekit.evals.runner import gate, run_eval

HERE = Path(__file__).resolve().parents[1]


@pytest.fixture
def econ(demo_copy):
    data = load_yaml(HERE / "exercise" / "business.yaml")
    pilot = load(demo_copy)
    pilot.raw["business"].update(data["business"])
    pilot.raw["deploy"].update(data.get("deploy", {}))
    pick = {
        "recommended": "fake:chosen",
        "rows": [{"label": "fake:chosen", "status": "ok", "cost_per_1k": 1.2}],
    }
    return handover.economics(pilot, None, pick), pilot


def test_business_numbers(econ):
    e, pilot = econ
    assert pilot["business"]["currency"] == "RM"
    assert e["requests"] == 2400
    assert e["hours"] == pytest.approx(200)
    assert e["value"] == pytest.approx(7000)
    assert e["run_monthly"] == pytest.approx(2.4 * 1.2 + 120 + 500)
    assert e["payback_months"] == pytest.approx(25000 / (7000 - 622.88), rel=1e-3)


def test_steering_note(econ):
    e, _ = econ
    text = (HERE / "exercise" / "steering-note.md").read_text()
    words = len(re.findall(r"\b\w+\b", text))
    assert 60 <= words <= 250, f"{words} words; keep it to one page"
    for h in ("Recommendation", "Evidence", "Risks", "Ask"):
        assert re.search(rf"^#+\s*{h}\b", text, re.M), f"missing heading: {h}"
    assert f"{e['payback_months']:.1f}" in text, "quote the payback period to one decimal place"


def test_capstone_if_present(tmp_path):
    cap = HERE / "exercise" / "capstone"
    if not (cap / "pilot.yaml").exists():
        pytest.skip("capstone not attempted yet")
    work = tmp_path / "capstone"
    shutil.copytree(cap, work, ignore=shutil.ignore_patterns("reports", "handover", ".fde"))
    pilot = load(work)
    readme = work / "data" / "README.md"
    assert readme.exists() and re.search(r"licen[cs]e", readme.read_text(), re.I), (
        "say where the data came from"
    )
    items = __import__("yaml").safe_load((work / pilot["evals"]["dataset"]).read_text())["items"]
    kinds = [i.get("type", "answer") for i in items]
    assert len(items) >= 20 and kinds.count("refuse") >= 2 and kinds.count("attack") >= 2
    rep = run_eval(pilot)
    ok, msgs = gate(rep, pilot)
    assert ok, msgs
    files = handover.generate(pilot)
    assert json.loads(rep.to_json())["metrics"]["n"] == len(items) and len(files) == len(handover.FILES)
