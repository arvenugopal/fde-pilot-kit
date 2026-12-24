"""The rules that code can check. No model is used in this file."""
from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, time, timedelta

from council.facts import Record

LEVEL = {"approve": 0, "ask": 1, "weigh": 2}

DAYS_BEFORE = 42
PLACES = {"Market Square": 1500, "River Park": 3000, "Castle Yard": 400}
SAFETY_PLAN_ABOVE = 200
FIRST_AID_ABOVE = 500
COVER, BIG_COVER, BIG_ABOVE = 1_000_000, 3_000_000, 1000


# [region finding]
@dataclass(frozen=True)
class Finding:
    rule_id: str    # "" means: no rule fits, a person must think
    step: str       # approve = fine, ask = applicant, weigh = officer
    text: str


@dataclass(frozen=True)
class Booking:
    place: str
    first_day: date
    last_day: date
    event: str
# [end finding]


Checks = list[Finding]


# [region need]
def need(record: Record, rule_id: str, *names: str) -> Checks:
    """One line for each value that this rule needs but does not have."""
    return [Finding(rule_id, "ask", f"not checked: {name} is not sure"
                    if record.in_doubt(name)
                    else f"not in the documents: {name}")
            for name in names if record.value(name) is None]
# [end need]


def check_deadline(record: Record, received: date) -> Checks:
    if gaps := need(record, "S1", "first_day"):
        return gaps
    days = (record.value("first_day") - received).days
    if days >= DAYS_BEFORE:
        return [Finding("S1", "approve", f"arrived {days} days before")]
    return [Finding("S1", "weigh", f"arrived {days} days before the event,"
                    f" the rule asks for {DAYS_BEFORE}")]


# [region documents]
def check_documents(record: Record) -> Checks:
    needed = ["application", "site_plan", "insurance"]
    if (record.value("visitors") or 0) > SAFETY_PLAN_ABOVE:
        needed.append("safety_plan")
    if record.value("sound"):
        needed.append("noise_note")
    have = set(record.doc_types.values())
    gaps = [Finding("S2", "ask", "missing document: "
                    + name.replace("_", " "))
            for name in needed if name not in have]
    gaps += [Finding("S2", "ask", f"nobody can read this paper: {doc}")
             for doc, kind in record.doc_types.items()
             if kind == "unreadable"]
    gaps += need(record, "S2", "visitors", "sound")
    return gaps or [Finding("S2", "approve", "all documents are here")]
# [end documents]


def check_place(record: Record) -> Checks:
    if gaps := need(record, "S3", "place", "visitors"):
        return gaps
    place, visitors = record.value("place"), record.value("visitors")
    line = record.facts["place"].line.casefold()
    if sum(name.casefold() in line for name in PLACES) > 1:
        return [Finding("S3", "weigh", f"more than one place: {line}")]
    limits = {name.casefold(): limit for name, limit in PLACES.items()}
    limit = limits.get(place.casefold())
    if limit is None:
        return [Finding("S3", "ask", f"{place} is not open for events")]
    if visitors > limit:
        return [Finding("S3", "ask", f"{visitors} visitors, but {place} "
                        f"allows {limit}")]
    return [Finding("S3", "approve", f"{visitors} of {limit} visitors")]


# [region sound]
def minutes(clock: time) -> int:
    """An end before noon means the next morning: 00:30 is 24:30."""
    total = clock.hour * 60 + clock.minute
    return total + 24 * 60 if clock.hour < 12 else total


def check_sound(record: Record) -> Checks:
    if gaps := need(record, "S4", "sound"):
        return gaps
    if not record.value("sound"):
        return [Finding("S4", "approve", "no amplified sound")]
    names = ("sound_end", "first_day", "last_day")
    if gaps := need(record, "S4", *names):
        return gaps
    end, first, last = (record.value(name) for name in names)
    days = [first + timedelta(n) for n in range((last - first).days + 1)]
    late = all(day.weekday() in (4, 5) for day in days)    # Fri and Sat
    limit = time(23) if late else time(22)
    text = f"sound ends at {end:%H:%M}, the limit is {limit:%H:%M}"
    fine = minutes(end) <= minutes(limit)
    return [Finding("S4", "approve" if fine else "weigh", text)]
# [end sound]


# [region people]
def check_people(record: Record) -> Checks:
    if gaps := need(record, "S5", "visitors"):
        return gaps
    visitors = record.value("visitors")
    if visitors <= SAFETY_PLAN_ABOVE:
        return [Finding("S5", "approve", "no stewards needed")]
    found = need(record, "S5", "stewards")
    stewards, needed = record.value("stewards"), math.ceil(visitors / 100)
    if stewards is not None and stewards < needed:
        found.append(Finding("S5", "ask", f"{stewards} stewards, but "
                             f"{visitors} visitors need {needed}"))
    if visitors > FIRST_AID_ABOVE:
        found += need(record, "S5", "first_aid_posts")
        if record.value("first_aid_posts") == 0:
            found.append(Finding("S5", "ask", "no first aid post"))
    return found or [Finding("S5", "approve", f"{stewards} stewards for "
                             f"{visitors} visitors")]
# [end people]


def check_insurance(record: Record) -> Checks:
    names = ("insurance_cover", "visitors", "insurance_from",
             "insurance_until", "first_day", "last_day")
    if gaps := need(record, "S6", *names):
        return gaps
    cover, visitors, start, end, first, last = (
        record.value(name) for name in names)
    found = []
    needed = BIG_COVER if visitors > BIG_ABOVE else COVER
    if cover < needed:
        found.append(Finding("S6", "ask", f"cover is {cover:,} euros, "
                             f"{needed:,} needed"))
    if start > first or end < last:
        found.append(Finding("S6", "ask", f"valid {start} to {end}, but "
                             f"the event is {first} to {last}"))
    return found or [Finding("S6", "approve", "cover and dates are fine")]


def check_fire(record: Record) -> Checks:
    if gaps := need(record, "S7", "fire"):
        return gaps
    if record.value("fire"):
        return [Finding("S7", "weigh", "open fire: the officer must ask "
                        "the fire office")]
    return [Finding("S7", "approve", "no open fire")]


def check_booking(record: Record, calendar: list[Booking]) -> Checks:
    if gaps := need(record, "S9", "place", "first_day", "last_day"):
        return gaps
    place = record.value("place")
    first, last = record.value("first_day"), record.value("last_day")
    if last < first:
        return [Finding("S9", "weigh", "the last day is before the first")]
    for booking in calendar:
        if (booking.place.casefold() == place.casefold()
                and first <= booking.last_day
                and last >= booking.first_day):
            return [Finding("S9", "ask", f"{booking.place} is booked for "
                            f"{booking.event}")]
    return [Finding("S9", "approve", "the place is free")]


# [region all]
def run_checks(record: Record, received: date, calendar: list[Booking],
               alarms: list[str]) -> Checks:
    checks: list[Callable[[Record], Checks]] = [
        lambda r: check_deadline(r, received), check_documents,
        check_place, check_sound, check_people, check_insurance,
        check_fire, lambda r: check_booking(r, calendar)]
    found = [Finding("", "weigh", text) for text in alarms]
    found += [Finding("", "weigh", f"{d.field} is not sure: {d.why}")
              for d in record.doubts]
    found += [Finding("", "weigh", f"{doc} fits no type, please read it")
              for doc, kind in record.doc_types.items() if kind == "other"]
    for check in checks:
        found += check(record)
    found += [Finding("", "weigh", f"other wish: {text}")
              for text in record.requests]
    return list(dict.fromkeys(found))       # no double lines


def needed_step(findings: Checks) -> str:
    """The most careful step wins. Nothing checked is never 'approve'."""
    return max((f.step for f in findings), key=LEVEL.__getitem__,
               default="weigh")
# [end all]
