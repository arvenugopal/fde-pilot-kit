"""Choose the threshold with 400 labelled records (invented numbers)."""
import math

from extract_records import choices

# [region data]
# score of the group: (records, wrong records)
GROUPS = {0.95: (160, 2), 0.90: (80, 3), 0.80: (60, 6),
          0.60: (60, 15), 0.40: (40, 22)}
REVIEW, ERROR = 1.50, 20.00         # euros: 2 minutes of work, one mistake
# [end data]

LABELLED = [(score, i >= wrong) for score, (n, wrong) in GROUPS.items()
            for i in range(n)]


def wilson(wrong: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% range for a rate that was measured on n cases."""
    p, zz = wrong / n, z * z / n
    middle = p + zz / 2
    half = z * math.sqrt(p * (1 - p) / n + zz / (4 * n))
    return (middle - half) / (1 + zz), (middle + half) / (1 + zz)


if __name__ == "__main__":
    print("accept from  automatic  wrong  reviewed    cost")
    for c in sorted(choices(LABELLED, REVIEW, ERROR),
                    key=lambda c: -c.threshold):
        name = "nothing" if c.threshold == math.inf else f"{c.threshold}"
        print(f"{name:11}  {c.accepted:9}  {c.wrong:5}  "
              f"{len(LABELLED) - c.accepted:8}  {c.cost:6.2f}")
    print(f"\naccept a group if its error rate is below "
          f"{REVIEW / ERROR:.1%}")
    for score, (n, wrong) in GROUPS.items():
        low, high = wilson(wrong, n)
        print(f"score {score:.2f}: {wrong / n:6.2%} wrong "
              f"(95% range {low:.1%} to {high:.1%})")
