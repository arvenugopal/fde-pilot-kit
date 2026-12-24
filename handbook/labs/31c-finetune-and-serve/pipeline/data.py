"""Lab 1: build, clean and split the chat dataset.

Every message is invented by a seeded generator. The same seed gives the
same file on every machine, so the tests can check it byte for byte.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from pathlib import Path

from .schema import SYSTEM_PROMPT, make_ticket

PRODUCT_WORDS = {
    "credit_card": ["credit card", "visa card", "platinum card"],
    "debit_card": ["debit card", "atm card"],
    "savings": ["savings account", "saver account"],
    "current_account": ["current account", "salary account"],
    "home_loan": ["home loan", "mortgage"],
    "personal_loan": ["personal loan", "cash loan"],
    "mobile_app": ["mobile app", "banking app"],
}

TEMPLATES = {
    "card_lost": (["credit_card", "debit_card"], [
        "I lost my {p} {when}. Please block it.",
        "My {p} was stolen {where}, can you freeze it?",
        "I cannot find my {p} since {when}, I think I dropped it.",
        "Please cancel my {p}, it is missing after my trip.",
    ]),
    "fraud": (["credit_card", "debit_card", "current_account"], [
        "There is a payment of {amt} on my {p} that I did not make.",
        "Someone used my {p} at {shop}, I never shopped there.",
        "I got an SMS asking for my PIN, then {amt} left my {p}.",
        "Unknown charge of {amt} from {shop} on my {p}.",
    ]),
    "loan": (["home_loan", "personal_loan"], [
        "What is the interest rate on a {p} for {amt}?",
        "Can I pay off my {p} early without a fee?",
        "My {p} application is pending for {days} days.",
        "How do I change the monthly instalment on my {p}?",
    ]),
    "access": (["mobile_app", "current_account", "savings"], [
        "I cannot log in to the {p}, it says I am locked out.",
        "The OTP for the {p} never arrives on my phone.",
        "I forgot my password for the {p}.",
        "The {p} shows an error after the update, I cannot sign in.",
    ]),
    "fee_dispute": (["current_account", "savings", "credit_card"], [
        "Why was I charged a {amt} fee on my {p}?",
        "Please refund the late fee on my {p}, I paid on time.",
        "The annual fee on my {p} was charged twice.",
        "I do not agree with the {amt} service charge on my {p}.",
    ]),
    "transfer": (["current_account", "savings", "mobile_app"], [
        "My transfer of {amt} from my {p} has not arrived after "
        "{days} days.",
        "I sent {amt} to the wrong account from my {p}.",
        "PayNow transfer failed but {amt} left my {p}.",
        "The overseas transfer from my {p} is stuck for {days} days.",
    ]),
}

SLOTS = {
    "when": ["yesterday", "this morning", "last night", "on Monday"],
    "where": ["on the MRT", "at the mall", "in a taxi", "at the gym"],
    "amt": ["SGD 45", "SGD 120", "SGD 380", "SGD 2,400", "SGD 5,000"],
    "shop": ["an online game store", "a hotel in Bangkok",
             "a petrol station", "an electronics shop"],
    "days": ["two", "three", "five"],
}
BIG_AMOUNTS = {"SGD 2,400", "SGD 5,000"}
PII_TAILS = [
    " You can call me on 9123 4567.",
    " Email me at tan.wei.demo@example.com please.",
    " My card is 4111 1111 1111 1111.",
    " Account number 123-456789-0.",
]
URGENT_TAIL = " This is urgent!"


def gold_priority(category: str, text: str, amount: str | None) -> str:
    """The labelling rule a support lead gave us (invented)."""
    level = {"fraud": 2, "card_lost": 1, "transfer": 1, "access": 1,
             "fee_dispute": 0, "loan": 0}[category]
    if category == "card_lost" and "stolen" in text:
        level = 2
    if category == "transfer" and ("wrong account" in text
                                   or amount in BIG_AMOUNTS):
        level = 2
    if URGENT_TAIL.strip() in text:
        level = min(2, level + 1)
    return ["low", "medium", "high"][level]


def generate(n: int = 240, seed: int = 31, n_dupes: int = 12) -> list[dict]:
    """Make n invented messages, then add near-duplicates on purpose."""
    rng = random.Random(seed)
    rows = []
    cats = list(TEMPLATES)
    for i in range(n):
        cat = cats[i % len(cats)]
        products, templates = TEMPLATES[cat]
        product = rng.choice(products)
        slots = {k: rng.choice(v) for k, v in SLOTS.items()}
        slots["p"] = rng.choice(PRODUCT_WORDS[product])
        text = rng.choice(templates).format(**slots)
        amount = slots["amt"] if slots["amt"] in text else None
        if rng.random() < 0.2:
            text += URGENT_TAIL
        priority = gold_priority(cat, text, amount)
        if rng.random() < 0.3:
            text += rng.choice(PII_TAILS)
        rows.append({"id": f"m{i:03d}", "text": text,
                     "ticket": make_ticket(cat, priority, product)})
    for j in range(n_dupes):           # the same message sent twice
        src = rows[rng.randrange(n)]
        text = "  " + src["text"].upper() + " "
        rows.append({"id": f"d{j:03d}", "text": text,
                     "ticket": dict(src["ticket"])})
    return rows


# [region pii]
PII_PATTERNS = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){13,19}\b")),
    ("ACCOUNT", re.compile(r"\b\d{3}-\d{6}-\d\b")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+65[ -]?)?[689]\d{3}[ -]?\d{4}"
                         r"(?!\d)")),
]


def scrub_pii(text: str) -> tuple[str, Counter]:
    """Replace personal data with a tag. Returns new text and counts."""
    found: Counter = Counter()
    for tag, pattern in PII_PATTERNS:
        text, n = pattern.subn(f"[{tag}]", text)
        found[tag] += n
    return text, found
# [end pii]


def normalise(text: str) -> str:
    """The key for finding duplicates: case, spaces, punctuation."""
    text = re.sub(r"[^\w\s\[\]]", " ", text.lower())
    return " ".join(text.split())


# [region split]
def dedupe(rows: list[dict]) -> tuple[list[dict], int]:
    seen, kept = set(), []
    for row in rows:
        key = normalise(row["text"])
        if key in seen:
            continue
        seen.add(key)
        kept.append(row)
    return kept, len(rows) - len(kept)


def split_of(text: str, val_pct: int = 15, test_pct: int = 20) -> str:
    """Hash of the normalised text decides the split.

    The same text always lands in the same split, even after you add
    new rows. So a copy can never sit in train and in test at once.
    """
    digest = hashlib.sha256(normalise(text).encode()).hexdigest()
    bucket = int(digest[:8], 16) % 100
    if bucket < test_pct:
        return "test"
    if bucket < test_pct + val_pct:
        return "val"
    return "train"
# [end split]


def to_chat(row: dict) -> dict:
    """One JSONL line in the chat format most tuning tools accept."""
    return {"id": row["id"], "messages": [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": row["text"]},
        {"role": "assistant",
         "content": json.dumps(row["ticket"], sort_keys=True)},
    ]}


def to_prompt_completion(row: dict) -> dict:
    """The older two-field format some services want (OCI, for one)."""
    return {"prompt": SYSTEM_PROMPT + "\n\n" + row["text"],
            "completion": json.dumps(row["ticket"], sort_keys=True)}


def from_chat(line: dict) -> dict:
    msgs = line["messages"]
    return {"id": line["id"], "text": msgs[1]["content"],
            "ticket": json.loads(msgs[2]["content"])}


def write_jsonl(path: Path, rows: list[dict]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
    path.write_text(body, encoding="utf-8")
    return hashlib.sha256(body.encode()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def build(out_dir: Path, seed: int = 31) -> dict:
    """Run the whole of Lab 1 and write the files. Returns a report."""
    raw = generate(seed=seed)
    pii_total: Counter = Counter()
    clean = []
    for row in raw:
        text, found = scrub_pii(row["text"])
        pii_total.update(found)
        clean.append({**row, "text": " ".join(text.split())})
    kept, n_dupes = dedupe(clean)
    splits: dict[str, list] = {"train": [], "val": [], "test": []}
    for row in kept:
        splits[split_of(row["text"])].append(row)
    keys = {s: {normalise(r["text"]) for r in rows}
            for s, rows in splits.items()}
    leaks = (len(keys["train"] & keys["test"])
             + len(keys["train"] & keys["val"])
             + len(keys["val"] & keys["test"]))
    hashes = {s: write_jsonl(out_dir / f"{s}.jsonl",
                             [to_chat(r) for r in rows])
              for s, rows in splits.items()}
    report = {
        "seed": seed, "raw": len(raw), "duplicates_removed": n_dupes,
        "kept": len(kept), "pii_masked": dict(sorted(pii_total.items())),
        "sizes": {s: len(r) for s, r in splits.items()},
        "leaks": leaks, "sha256": hashes,
        "categories": {s: dict(sorted(Counter(
            r["ticket"]["category"] for r in rows).items()))
            for s, rows in splits.items()},
    }
    (out_dir / "dataset_card.md").write_text(dataset_card(report),
                                             encoding="utf-8")
    return report


def load_split(data_dir: Path, name: str) -> list[dict]:
    return [from_chat(x) for x in read_jsonl(data_dir / f"{name}.jsonl")]


def dataset_card(r: dict) -> str:
    lines = [
        "# Dataset card: bank-tickets-v1", "",
        "**What it is.** Invented bank customer messages with a JSON",
        "ticket each. No real customer wrote any of them.", "",
        f"**How it was made.** `pipeline/data.py`, seed {r['seed']}. "
        f"{r['raw']} rows made, {r['duplicates_removed']} duplicates "
        f"removed, {r['kept']} kept.", "",
        "**Personal data.** Masked before the split: "
        + ", ".join(f"{k} {v}" for k, v in r["pii_masked"].items())
        + ".", "",
        "**Split.** By a hash of the normalised text. "
        f"Leaks between splits: {r['leaks']}.", "",
        "| Split | Rows | sha256 (first 12) |", "|---|---|---|",
    ]
    for s in ("train", "val", "test"):
        lines.append(f"| {s} | {r['sizes'][s]} | {r['sha256'][s][:12]} |")
    lines += ["", "**Limits.** English only, Singapore dollars only,",
              "six categories. Real messages are longer and messier.",
              "Do not use this data to judge a real model.", ""]
    return "\n".join(lines)
