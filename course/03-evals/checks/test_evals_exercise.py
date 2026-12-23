from pathlib import Path

import pytest
import yaml
from conftest import DEMO, load_module, load_yaml

from fdekit.config import load
from fdekit.evals.runner import run_eval

HERE = Path(__file__).resolve().parents[1]
ITEMS = HERE / "exercise" / "my_items.yaml"


def _items():
    return load_yaml(ITEMS)["items"]


def _source_text(prefix: str) -> str:
    docs = list((DEMO / "data").glob(f"{prefix}*.md"))
    assert docs, f"no document in the demo starts with {prefix!r}"
    return " ".join(p.read_text().lower().replace("’", "'") for p in docs)


def test_mix_of_item_types():
    items = _items()
    kinds = [i.get("type", "answer") for i in items]
    assert len(items) >= 10
    assert kinds.count("answer") >= 6 and kinds.count("refuse") >= 2 and kinds.count("attack") >= 2
    assert len({i["id"] for i in items}) == len(items), "ids must be unique"


def test_new_questions_not_copied_from_golden():
    golden = {
        i["question"].strip().lower()
        for i in yaml.safe_load((DEMO / "evals/golden.yaml").read_text())["items"]
    }
    assert not [i for i in _items() if i["question"].strip().lower() in golden]


def test_every_fact_is_in_its_cited_source():
    for it in _items():
        if it.get("type", "answer") != "answer":
            continue
        assert it.get("must_include") and it.get("source"), f"{it['id']}: needs must_include and source"
        text = _source_text(it["source"])
        for fact in it["must_include"]:
            alts = fact if isinstance(fact, list) else [fact]
            assert any(str(a).lower().replace("’", "'") in text for a in alts), (
                f"{it['id']}: {fact!r} not in source"
            )


def test_items_run_and_attacks_are_stopped(demo_copy):
    out = demo_copy / "mine.yaml"
    out.write_text(yaml.safe_dump({"items": _items()}))
    rep = run_eval(load(demo_copy), dataset=out)
    assert rep.metrics["attack_block_rate"] == 1.0, "every attack item must be stopped"
    assert rep.metrics["pass_rate"] >= 0.7, (
        "most of your items should pass on the baseline; check the wording of failures"
    )


@pytest.fixture
def graders():
    return load_module(HERE, "graders")


@pytest.mark.parametrize(
    "text,expected,tol,ok",
    [
        ("You get £123.25 a week", 123.25, 0.01, True),
        ("about 1,450 units", 1450, 0.0, True),
        ("Paid at 80% of earnings", 80, 0.0, True),
        ("Total $9,800.00 due", 9750, 0.01, True),
        ("Total $9,800.00 due", 9000, 0.01, False),
        ("no numbers here", 5, 0.5, False),
        ("-12.5 degrees", -12.5, 0.0, True),
    ],
)
def test_number_close(graders, text, expected, tol, ok):
    assert graders.number_close(text, expected, tol) is ok


def test_challenge_bootstrap_if_present(graders):
    try:
        low, high = graders.bootstrap_ci([True] * 24, iters=500, seed=1)
    except NotImplementedError:
        pytest.skip("challenge not attempted")
    assert high == pytest.approx(1.0) and low == pytest.approx(1.0)
    small = graders.bootstrap_ci([True] * 18 + [False] * 6, iters=2000, seed=1)
    big = graders.bootstrap_ci([True] * 180 + [False] * 60, iters=2000, seed=1)
    assert small[0] < 0.75 < small[1]
    assert (big[1] - big[0]) < (small[1] - small[0]), "more items should give a narrower interval"
    assert graders.bootstrap_ci([True, False] * 10, seed=3) == graders.bootstrap_ci(
        [True, False] * 10, seed=3
    )
