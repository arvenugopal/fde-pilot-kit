"""Prompt template with named slots and strict checks."""
import re
from dataclasses import dataclass

# [region template]
SLOT = re.compile(r"\{\{(\w+)\}\}")


@dataclass(frozen=True)
class PromptTemplate:
    text: str

    def slots(self) -> set[str]:
        return set(SLOT.findall(self.text))

    def render(self, values: dict[str, str]) -> str:
        if "{{" in SLOT.sub("", self.text):
            raise ValueError("a slot has a wrong name, see {{")
        missing = self.slots() - values.keys()
        unknown = values.keys() - self.slots()
        if missing or unknown:
            raise ValueError(
                f"missing={sorted(missing)} unknown={sorted(unknown)}")
        return SLOT.sub(lambda m: values[m.group(1)], self.text)


def as_data(tag: str, text: str) -> str:
    """Wrap outside text in a tag that the text cannot close."""
    pattern = rf"<(?=\s*/?\s*{re.escape(tag)}\b)"
    safe = re.sub(pattern, "&lt;", text, flags=re.IGNORECASE)
    return f"<{tag}>\n{safe}\n</{tag}>"
# [end template]
