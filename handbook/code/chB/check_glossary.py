"""Check Appendix B: order, length, chapter ids, and that each term is used
in the chapter that the glossary names."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINE = re.compile(r"^\*\*(.+?)\*\*: (.+) \(Chapter\s(\d+b?)\)\.$")


def entries() -> list[tuple[str, str, str, str]]:
    """Return (letter, term, explanation, chapter) for each line."""
    found, letter, in_box = [], "", False
    text = (ROOT / "chapters/B-glossary.md").read_text()
    for line in text.split("\n"):
        if line.startswith(":::"):  # skip boxes, such as the Start here box of the enhanced edition
            in_box = not line.strip() == ":::"
            continue
        if in_box:
            continue
        if line.startswith("### "):
            letter = line[4:].strip()
        elif line.startswith("**"):
            match = LINE.match(line)
            if not match:
                raise ValueError(f"wrong format: {line}")
            found.append((letter, *match.groups()))
    return found


def chapter_text(chapter: str) -> str:
    """The prose of one chapter, without code and sources, in lower case."""
    files = sorted((ROOT / "chapters").glob(f"{chapter.zfill(2)}-*.md"))
    if chapter == "19b":
        files = sorted((ROOT / "chapters").glob("19b-*.md"))
    if len(files) != 1:
        raise ValueError(f"no single file for chapter {chapter}")
    text = files[0].read_text().split("\n## Sources")[0]
    text = re.sub(r"^```.*?^```\s*$", "", text, flags=re.S | re.M)
    return re.sub(r"[*`]", "", text).lower()


ALIAS = {"OWASP Top 10 for LLM applications": "Top 10 for LLM applications"}


# A bracket with one of these words names an area. It is not a long form.
AREAS = {"SQL", "system design", "metric", "system", "project", "token",
         "EU AI Act"}


def names(term: str) -> list[str]:
    """All spellings that count: the term and its long form."""
    term = ALIAS.get(term, term)
    match = re.match(r"(.+?) \((.+)\)$", term)
    parts = [match.group(1), match.group(2)] if match else [term]
    if match and match.group(2) in AREAS:
        parts = parts[:1]
    return [p.lower() for p in parts]


def is_used(name: str, text: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(name)}(?:s|es)?(?!\w)",
                     text) is not None


def problems() -> list[str]:
    rows, out, seen = entries(), [], set()
    keys = [re.sub(r"[^a-z0-9]", "", t.lower()) for _, t, _, _ in rows]
    if keys != sorted(keys):
        bad = next(i for i in range(1, len(keys)) if keys[i] < keys[i - 1])
        out.append(f"order: {rows[bad - 1][1]} before {rows[bad][1]}")
    for letter, term, text, chapter in rows:
        if term[0].upper() != letter:
            out.append(f"{term}: under letter {letter}")
        if term in seen:
            out.append(f"{term}: twice")
        seen.add(term)
        if len(text.split()) > 22:
            out.append(f"{term}: {len(text.split())} words")
        if not any(is_used(n, chapter_text(chapter)) for n in names(term)):
            out.append(f"{term}: not found in chapter {chapter}")
    return out


if __name__ == "__main__":
    print(len(entries()), "terms")
    print("\n".join(problems()) or "no problems")
