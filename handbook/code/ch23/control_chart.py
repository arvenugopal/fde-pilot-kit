"""Case 9: the smallest useful process alarm."""
from math import isnan


# [region chart]
def first_alarm(values: list[float], mean: float,
                sigma: float) -> tuple[int, int] | None:
    """(index, rule) of the first point that breaks a rule.

    Rule 0: the value is missing (NaN), for example a dead sensor.
    Rule 1: more than 3 sigma away from the mean.
    Rule 2: the 8th point in a row on the same side of the mean.
    """
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    side, run = 0, 0
    for i, value in enumerate(values):
        if isnan(value):
            return i, 0
        if abs(value - mean) > 3 * sigma:
            return i, 1
        new_side = (value > mean) - (value < mean)
        if new_side == 0:
            run = 0
        elif new_side == side:
            run += 1
        else:
            run = 1
        side = new_side
        if run == 8:
            return i, 2
    return None
# [end chart]


if __name__ == "__main__":
    normal = [700, 702, 699, 701, 698, 700, 703, 697]
    drift = normal + [701, 702, 703, 703, 704, 705, 706, 707]
    jump = normal + [701, 712]
    for name, data in [("normal", normal), ("drift", drift),
                       ("jump", jump)]:
        print(f"{name}: (point, rule) =",
              first_alarm(data, mean=700, sigma=3))
