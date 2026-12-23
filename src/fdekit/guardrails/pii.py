"""PII detection and masking.

Checksums are verified where the identifier has one (cards, Singapore NRIC/FIN, Aadhaar,
IBAN) so a random 16-digit order number is not masked as a card. Patterns cover the
markets I deliver in most (Singapore, Malaysia, India, UK) plus common global ones.
Add your own with `extra_patterns` in pilot.yaml.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date


def luhn_ok(digits: str) -> bool:
    d = [int(c) for c in digits][::-1]
    total = sum(d[0::2]) + sum(sum(divmod(2 * x, 10)) for x in d[1::2])
    return len(d) >= 13 and total % 10 == 0


def sg_nric_ok(s: str) -> bool:
    s = s.upper()
    prefix, digits, check = s[0], s[1:8], s[8]
    weights = [2, 7, 6, 5, 4, 3, 2]
    total = sum(int(c) * w for c, w in zip(digits, weights))
    if prefix in "TG":
        total += 4
    elif prefix == "M":
        total += 3
    st = "JZIHGFEDCBA"
    fg = "XWUTRQPNMLK"
    m = "KLJNPQRTUWX"
    table = st if prefix in "ST" else fg if prefix in "FG" else m
    return table[total % 11] == check


def my_nric_ok(s: str) -> bool:
    raw = s.replace("-", "")
    yy, mm, dd = int(raw[0:2]), int(raw[2:4]), int(raw[4:6])
    for century in (1900, 2000):
        try:
            date(century + yy, mm, dd)
            return True
        except ValueError:
            continue
    return False


_V_D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]
_V_P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]


def verhoeff_ok(num: str) -> bool:
    c = 0
    for i, ch in enumerate(reversed(num)):
        c = _V_D[c][_V_P[i % 8][int(ch)]]
    return c == 0


def iban_ok(s: str) -> bool:
    s = s.replace(" ", "").upper()
    if not 15 <= len(s) <= 34:
        return False
    moved = s[4:] + s[:4]
    num = "".join(str(int(ch, 36)) for ch in moved)
    return int(num) % 97 == 1


@dataclass
class Detector:
    kind: str
    pattern: re.Pattern
    check: object = None  # callable(str) -> bool

    def find(self, text: str):
        for m in self.pattern.finditer(text):
            value = m.group(0)
            if self.check is not None:
                digits = re.sub(r"[\s-]", "", value) if self.kind in {"CREDIT_CARD", "IN_AADHAAR"} else value
                if not self.check(digits):
                    continue
            yield m.start(), m.end(), value


DETECTORS = [
    Detector("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    Detector("CREDIT_CARD", re.compile(r"\b(?:\d[ -]?){13,19}\b"), luhn_ok),
    Detector("SG_NRIC", re.compile(r"\b[STFGMstfgm]\d{7}[A-Za-z]\b"), sg_nric_ok),
    Detector("MY_NRIC", re.compile(r"\b\d{6}-\d{2}-\d{4}\b"), my_nric_ok),
    Detector("IN_AADHAAR", re.compile(r"\b[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}\b"), verhoeff_ok),
    Detector("IN_PAN", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")),
    Detector(
        "UK_NINO",
        re.compile(r"\b(?!BG|GB|NK|KN|TN|NT|ZZ)[A-CEGHJ-PR-TW-Z]{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?[A-D]\b"),
    ),
    Detector("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){2,7}(?:\s?[A-Z0-9]{1,4})?\b"), iban_ok),
    Detector(
        "PHONE",
        re.compile(
            r"(?<![\w+])(?<!\d\s)(?<!\d-)(?:\+\d{1,3}[\s-]?)?(?:\(\d{1,4}\)[\s-]?)?\d{3,4}[\s-]\d{3,4}(?:[\s-]\d{3,4})?(?![\w])(?![\s-]\d)"
        ),
    ),
    Detector(
        "IP_ADDRESS", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")
    ),
]


@dataclass
class PIIResult:
    text: str
    findings: list[dict] = field(default_factory=list)

    @property
    def kinds(self) -> list[str]:
        return sorted({f["kind"] for f in self.findings})


def mask(text: str, extra: dict[str, str] | None = None) -> PIIResult:
    detectors = list(DETECTORS)
    for kind, pat in (extra or {}).items():
        detectors.insert(0, Detector(kind.upper(), re.compile(pat)))
    spans: list[tuple[int, int, str, str]] = []
    for det in detectors:
        for s, e, v in det.find(text):
            if any(s < pe and e > ps for ps, pe, _, _ in spans):
                continue  # an earlier, stronger detector already owns these characters
            spans.append((s, e, det.kind, v))
    spans.sort()
    counters: dict[str, int] = {}
    out, last, findings = [], 0, []
    for s, e, kind, _v in spans:
        counters[kind] = counters.get(kind, 0) + 1
        tag = f"[{kind}_{counters[kind]}]"
        out.append(text[last:s])
        out.append(tag)
        last = e
        findings.append({"kind": kind, "tag": tag})
    out.append(text[last:])
    return PIIResult("".join(out), findings)
