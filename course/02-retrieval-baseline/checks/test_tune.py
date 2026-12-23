from pathlib import Path

import pytest
import yaml
from conftest import load_module, load_yaml

HERE = Path(__file__).resolve().parents[1]


@pytest.fixture
def tune():
    return load_module(HERE, "tune")


def test_grid_shape_and_scores(tune, demo_copy):
    rows = tune.grid(demo_copy, [500, 900], [2, 4])
    assert len(rows) == 4
    assert {(r["chunk_size"], r["top_k"]) for r in rows} == {(500, 2), (500, 4), (900, 2), (900, 4)}
    for r in rows:
        assert 0.0 <= r["golden"] <= 1.0 and 0.0 <= r["holdout"] <= 1.0
    best = next(r for r in rows if (r["chunk_size"], r["top_k"]) == (900, 4))
    assert best["golden"] > 0.9, "the demo's own settings should score well on golden"


def test_grid_does_not_change_the_demo_files(tune, demo_copy):
    before = (demo_copy / "pilot.yaml").read_text()
    tune.grid(demo_copy, [600], [3])
    assert (demo_copy / "pilot.yaml").read_text() == before


def test_pick_best_uses_golden_not_holdout(tune):
    rows = [
        {"chunk_size": 500, "top_k": 2, "golden": 0.80, "holdout": 0.99},
        {"chunk_size": 900, "top_k": 4, "golden": 0.95, "holdout": 0.70},
    ]
    assert tune.pick_best(rows)["chunk_size"] == 900, "never choose settings by the holdout score"


def test_pick_best_breaks_ties_with_holdout(tune):
    rows = [
        {"chunk_size": 500, "top_k": 2, "golden": 0.95, "holdout": 0.80},
        {"chunk_size": 900, "top_k": 4, "golden": 0.95, "holdout": 0.90},
    ]
    assert tune.pick_best(rows)["chunk_size"] == 900


def test_challenge_hard_questions_if_present(demo_copy):
    path = HERE / "exercise" / "hard_questions.yaml"
    if "todo: true" in path.read_text():
        pytest.skip("challenge not attempted")
    items = load_yaml(path)["items"]
    assert len(items) >= 3
    data = demo_copy / "data"
    for it in items:
        docs = [p for p in data.glob(f"{it['source']}*.md")]
        assert docs, f"{it['id']}: no document starts with {it['source']}"
        text = " ".join(p.read_text().lower().replace("’", "'") for p in docs)
        for fact in it["must_include"]:
            alts = fact if isinstance(fact, list) else [fact]
            assert any(a.lower() in text for a in alts), f"{it['id']}: {fact!r} is not in the source"
    from fdekit.config import load
    from fdekit.evals.runner import run_eval

    out = demo_copy / "hard.yaml"
    out.write_text(yaml.safe_dump({"items": items}))
    rep = run_eval(load(demo_copy), dataset=out)
    failed = sum(1 for r in rep.items if not r["grade"]["pass"])
    assert failed >= 2, "these should be questions the baseline gets wrong"
