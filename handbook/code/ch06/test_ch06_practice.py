"""The prompts themselves need a live model. Here we test the parts
that can be wrong without one: slots, labels, examples, checkers."""
import json
import re

import pytest

import ch06_checkers as c

STRONG = [f"task{i}_strong.txt" for i in range(1, 5)]
WEAK = [f"task{i}_weak.txt" for i in range(1, 5)]


@pytest.mark.parametrize("name", STRONG + WEAK)
def test_every_prompt_has_one_input_slot(name):
    assert c.load(name).count("{{input}}") == 1


def test_task1_labels_and_examples_agree_with_checker():
    prompt = c.load("task1_strong.txt")
    listed = set(re.findall(r"^- (\w+):", prompt, re.M))
    assert listed == c.LABELS
    examples = re.findall(r"<mail>(.*?)</mail>\s*<label>(\w+)<",
                          prompt, re.S)
    assert len(examples) == 3
    assert {label for _, label in examples} <= c.LABELS
    inputs = {mail for mail, _ in c.task1_cases()}
    assert not inputs & {" ".join(m.split()) for m, _ in examples}


def test_task1_cases_cover_every_label():
    cases = c.task1_cases()
    assert len(cases) == 10
    assert {label for _, label in cases} == c.LABELS
    assert ("", "unsure") in cases


def test_label_checker_is_strict():
    assert c.check_label("billing", "billing")
    assert not c.check_label("Billing.", "billing")


def test_task2_example_is_valid_json_and_does_not_calculate():
    prompt = c.load("task2_strong.txt")
    shown = json.loads(re.search(r"<json>(.*?)</json>", prompt,
                                 re.S).group(1))
    keys = set(json.loads(c.load("task2_expected1.txt")))
    assert set(shown) == keys
    assert shown["gross"] is None


@pytest.mark.parametrize("i", [1, 2, 3])
def test_task2_expected_answers(i):
    want = c.load(f"task2_expected{i}.txt")
    data = json.loads(want)
    assert c.check_invoice(want, want)
    assert not c.check_invoice("```json\n" + want + "```", want)
    if data["is_invoice"]:
        total = round(data["net"] + data["vat"], 2)
        assert total == data["gross"]
    else:
        assert all(v is None for k, v in data.items()
                   if k != "is_invoice")


def test_task3_good_answer_passes_and_source_text_fails():
    assert c.rewrite_problems(c.load("task3_good.txt")) == []
    problems = c.rewrite_problems(c.load("task3_input.txt"))
    assert "not allowed: cluster" in problems
    assert "not allowed: never" in problems


def test_task3_checker_ignores_capital_letters():
    text = c.load("task3_good.txt").replace(
        "No payment data was lost.", "Payment data was not affected.")
    assert c.rewrite_problems(text) == []


def test_task3_checker_finds_long_text():
    text = c.load("task3_good.txt") + " really" * 40
    assert any("limit is 60" in p for p in c.rewrite_problems(text))


GOOD_JUDGE = [
    (1, "You can return a bicycle within 30 days of delivery.",
     "SUPPORTED"),
    (2, "Return shipping for a bicycle costs 29 euros.", "WRONG"),
    (3, None, "NOT_IN_POLICY"),
    (4, "We pay the money back within 14 days after the parcel "
        "reaches us.", "WRONG"),
    (5, "Helmets cannot be returned once the seal is broken.",
     "WRONG"),
    (6, "Return shipping for a bicycle costs 29 euros.", "SUPPORTED"),
]


def as_json(rows):
    return json.dumps([{"claim": n, "quote": q, "label": lab}
                       for n, q, lab in rows])


def test_task4_checker():
    given = c.load("task4_input.txt")
    assert c.judge_problems(as_json(GOOD_JUDGE), given) == []
    invented = [(1, "Bicycles are great.", "SUPPORTED")]
    problems = c.judge_problems(
        as_json(invented + GOOD_JUDGE[1:]), given)
    assert problems == ["claim 1: quote not found"]


def test_task4_prompt_names_the_labels_of_the_checker():
    prompt = c.load("task4_strong.txt")
    assert set(re.findall(r"^- ([A-Z_]+):", prompt, re.M)) == c.JUDGE
    shown = json.loads(re.search(r"<json>(.*?)</json>", prompt,
                                 re.S).group(1))
    assert [i["label"] for i in shown] == ["WRONG", "NOT_IN_POLICY"]
