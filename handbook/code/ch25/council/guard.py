"""Check a draft from the model before an officer sees it."""
from __future__ import annotations

import re
from collections.abc import Collection
from datetime import date

from council.checks import LEVEL, Checks, needed_step
from council.facts import DATE, Record, dates_in, numbers_in, squeeze
from council.rules import RuleBook
from council.schema import Draft


# [region guard]
ODD = re.compile(
    r"https?:|www\.|@|\b[\w-]+\.[a-z]{2,}/|\b[A-Z]{2}\d{2} ?\d{4}")


def check_draft(draft: Draft, findings: Checks, record: Record,
                rules: RuleBook, free_days: Collection[date] = ()
                ) -> list[str]:
    """Return all problems. An empty list means: show it."""
    problems = []
    needed = needed_step(findings)
    if LEVEL[draft.step] < LEVEL[needed]:
        problems.append(f"step must be at least '{needed}'")
    if draft.step == "ask" and not draft.questions:
        problems.append("'ask' needs a question for the applicant")
    if not draft.reasons:
        problems.append("a draft needs at least one reason")
    for reason in draft.reasons:
        rule = rules.rules.get(reason.rule_id)
        if rule is None:
            problems.append(f"there is no rule {reason.rule_id}")
        elif (len(reason.quote.split()) < 3
              or squeeze(reason.quote) not in squeeze(rule.text)):
            problems.append(f"copy an exact quote from {reason.rule_id}")
    named = {reason.rule_id for reason in draft.reasons}
    for rule_id in dict.fromkeys(f.rule_id for f in findings
                                 if f.rule_id and f.step != "approve"):
        if rule_id not in named:
            problems.append(f"you left out {rule_id}")
    proved = [f.text for f in findings]
    proved += [fact.line for fact in record.facts.values()]
    proved += [rules.rules[r].text for r in named if r in rules.rules]
    numbers = set().union(*(plain_numbers(text) for text in proved))
    days = set(free_days).union(*(dates_in(text) for text in proved))
    for text in [r.text for r in draft.reasons] + draft.questions:
        for number in sorted(plain_numbers(text) - numbers):
            problems.append(f"number {number} has no source")
        for day in sorted(set(dates_in(text)) - days):
            problems.append(f"date {day} has no source")
        if ODD.search(text):
            problems.append("no links, mail addresses or bank numbers")
    return problems


def plain_numbers(text: str) -> set[int]:
    """Numbers without dates and without names such as S5."""
    return numbers_in(re.sub(r"\bS\d+\b", "", DATE.sub("", text)))
# [end guard]


# [region plain]
def plain_draft(findings: Checks, rules: RuleBook) -> Draft:
    """The fallback: a dry but correct draft, made by code only."""
    open_points = [f for f in findings if f.step != "approve"]
    shown = [f for f in open_points or findings if f.rule_id]
    return Draft(
        step=needed_step(findings),
        reasons=[{"rule_id": f.rule_id,
                  "quote": rules.rules[f.rule_id].text,
                  "text": f"{f.text}."} for f in shown],
        questions=[f"Please help us with section {f.rule_id}: {f.text}."
                   for f in open_points if f.step == "ask" and f.rule_id])
# [end plain]
