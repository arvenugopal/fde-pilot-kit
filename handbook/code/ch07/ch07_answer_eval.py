"""Scores answers after a judge (person or model) marked the claims."""
from dataclasses import dataclass


# [region summary]
@dataclass(frozen=True)
class Judged:
    answerable: bool       # do our documents contain the answer?
    refused: bool          # the system said "I do not know"
    correct: bool          # agrees with the reference answer
    claims: int = 0        # facts stated in the answer
    supported: int = 0     # facts backed by the given sources


def share(part: int, whole: int) -> float | None:
    return part / whole if whole else None


def summary(rows: list[Judged]) -> dict[str, float | None]:
    can = [r for r in rows if r.answerable]
    cannot = [r for r in rows if not r.answerable]
    answered = [r for r in rows if not r.refused]
    return {
        "correct (answerable)":
            share(sum(r.correct and not r.refused for r in can),
                  len(can)),
        "refused by mistake":
            share(sum(r.refused for r in can), len(can)),
        "invented an answer":
            share(sum(not r.refused for r in cannot), len(cannot)),
        "faithfulness (claims)":
            share(sum(r.supported for r in answered),
                  sum(r.claims for r in answered)),
        "answers fully faithful":
            share(sum(r.supported == r.claims for r in answered),
                  len(answered)),
    }
# [end summary]


EXAMPLE = (
    [Judged(True, False, True, 3, 3)] * 6       # good answers
    + [Judged(True, False, True, 4, 3)]         # right, plus an extra
    + [Judged(True, False, False, 2, 2)]        # faithful, but wrong
    + [Judged(True, True, False)]               # refused by mistake
    + [Judged(True, False, False, 3, 1)]        # made up
    + [Judged(False, True, False)] * 4          # correctly refused
    + [Judged(False, False, False, 2, 0)]       # invented
)

if __name__ == "__main__":
    print(len(EXAMPLE), "questions, 10 with an answer in the documents")
    for name, value in summary(EXAMPLE).items():
        print(f"{name:<24}{value:>6.0%}")
