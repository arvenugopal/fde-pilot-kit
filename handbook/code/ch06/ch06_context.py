"""Build a prompt that never gets larger than its token budget."""
from collections.abc import Callable
from dataclasses import dataclass

from ch06_template import as_data

# [region shrink]
Fits = Callable[[str], bool]


def _most(parts: list[str], join: Callable[[int], str], fits: Fits
          ) -> str:
    """Largest number of parts that still fits (binary search)."""
    low, high = 0, len(parts)
    while low < high:
        middle = (low + high + 1) // 2
        if fits(join(middle)):
            low = middle
        else:
            high = middle - 1
    return join(low) if low else ""


def newest_lines(text: str, fits: Fits) -> str:
    """For chat history: drop the oldest lines."""
    lines = text.splitlines()
    note = "[older messages removed]\n"
    return _most(lines, lambda n: note + "\n".join(lines[-n:]), fits)


def best_parts(text: str, fits: Fits) -> str:
    """For ranked search results: drop the worst parts."""
    parts = text.split("\n\n")
    note = "\n\n[more results were cut]"
    return _most(parts, lambda n: "\n\n".join(parts[:n]) + note, fits)
# [end shrink]


# [region build]
@dataclass(frozen=True)
class Block:
    tag: str
    text: str
    priority: int          # 0 = must fit; higher = cut earlier
    shrink: Callable[[str, Fits], str] | None = None


def wrap(tag: str, text: str) -> str:
    return as_data(tag, text) + "\n\n"      # cannot close its tag


def build_context(blocks: list[Block], budget: int,
                  count: Callable[[str], int]
                  ) -> tuple[str, dict[str, str]]:
    """Blocks come in reading order. Returns the text and a report."""
    if len({b.tag for b in blocks}) != len(blocks):
        raise ValueError("each tag may be used once")
    left = budget
    kept: dict[int, str] = {}
    report: dict[str, str] = {}
    by_priority = sorted(range(len(blocks)),
                         key=lambda i: blocks[i].priority)
    for i in by_priority:
        block = blocks[i]
        if not block.text.strip():
            if block.priority == 0:
                raise ValueError(f"<{block.tag}> is empty")
            report[block.tag] = "empty"
            continue
        text, state = wrap(block.tag, block.text), "full"
        if count(text) > left and block.priority == 0:
            raise ValueError(f"<{block.tag}> must fit but does not")
        if count(text) > left:
            text, state = "", "dropped"
            if block.shrink:
                def fits(t: str) -> bool:
                    return count(wrap(block.tag, t)) <= left
                short = block.shrink(block.text, fits)
                if short and fits(short):
                    text, state = wrap(block.tag, short), "cut"
        if text:
            kept[i] = text
            left -= count(text)
        report[block.tag] = state
    return "".join(kept[i] for i in sorted(kept)), report
# [end build]


# [region tool]
def trim_rows(rows: list[dict], keep: int, hint: str) -> dict:
    """A tool result that is short but tells the model the truth."""
    if keep < 0:
        raise ValueError("keep must not be negative")
    result = {"total": len(rows), "shown": min(keep, len(rows)),
              "rows": rows[:keep]}
    if len(rows) > keep:
        result["note"] = f"{len(rows) - keep} rows hidden. {hint}"
    return result
# [end tool]
