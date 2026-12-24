"""Lab 2 and Lab 4: strict parsing, metrics and the gate."""

import json

import pytest
from track31c_pipeline import evaluate, models
from track31c_pipeline.schema import make_ticket, parse_ticket

GOOD = make_ticket("fraud", "high", "credit_card")


def test_parse_accepts_a_valid_ticket():
    assert parse_ticket(json.dumps(GOOD)) == GOOD


@pytest.mark.parametrize("text", [
    "Sure! " + json.dumps(GOOD),
    "```json\n" + json.dumps(GOOD) + "\n```",
    json.dumps({**GOOD, "category": "card_issue"}),
    json.dumps({**GOOD, "extra": 1}),
    json.dumps({**GOOD, "summary": ""}),
    "[]", "", None,
])
def test_parse_rejects_bad_answers(text):
    assert parse_ticket(text) is None


def test_macro_f1_known_values():
    gold = ["a", "a", "b", "c"]
    assert evaluate.macro_f1(gold, gold, ["a", "b", "c"]) == 1.0
    pred = ["a", "b", "b", "c"]        # a: 2/3, b: 2/3, c: 1
    score = evaluate.macro_f1(gold, pred, ["a", "b", "c"])
    assert score == pytest.approx((2 / 3 + 2 / 3 + 1) / 3)


def test_macro_f1_skips_labels_not_present():
    assert evaluate.macro_f1(["a"], ["a"], ["a", "b"]) == 1.0


def test_rules_baseline_fails_the_gate(built):
    m = evaluate.evaluate(models.RulesModel(), built["test"])
    ok, why = evaluate.gate(m)
    assert not ok and any("priority" in w for w in why)


def test_prompt_only_breaks_the_format_sometimes(built):
    m = evaluate.evaluate(models.FakePromptModel(), built["test"])
    assert 0.8 < m["json_valid"] < 1.0


def test_gate_blocks_a_regression():
    floor = {"category_macro_f1": 0.90, "priority_exact": 0.85}
    current = {k: 0.99 for k in floor}
    new = {k: 0.95 for k in floor}       # above the floor, but fell
    ok, why = evaluate.gate(new, floor, current)
    assert not ok and all("fell" in w for w in why)


def test_compare_lists_rows():
    rows = [{"id": "r1", "ticket": GOOD}, {"id": "r2", "ticket": GOOD}]
    a = {"_preds": [GOOD, {}], **{k: 0 for k in [
        "json_valid", "category_macro_f1", "category_exact",
        "priority_exact", "product_exact", "all_fields_exact"]}}
    b = {**a, "_preds": [{}, GOOD]}
    rep = evaluate.compare(a, b, rows)
    assert rep["worse"] == ["r1"] and rep["better"] == ["r2"]


def test_psi_is_zero_for_the_same_mix_and_grows_with_change():
    same = evaluate.psi({"a": 10, "b": 10}, {"a": 5, "b": 5})
    moved = evaluate.psi({"a": 10, "b": 10}, {"a": 19, "b": 1})
    assert same == pytest.approx(0.0)
    assert moved > 0.25
