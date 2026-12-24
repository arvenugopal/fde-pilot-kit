import json
from pathlib import Path

import pytest

from extract_records import (Record, cents, check, choices, extract,
                             needs_person)
from fake_llm import FakeLlm, Reply
from threshold_demo import ERROR, LABELLED, REVIEW

MAIL = """Hallo Lena, anbei die Rechnung RE-2207 von uns.
Gesamt: 1.234,50 EUR, bitte bis 15.01.2027. Grüße, Jörg"""


def reply(**change):
    data = {
        "number": {"value": "RE-2207", "quote": "RE-2207", "sure": 0.99},
        "total_cents": {"value": 123450, "quote": "1.234,50 EUR",
                        "sure": 0.95},
        "due": {"value": "2027-01-15", "quote": "15.01.2027", "sure": 0.9}}
    for name, part in change.items():
        data[name] = data[name] | part
    return json.dumps(data)


@pytest.mark.parametrize("text,value", [
    ("1.234,50 EUR", 123450), ("$1,234.50", 123450), ("12,50", 1250),
    ("99", 9900), ("1'234.50 CHF", 123450), ("1 234,50", 123450),
    ("1.234.567,89", 123456789), ("0,99", 99), ("1.234.567", 123456700),
    ("1.234", None), ("1.234.56", None), ("12.5", None), ("", None),
    ("-5,00", None),
    ("50 of 60", None), ("1,23,456.00", None),
    ("- 5,00", None), ("−5,00", None),
    ("1\u00a0234,50", 123450),
    ("1’234.50", None)])
def test_cents(text, value):
    assert cents(text) == value


def test_good_record():
    record = extract(MAIL, FakeLlm(reply()))
    assert record.values["total_cents"] == 123450
    assert record.score == 0.9 and record.reasons == []
    assert not needs_person(record, 0.9) and needs_person(record, 0.91)


@pytest.mark.parametrize("change,part", [
    ({"total_cents": {"value": 12345}}, "the quote 123450"),
    ({"number": {"value": "RE-2208"}}, "not in the quote"),
    ({"number": {"value": "RE-22"}}, "not in the quote"),
    ({"number": {"value": "2207"}}, "not in the quote"),
    ({"number": {"value": 2}}, "not in the quote"),
    ({"due": {"value": "2027-05-15"}}, "the month"),
    ({"number": {"value": None, "quote": None}}, "missing"),
    ({"number": {"quote": "RE-9999", "value": "RE-9999"}},
     "not in the text"),
    ({"due": {"value": "2027-02-30"}}, "real date"),
    ({"due": {"value": "2027-01-16"}}, "day or year"),
    ({"due": {"value": 5}}, "real date")])
def test_problems_go_to_a_person_even_if_the_model_is_sure(change, part):
    record = extract(MAIL, FakeLlm(reply(**change)))
    assert part in record.reasons[0] and record.score == 0
    assert needs_person(record, 0.0)


@pytest.mark.parametrize("answer", [
    reply(due={"sure": True}),
    "sorry", "[]", "{}", '{"number": 1}', Reply("{", stop="length")])
def test_broken_answers(answer):
    record = extract(MAIL, FakeLlm(answer))
    assert record.values == {} and needs_person(record, 0.0)


def test_swapped_day_and_month():
    def due(value, quote):
        return check("due", value, quote, quote)
    assert "swapped" in due("2027-03-04", "due 03/04/2027")
    assert due("2027-03-03", "03/03/2027") is None
    assert due("2027-03-14", "03/14/2027") is None
    assert due("2027-04-03", "03.04.2027") is None
    assert "month" in due("2027-05-03", "03.04.2027")
    assert due("2027-03-03", "03.03.2027") is None
    assert due("2027-03-15", "15 March 2027") is None
    assert due("2027-05-15", "15 March 2027") is None    # known limit


def test_known_limit_a_space_can_join_two_numbers():
    assert cents("Position 2 150,00 EUR") == 215000


def test_the_threshold_and_the_printed_table():
    best = choices(LABELLED, REVIEW, ERROR)[0]
    assert (best.threshold, best.accepted, best.wrong) == (0.9, 240, 5)
    assert best.cost == 340
    import subprocess, sys
    here = Path(__file__).parent
    out = subprocess.run([sys.executable, "threshold_demo.py"], cwd=here,
                         capture_output=True, text=True).stdout
    assert out == (here / "out_threshold.txt").read_text()


def test_choices_with_no_data():
    assert choices([], 1, 1)[0].accepted == 0
    assert Record().score == 0


def test_known_limit_the_right_quote_of_the_wrong_field():
    text = "Rechnung vom 01.12.2026, " + MAIL
    record = extract(text, FakeLlm(reply(due={
        "value": "2026-12-01", "quote": "01.12.2026"})))
    assert not needs_person(record, 0.9)
