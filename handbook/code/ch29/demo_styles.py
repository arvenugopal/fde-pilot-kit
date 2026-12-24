"""Small demo and a time measurement. Writes the two out files."""
import sys
import time
from pathlib import Path

from styles import Editor, Segment, set_style

HERE = Path(__file__).parent


def demo() -> str:
    ed = Editor("No refund after 30 days.")
    lines = []

    def show(label: str) -> None:
        parts = [f"{s.text!r}" + (f" {sorted(s.styles)}" if s.styles else "")
                 for s in ed.segments]
        lines.append(f"{label:<18}" + "\n".join(
            p if i == 0 else " " * 18 + p for i, p in enumerate(parts)))

    show("start")
    ed.toggle(0, 9, "risk")
    show("risk 0:9")
    ed.toggle(3, 15, "bold")
    show("bold 3:15")
    ed.undo()
    show("undo")
    return "\n".join(lines) + "\n"


def measure(count: int = 10_000) -> float:
    """Milliseconds for one change in a text with many segments."""
    segs = [Segment("x" * 100, frozenset({"a"}) if i % 2 else frozenset())
            for i in range(count)]
    start = time.perf_counter()
    for _ in range(5):
        set_style(segs, 500_050, 500_250, "bold", on=True)
    return (time.perf_counter() - start) / 5 * 1000


if __name__ == "__main__":
    text = demo()
    (HERE / "out_demo.txt").write_text(text)
    print(text)
    print(f"one change, 10,000 segments: {measure():.1f} ms", file=sys.stderr)
