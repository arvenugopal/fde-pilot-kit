"""Prints the demo output for the text. Counts words, not tokens."""
from ch06_context import Block, best_parts, build_context, newest_lines


def words(text: str) -> int:
    return len(text.split())


def demo(budget: int) -> tuple[str, dict[str, str]]:
    history = "\n".join(f"Turn {i}: " + "word " * 20 for i in range(1, 31))
    chunks = "\n\n".join(f"[{i}] " + "text " * 60 for i in range(1, 11))
    blocks = [
        Block("rules", "rule " * 150, 0),
        Block("search_results", chunks, 1, best_parts),
        Block("history", history, 2, newest_lines),
        Block("old_summary", "note " * 200, 3),
        Block("question", "What is the return period for a helmet?", 0),
    ]
    return build_context(blocks, budget, words)


if __name__ == "__main__":
    sizes = (2500, 1000, 600)
    results = [demo(size) for size in sizes]
    print(f"{'budget':<16}" + "".join(f"{s:>9}" for s in sizes))
    print(f"{'used':<16}"
          + "".join(f"{words(text):>9}" for text, _ in results))
    for tag in ("rules", "search_results", "history", "old_summary",
                "question"):
        print(f"{tag:<16}"
              + "".join(f"{report[tag]:>9}" for _, report in results))
