"""The whole way from a case folder to a page for the officer."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from council import prompts
from council.agent import investigate
from council.audit import Audit, digest
from council.checks import Booking, Checks, run_checks
from council.facts import Record, build_record, show
from council.guard import check_draft, plain_draft
from council.intake import load_case
from council.letter import build_letter, build_page
from council.model import Model, ModelError
from council.rules import RuleBook
from council.schema import DocRead, Draft
from council.tools import ToolBox


@dataclass(frozen=True)
class Package:
    case_id: str
    draft: Draft
    findings: Checks
    record: Record
    by_model: bool      # False: the draft was made by code
    page: str
    letter: str         # empty if the officer must judge first


def load_calendar(path: Path) -> list[Booking]:
    return [Booking(b["place"], date.fromisoformat(b["first_day"]),
                    date.fromisoformat(b["last_day"]), b["event"])
            for b in json.loads(path.read_text("utf-8"))]


# [region prepare]
def prepare(folder: Path, model: Model, rules: RuleBook,
            calendar: list[Booking], audit: Audit) -> Package:
    case = load_case(folder)
    case_id, alarms = case.case_id, list(case.alarms)
    audit.add(case_id, "start", model=model.name, prompts=prompts.VERSION,
              rules=rules.version,
              docs={name: digest(text) for name, text in case.docs.items()})

    reads: dict[str, DocRead] = {}              # 1. the model reads
    for name, text in case.docs.items():
        try:
            reads[name] = model.parse(prompts.READ,
                                      f"<document>\n{text}\n</document>",
                                      DocRead)
        except Exception as error:      # also a bug in a model client
            alarms.append(f"{name}: the model could not read it "
                          f"({reason_of(error)})")

    record = build_record(case.docs, reads)     # 2. code wants proof
    findings = run_checks(record, case.received, calendar, alarms)

    accepted: list[Draft] = []                  # 3. the model drafts

    def submit(draft: Draft) -> list[str]:
        problems = check_draft(draft, findings, record, rules,
                               box.free_days)
        audit.add(case_id, "draft", step=draft.step, problems=problems)
        if not problems:
            accepted.append(draft)
        return problems

    box = ToolBox(case_id, case.docs, rules, calendar, submit, audit,
                  place=record.value("place") or "")
    try:
        investigate(model, box, make_task(case.docs, record, findings,
                                          alarms), accepted)
    except Exception as error:          # the officer still gets a page
        audit.add(case_id, "model_error", reason=reason_of(error))
    draft = accepted[0] if accepted else plain_draft(findings, rules)

    audit.add(case_id, "waiting_for_officer", step=draft.step,
              by_model=bool(accepted))
    return Package(
        case_id, draft, findings, record, bool(accepted),
        build_page(case_id, record, findings, draft, bool(accepted),
                   case.mask, rules),
        build_letter(case_id, record, draft, case.mask))
# [end prepare]


def reason_of(error: Exception) -> str:
    return (str(error) if isinstance(error, ModelError)
            else type(error).__name__)


def make_task(docs: dict[str, str], record: Record, findings: Checks,
              alarms: list[str]) -> str:
    """The model learns that there is an alarm, but not its text."""
    hidden = "alarm: the officer will look at one document"
    return json.dumps({
        "documents": {name: record.doc_types.get(name, "not read")
                      for name in docs},
        "facts": {name: show(fact.value)
                  for name, fact in record.facts.items()},
        "findings": [
            {"rule_id": f.rule_id, "step": f.step,
             "text": hidden if f.text in alarms else f.text}
            for f in findings],
        "other_wishes": record.requests}, indent=1, ensure_ascii=False)


# [region decide]
def decide(package: Package, officer: str, decision: str, reason: str,
           audit: Audit) -> None:
    """Called from the officer's screen, with the name from the login."""
    proposed = package.draft.step
    if not officer.strip():
        raise PermissionError("only a named officer can decide")
    if decision not in ("approve", "ask", "refuse"):
        raise ValueError("unknown decision")
    if decision not in ("ask", proposed) and not reason.strip():
        raise ValueError("write the reason into the file")
    audit.add(package.case_id, "decision", officer=officer,
              decision=decision, proposed=proposed, reason=reason,
              changed=None if proposed == "weigh" else decision != proposed)
# [end decide]
