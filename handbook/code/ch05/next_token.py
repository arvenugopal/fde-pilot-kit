"""A tiny next-token model. It counts which word follows which word."""
from collections import Counter, defaultdict
from math import log

CORPUS = [
    "the pump is broken <end>",
    "the pump is loud <end>",
    "the pump is broken <end>",
    "the filter is broken <end>",
]


# [region train]
def train(lines: list[str]) -> dict[str, dict[str, float]]:
    """For each token: the probability of every possible next token."""
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for line in lines:
        tokens = line.split()
        for current, following in zip(tokens, tokens[1:]):
            counts[current][following] += 1
    return {t: {n: c / sum(nexts.values()) for n, c in nexts.items()}
            for t, nexts in counts.items()}


def generate(model: dict[str, dict[str, float]], prompt: str,
             max_tokens: int = 10) -> str:
    """Pick the most likely next token, add it, repeat."""
    tokens = prompt.split()
    for _ in range(max_tokens):
        options = model.get(tokens[-1]) if tokens else None
        if not options:
            break                        # unknown token: no prediction
        best = max(options, key=options.get)
        if best == "<end>":
            break
        tokens.append(best)
    return " ".join(tokens)
# [end train]


def loss(probability_of_right_token: float) -> float:
    """The training loss for one token: minus the natural logarithm."""
    return -log(probability_of_right_token)


def main() -> None:
    model = train(CORPUS)
    print("after 'the':", model["the"])
    print("after 'is': ", model["is"])
    print("generate:   ", generate(model, "the filter"))
    for p in (0.9, 0.5, 0.01):
        print(f"right token had probability {p}: loss {loss(p):.2f}")


if __name__ == "__main__":
    main()
