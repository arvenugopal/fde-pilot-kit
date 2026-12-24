"""Automatic checks for the four practice tasks."""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent / "practice"
LABELS = {"billing", "delivery", "technical", "cancellation", "unsure"}
JUDGE = {"SUPPORTED", "WRONG", "NOT_IN_POLICY"}


def load(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8")


def task1_cases() -> list[tuple[str, str]]:
    pairs = [line.rsplit("=>", 1) for line in
             load("task1_cases.txt").splitlines()]
    return [(mail.strip(), label.strip()) for mail, label in pairs]


def check_label(answer: str, expected: str) -> bool:
    return answer in LABELS and answer == expected


def check_invoice(answer: str, expected: str) -> bool:
    try:
        return json.loads(answer) == json.loads(expected)
    except json.JSONDecodeError:
        return False


# [region rewrite]
MUST = ["14 March", "08:10", "09:45", "1,300", "payment data"]
MUST_NOT = ["cluster", "config", "database", "hostplus", "partner",
            "never", "rolled back", "discount"]


def rewrite_problems(text: str) -> list[str]:
    problems = [f"missing: {m}" for m in MUST
                if m.lower() not in text.lower()]
    problems += [f"not allowed: {w}" for w in MUST_NOT
                 if re.search(rf"\b{w}", text, re.IGNORECASE)]
    if len(text.split()) > 60:
        problems.append(f"{len(text.split())} words, limit is 60")
    if len(re.findall(r"\bsorry\b|\bapolog", text, re.I)) != 1:
        problems.append("say sorry exactly once")
    return problems
# [end rewrite]


def judge_problems(answer: str, given: str) -> list[str]:
    """Order, labels, and quotes that really stand in the policy."""
    policy = given.split("<policy>")[1].split("</policy>")[0]
    clean = " ".join(policy.split())
    expected = [line.split() for line in
                load("task4_expected.txt").splitlines()]
    items = json.loads(answer)
    got = [[str(i["claim"]), i["label"]] for i in items]
    problems = [] if got == expected else [f"labels: {got}"]
    for item in items:
        quote = item["quote"]
        if quote is not None and " ".join(quote.split()) not in clean:
            problems.append(f"claim {item['claim']}: quote not found")
        if (quote is None) != (item["label"] == "NOT_IN_POLICY"):
            problems.append(f"claim {item['claim']}: quote and label")
    return problems
