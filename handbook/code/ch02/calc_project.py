"""Checks every number of the invented Elbwerk Pumps project (Chapter 2)."""

EMAILS_PER_WEEK = 1200
MIN_BEFORE = 14          # average minutes of work per email
MIN_AFTER = 8            # average minutes with the assistant
HOURS_FULL_TIME = 35     # one full-time week

# Sample of 200 real emails
SAMPLE = {"serial number": 110, "no serial number": 60, "not a parts request": 30}
IN_SCOPE = 132           # emails about the three biggest pump series
USED = 0.85              # share of in-scope emails handled with the tool

# Test set of 150 emails
TEST = 150
FIRST_VERSION_RIGHT = 102
OLD_LIST_ERRORS = 21
SECOND_VERSION_RIGHT = 129
IN_TOP_THREE = 142
NOT_SURE = 18
NOT_SURE_BUT_RIGHT = 4


def hours_per_week(emails: float, minutes: float) -> float:
    return emails * minutes / 60


def results() -> dict[str, float]:
    in_scope_week = EMAILS_PER_WEEK * IN_SCOPE / 200
    shown = TEST - NOT_SURE
    shown_right = SECOND_VERSION_RIGHT - NOT_SURE_BUT_RIGHT
    return {
        "hours before": hours_per_week(EMAILS_PER_WEEK, MIN_BEFORE),
        "full-time people": hours_per_week(EMAILS_PER_WEEK, MIN_BEFORE)
        / HOURS_FULL_TIME,
        "share with serial": SAMPLE["serial number"] / 200,
        "share without serial": SAMPLE["no serial number"] / 200,
        "share other": SAMPLE["not a parts request"] / 200,
        "share in scope": IN_SCOPE / 200,
        "in scope per week": in_scope_week,
        "hours saved": hours_per_week(in_scope_week * USED,
                                      MIN_BEFORE - MIN_AFTER),
        "hours saved at 38% use": hours_per_week(in_scope_week * 0.38,
                                                 MIN_BEFORE - MIN_AFTER),
        "share of all hours": hours_per_week(in_scope_week * USED,
                                             MIN_BEFORE - MIN_AFTER)
        / hours_per_week(EMAILS_PER_WEEK, MIN_BEFORE),
        "average in scope": USED * MIN_AFTER + (1 - USED) * MIN_BEFORE,
        "first version": FIRST_VERSION_RIGHT / TEST,
        "first version wrong": TEST - FIRST_VERSION_RIGHT,
        "second version": SECOND_VERSION_RIGHT / TEST,
        "top three": IN_TOP_THREE / TEST,
        "shown": shown,
        "shown right": shown_right,
        "shown wrong": shown - shown_right,
        "right when shown": shown_right / shown,
    }


if __name__ == "__main__":
    for name, value in results().items():
        print(f"{name:24} {value:8.3f}")
