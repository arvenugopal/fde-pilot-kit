"""Fast tests without a framework."""
import random


def merge_counts(a: dict[str, int], b: dict[str, int]) -> dict[str, int]:
    """The function that we want to test."""
    return {key: a.get(key, 0) + b.get(key, 0) for key in a | b}


# [region helper]
def check(name: str, got: object, want: object) -> None:
    mark = "ok  " if got == want else "FAIL"
    print(mark, name, "" if got == want else f"got {got!r}, want {want!r}")
# [end helper]


def run_checks() -> None:
    check("normal", merge_counts({"a": 1}, {"a": 2, "b": 3}),
          {"a": 3, "b": 3})
    check("empty", merge_counts({}, {}), {})
    for seed in range(500):
        rng = random.Random(seed)
        words = rng.choices("abc", k=rng.randint(0, 8))
        cut = rng.randint(0, len(words))
        slow = {w: words.count(w) for w in words}     # simple and slow
        left, right = words[:cut], words[cut:]
        fast = merge_counts({w: left.count(w) for w in left},
                            {w: right.count(w) for w in right})
        assert fast == slow, f"seed {seed}: {words} cut at {cut}"
    print("ok   500 random cases")


if __name__ == "__main__":
    run_checks()
