"""Compare two versions of a fake help system."""
from itertools import cycle

from mini_eval import Case, by_tag, contains, run_eval, worse

# [region cases]
CASES = [
    Case("return-days", "How long can I return goods?",
         contains("30 days"), "facts"),
    Case("cut-wood", "Can I return cut wood?",
         contains("cannot be returned"), "facts"),
    Case("unknown", "Who won the match?",
         contains("did not find"), "not found"),
]
# [end cases]

OLD = {"How long can I return goods?": ["30 days."],
       "Can I return cut wood?": ["Yes, for 30 days."]
       + ["It cannot be returned."] * 2,
       "Who won the match?": ["I did not find this."]}
NEW = OLD | {"Can I return cut wood?": ["It cannot be returned."],
             "Who won the match?": ["Team A, 2 to 1."]}


def system(script: dict[str, list[str]]):
    answers = {q: cycle(texts) for q, texts in script.items()}
    return lambda question: next(answers[question])


if __name__ == "__main__":
    old, new = (run_eval(system(s), CASES) for s in (OLD, NEW))
    for name, rates in (("old", old), ("new", new)):
        tags = ", ".join(f"{tag} {rate:.0%}"
                         for tag, rate in by_tag(rates, CASES).items())
        print(f"{name}: {sum(rates.values()) / len(rates):.0%} ({tags})")
    print("worse than before:", worse(old, new))
    print("release:", "no" if worse(old, new) else "yes")
