"""Match customer records from two systems (standard library only)."""
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from difflib import SequenceMatcher

# [region normalise]
LEGAL = {"gmbh", "ag", "kg", "se", "co", "ltd", "limited", "inc",
         "llc", "sarl", "bv", "ohg", "ug"}
FREE_MAIL = {"gmail.com", "gmx.de", "web.de", "outlook.com", "icloud.com"}
UMLAUT = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})


@dataclass(frozen=True)
class Company:
    key: str            # the key inside its own system
    name: str
    postal: str = ""
    vat: str = ""
    domain: str = ""    # e-mail or web domain


def clean_name(name: str) -> str:
    """'Müller & Söhne GmbH' -> 'mueller soehne'"""
    text = unicodedata.normalize("NFC", name).lower().translate(UMLAUT)
    text = unicodedata.normalize("NFKD", text)      # é -> e + accent
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\b(\w)\.(?=\w\b)", r"\1", text)      # b.v. -> bv.
    words = re.findall(r"\w+", text)
    return " ".join(w for w in words if w not in LEGAL) or text.strip()


def clean_code(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())
# [end normalise]


# [region score]
def name_similarity(a: str, b: str) -> float:
    # Sort the pair: SequenceMatcher(a, b) can differ from (b, a).
    a, b = sorted((clean_name(a), clean_name(b)))
    if not a or not b:
        return 0.0                 # two empty names are not a match
    in_order = SequenceMatcher(None, a, b).ratio()
    sa, sb = sorted(" ".join(sorted(x.split())) for x in (a, b))
    return max(in_order, SequenceMatcher(None, sa, sb).ratio())


def firm_domain(c: Company) -> str:
    domain = c.domain.lower()
    return "" if domain in FREE_MAIL else domain


def score(a: Company, b: Company) -> tuple[float, str]:
    """Return (score from 0 to 1, reason in words)."""
    name = name_similarity(a.name, b.name)
    vat_a, vat_b = clean_code(a.vat), clean_code(b.vat)
    if vat_a and vat_a == vat_b:
        if name >= 0.5:
            return 1.0, "same VAT ID"
        return 0.8, f"same VAT ID, but name only {name:.2f}"
    if vat_a and vat_b:
        return min(name, 0.7), "different VAT IDs"
    points, why = 0.6 * name, [f"name {name:.2f}"]
    if a.postal and clean_code(a.postal) == clean_code(b.postal):
        points += 0.2
        why.append("same postal code")
    if firm_domain(a) and firm_domain(a) == firm_domain(b):
        points += 0.2
        why.append("same domain")
    return round(points, 2), ", ".join(why)
# [end score]


# [region match]
def candidates(left: list[Company],
               right: list[Company]) -> set[tuple[Company, Company]]:
    """Blocking: compare only pairs that share one cheap key."""
    blocks: dict[tuple[str, str], list[Company]] = defaultdict(list)

    def keys(c: Company):
        yield "vat", clean_code(c.vat)
        yield "postal", clean_code(c.postal)
        yield "domain", firm_domain(c)
        yield "name", clean_name(c.name)[:4]

    for r in right:
        for kind, value in keys(r):
            if value:
                blocks[kind, value].append(r)
    return {(le, r) for le in left for key in keys(le)
            for r in blocks.get(key, [])}


def match(left: list[Company], right: list[Company], auto: float = 0.85,
          review: float = 0.6) -> list[tuple]:
    """Return rows (left key, right key, score, decision, reason)."""
    rows = []
    for a, b in candidates(left, right):
        points, why = score(a, b)
        if points >= review:
            decision = "auto" if points >= auto else "review"
            rows.append((a.key, b.key, points, decision, why))
    # Two good matches on either side? Then a person must choose.
    auto_a = Counter(r[0] for r in rows if r[3] == "auto")
    auto_b = Counter(r[1] for r in rows if r[3] == "auto")
    rows = [(a, b, p, "review", why + "; several matches")
            if d == "auto" and (auto_a[a] > 1 or auto_b[b] > 1)
            else (a, b, p, d, why) for a, b, p, d, why in rows]
    return sorted(rows, key=lambda r: (r[1], -r[2], r[0]))
# [end match]


# [region data]
SAP = [
    Company("0000104711", "Müller Maschinenbau GmbH", "01067",
            "DE123456789", "mueller-mb.example"),
    Company("0000104712", "Mueller Logistik GmbH", "01067", "",
            "mueller-logistik.example"),
    Company("0000104800", "Nordwind Energie AG", "20095", "", ""),
    Company("0000104900", "Bäckerei Schulze", "04109", "", ""),
    Company("0000105000", "ACME Tools B.V.", "1012 AB",
            "NL001234567B01", "acme.example"),
]
SALESFORCE = [
    Company("ACC-1", "MUELLER MASCHINENBAU", "", "DE 123 456 789", ""),
    Company("ACC-2", "Nordwind Energy AG", "20095", "",
            "nordwind.example"),
    Company("ACC-3", "Schulze Bäckerei GmbH", "04109", "", ""),
    Company("ACC-4", "Acme Holding", "1012AB", "", "acme.example"),
    Company("ACC-5", "Müller Logistik", "01067", "",
            "mueller-logistik.example"),
    Company("ACC-6", "Kaffeerösterei Bonn", "53111", "", ""),
]
# [end data]


# [region measure]
def precision_recall(rows: list[tuple],
                     truth: set[tuple[str, str]]) -> tuple[float, float]:
    """Quality of the automatic matches only."""
    auto = {(r[0], r[1]) for r in rows if r[3] == "auto"}
    good = len(auto & truth)
    precision = good / len(auto) if auto else 1.0
    recall = good / len(truth) if truth else 1.0
    return precision, recall
# [end measure]


TRUTH = {("0000104711", "ACC-1"), ("0000104800", "ACC-2"),
         ("0000104900", "ACC-3"), ("0000104712", "ACC-5")}

if __name__ == "__main__":
    result = match(SAP, SALESFORCE)
    print(f"pairs compared: {len(candidates(SAP, SALESFORCE))}"
          f" of {len(SAP) * len(SALESFORCE)}\n")
    print(f"{'SAP':<11}{'CRM':<7}{'score':<7}{'decision':<9}reason")
    for sap, crm, points, decision, why in result:
        print(f"{sap:<11}{crm:<7}{points:<7.2f}{decision:<9}{why}")
    found = {row[1] for row in result}
    print("no match  :", [c.key for c in SALESFORCE if c.key not in found])
    p, r = precision_recall(result, TRUTH)
    print(f"automatic matches: precision {p:.2f}, recall {r:.2f}")
