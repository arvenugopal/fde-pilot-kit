import random

import pytest

from ch19_delivery_pay import (DAY, Delivery, PayBook, Peak, Report, Tariff,
                               merge, pay_for_active_time, pay_per_delivery)


def test_stage1_and_2():
    # [region test12]
    trips = [Delivery("d1", "omar", 690, 720),       # 11:30 to 12:00
             Delivery("d2", "omar", 710, 740),       # 11:50 to 12:20
             Delivery("d3", "lena", 700, 701)]
    assert pay_per_delivery(trips, 30) == {"omar": 1800, "lena": 30}
    assert pay_for_active_time(trips, 30) == {"omar": 1500, "lena": 30}
    assert merge([(5, 9), (1, 3), (3, 4), (6, 7)]) == [(1, 4), (5, 9)]
    # [end test12]
    assert pay_per_delivery([], 30) == pay_for_active_time([], 30) == {}
    for end in (5, 4):
        with pytest.raises(ValueError):
            Delivery("x", "omar", 5, end)


def test_stage3():
    # [region test3]
    lunch = Peak(720, 780, 150)                      # 12:00 to 13:00
    tariff = Tariff(30, [lunch])
    # 30 normal minutes and 20 minutes at 150 percent
    assert tariff.pay([(690, 720), (710, 740)]) == 30 * 30 + 20 * 45
    assert tariff.pay([]) == 0
    # From day 0, 23:50 to day 1, 12:10: 730 + 10 minutes at 150
    assert tariff.pay([(1430, DAY + 730)]) == 730 * 30 + 10 * 45
    # 3 minutes at 49.5 cents are 148.5 cents, so we pay 149.
    # If you round each minute, you get 3 * 50 = 150.
    assert Tariff(33, [lunch]).pay([(720, 723)]) == 149
    # [end test3]


def test_stage4():
    # [region test4]
    book = PayBook(Tariff(30, [Peak(720, 780, 150)]))
    book.record(Report(Delivery("d1", "omar", 690, 720), version=1))
    book.record(Report(Delivery("d2", "omar", 710, 740), version=1))
    assert book.settle() == {"omar": 1800}
    assert book.settle() == {}                       # nothing is new

    fix = Report(Delivery("d2", "omar", 710, 730), version=3)
    book.record(fix)
    book.record(fix)                                 # sent twice
    book.record(Report(Delivery("d2", "omar", 0, 999), version=2))
    assert book.settle() == {"omar": -450}           # 10 min at 45

    book.record(Report(Delivery("d1", "lena", 690, 720), version=2))
    assert book.settle() == {"lena": 900, "omar": -600}
    # [end test4]


def slow_pay(spans, cents, peaks):
    """Look at each single minute."""
    minutes = {m for start, end in spans for m in range(start, end)}
    total = 0
    for m in minutes:
        now = [p.percent for p in peaks if p.start <= m % DAY < p.end]
        total += max(now) if now else 100
    hundredths = total * cents
    return hundredths // 100 + (1 if hundredths % 100 >= 50 else 0)


def random_peaks(rng):
    peaks = []
    for _ in range(rng.randint(0, 3)):
        a, b = sorted(rng.sample(range(DAY + 1), 2))
        peaks.append(Peak(a, b, rng.choice([80, 125, 150, 199])))
    return peaks


def test_random_against_minute_by_minute():
    for seed in range(200):
        rng = random.Random(seed)
        peaks, cents = random_peaks(rng), rng.randint(1, 60)
        trips = []
        for n in range(rng.randint(0, 12)):
            start = rng.randint(0, 3 * DAY)
            trips.append(Delivery(str(n), rng.choice("ab"), start,
                                  start + rng.randint(1, 600)))
        tariff = Tariff(cents, peaks)
        no_peaks = pay_for_active_time(trips, cents)
        for driver in "ab":
            spans = [(t.start, t.end) for t in trips if t.driver == driver]
            assert tariff.pay(spans) == slow_pay(spans, cents, peaks)
            assert no_peaks.get(driver, 0) == slow_pay(spans, cents, [])


def test_paybook_random():
    """After each settle, the sum of payments must be the true pay."""
    for seed in range(100):
        rng = random.Random(seed)
        peaks, cents = random_peaks(rng), rng.randint(1, 60)
        book = PayBook(Tariff(cents, peaks))
        reports, versions = [], {}
        for _ in range(30):
            name = rng.choice("pqrs")
            versions[name] = versions.get(name, 0) + 1
            start = rng.randint(0, 2 * DAY)
            trip = Delivery(name, rng.choice("ab"), start,
                            start + rng.randint(1, 300))
            reports.append(Report(trip, versions[name],
                                  rng.random() < 0.2))
        rng.shuffle(reports)
        reports += rng.sample(reports, 5)           # some come twice
        paid, seen = {"a": 0, "b": 0}, []
        for report in reports:
            book.record(report)
            seen.append(report)
            if rng.random() < 0.4:
                for driver, cents_now in book.settle().items():
                    paid[driver] += cents_now
                best = {}
                for r in seen:
                    key = r.delivery.delivery_id
                    if key not in best or r.version > best[key].version:
                        best[key] = r
                for driver in "ab":
                    spans = [(r.delivery.start, r.delivery.end)
                             for r in best.values() if not r.cancelled
                             and r.delivery.driver == driver]
                    assert paid[driver] == slow_pay(spans, cents, peaks)
