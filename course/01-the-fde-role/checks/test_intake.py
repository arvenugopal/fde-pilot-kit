from pathlib import Path

from conftest import load_yaml

from fdekit.discovery import score_intake, score_use_case

HERE = Path(__file__).resolve().parents[1]
INTAKE = HERE / "exercise" / "intake.yaml"


def _cases():
    return load_yaml(INTAKE)["use_cases"]


def test_five_use_cases_with_valid_ratings():
    cases = _cases()
    assert len(cases) == 5, "the scenario has five ideas"
    for uc in cases:
        score_use_case(uc)  # raises if a rating is missing or outside 1..5


def test_regulated_automatic_decision_is_blocked():
    auto = [uc for uc in _cases() if "approv" in uc["name"].lower()]
    assert auto, "keep the automatic claim approval idea in the list, with its name mentioning approval"
    assert auto[0].get("blockers"), "a fully automated regulated decision is a blocker for a first pilot"


def test_every_idea_has_a_countable_success_metric():
    for uc in _cases():
        metric = str(uc.get("success_metric", ""))
        assert any(ch.isdigit() for ch in metric), f"{uc['name']}: put a number in the success metric"


def test_first_pick_is_unblocked_and_buildable():
    result = score_intake(INTAKE)
    pick = result["pick"]
    assert pick, "no first pilot was picked"
    assert not pick["blockers"] and pick["starter_app"] in {"docqa", "extractor", "support", "analyst"}
    assert pick["score"] >= 60


def test_challenge_weights_if_present():
    path = HERE / "exercise" / "risk_averse_weights.yaml"
    if not path.exists():
        return
    import yaml

    w = yaml.safe_load(path.read_text())
    assert abs(sum(w.values()) - 1.0) < 1e-6
    base = [r["name"] for r in score_intake(INTAKE)["rows"]][:2]
    data = yaml.safe_load(INTAKE.read_text())
    data["weights"] = w
    tmp = HERE / "exercise" / ".reweighted.yaml"
    tmp.write_text(yaml.safe_dump(data))
    try:
        new = [r["name"] for r in score_intake(tmp)["rows"]][:2]
    finally:
        tmp.unlink()
    assert new != base, "the new weights should change the order of the top two"
