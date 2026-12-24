from datetime import date, time

import pytest

from council import checks as c
from council.facts import Doubt, Fact, Record

from ch25_helpers import CALENDAR, RULES

GOOD = {
    "place": "River Park", "first_day": date(2027, 6, 19),
    "last_day": date(2027, 6, 19), "visitors": 900, "sound": True,
    "sound_end": time(22, 30), "fire": False, "stewards": 9,
    "first_aid_posts": 1, "insurance_cover": 1_000_000,
    "insurance_from": date(2027, 6, 1),
    "insurance_until": date(2027, 6, 30)}
DOCS = {name: name for name in (
    "application", "site_plan", "insurance", "safety_plan", "noise_note")}


def record(docs=DOCS, **change):
    values = {**GOOD, **change}
    return Record({k: Fact(v, "form", f"line about {k}")
                   for k, v in values.items() if v is not None},
                  doc_types=dict(docs))


def run(rec, received=date(2027, 3, 1), alarms=()):
    return c.run_checks(rec, received, CALENDAR, list(alarms))


def open_rules(rec, **more):
    return {f.rule_id for f in run(rec, **more) if f.step != "approve"}


def test_a_good_case_is_fine():
    found = run(record())
    assert c.needed_step(found) == "approve"
    assert [f.rule_id for f in found] == [
        "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S9"]


@pytest.mark.parametrize("change, rule_id, step", [
    ({"visitors": 3001, "stewards": 31, "insurance_cover": 3_000_000},
     "S3", "ask"),
    ({"place": "Mill Pond"}, "S3", "ask"),
    ({"sound_end": time(23, 1)}, "S4", "weigh"),
    ({"sound_end": time(0, 30)}, "S4", "weigh"),    # after midnight
    ({"sound_end": time(6, 30)}, "S4", "weigh"),    # the whole night
    ({"stewards": 8}, "S5", "ask"),
    ({"stewards": 0}, "S5", "ask"),
    ({"first_aid_posts": 0}, "S5", "ask"),
    ({"first_aid_posts": None}, "S5", "ask"),
    ({"insurance_cover": 999_999}, "S6", "ask"),
    ({"insurance_from": date(2027, 6, 20)}, "S6", "ask"),
    ({"insurance_until": date(2027, 6, 18)}, "S6", "ask"),
    ({"fire": True}, "S7", "weigh"),
    ({"fire": None}, "S7", "ask")])
def test_each_rule_finds_its_problem(change, rule_id, step):
    rec = record(**change)
    assert open_rules(rec) == {rule_id}
    assert c.needed_step(run(rec)) == step


def test_limits_themselves_are_allowed():
    assert open_rules(record(sound_end=time(23))) == set()
    assert open_rules(record(visitors=200, stewards=None,
                             first_aid_posts=None)) == set()
    assert open_rules(record(visitors=201, stewards=2)) == {"S5"}
    assert open_rules(record(visitors=500, stewards=5,
                             first_aid_posts=None)) == set()
    assert open_rules(record(visitors=1000, stewards=10)) == set()
    assert open_rules(record(visitors=1001, stewards=11)) == {"S6"}


def test_deadline_is_42_days():
    assert open_rules(record(), received=date(2027, 5, 8)) == set()
    assert open_rules(record(), received=date(2027, 5, 9)) == {"S1"}


def test_the_strictest_day_counts_for_sound():
    """Saturday to Sunday: Sunday ends at 22:00."""
    assert open_rules(record(last_day=date(2027, 6, 20))) == {"S4"}


def test_booking_overlap_on_the_last_day():
    rec = record(first_day=date(2027, 7, 9), last_day=date(2027, 7, 10),
                 insurance_until=date(2027, 7, 31))
    assert open_rules(rec) == {"S9"}


def test_days_in_the_wrong_order_go_to_the_officer():
    rec = record(last_day=date(2027, 6, 18))
    assert c.needed_step(run(rec)) == "weigh"


def test_missing_documents():
    rec = record(docs={"form": "application"})
    texts = [f.text for f in run(rec) if f.rule_id == "S2"]
    assert texts == [f"missing document: {name}" for name in (
        "site plan", "insurance", "safety plan", "noise note")]


def test_unreadable_and_unknown_papers_stop_an_approval():
    unreadable = record(docs=DOCS | {"scan": "unreadable"})
    assert c.needed_step(run(unreadable)) == "ask"
    unknown = record(docs=DOCS | {"letter": "other"})
    assert c.needed_step(run(unknown)) == "weigh"


def test_two_places_in_one_line_go_to_the_officer():
    rec = record()
    rec.facts["place"] = Fact("River Park", "form",
                              "Place: River Park or Castle Yard")
    assert c.needed_step(run(rec)) == "weigh"


def test_a_doubt_makes_every_rule_that_needs_it_visible():
    rec = record(visitors=None)
    rec.doubts.append(Doubt("visitors", "two answers"))
    found = run(rec)
    assert c.needed_step(found) == "weigh"
    assert {f.rule_id for f in found if "not checked" in f.text} == {
        "S2", "S3", "S5", "S6"}


def test_nothing_known_is_never_approve():
    assert c.needed_step([]) == "weigh"
    assert c.needed_step(run(Record())) == "ask"
    assert c.needed_step(run(record(), alarms=["odd text"])) == "weigh"


def test_the_numbers_in_code_are_the_numbers_in_the_rule_text():
    """If somebody changes the rule book, this test must fail."""
    for rule_id, number in [
            ("S1", c.DAYS_BEFORE), ("S2", c.SAFETY_PLAN_ABOVE),
            ("S5", c.SAFETY_PLAN_ABOVE), ("S5", c.FIRST_AID_ABOVE),
            ("S6", c.COVER), ("S6", c.BIG_COVER), ("S6", c.BIG_ABOVE)]:
        assert f"{number:,}" in RULES.rules[rule_id].text
    for place, limit in c.PLACES.items():
        assert f"{limit:,} for {place}" in RULES.rules["S3"].text
