"""Build the page for the officer. Code writes it, not the model."""
from __future__ import annotations

from textwrap import fill

from council.checks import LEVEL, Checks
from council.facts import Record, show
from council.intake import Mask
from council.rules import RuleBook
from council.schema import Draft

HEAD = "DRAFT. Not sent. No decision was made."
MEANING = {"approve": "All checks are fine. You can approve.",
           "ask": "Ask the applicant first.",
           "weigh": "You must judge this case yourself."}


def wrap(text: str, first: str = "") -> str:
    return fill(text, 76, initial_indent=first,
                subsequent_indent=" " * len(first))


# [region letter]
def build_letter(case_id: str, record: Record, draft: Draft,
                 mask: Mask) -> str:
    """'weigh' gets no letter: the officer must think first."""
    if draft.step == "weigh":
        return ""
    name = next((label for label in mask.table
                 if label.startswith("[APPLICANT_")), "applicant")
    event = record.value("event") or "your event"
    lines = [HEAD, "", f"Case {case_id}: {event}", f"Dear {name},", ""]
    if draft.step == "approve":
        first, last = record.value("first_day"), record.value("last_day")
        when = f"on {first}" if first == last else f"{first} to {last}"
        lines += [wrap(f"we approve your event at {record.value('place')} "
                       f"{when} with up to {record.value('visitors')} "
                       "visitors."), "",
                  wrap("Please clean the place by 12:00 on the day after "
                       "the event (section S11)."), "",
                  wrap("You can object in writing within one month "
                       "(section S10).")]
    else:
        lines += ["we cannot decide yet. We need this from you:", ""]
        lines += [wrap(question, "- ") for question in draft.questions]
    lines += ["", "City of Auenbruck, Events Office",
              "Officer: ______________________"]
    return mask.show("\n".join(lines))
# [end letter]


# [region page]
def build_page(case_id: str, record: Record, findings: Checks,
               draft: Draft, by_model: bool, mask: Mask,
               rules: RuleBook) -> str:
    mark = {"approve": "ok   ", "ask": "ASK  ", "weigh": "JUDGE"}
    open_first = sorted(findings, key=lambda f: -LEVEL[f.step])
    checked = {f.rule_id for f in findings}
    unchecked = [f"{r.rule_id} {r.title}" for r in rules.rules.values()
                 if r.rule_id not in checked]
    lines = [f"CASE {case_id}", HEAD, "",
             f"Proposed next step: {draft.step.upper()}. "
             f"{MEANING[draft.step]}", "", "CHECKS"]
    lines += [wrap(f.text, f"  {mark[f.step]} {f.rule_id or '-':<3} ")
              for f in open_first]
    lines += [wrap("; ".join(unchecked), "  NOT CHECKED BY CODE: "), "",
              wrap("; ".join(f"{name} = {kind.replace('_', ' ')}" for
                             name, kind in record.doc_types.items()),
                   "DOCUMENTS: ")]
    lines += ["", "REASONS (written by the model, quotes checked)"
              if by_model else "REASONS (written by code, no model text)"]
    for reason in draft.reasons:
        lines += [wrap(reason.text, f"  {reason.rule_id}: "),
                  wrap(f"\"{reason.quote}\"", "      ")]
    if draft.step == "weigh" and draft.questions:
        lines += ["", "POSSIBLE QUESTIONS TO THE APPLICANT"]
        lines += [wrap(question, "  - ") for question in draft.questions]
    lines += ["", "FACTS AND WHERE THEY COME FROM"]
    lines += [wrap(f"{name} = {show(fact.value)} <- {fact.doc}: "
                   f"\"{fact.line}\"", "  ")
              for name, fact in record.facts.items()]
    return mask.show("\n".join(lines))
# [end page]
