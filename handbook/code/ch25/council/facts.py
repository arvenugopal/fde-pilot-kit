"""Turn what the model says into facts. A fact needs proof."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, time
from typing import Any

from council.schema import DocRead

MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep",
          "oct", "nov", "dec")
DATE = re.compile(r"\b(\d{1,2})\.? ([A-Za-z]{3,9}) (\d{4})\b"
                  r"|\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b"
                  r"|\b(\d{4})-(\d{2})-(\d{2})\b")
UNTIL = re.compile(r"\b(?:until|till|ends? at) (\d{1,2}:\d{2})\b", re.I)

# [region words]
KEY_WORDS = {       # the line must talk about this field
    "event": ("event",), "place": ("place",),
    "first_day": ("first day", "start"), "last_day": ("last day", "end"),
    "visitors": ("visitor", "guest", "people", "person"),
    "sound": ("sound",), "sound_end": ("sound", "music"),
    "fire": ("fire",), "stewards": ("steward",),
    "first_aid_posts": ("first aid",), "insurance_cover": ("cover",),
    "insurance_from": ("valid",), "insurance_until": ("valid",)}
TYPE_WORDS = {      # the first words of the paper must fit its type
    "application": "application", "site_plan": "site plan",
    "safety_plan": "safety", "insurance": "insur", "noise_note": "nois"}
# [end words]


@dataclass(frozen=True)
class Fact:
    value: Any
    doc: str
    line: str       # the whole line in the document


@dataclass(frozen=True)
class Doubt:
    field: str
    why: str


@dataclass
class Record:
    facts: dict[str, Fact] = field(default_factory=dict)
    doubts: list[Doubt] = field(default_factory=list)
    doc_types: dict[str, str] = field(default_factory=dict)
    requests: list[str] = field(default_factory=list)

    def value(self, name: str) -> Any:
        return self.facts[name].value if name in self.facts else None

    def in_doubt(self, name: str) -> bool:
        return any(doubt.field == name for doubt in self.doubts)


def show(value: Any) -> str:
    """The same plain form that the model uses."""
    if isinstance(value, bool):
        return "yes" if value else "no"
    return f"{value:%H:%M}" if isinstance(value, time) else str(value)


# [region numbers]
def numbers_in(text: str) -> set[int]:
    """1,200 and 1.200 and '3 million' are numbers. 'fifty' is not."""
    found = set()
    for digits, word in re.findall(
            r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+|\d+)(\s+million)?",
            text, re.I):
        number = int(re.sub(r"[.,]", "", digits))
        found.add(number * 1_000_000 if word else number)
    return found
# [end numbers]


def dates_in(text: str) -> list[date]:
    """8 May 2027, 08.05.2027, 08/05/2027 (day first), 2027-05-08."""
    found = []
    for d1, name, y1, d2, m2, y2, y3, m3, d3 in DATE.findall(text):
        short = name[:3].lower()
        month = (MONTHS.index(short) + 1 if short in MONTHS
                 else int(m2 or m3 or 0))
        try:
            found.append(date(int(y1 or y2 or y3), month,
                              int(d1 or d2 or d3)))
        except ValueError:          # 31 June, or "30 tables 2027"
            continue
    return found


# [region proof]
def full_line(quote: str, text: str) -> str:
    """The whole line around the quote. "" if the quote is not there.
    The model picks the words. It cannot hide the rest of the line."""
    words = r"\s+".join(re.escape(word) for word in quote.split())
    hit = re.search(rf"(?<!\w){words}(?!\w)", text, re.I)
    if not words or not hit:
        return ""
    end = text.find("\n", hit.end())
    return text[text.rfind("\n", 0, hit.start()) + 1:
                len(text) if end < 0 else end].strip()


def parse(name: str, value: str, line: str) -> Any:
    """Return a typed value that this line proves, or raise."""
    low = line.casefold()
    if not any(re.search(rf"\b{word}", low) for word in KEY_WORDS[name]):
        raise ValueError("the line is about something else")
    if name in ("sound", "fire"):
        if set(re.findall(r"\b(yes|no)\b", low)) != {value}:
            raise ValueError("the line does not say so")
        return value == "yes"
    if name in ("event", "place"):
        if not value.strip() or value.casefold() not in low:
            raise ValueError("the line does not say so")
        return value.strip()
    if name == "sound_end":
        if set(UNTIL.findall(line)) != {value}:
            raise ValueError("the line does not hold this one end time")
        return time.fromisoformat(value)
    if name in ("visitors", "stewards", "first_aid_posts",
                "insurance_cover"):
        if not value.isdecimal() or numbers_in(line) != {int(value)}:
            raise ValueError("the line does not hold this one number")
        return int(value)
    dates = dates_in(line)          # "valid from A to B" holds two
    if len(dates) > (2 if name.startswith("insurance") else 1):
        raise ValueError("the line holds too many dates")
    if name == "insurance_from":
        dates = dates[:1]
    if name == "insurance_until":
        dates = dates[-1:]
    if dates != [date.fromisoformat(value)]:
        raise ValueError("the line does not hold this one date")
    return dates[0]
# [end proof]


def squeeze(text: str) -> str:
    return " ".join(text.casefold().split())


# [region merge]
def build_record(docs: dict[str, str], reads: dict[str, DocRead]) -> Record:
    record = Record()
    seen: dict[str, list[Fact]] = {}
    for doc, read in reads.items():
        kind, text = read.doc_type, docs[doc]
        if TYPE_WORDS.get(kind, "") not in text[:200].casefold():
            record.doubts.append(Doubt("document", f"the model calls {doc} "
                                       f"a {kind}, its text does not"))
            kind = "other"
        record.doc_types[doc] = kind
        record.requests += read.other_requests
        for item in read.found:
            line = full_line(item.quote, text)
            try:
                if not line:
                    raise ValueError("these words are not in the document")
                if item.field.startswith("insurance") and (
                        kind != "insurance"):
                    raise ValueError("this is not the proof of insurance")
                seen.setdefault(item.field, []).append(
                    Fact(parse(item.field, item.value, line), doc, line))
            except ValueError as error:
                record.doubts.append(Doubt(
                    item.field, f"the model reads \"{item.value}\" in "
                    f"{doc}, but {error}: \"{line or item.quote}\""))
    for name, facts in seen.items():
        different = {str(fact.value).casefold() for fact in facts}
        if len(different) > 1 and name != "event":
            both = " and ".join(f"\"{f.line}\" ({f.doc})" for f in facts)
            record.doubts.append(Doubt(name, f"two answers: {both}"))
        elif not record.in_doubt(name):
            record.facts[name] = facts[0]
    second_look(docs, record)
    return record
# [end merge]


# [region second]
WHO = r"(?:visitors|guests|people|persons)"
CROWD = re.compile(rf"\d[\d.,]* +(?:\w+ +)?{WHO}\b|\b{WHO}:? +\d[\d.,]*",
                   re.I)


def second_look(docs: dict[str, str], record: Record) -> None:
    """Plain code looks for a bigger crowd. A model can leave out a line,
    and then there is no wrong quote that we could find."""
    visitors = record.value("visitors")
    for doc, text in docs.items():
        for words in CROWD.findall(text):
            if visitors and max(numbers_in(words), default=0) > visitors:
                record.facts.pop("visitors", None)
                record.doubts.append(Doubt(
                    "visitors", f"the model reads {visitors}, but {doc} "
                    f"says \"{words}\""))
                return
# [end second]
