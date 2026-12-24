"""Temperature and top-p on a small list of candidate tokens."""
from math import exp

SCORES = {"broken": 4.0, "loud": 3.0, "hot": 2.0, "purple": 0.0}


# [region sampling]
def probabilities(scores: dict[str, float],
                  temperature: float) -> dict[str, float]:
    """Softmax with temperature. 0 means: always the best token."""
    if temperature < 0:
        raise ValueError("temperature must not be negative")
    best = max(scores, key=scores.get)
    if temperature == 0:
        return {t: 1.0 if t == best else 0.0 for t in scores}
    top = scores[best]
    e = {t: exp((s - top) / temperature) for t, s in scores.items()}
    total = sum(e.values())
    return {t: x / total for t, x in e.items()}


def top_p(probs: dict[str, float], p: float) -> dict[str, float]:
    """Keep the likeliest tokens until they reach p. Drop the rest."""
    kept: dict[str, float] = {}
    for token in sorted(probs, key=probs.get, reverse=True):
        kept[token] = probs[token]
        if sum(kept.values()) >= p:
            break
    total = sum(kept.values())
    return {t: x / total for t, x in kept.items()}
# [end sampling]


def main() -> None:
    print(f"{'':<18}" + "".join(f"{t:>9}" for t in SCORES))
    print(f"{'score':<18}" + "".join(f"{s:>9.1f}"
                                     for s in SCORES.values()))
    for temp in (0.0, 0.5, 1.0, 2.0):
        probs = probabilities(SCORES, temp)
        print(f"{f'temperature {temp}':<18}"
              + "".join(f"{x:>9.1%}" for x in probs.values()))
    kept = top_p(probabilities(SCORES, 1.0), 0.9)
    print(f"{'T 1.0, top-p 0.9':<18}"
          + "".join(f"{kept.get(t, 0):>9.1%}" for t in SCORES))


if __name__ == "__main__":
    main()
