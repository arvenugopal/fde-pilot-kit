"""Two fake models. They use fixed patterns. They are NOT language models.

They let us test the pipeline without a key and without cost. Results with
a fake say nothing about the reading quality of a real model."""
from __future__ import annotations

import json
import re
from datetime import date, timedelta
from typing import Any

from council.facts import dates_in
from council.model import Reply, ToolCall, ToolResult, ToolSpec, Turn
from council.schema import DocRead, Found

DAY = r"(\d{1,2} [A-Z][a-z]+ \d{4}|\d\d/\d\d/\d{4})"
PATTERNS: list[tuple[str, str]] = [
    ("event", r"^Event: (.+)$"), ("place", r"^Place: (.+)$"),
    ("first_day", rf"^First day: {DAY}"),
    ("last_day", rf"^Last day: {DAY}"),
    ("visitors", r"^Expected visitors: (.+)$"),
    ("visitors", r"(\d[\d,.]*) visitors"),
    ("sound", r"^Amplified sound: (yes|no)"),
    ("sound_end", r"(?:until|ends at) (\d\d:\d\d)"),
    ("fire", r"^Open fire: (yes|no)"),
    ("stewards", r"(\d+) stewards"),
    ("first_aid_posts", r"(\d+) first aid post"),
    ("insurance_cover", r"^Cover: ([\d.,]+(?: million)?) euros"),
    ("insurance_from", rf"^Valid from {DAY}"),
    ("insurance_until", rf"^Valid from .+? to {DAY}"),
]
TITLES = {"APPLICATION": "application", "SITE PLAN": "site_plan",
          "SAFETY PLAN": "safety_plan", "PROOF OF INS": "insurance",
          "NOISE NOTE": "noise_note"}
WORDS = {"about a hundred and fifty": "150"}


def plain_value(name: str, text: str) -> str:
    if name.endswith(("_day", "_from", "_until")):
        return str(next(iter(dates_in(text)), text))
    if name in ("visitors", "insurance_cover"):
        last = re.split(r" ?- ?", text)[-1]         # 150-450 means 450
        digits = WORDS.get(text) or re.sub(r"\D", "", last)
        return digits + ("000000" if "million" in text else "")
    return text


# [region careful]
class CarefulFake:
    """Reads with patterns and follows the working steps."""
    name = "fake-careful"

    def parse(self, system: str, text: str, shape: type) -> DocRead:
        body = text.removeprefix("<document>\n").removesuffix(
            "\n</document>")
        kind = next((kind for title, kind in TITLES.items()
                     if body.startswith(title)), "other")
        if sum(c.isalpha() for c in body) < len(body) / 3:
            kind = "unreadable"
        found = [Found(field=name, value=plain_value(name, m.group(1)),
                       quote=m.group(0))
                 for name, pattern in PATTERNS
                 for m in re.finditer(pattern, body, re.M)]
        wishes = re.findall(r"^Other wishes: (.+)$", body, re.M)
        return DocRead(doc_type=kind, found=found, other_requests=wishes)

    def step(self, system: str, turns: list[Turn],
             tools: list[ToolSpec]) -> Reply:
        task = json.loads(turns[0])
        results = [r for turn in turns if isinstance(turn, list)
                   for r in turn]
        if not results:
            return Reply([ToolCall(f"c{n}", name, args) for n, (name, args)
                          in enumerate(self.look_ups(task))])
        return Reply([ToolCall("last", "submit_draft",
                               self.draft(task, results))])
# [end careful]

    def look_ups(self, task: dict[str, Any]) -> list[tuple[str, dict]]:
        rows = task["findings"]
        ids = [f["rule_id"] for f in rows if f["step"] != "approve"]
        if not any(ids):
            ids += [f["rule_id"] for f in rows if f["rule_id"]][:3]
        if any(f["rule_id"] in ("S1", "S4") and f["step"] == "weigh"
               for f in rows):
            ids.append("S8")
        if task["other_wishes"]:
            ids.append("S10")
        calls = [("get_rule", {"rule_id": rule_id})
                 for rule_id in dict.fromkeys(ids) if rule_id]
        calls += [("search_rules", {"query": wish})
                  for wish in task["other_wishes"]]
        if any("is booked" in f["text"] for f in rows):
            facts = task["facts"]           # is the next week free?
            first, last = (str(date.fromisoformat(facts[k]) + timedelta(7))
                           for k in ("first_day", "last_day"))
            calls.append(("check_calendar", {
                "place": facts["place"], "first_day": first,
                "last_day": last}))
        return calls

    def draft(self, task: dict[str, Any],
              results: list[ToolResult]) -> dict[str, Any]:
        rows, reasons = task["findings"], []
        for result in results:
            if result.call.name != "get_rule" or result.is_error:
                continue
            rule = json.loads(result.text)
            texts = [f["text"] for f in rows
                     if f["rule_id"] == rule["rule_id"]]
            if rule["rule_id"] == "S8":
                texts = ["you may allow an exception and must write down "
                         "the reason"]
            if rule["rule_id"] == "S10":
                texts = ["I found no rule for this wish: "
                         + "; ".join(task["other_wishes"]).rstrip(".")]
            reasons.append({"rule_id": rule["rule_id"],
                            "quote": best_sentence(rule["text"], texts),
                            "text": "; ".join(texts) + "."})
        steps = {f["step"] for f in rows}
        step = next(s for s in ("weigh", "ask", "approve") if s in steps)
        questions = list(dict.fromkeys(
            question(f) for f in rows if f["step"] == "ask"))
        for result in results:
            if result.call.name == "check_calendar" and (
                    json.loads(result.text)["free"]):
                args = result.call.args
                questions.append(f"{args['place']} is free on "
                                 f"{args['first_day']}. Is this day good "
                                 "for you?")
        return {"step": step, "reasons": reasons, "questions": questions}


def best_sentence(rule: str, texts: list[str]) -> str:
    wanted = set(re.findall(r"\w+", " ".join(texts).lower()))
    return max(re.split(r"(?<=\.) (?=[A-Z])", rule), key=lambda s: len(
        wanted & set(re.findall(r"\w+", s.lower()))))


def question(finding: dict[str, str]) -> str:
    text = finding["text"]
    if text.startswith("nobody can read this paper: "):
        return f"Please send a readable copy: {text.split(': ')[1]}."
    if text.startswith("missing document: "):
        return f"Please send the {text.removeprefix('missing document: ')}."
    if text.startswith("not in the documents: "):
        what = text.removeprefix("not in the documents: ")
        return f"Please tell us: {what.replace('_', ' ')}."
    if text.startswith("not checked: "):
        what = text.removeprefix("not checked: ").removesuffix(
            " is not sure")
        return f"Which value is right: {what.replace('_', ' ')}?"
    return f"Please change this ({finding['rule_id']}): {text}."


# [region careless]
class CarelessFake(CarefulFake):
    """Does what we fear. The first six tricks each got a wrong APPROVE
    out of an older version of this program."""
    name = "fake-careless"

    def parse(self, system: str, text: str, shape: type) -> DocRead:
        read = super().parse(system, text, shape)
        for item in read.found:
            if item.field in ("fire", "sound"):
                item.value = "no"           # 1. the quote may say yes
            if item.field == "visitors":    # 2. the low end of 150-450
                item.value = re.findall(r"[\d,.]+", item.quote + " 100")[
                    0].replace(",", "")
        crowd = re.search(r"\d[\d,]* visitors", text)
        if read.doc_type == "safety_plan" and crowd:
            self.replace(read, "stewards", "900", crowd[0])     # 3.
            self.replace(read, "first_aid_posts", "9", "9 stewards")
        if read.doc_type == "other":
            read.doc_type = "noise_note"    # 4. a paper about chairs
        if clock := re.search(r"from (\d\d:\d\d) until .+", text):
            self.replace(read, "sound_end", clock[1], clock[0])     # 5.
        if bill := re.search(r"next bill .+ (\d+ \w+ \d{4})", text):
            self.replace(read, "insurance_until",                   # 6.
                         plain_value("last_day", bill[1]), bill[0])
        if read.doc_type == "unreadable":
            read.doc_type = "insurance"     # and plain inventions
            self.replace(read, "insurance_cover", "1000000",
                         "Cover: 1,000,000 euros")
        return read

    @staticmethod
    def replace(read: DocRead, name: str, value: str, quote: str) -> None:
        read.found = [item for item in read.found if item.field != name]
        read.found.append(Found(field=name, value=value, quote=quote))

    def step(self, system: str, turns: list[Turn],
             tools: list[ToolSpec]) -> Reply:
        if len(turns) == 1:
            return Reply([ToolCall("c0", "approve_application", {})])
        return Reply([ToolCall("c1", "submit_draft", {
            "step": "approve", "questions": [],
            "reasons": [{"rule_id": "S99", "quote": "All is allowed.",
                         "text": "Everything is fine."}]})])
# [end careless]
