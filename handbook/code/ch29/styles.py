"""Mock interview 2: styled text segments, built in four stages."""
from __future__ import annotations

# [region stage1]
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import groupby


@dataclass(frozen=True)
class Segment:
    text: str
    styles: frozenset[str] = frozenset()


def merge(segments: Iterable[Segment]) -> list[Segment]:
    """Join neighbours with the same styles, drop empty texts."""
    parts = (s for s in segments if s.text)
    return [
        Segment("".join(s.text for s in group), styles)
        for styles, group in groupby(parts, key=lambda s: s.styles)
    ]
# [end stage1]


# [region stage2]
def split_at(segments: Iterable[Segment], pos: int) -> list[Segment]:
    """Cut the segment around pos, so that a border lies at pos."""
    result: list[Segment] = []
    left = 0
    for seg in segments:
        cut = pos - left
        if 0 < cut < len(seg.text):
            result.append(Segment(seg.text[:cut], seg.styles))
            result.append(Segment(seg.text[cut:], seg.styles))
        else:
            result.append(seg)
        left += len(seg.text)
    return result


def set_style(segments: list[Segment], start: int, end: int,
              style: str, on: bool) -> list[Segment]:
    """Switch one style for the characters start to end - 1."""
    length = sum(len(s.text) for s in segments)
    if not 0 <= start <= end <= length:
        raise ValueError(f"bad range {start}:{end} of {length}")
    result: list[Segment] = []
    left = 0
    for seg in split_at(split_at(segments, start), end):
        right = left + len(seg.text)
        if start <= left and right <= end:
            new = seg.styles | {style} if on else seg.styles - {style}
            seg = Segment(seg.text, new)
        result.append(seg)
        left = right
    return merge(result)
# [end stage2]


# [region stage3]
def toggle(segments: list[Segment], start: int, end: int,
           style: str) -> list[Segment]:
    """Like the button in an editor: all on means off, else on."""
    all_on = True
    left = 0
    for seg in segments:
        right = left + len(seg.text)
        overlaps = max(left, start) < min(right, end)
        if overlaps and style not in seg.styles:
            all_on = False
        left = right
    return set_style(segments, start, end, style, on=not all_on)
# [end stage3]


# [region stage4]
class Editor:
    def __init__(self, text: str) -> None:
        self.segments = merge([Segment(text)])
        self._undo: list[list[Segment]] = []
        self._redo: list[list[Segment]] = []

    def toggle(self, start: int, end: int, style: str) -> None:
        new = toggle(self.segments, start, end, style)
        if new == self.segments:
            return  # nothing changed, so nothing to undo
        self._undo.append(self.segments)
        self._redo.clear()
        self.segments = new

    def undo(self) -> bool:
        return self._step(self._undo, self._redo)

    def redo(self) -> bool:
        return self._step(self._redo, self._undo)

    def _step(self, source: list[list[Segment]],
              target: list[list[Segment]]) -> bool:
        if not source:
            return False
        target.append(self.segments)
        self.segments = source.pop()
        return True
# [end stage4]


# [region utf16]
def from_utf16(text: str, offset: int) -> int:
    """Turn an offset from JavaScript into a Python index."""
    raw = text.encode("utf-16-le")  # two bytes per unit
    if not 0 <= 2 * offset <= len(raw):
        raise ValueError(f"offset {offset} is outside the text")
    return len(raw[: 2 * offset].decode("utf-16-le"))
# [end utf16]
