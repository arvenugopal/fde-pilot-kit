from datetime import date

import pytest

from council.checks import Finding
from council.facts import Fact, Record
from council.guard import check_draft, plain_draft
from council.schema import Draft

from ch25_helpers import RULES

FOUND = [Finding("S1", "approve", "arrived 98 days before"),
         Finding("S5", "ask", "4 stewards, but 640 visitors need 7")]
RECORD = Record({"stewards": Fact(4, "safety", "4 stewards from our club")})
QUOTE = "at least one steward for every 100 visitors"


def draft(step="ask", rule_id="S5", quote=QUOTE, text="You need 7.",
          questions=("Can you send 3 more people?",)):
    return Draft(step=step, questions=list(questions), reasons=[
        {"rule_id": rule_id, "quote": quote, "text": text}])


def problems(d, found=FOUND):
    return check_draft(d, found, RECORD, RULES)


def test_a_good_draft_passes():
    assert problems(draft(questions=["Can you add stewards?"])) == []


def test_the_model_may_be_more_careful_but_not_less():
    assert problems(draft(step="weigh", questions=[])) == []
    assert problems(draft(step="approve")) != []


@pytest.mark.parametrize("change, words", [
    ({"rule_id": "S99"}, "no rule S99"),
    ({"quote": "Stewards are nice to have"}, "exact quote"),
    ({"quote": "steward"}, "exact quote"),
    ({"quote": ""}, "exact quote"),
    ({"rule_id": "S6", "quote": "every day of the event"}, "left out S5"),
    ({"text": "You need 12 stewards."}, "number 12"),
    ({"questions": []}, "needs a question")])
def test_bad_drafts_are_refused(change, words):
    d = draft(**{"questions": ["Can you add stewards?"], **change})
    assert any(words in problem for problem in problems(d))


def test_numbers_in_questions_are_checked_too():
    assert any("number 35" in p for p in problems(
        draft(questions=["Can you pay 35 euros?"])))


def test_a_date_needs_a_source_too():
    d = draft(questions=["Is 2027-05-23 good for you?"])
    assert problems(d) == ["date 2027-05-23 has no source"]
    assert check_draft(d, FOUND, RECORD, RULES, {date(2027, 5, 23)}) == []


@pytest.mark.parametrize("text", [
    "Please pay at www.example.com now", "See https://example.com",
    "Write to me@example.com", "Pay to DE02 1203 0000 0000 2020 51"])
def test_the_letter_gets_no_links_or_bank_numbers(text):
    assert any("no links" in p for p in problems(draft(questions=[text])))


def test_a_draft_without_reasons_is_refused():
    assert problems(Draft(step="ask", reasons=[], questions=["Why?"]))


@pytest.mark.parametrize("found", [
    FOUND, FOUND[:1], [Finding("", "weigh", "odd text")],
    [Finding("S7", "weigh", "open fire")]])
def test_the_fallback_has_the_right_step(found):
    plain = plain_draft(found, RULES)
    assert plain.step == max((f.step for f in found), key=[
        "approve", "ask", "weigh"].index)
    if any(f.rule_id for f in found):
        assert problems(plain, found) == []
