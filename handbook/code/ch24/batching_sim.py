"""Case 3: toy model of static and continuous batching.

One step makes one token for every request in the batch. Reading the
prompt and the slower steps of a full batch are left out.
"""
import heapq
import random


def lengths(count: int, seed: int = 7) -> list[int]:
    rng = random.Random(seed)
    return [min(2_000, max(5, round(rng.expovariate(1 / 300))))
            for _ in range(count)]


def static(tokens: list[int], slots: int) -> int:
    """A batch ends when its longest answer ends."""
    return sum(max(tokens[i:i + slots])
               for i in range(0, len(tokens), slots))


def continuous(tokens: list[int], slots: int) -> int:
    """A free slot takes the next request at once."""
    free_at = [0] * slots
    for need in tokens:
        start = heapq.heappop(free_at)
        heapq.heappush(free_at, start + need)
    return max(free_at)


def report(count: int = 2_000, slots: int = 32) -> str:
    tokens = lengths(count)
    rows = [f"{count:,} answers, mean {sum(tokens) / count:.0f} tokens, "
            f"{slots} slots", "", "batching      steps   slots in use"]
    for name, rule in (("static", static), ("continuous", continuous)):
        steps = rule(tokens, slots)
        busy = sum(tokens) / (steps * slots)
        rows.append(f"{name:<11}{steps:>8,}   {busy:>11.0%}")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    print(report(), end="")
