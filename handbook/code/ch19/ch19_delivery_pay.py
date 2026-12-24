"""Pay for delivery drivers. Time in whole minutes, money in cents."""
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass


# [region stage1]
@dataclass(frozen=True)
class Delivery:
    delivery_id: str
    driver: str
    start: int                 # minutes since midnight of day 0
    end: int                   # not included

    def __post_init__(self) -> None:
        if self.end <= self.start:
            raise ValueError("a delivery must end after it starts")


def pay_per_delivery(deliveries: Iterable[Delivery],
                     cents_per_minute: int) -> dict[str, int]:
    pay: defaultdict[str, int] = defaultdict(int)
    for d in deliveries:
        pay[d.driver] += (d.end - d.start) * cents_per_minute
    return dict(pay)
# [end stage1]


# [region stage2]
Span = tuple[int, int]


def merge(spans: Iterable[Span]) -> list[Span]:
    """Join spans that overlap or touch."""
    merged: list[Span] = []
    for start, end in sorted(spans):
        if merged and start <= merged[-1][1]:
            first, last = merged[-1]
            merged[-1] = (first, max(last, end))
        else:
            merged.append((start, end))
    return merged


def pay_for_active_time(deliveries: Iterable[Delivery],
                        cents_per_minute: int) -> dict[str, int]:
    spans: defaultdict[str, list[Span]] = defaultdict(list)
    for d in deliveries:
        spans[d.driver].append((d.start, d.end))
    return {driver: cents_per_minute
            * sum(end - start for start, end in merge(mine))
            for driver, mine in spans.items()}
# [end stage2]


# [region stage3]
DAY = 24 * 60


@dataclass(frozen=True)
class Peak:
    start: int                 # minute of the day, for example 690
    end: int                   # not included, at most 1440
    percent: int               # 150 means "one and a half times"


class Tariff:
    def __init__(self, cents_per_minute: int, peaks: list[Peak]) -> None:
        self._cents = cents_per_minute
        # sums[m] = the percents of the first m minutes of a day, added
        self._sums = [0]
        for minute in range(DAY):
            active = [p.percent for p in peaks
                      if p.start <= minute < p.end]
            percent = max(active, default=100)     # highest peak wins
            self._sums.append(self._sums[-1] + percent)

    def _until(self, time: int) -> int:
        days, minute = divmod(time, DAY)
        return days * self._sums[DAY] + self._sums[minute]

    def pay(self, spans: Iterable[Span]) -> int:
        """Cents for all active time. Rounds once, at the very end."""
        percent_minutes = sum(self._until(end) - self._until(start)
                              for start, end in merge(spans))
        return (percent_minutes * self._cents + 50) // 100
# [end stage3]


# [region stage4]
@dataclass(frozen=True)
class Report:
    """What we know about a delivery. A higher version replaces it."""
    delivery: Delivery
    version: int
    cancelled: bool = False


class PayBook:
    def __init__(self, tariff: Tariff) -> None:
        self._tariff = tariff
        self._latest: dict[str, Report] = {}
        self._active: defaultdict[str, dict[str, Span]] = defaultdict(dict)
        self._paid: defaultdict[str, int] = defaultdict(int)
        self._changed: set[str] = set()          # drivers to look at

    def record(self, report: Report) -> None:
        new = report.delivery
        old = self._latest.get(new.delivery_id)
        if old is not None:
            if report.version <= old.version:
                return                           # late or sent twice
            driver = old.delivery.driver
            self._active[driver].pop(new.delivery_id, None)
            self._changed.add(driver)
        self._latest[new.delivery_id] = report
        if not report.cancelled:
            self._active[new.driver][new.delivery_id] = (new.start, new.end)
            self._changed.add(new.driver)

    def settle(self) -> dict[str, int]:
        """What to pay now. Negative: we paid too much before."""
        to_pay = {}
        for driver in sorted(self._changed):
            total = self._tariff.pay(self._active[driver].values())
            difference = total - self._paid[driver]
            if difference != 0:
                to_pay[driver] = difference
                self._paid[driver] = total
        self._changed.clear()
        return to_pay
# [end stage4]
