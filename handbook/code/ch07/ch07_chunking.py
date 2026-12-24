"""Five ways to cut a document into chunks."""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    doc: str
    text: str


# [region fixed]
def fixed_chunks(doc: str, text: str, size: int, overlap: int = 0
                 ) -> list[Chunk]:
    """Cut after every `size` words. Ignores the structure."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be smaller than size")
    words, chunks = text.split(), []
    for start in range(0, len(words), size - overlap):
        chunks.append(Chunk(doc, " ".join(words[start:start + size])))
        if start + size >= len(words):
            break
    return chunks
# [end fixed]


# [region sections]
def sections(text: str) -> list[tuple[str, list[str]]]:
    """(heading path, paragraphs) for Markdown with # and ##."""
    title, current = "", ("", [])
    result = [current]
    for block in re.split(r"\n\s*\n", text.strip()):
        first, _, rest = block.strip().partition("\n")
        if first.startswith("# "):
            title = first[2:].strip()
            current = (title, [])
        elif first.startswith("## "):
            current = (f"{title} > {first[3:].strip()}", [])
        else:
            rest = block                 # no heading in this block
        if current is not result[-1]:
            result.append(current)
        if rest.strip():
            current[1].append(rest.strip())
    return [s for s in result if s[1]]


def heading_chunks(doc: str, text: str, size: int = 120,
                   with_path: bool = True) -> list[Chunk]:
    """Never crosses a heading. Joins paragraphs up to `size` words.
    A longer paragraph or table stays whole."""
    chunks = []
    for path, paragraphs in sections(text):
        group: list[str] = []
        for part in paragraphs + [""]:
            total = sum(len(p.split()) for p in group + [part])
            if group and (not part or total > size):
                body = "\n\n".join(group)
                chunks.append(Chunk(
                    doc, f"{path}\n{body}" if with_path else body))
                group = []
            if part:
                group.append(part)
    return chunks
# [end sections]
