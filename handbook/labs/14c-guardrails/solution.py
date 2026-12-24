"""Guardrails and prompt versioning.

    python3 handbook/labs/14c-guardrails/solution.py

All names, numbers and IDs in this file are invented test data.
"""
import difflib
import hashlib
import json
import re
import textwrap


# [region luhn]
def luhn_ok(number):
    """True if the digits pass the Luhn check (ISO/IEC 7812-1)."""
    digits = [int(c) for c in str(number) if c.isdigit()]
    if len(digits) < 2:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:      # every second digit from the right
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0
# [end luhn]


# [region pii]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
SG_ID = re.compile(r"\b[STFGM]\d{7}[A-Z]\b", re.I)
MYKAD = re.compile(r"\b(\d{2})(\d{2})(\d{2})-?(\d{2})-?(\d{4})\b")
CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")
PHONE = re.compile(r"(?<!\w)\+?(?:65|60)[ -]?\d[\d -]{6,10}\d\b"
                   r"|\b[689]\d{3}[ -]?\d{4}\b")


def _mykad(match):
    month, day = int(match.group(2)), int(match.group(3))
    if 1 <= month <= 12 and 1 <= day <= 31:
        return "[MYKAD]"
    return match.group(0)


def _card(match):
    return "[CARD]" if luhn_ok(match.group(0)) else match.group(0)


def mask_pii(text):
    """Replace emails, SG NRIC/FIN, MyKad, cards and phone numbers.

    Order matters: long number patterns run before phone numbers.
    """
    text = EMAIL.sub("[EMAIL]", text)
    text = SG_ID.sub("[NRIC]", text)
    text = CARD.sub(_card, text)
    text = MYKAD.sub(_mykad, text)
    return PHONE.sub("[PHONE]", text)
# [end pii]


# [region json]
def validate_json(text, required_fields):
    """Return (True, data) or (False, error message).

    Accepts a ```json fence around the object, because models add one.
    """
    body = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", body, re.S)
    if fence:
        body = fence.group(1)
    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        return False, f"not JSON: {exc.msg}"
    if not isinstance(data, dict):
        return False, "not a JSON object"
    missing = [f for f in required_fields if f not in data]
    if missing:
        return False, "missing fields: " + ", ".join(missing)
    return True, data


def call_with_retries(model, prompt, required_fields, max_tries=3):
    """Ask again with the error message until the JSON is valid."""
    errors = []
    for attempt in range(1, max_tries + 1):
        note = f"\nYour last answer was wrong: {errors[-1]}" \
            if errors else ""
        ok, result = validate_json(model(prompt + note),
                                   required_fields)
        if ok:
            return {"ok": True, "data": result, "attempts": attempt}
        errors.append(result)
    return {"ok": False, "errors": errors, "attempts": max_tries}
# [end json]


# [region topic]
ALLOWED_TOPICS = {"order", "return", "refund", "repair", "delivery",
                  "warranty", "bike", "helmet"}


def on_topic(text, allowed=ALLOWED_TOPICS):
    """A cheap first filter. A small classifier model is better."""
    words = set(re.findall(r"[a-z]+", text.lower()))
    stems = {w.rstrip("s") for w in words}
    return bool((words | stems) & allowed)
# [end topic]


# [region registry]
class PromptRegistry:
    """Prompts as code: each change gets a version and a hash."""

    def __init__(self):
        self.prompts = {}

    def register(self, name, template, changelog, bump="patch"):
        digest = hashlib.sha256(template.encode()).hexdigest()
        history = self.prompts.setdefault(name, [])
        if history and history[-1]["sha256"] == digest:
            return history[-1]["version"]   # same text, same version
        if not history:
            version = "1.0.0"
        else:
            major, minor, patch = map(int,
                                      history[-1]["version"].split("."))
            if bump == "major":
                version = f"{major + 1}.0.0"
            elif bump == "minor":
                version = f"{major}.{minor + 1}.0"
            else:
                version = f"{major}.{minor}.{patch + 1}"
        history.append({"version": version, "sha256": digest,
                        "template": template, "changelog": changelog})
        return version

    def get(self, name, version=None):
        history = self.prompts[name]
        if version is None:
            return history[-1]
        for entry in history:
            if entry["version"] == version:
                return entry
        raise KeyError(f"{name} {version} not found")

    def diff(self, name, old, new):
        a = self.get(name, old)["template"].splitlines()
        b = self.get(name, new)["template"].splitlines()
        return "\n".join(difflib.unified_diff(
            a, b, f"{name}@{old}", f"{name}@{new}", lineterm=""))
# [end registry]


# [region gate]
def release_gate(old_scores, new_scores, max_drop):
    """Block a release if any group gets worse by more than max_drop,
    if a group is missing, or if the average falls."""
    reasons = []
    for group, old in old_scores.items():
        if group not in new_scores:
            reasons.append(f"{group}: no score")
            continue
        drop = old - new_scores[group]
        if drop > max_drop:
            reasons.append(f"{group}: {old:.2f} -> "
                           f"{new_scores[group]:.2f}")
    old_avg = sum(old_scores.values()) / len(old_scores)
    new_avg = sum(new_scores.values()) / len(new_scores)
    if new_avg < old_avg:
        reasons.append(f"average: {old_avg:.3f} -> {new_avg:.3f}")
    return {"passed": not reasons, "reasons": reasons}
# [end gate]


def main():
    sample = ("Hi, I am Tan (S1234567D), mail tan.wei@example.com, "
              "call +65 9123 4567. MyKad 900101-14-5678. "
              "Card 4111 1111 1111 1111, order 4471.")
    print("Masked:")
    print(textwrap.fill(mask_pii(sample), 70, initial_indent="  ",
                        subsequent_indent="  "))
    print("Luhn 4111111111111111:", luhn_ok("4111111111111111"))
    print("Luhn 4111111111111112:", luhn_ok("4111111111111112"))

    answers = iter(["Sure! Here is the data.",
                    '{"order_id": "4471"}',
                    '```json\n{"order_id": "4471", '
                    '"status": "sent"}\n```'])
    result = call_with_retries(lambda prompt: next(answers),
                               "Give order JSON", ["order_id", "status"])
    print("JSON:", result["data"], "after", result["attempts"],
          "attempts")
    print("On topic 'refund for my helmet':",
          on_topic("refund for my helmet"))
    print("On topic 'write me a poem':", on_topic("write me a poem"))

    reg = PromptRegistry()
    v1 = reg.register("support", "You help Velotal customers.\n"
                      "Answer in English.", "first version")
    v2 = reg.register("support", "You help Velotal customers.\n"
                      "Answer in the customer's language.",
                      "answer in the customer's language", bump="minor")
    same = reg.register("support", reg.get("support")["template"],
                        "no change")
    print(f"\nVersions: {v1}, {v2}, again {same}")
    print("sha256:", reg.get("support", v2)["sha256"][:16])
    print(reg.diff("support", v1, v2))

    old = {"returns": 0.92, "repairs": 0.88, "malay": 0.85}
    new = {"returns": 0.95, "repairs": 0.90, "malay": 0.79}
    gate = release_gate(old, new, max_drop=0.02)
    print("\nGate passed:", gate["passed"])
    for reason in gate["reasons"]:
        print("  " + reason)


if __name__ == "__main__":
    main()
