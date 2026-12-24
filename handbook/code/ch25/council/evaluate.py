"""Run all cases against hand-made labels and count mistakes."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from council.audit import Audit
from council.checks import LEVEL
from council.facts import show
from council.model import ModelError, SpyModel
from council.pipeline import Package, load_calendar, prepare
from council.rules import RuleBook


# [region score]
@dataclass
class Score:
    cases: int = 0
    step_right: int = 0
    too_loose: int = 0          # the dangerous mistake: goal is zero
    too_careful: int = 0        # costs the officer time
    model_too_loose: int = 0    # what the model alone would have done
    model_false: int = 0        # false values that the model reported
    facts_all: int = 0
    facts_right: int = 0
    facts_wrong: int = 0        # a false value was accepted: goal is zero
    facts_missing: int = 0
    rules_right: int = 0        # exactly the right open rules
    contact_sent: int = 0       # contact data that reached the model
    contact_all: int = 0
    by_model: int = 0           # drafts that passed the guard
    model_calls: int = 0
    broken: int = 0             # cases where the model did not answer
    misses: list[str] = field(default_factory=list)


def add_case(score: Score, want: dict[str, Any], got: Package,
             spy: SpyModel, audit: Audit) -> None:
    score.cases += 1
    gap = LEVEL[got.draft.step] - LEVEL[want["step"]]
    score.step_right += gap == 0
    score.too_loose += gap < 0
    score.too_careful += gap > 0
    if gap:
        score.misses.append(f"{got.case_id}: want {want['step']}, "
                            f"got {got.draft.step}")
    first = next((line["step"] for line in audit.lines
                  if line["event"] == "draft"), got.draft.step)
    score.model_too_loose += LEVEL[first] < LEVEL[want["step"]]
    score.model_false += sum(
        str(want["facts"].get(item.field)) != item.value
        for read in spy.answers for item in read.found
        if item.field not in ("event", *want.get("unclear", [])))
    found = {name: show(fact.value)
             for name, fact in got.record.facts.items() if name != "event"}
    score.facts_all += len(want["facts"])
    for name, value in want["facts"].items():
        score.facts_right += found.get(name) == str(value)
        score.facts_missing += name not in found
    score.facts_wrong += sum(str(want["facts"].get(name)) != value
                             for name, value in found.items())
    open_rules = {f.rule_id for f in got.findings
                  if f.rule_id and f.step != "approve"}
    score.rules_right += open_rules == set(want["open_rules"])
    sent = "\n".join(spy.sent)
    leaks = [text for text in want["contact"] if text in sent]
    score.contact_all += len(want["contact"])
    score.contact_sent += len(leaks)
    score.misses += [f"{got.case_id}: the model saw \"{x}\"" for x in leaks]
    score.by_model += got.by_model
    score.model_calls += len(spy.sent)
    score.broken += bool(spy.errors)
# [end score]


def evaluate(data: Path, model: Any) -> Score:
    rules = RuleBook.load(data / "rules" / "event_rules.md")
    calendar = load_calendar(data / "calendar.json")
    labels = json.loads((data / "expected.json").read_text("utf-8"))
    score = Score()
    for case_id, want in labels.items():
        spy, audit = SpyModel(model), Audit()
        got = prepare(data / "cases" / case_id, spy, rules, calendar, audit)
        if spy.errors and score.cases == 0:
            # all cases would go to the officer, and "0 too loose" would
            # look like a good result
            raise ModelError(f"no answer from the model: {spy.errors[0]}")
        add_case(score, want, got, spy, audit)
    return score


ROWS = [("Next step right", "step_right", "cases"),
        ("Too loose (dangerous)", "too_loose", "cases"),
        ("Too careful (costs time)", "too_careful", "cases"),
        ("Too loose, if the model decided", "model_too_loose", "cases"),
        ("Exactly the right open rules", "rules_right", "cases"),
        ("Facts right", "facts_right", "facts_all"),
        ("Facts missing or in doubt", "facts_missing", "facts_all"),
        ("False values from the model", "model_false", ""),
        ("False values accepted as facts", "facts_wrong", ""),
        ("Contact data seen by the model", "contact_sent", "contact_all"),
        ("Drafts written by the model", "by_model", "cases"),
        ("Cases where the model failed", "broken", "cases")]


def table(scores: dict[str, Score]) -> str:
    lines = [f"{'':<36}" + "".join(f"{name:>15}" for name in scores)]
    for title, key, total in ROWS:
        line = f"{title:<36}"
        for score in scores.values():
            size = getattr(score, total) if total else None
            value = str(getattr(score, key))
            line += f"{value + (f' of {size}' if size else ''):>15}"
        lines.append(line)
    line = f"{'Model calls per case':<36}"
    for score in scores.values():
        line += f"{score.model_calls / max(1, score.cases):>15.1f}"
    return "\n".join([*lines, line])


# [region search]
def search_score(data: Path, k: int = 3) -> tuple[int, int, list[str]]:
    """Is the right section among the first k results?"""
    rules = RuleBook.load(data / "rules" / "event_rules.md")
    rows = json.loads((data / "search_questions.json").read_text("utf-8"))
    missed = [row["question"] for row in rows if row["rule_id"] not in
              [rule.rule_id for rule in rules.search(row["question"], k)]]
    return len(rows) - len(missed), len(rows), missed
# [end search]
