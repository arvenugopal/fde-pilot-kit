from datetime import date, time

import pytest

from council.facts import (CROWD, build_record, dates_in, full_line,
                           numbers_in, parse)
from council.schema import DocRead, Found


def read(*found, kind="application"):
    return DocRead(doc_type=kind, other_requests=[], found=[
        Found(field=f, value=v, quote=q) for f, v, q in found])


def record(text, *found, kind="application"):
    text = "APPLICATION\n" + text if kind == "application" else text
    return build_record({"form": text}, {"form": read(*found, kind=kind)})


def test_numbers_in_text():
    assert numbers_in("1,200 or 1.200 people") == {1200}
    assert numbers_in("3 million euros") == {3_000_000}
    assert numbers_in("fifty") == set()
    assert numbers_in("1.5 million") == {1}     # doubt, never a wrong yes


def test_dates_in_text():
    day = date(2027, 6, 1)
    for text in ("1 June 2027", "01.06.2027", "01/06/2027", "2027-06-01",
                 "1. June 2027"):
        assert dates_in(f"on {text}, rain or sun") == [day]
    assert dates_in("31 June 2027, 30 tables 2027, 99/99/2027") == []


def test_full_line_does_not_let_the_model_cut_the_line():
    text = "Hello\nExpected visitors: 150-450\nBye"
    whole = "Expected visitors: 150-450"
    assert full_line("Expected visitors: 150", text) == whole
    assert full_line("expected   VISITORS:", text) == whole
    assert full_line("visitors: 15", text) == ""        # half a number
    assert full_line("visitors: 150-450 Bye", text) == whole + "\nBye"
    assert full_line("", text) == full_line("night", text) == ""


@pytest.mark.parametrize("name, value, line", [
    ("first_day", "2027-06-18", "First day: 19 June 2027"),
    ("first_day", "2027-07-19", "First day: 19 June 2027"),
    ("first_day", "2027-06-19", "First day: 19 June 2027 or 26 June 2027"),
    ("first_day", "19 June", "First day: 19 June 2027"),
    ("visitors", "90", "about 900 visitors"),
    ("visitors", "-5", "minus -5 visitors"),
    ("visitors", "150", "visitors: a hundred and fifty"),
    ("visitors", "150", "Expected visitors: 150-450"),
    ("stewards", "900", "We expect 900 visitors"),
    ("first_aid_posts", "9", "9 stewards work"),
    ("sound", "maybe", "Sound: maybe"),
    ("sound", "no", "Amplified sound: yes, until 23:30"),
    ("fire", "no", "Open fire: yes"), ("fire", "no", "Open fire: small"),
    ("sound_end", "24:00", "Music until 24:00"),
    ("sound_end", "18:00", "Sound: yes, from 18:00 until 23:30"),
    ("sound_end", "18:00", "Music until 18:00, sound until 23:30"),
    ("sound_end", "18:00", "Doors open for friends until 18:00"),
    ("insurance_until", "2027-06-30", "The next bill comes on 30 June 2027"),
    ("insurance_until", "2027-06-01",
     "Valid from 1 June 2027 to 9 June 2027"),
    ("insurance_until", "2027-06-30", "Valid from 1 June 2027 to "
     "10 June 2027, next bill on 30 June 2027."),
    ("place", "River Park", "Place: at the park")])
def test_a_value_that_the_line_does_not_prove_is_refused(name, value, line):
    with pytest.raises(ValueError):
        parse(name, value, line)


@pytest.mark.parametrize("name, value, line, result", [
    ("sound_end", "22:30", "The music ends at 22:30.", time(22, 30)),
    ("sound_end", "06:30", "Sound: from 18:00 until 06:30", time(6, 30)),
    ("fire", "no", "Open fire: no", False),
    ("visitors", "1200", "We expect 1,200 visitors per day.", 1200),
    ("stewards", "9", "9 stewards in two shifts, always 9 of them", 9),
    ("insurance_from", "2027-06-01",
     "Valid from 1 June 2027 to 9 June 2027", date(2027, 6, 1)),
    ("insurance_until", "2027-06-09",
     "Valid from 1 June 2027 to 9 June 2027", date(2027, 6, 9))])
def test_a_value_that_the_line_proves(name, value, line, result):
    assert parse(name, value, line) == result


def test_code_does_not_understand_the_sentence():
    """A known limit. The officer sees the whole line."""
    assert parse("stewards", "9", "Last year we had 9 stewards") == 9


def test_an_invented_quote_becomes_a_doubt():
    rec = record("Expected visitors: 90",
                 ("visitors", "190", "Expected visitors: 190"))
    assert "visitors" not in rec.facts
    assert "not in the document" in rec.doubts[0].why


def test_two_documents_that_disagree_become_a_doubt():
    docs = {"form": "APPLICATION\nExpected visitors: 450",
            "plan": "SAFETY PLAN\nfor 900 visitors"}
    rec = build_record(docs, {
        "form": read(("visitors", "450", "Expected visitors: 450")),
        "plan": read(("visitors", "900", "900 visitors"),
                     kind="safety_plan")})
    assert "visitors" not in rec.facts
    assert "450" in rec.doubts[0].why and "900" in rec.doubts[0].why


def test_two_documents_that_agree_are_one_fact():
    docs = {"a": "APPLICATION\nExpected   Visitors: 450",
            "b": "SAFETY PLAN\nfor 450 visitors"}
    rec = build_record(docs, {
        "a": read(("visitors", "450", "expected visitors: 450")),
        "b": read(("visitors", "450", "450 visitors"),
                  kind="safety_plan")})
    assert rec.facts["visitors"].value == 450 and rec.doubts == []


def test_a_paper_must_say_what_it_is():
    rec = record("NOTES\nWe bring our own chairs", kind="noise_note")
    assert rec.doc_types == {"form": "other"}
    assert "its text does not" in rec.doubts[0].why


def test_only_the_insurance_paper_proves_the_insurance():
    rec = record("My cover is 3,000,000 euros",
                 ("insurance_cover", "3000000", "My cover is 3,000,000"))
    assert rec.facts == {} and "proof of insurance" in rec.doubts[0].why


def test_the_second_look_stays_on_one_line():
    """This was a real bug: 13 of 14 right steps fell to 5 of 14."""
    text = "Last day: 24 June 2027\nExpected visitors: 700"
    assert CROWD.findall(text) == ["visitors: 700"]
    assert CROWD.findall("for 900 happy guests") == ["900 happy guests"]


def test_the_second_look_wants_a_bigger_crowd():
    found = ("visitors", "300", "Expected visitors: 300")
    small = "Expected visitors: 300\nOne steward per 100 visitors"
    assert record(small, found).value("visitors") == 300
    big = "Expected visitors: 300\nToilets for 900 people"
    assert record(big, found).in_doubt("visitors")
