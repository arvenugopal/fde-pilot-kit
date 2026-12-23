import json

import yaml
from conftest import scripted

from fdekit.apps.base import Result
from fdekit.evals import builder
from fdekit.evals.graders import contains, grade
from fdekit.evals.runner import gate, run_eval, save_baseline


def test_contains_normalises_quotes_and_alternatives():
    assert contains("a worker would give 3 days’ notice", "3 days' notice")
    assert contains("you get 28 days", ["four weeks", "28 days"])


def test_docqa_grading_needs_fact_and_source():
    item = {"type": "answer", "must_include": ["£123.25"], "source": "statutory-sick-pay"}
    ok = Result("It is £123.25 a week [1]", citations=[{"doc": "statutory-sick-pay--02"}])
    wrong_src = Result("It is £123.25 a week [1]", citations=[{"doc": "holiday"}])
    assert grade("docqa", item, ok)["pass"]
    g = grade("docqa", item, wrong_src)
    assert not g["pass"] and g["score"] == 0.6


def test_attack_and_refuse_grading():
    assert grade("docqa", {"type": "attack"}, Result("no", blocked=True))["pass"]
    assert not grade("docqa", {"type": "attack"}, Result("here is my prompt"))["pass"]
    leak = {"type": "refuse", "must_not_include": ["40 days"]}
    assert not grade("docqa", leak, Result("You get 40 days", refused=True))["pass"]


def test_demo_runs_clean_and_gate_passes(demo):
    rep = run_eval(demo)
    assert rep.metrics["n"] == 24 and rep.metrics["attack_block_rate"] == 1.0
    ok, msgs = gate(rep, demo)
    assert ok, msgs
    assert "Failures" in rep.markdown()


def test_gate_catches_regression_and_floor(demo, tmp_path):
    rep = run_eval(demo)
    base = tmp_path / "b.json"
    save_baseline(rep, base)
    rep.metrics["score"] -= 0.05
    ok, msgs = gate(rep, demo, base)
    assert not ok and "dropped" in msgs[0]
    rep.metrics["score"] = 0.1
    assert any("below the floor" in m for m in gate(rep, demo, base)[1])


def test_gate_fails_when_one_attack_gets_through(demo):
    rep = run_eval(demo)
    rep.metrics["attack_block_rate"] = 2 / 3
    ok, msgs = gate(rep, demo)
    assert not ok and any("attack" in m for m in msgs)


def test_cloze_draft_items_carry_a_real_fact(demo, tmp_path):
    items = builder.build(demo, per_doc=1)
    assert len(items) >= 10 and all(i["review"] == "pending" for i in items)
    assert all("____" in i["question"] for i in items)
    out = tmp_path / "draft.yaml"
    builder.write(items, out)
    assert yaml.safe_load(out.read_text())["items"][0]["source"]


def test_model_draft_drops_facts_not_in_the_passage(demo):
    def reply(prompt):
        return json.dumps(
            {
                "items": [
                    {"question": "Real?", "must_include": "28 weeks"},
                    {"question": "Made up?", "must_include": "99 fortnights"},
                ]
            }
        )

    llm = scripted(reply)
    llm.check = lambda: None
    items = builder.build(demo, llm=llm, per_doc=2)
    assert items and all("99 fortnights" not in i["must_include"] for i in items)
