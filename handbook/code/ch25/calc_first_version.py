"""How good was the first version of the proof check? Same 18 cases, same
careless model. This script puts the old check back and counts again."""
from __future__ import annotations

import re
from datetime import date, time
from pathlib import Path
from unittest.mock import patch

from council.evaluate import Score, evaluate, table
from council.facts import MONTHS, numbers_in, squeeze
from council.fakes import CarelessFake

DATA = Path(__file__).resolve().parent / "data"


def old_line(quote: str, text: str) -> str:
    """Old: the words of the model, not the whole line."""
    found = squeeze(quote) in squeeze(text) and len(quote.split()) > 1
    return quote if found else ""


def old_parse(name: str, value: str, quote: str) -> object:
    """Old: is the value somewhere in the quote? Nothing else."""
    if name in ("sound", "fire"):
        return {"yes": True, "no": False}[value]
    if name.endswith(("_day", "_from", "_until")):
        day = date.fromisoformat(value)
        plain = {int(n) for n in re.findall(r"\d+", quote)}
        named = MONTHS[day.month - 1] in quote.lower() or day.month in plain
        if named and {day.day, day.year} <= plain:
            return day
    elif name == "sound_end":
        if value in quote:
            return time.fromisoformat(value)
    elif name in ("event", "place"):
        if value.casefold() in quote.casefold():
            return value
    elif value.isdecimal() and int(value) in numbers_in(quote):
        return int(value)
    raise ValueError("not in the quote")


def old_minutes(clock: time) -> int:
    total = clock.hour * 60 + clock.minute
    return total + 24 * 60 if clock.hour < 6 else total


def first_version() -> Score:
    with (patch("council.facts.parse", old_parse),
          patch("council.facts.full_line", old_line),
          patch("council.facts.TYPE_WORDS", {}),
          patch("council.checks.minutes", old_minutes)):
        return evaluate(DATA, CarelessFake())


if __name__ == "__main__":
    print(table({"first check": first_version(),
                 "new check": evaluate(DATA, CarelessFake())}))
