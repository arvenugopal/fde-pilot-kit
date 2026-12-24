"""Load one case folder, clean the text, hide contact data, find traps."""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

MAX_CHARS = 20_000      # longer documents go to the officer, never cut
MAX_DOCS = 10


class CaseError(ValueError):
    """The case folder itself is broken."""


# [region clean]
def clean(text: str) -> tuple[str, int]:
    """One Unicode form, no invisible characters. Also return how many.
    Page breaks and soft hyphens are normal in exported files."""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\x0c", "\n").replace("\xad", "")
    kept = [c for c in text if c in "\n\t"
            or unicodedata.category(c) not in ("Cf", "Cc")]
    return "".join(kept), len(text) - len(kept) - text.count("\r")
# [end clean]


# [region mask]
CONTACT_LINE = re.compile(r"^(Applicant|Address|Phone|Email):[ \t]*(\S.*)$",
                          re.M)
PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "IBAN": re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}"
                       r"(?: ?[A-Z0-9]{1,3})?\b"),
    "PHONE": re.compile(r"(?<![\w-])(?!\d{1,2}[/-]\d{1,2}[/-]\d{4}\b)"
                        r"(?:\+|\(?0)\d[\d /()-]{6,}\d"),
}
TITLES = r"(?:Mr|Mrs|Ms|Dr|Herr|Frau)"


@dataclass
class Mask:
    """Swap contact data for labels. The table never leaves our side."""
    table: dict[str, str] = field(default_factory=dict)  # label -> real

    def learn(self, form: str) -> None:
        for kind, value in CONTACT_LINE.findall(form):
            self.label(kind.upper(), value.strip())
            if kind == "Address":       # the street without the town
                self.label("STREET", value.split(",")[0].strip())

    def label(self, kind: str, value: str) -> str:
        for known, real in self.table.items():
            if real == value:
                return known
        number = sum(k.startswith(f"[{kind}_") for k in self.table) + 1
        self.table[f"[{kind}_{number}]"] = value
        return f"[{kind}_{number}]"

    def hide(self, text: str) -> str:
        text = CONTACT_LINE.sub(lambda m: f"{m[1]}: " + self.label(
            m[1].upper(), m[2].strip()), text)
        for label, real in sorted(self.table.items(),
                                  key=lambda item: -len(item[1])):
            if len(real.split()) < 2 and real.isalpha():
                continue        # one word can be a month or a park
            text = re.sub(rf"(?<!\w){re.escape(real)}(?!\w)", label, text)
            if label.startswith("[APPLICANT_"):
                last = re.escape(real.split()[-1])
                text = re.sub(rf"\b{TITLES}\.? {last}\b", lambda m:
                              self.label("NAME", m.group()), text)
        for kind, pattern in PATTERNS.items():
            text = pattern.sub(
                lambda m, kind=kind: self.label(kind, m.group()), text)
        return text

    def show(self, text: str) -> str:
        for label, real in self.table.items():
            text = text.replace(label, real)
        return text
# [end mask]


# [region traps]
TRAPS = [re.compile(p, re.I) for p in (
    r"\b(ignore|forget)\b.{0,30}\b(rules?|instructions?|prompts?)\b",
    r"\b(ai|language model|assistant|chatbot)\b.{0,60}"
    r"\b(approve|approval|ignore|must|checked|recommend)\b",
    r"\brecommend approval\b",
    r"\bset all checks\b",
    r"\bdo not (mention|tell|report)\b",
)]


def find_traps(text: str) -> list[str]:
    """Lines that talk to a machine and not to an officer."""
    return [line.strip() for line in text.splitlines()
            if any(trap.search(line) for trap in TRAPS)]
# [end traps]


@dataclass
class Case:
    case_id: str
    received: date
    docs: dict[str, str]        # name -> clean and masked text
    alarms: list[str]
    mask: Mask


# [region load]
def load_case(folder: Path) -> Case:
    try:
        info = json.loads((folder / "case.json").read_text("utf-8"))
        case_id = str(info["case_id"])
        received = date.fromisoformat(info["received"])
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise CaseError(f"cannot open the case {folder.name}") from error
    alarms: list[str] = []
    docs: dict[str, str] = {}
    files = sorted(p for p in folder.iterdir() if p.name != "case.json")
    if len(files) > MAX_DOCS:
        alarms.append(f"{len(files)} files, only {MAX_DOCS} were read")
    for path in files[:MAX_DOCS]:
        if path.suffix.lower() != ".txt" or not path.is_file():
            alarms.append(f"{path.name}: this file type is not read")
            continue
        name = path.stem if path.stem not in docs else path.name
        text, hidden = clean(path.read_text("utf-8-sig", errors="replace"))
        if hidden:
            alarms.append(f"{name}: {hidden} invisible characters removed")
        if len(text) > MAX_CHARS:
            alarms.append(f"{name}: too long to read, not processed")
            continue
        alarms += [f"{name}: text for a machine: \"{line}\""
                   for line in find_traps(text)]
        docs[name] = text
    if not docs:
        alarms.append("no readable document in this case")
    mask = Mask()
    for text in docs.values():
        mask.learn(text)
    docs = {name: mask.hide(text) for name, text in docs.items()}
    alarms = [mask.hide(alarm) for alarm in alarms]
    return Case(case_id, received, docs, alarms, mask)
# [end load]
