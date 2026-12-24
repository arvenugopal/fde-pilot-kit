"""Checks every calculation in Chapter 18."""
from math import sqrt


def wilson(hits: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% range for a success rate, good for small samples."""
    p = hits / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    half = half / (1 + z * z / n)
    return centre - half, centre + half


def minutes(whole: int, seconds: int) -> float:
    """The Copilot study prints times as MM:SS."""
    return whole + seconds / 60


if __name__ == "__main__":
    # BMW lesson: 85 percent on 20 cases and on 200 cases (our sizes)
    print("17 of 20:", [round(x, 3) for x in wilson(17, 20)])
    print("170 of 200:", [round(x, 3) for x in wilson(170, 200)])
    # Tax pilot: throughput index 100 -> 150 at the same capacity
    print("time per return falls by", round(1 - 100 / 150, 3))
    # Voice: six steps, each right in 98 percent of cases
    print("0.98^6 =", round(0.98 ** 6, 3))
    # Novo style exercise: 10 weeks draft + 8 weeks review (invented)
    print("whole process falls by", round(10 / 18, 3))
    # Mammography: interval cancers 82 against 93
    print("82 vs 93:", round(1 - 82 / 93, 3))
    # NHS platform
    print("cost by March 2029 vs plan:", round(570 / 163, 2))
    print("trusts with a core module:", round(78 / 118, 3))
    print("theatre tool vs plan:", round(40 / 89, 3))
    # UK Copilot study, observed tasks (minutes)
    print("report:", round(minutes(12, 37)), "not", round(minutes(41, 34)))
    print("slides faster by", round(minutes(18, 30) - minutes(10, 47), 1))
    print("Excel:", round(minutes(25, 1)), "not", round(minutes(20, 33)))
    # Air Canada order
    print("total:", round(650.88 + 36.14 + 125, 2))
    # CBA exercise (invented): bot line and comparison line
    print("bot line:", (9000 - 10000) / 10000,
          "other line:", (4600 - 5000) / 5000)
