"""ROI model for the carrier message tool in Chapter 15.

All numbers belong to an invented company. Run this file to print
the base case, the sensitivity table and the break-even points.
"""
from collections.abc import Callable
from dataclasses import dataclass, replace


# [region inputs]
@dataclass(frozen=True)
class Case:
    messages_per_day: float = 600
    days_per_year: float = 250
    manual_min: float = 4.0         # minutes to handle one by hand
    review_min: float = 1.0         # minutes to check one draft
    coverage: float = 0.85          # share where the tool gives a draft
    manual_error: float = 0.005     # wrong entries today
    tool_error: float = 0.010       # wrong entries that pass the review
    cost_per_error: float = 40.0    # EUR
    hourly_cost: float = 45.0       # EUR, salary plus all side costs
    adoption: float = 0.80          # share of drafts people really use
    run_cost: float = 48_000.0      # EUR per year
    build_cost: float = 150_000.0   # EUR, one time
    weeks_to_full_use: float = 20   # 9 build, 6 pilot, 5 roll-out
# [end inputs]


# [region model]
def yearly_saving(c: Case) -> float:
    """EUR of working time saved per year if everybody uses the tool."""
    new_min = c.coverage * c.review_min + (1 - c.coverage) * c.manual_min
    saved_min = (c.manual_min - new_min) * c.messages_per_day
    return saved_min / 60 * c.days_per_year * c.hourly_cost


def yearly_extra_errors(c: Case) -> float:
    """EUR per year for errors the tool adds, compared with today."""
    more = c.coverage * (c.tool_error - c.manual_error)
    yearly_messages = c.messages_per_day * c.days_per_year
    return more * yearly_messages * c.cost_per_error


def yearly_net(c: Case) -> float:
    gain = yearly_saving(c) - yearly_extra_errors(c)
    return c.adoption * gain - c.run_cost


def years_of_use(c: Case, months: float) -> float:
    """Full use in years, if the project started `months` ago."""
    return max(0.0, months / 12 - c.weeks_to_full_use / 52)


def payback_months(c: Case) -> float | None:
    """Months from project start until all is paid. None means never."""
    net = yearly_net(c)
    if net <= 0:
        return None
    return (c.weeks_to_full_use / 52 + c.build_cost / net) * 12


def result_after(c: Case, months: float) -> float:
    return years_of_use(c, months) * yearly_net(c) - c.build_cost


def roi(c: Case, months: float) -> float:
    """(benefit - all cost) / all cost, counted from project start."""
    cost = c.build_cost + years_of_use(c, months) * c.run_cost
    return result_after(c, months) / cost
# [end model]


SENSITIVITY: list[tuple[str, str, float, float]] = [
    ("Review minutes", "review_min", 2.0, 0.5),
    ("Coverage", "coverage", 0.60, 0.95),
    ("Adoption", "adoption", 0.50, 0.95),
    ("Hourly cost (EUR)", "hourly_cost", 32.0, 55.0),
    ("Errors after review", "tool_error", 0.03, 0.005),
    ("Cost per error (EUR)", "cost_per_error", 100.0, 20.0),
    ("Messages per day", "messages_per_day", 450.0, 750.0),
    ("Build cost (EUR)", "build_cost", 225_000.0, 120_000.0),
]


# The worst pilot result that still means "Go" (see the pilot plan).
GO_LIMITS = Case(review_min=1.5, adoption=0.70, tool_error=0.015)


def break_even(field: str, low: float, high: float, base: Case) -> float:
    """Value of one input where the yearly net result is zero."""
    def net(value: float) -> float:
        return yearly_net(replace(base, **{field: value}))

    return bisect(net, low, high)


def bisect(f: Callable[[float], float], low: float, high: float) -> float:
    if f(low) * f(high) > 0:
        raise ValueError("no sign change between low and high")
    for _ in range(100):
        mid = (low + high) / 2
        if f(low) * f(mid) <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2


def months_text(c: Case) -> str:
    m = payback_months(c)
    return "never" if m is None else f"{m:.0f} months"


def show(field: str, value: float) -> str:
    if field in ("coverage", "adoption", "tool_error"):
        return f"{value:.1%}" if value < 0.1 else f"{value:.0%}"
    return f"{value:,.0f}" if value >= 100 else f"{value:g}"


def base_report(c: Case) -> str:
    rows = [
        ("Time value saved, everybody uses it", yearly_saving(c)),
        ("Cost of extra errors", -yearly_extra_errors(c)),
        ("Left when 80% of drafts are used",
         c.adoption * (yearly_saving(c) - yearly_extra_errors(c))),
        ("Running cost", -c.run_cost),
        ("Net result per year", yearly_net(c)),
        ("Build cost, one time", -c.build_cost),
    ]
    lines = [f"{name:<38}{value:>12,.0f} EUR" for name, value in rows]
    after_use = replace(c, weeks_to_full_use=0)
    for name, text in [
        ("Payback, counted from full use", months_text(after_use)),
        ("Payback, counted from project start", months_text(c)),
        ("Result 12 months after start",
         f"{result_after(c, 12):,.0f} EUR"),
        ("Result 36 months after start",
         f"{result_after(c, 36):,.0f} EUR"),
        ("ROI 36 months after start", f"{roi(c, 36):.0%}"),
    ]:
        lines.append(f"{name:<38}{text:>16}")
    return "\n".join(lines)


def sensitivity_report(base: Case) -> str:
    head = (f"{'Input':<22}{'Worse':>9}{'Net/year':>10}{'Payback':>11}"
            f"{'Better':>10}{'Net/year':>10}")
    lines = [head, "-" * len(head)]
    for label, field, bad, good in SENSITIVITY:
        low = replace(base, **{field: bad})
        high = replace(base, **{field: good})
        lines.append(
            f"{label:<22}{show(field, bad):>9}{yearly_net(low):>10,.0f}"
            f"{months_text(low):>11}{show(field, good):>10}"
            f"{yearly_net(high):>10,.0f}")
    for label, c in [
        ("2 min AND 50% use", replace(base, review_min=2.0, adoption=0.5)),
        ("At the Go limits", GO_LIMITS),
        ("Base case", base),
    ]:
        lines.append(f"{label:<22}{'':>9}{yearly_net(c):>10,.0f}"
                     f"{months_text(c):>11}")
    return "\n".join(lines)


if __name__ == "__main__":
    from pathlib import Path

    base = Case()
    here = Path(__file__).parent
    (here / "out_base.txt").write_text(base_report(base) + "\n")
    (here / "out_sensitivity.txt").write_text(
        sensitivity_report(base) + "\n")
    print(base_report(base))
    print()
    print(sensitivity_report(base))
    print()
    print("break-even review minutes",
          round(break_even("review_min", 0, 4, base), 2))
    print("break-even adoption",
          round(break_even("adoption", 0, 1, base), 3))
    print("break-even tool error",
          round(break_even("tool_error", 0, 0.2, base), 4))
    print("break-even coverage",
          round(break_even("coverage", 0, 1, base), 3))
