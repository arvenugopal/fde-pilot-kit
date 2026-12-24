"""Simple masking of personal data, with honest limits (Chapter 13)."""
from __future__ import annotations

import re


def iban_ok(text: str) -> bool:
    s = re.sub(r"[\s-]", "", text).upper()
    moved = s[4:] + s[:4]
    digits = "".join(str(int(ch, 36)) for ch in moved)
    return int(digits) % 97 == 1


def card_ok(text: str) -> bool:        # Luhn check
    digits = [int(ch) for ch in text if ch.isdigit()]
    total = 0
    for i, d in enumerate(reversed(digits)):
        d = d * 2 if i % 2 else d
        total += d - 9 if d > 9 else d
    return total % 10 == 0


def always(_: str) -> bool:
    return True


# [region rules]
RULES = [                              # order matters: longest first
    ("IBAN", re.compile(r"\bDE[0-9]{2}(?:[ -]?[0-9]{4}){4}[ -]?"
                        r"[0-9]{2}\b", re.IGNORECASE), iban_ok),
    ("CARD", re.compile(r"(?<![0-9])(?:[0-9][ -]?){12,18}[0-9](?![0-9])"),
     card_ok),
    ("EMAIL", re.compile(r"[\w.+-]{1,64}@[\w-]+(?:\.[\w-]+)+"), always),
    ("PHONE", re.compile(r"(?<![\w+])(?:\+49|0049|0)[ /-]?[0-9]{2,4}"
                         r"[ /-]?[0-9]{3,8}(?![0-9])"), always),
]
# [end rules]


def mask(text: str) -> tuple[str, dict[str, str]]:
    """Return the masked text and the table to undo it."""
    table: dict[str, str] = {}         # token -> real value
    for kind, pattern, is_real in RULES:
        def swap(m: re.Match[str]) -> str:
            value = m.group(0)
            if not is_real(value):
                return value
            for token, known in table.items():
                if known == value:     # same value, same token
                    return token
            n = 1
            while f"[{kind}_{n}]" in table or f"[{kind}_{n}]" in text:
                n += 1
            table[f"[{kind}_{n}]"] = value
            return f"[{kind}_{n}]"
        masked = pattern.sub(swap, text)
        text = masked
    return text, table


def unmask(text: str, table: dict[str, str]) -> str:
    for token, value in table.items():
        text = text.replace(token, value)
    return text


SAMPLES = [
    "Mail me: anna.b@shop.example",
    "Call 0351 4567890 or +49 351 4567890",
    "IBAN DE89 3704 0044 0532 0130 00",
    "Card 4111 1111 1111 1111",
    "Anna Berger, Lindenweg 4, Dresden",
    "Write to anna at shop dot example",
    "IBAN AT61 1904 3002 3457 3201",
    "Typo: DE89 3704 0044 0532 0130 01",
    "Born 12.03.1991, staff number 48213",
    "Our only pilot with diabetes",
    "Order 0123 456789 is late",
]


def demo() -> str:
    lines = []
    for sample in SAMPLES:
        masked, _ = mask(sample)
        result = masked if masked != sample else "(no change)"
        lines.append(f"{sample} -> {result}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(demo())
