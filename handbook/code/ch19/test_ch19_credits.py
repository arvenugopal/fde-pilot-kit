import itertools
import random

import pytest

from ch19_credits import (ADD, ANY, SPEND, CreditAccount, CreditLedger,
                          ScopedAccount, ScopedLedger)


def test_stage1_example():
    # [region test1]
    account = CreditAccount()
    account.add(10, now=0, expires_at=100)
    account.add(5, now=0, expires_at=30)
    assert account.spend(8, now=10)          # 5 from the short grant,
    assert account.balance(now=10) == 7      # 3 from the long one
    assert account.balance(now=30) == 7      # nothing left to expire
    assert not account.spend(8, now=30)      # not enough: take nothing
    assert account.balance(now=99) == 7
    assert account.balance(now=100) == 0     # the end is not included
    # [end test1]


def test_stage1_errors():
    account = CreditAccount()
    for amount, expires in ((0, 5), (-1, 5), (5, 0), (5, -1)):
        with pytest.raises(ValueError):
            account.add(amount, 0, expires)
    with pytest.raises(ValueError):
        account.spend(0, 0)
    assert account.balance(5) == 0
    with pytest.raises(ValueError):
        account.balance(4)


class SlowAccount:
    """Spends one credit at a time and always scans all grants."""

    def __init__(self):
        self.grants = []                 # [expires_at, scope, left, start]

    def usable(self, now, scope):
        return [g for g in self.grants
                if g[3] <= now < g[0] and g[2] > 0 and g[1] in (scope, ANY)]

    def add(self, amount, now, expires_at, scope=ANY):
        self.grants.append([expires_at, scope, amount, now])

    def balance(self, now, scope="s"):
        return sum(g[2] for g in self.usable(now, scope))

    def spend(self, amount, now, scope="s"):
        if self.balance(now, scope) < amount:
            return False
        for _ in range(amount):
            first = min(self.usable(now, scope),
                        key=lambda g: (g[0], g[1] == ANY))
            first[2] -= 1
        return True


def test_stage1_random():
    for seed in range(300):
        rng, now = random.Random(seed), 0
        fast, slow = CreditAccount(), SlowAccount()
        for _ in range(80):
            now += rng.choice([0, 1, 3])
            amount = rng.randint(1, 9)
            if rng.random() < 0.5:
                end = now + rng.randint(1, 20)
                fast.add(amount, now, end)
                slow.add(amount, now, end)
            else:
                assert fast.spend(amount, now) == slow.spend(amount, now)
            assert fast.balance(now) == slow.balance(now)


def can_cover(grants, spends):
    """Try every possible split. True if all spends can be paid."""
    if not spends:
        return True
    amount, now, scope = spends[0]
    usable = [i for i, g in enumerate(grants)
              if g[3] <= now < g[0] and g[1] in (scope, ANY)]
    ranges = [range(min(amount, grants[i][2]) + 1) for i in usable]
    for split in itertools.product(*ranges):
        if sum(split) == amount:
            rest = [list(g) for g in grants]
            for i, used in zip(usable, split):
                rest[i][2] -= used
            if can_cover(rest, spends[1:]):
                return True
    return False


def test_soonest_expiry_first_is_the_best_rule_without_scopes():
    """If any split can pay for all spends, then our rule can too."""
    seen_yes = seen_no = 0
    for seed in range(1500):
        rng = random.Random(seed)
        grants = []
        for _ in range(rng.randint(1, 3)):
            start = rng.randint(0, 4)
            grants.append([start + rng.randint(1, 6), ANY,
                           rng.randint(1, 3), start])
        spends = sorted((rng.randint(0, 8), rng.randint(1, 3))
                        for _ in range(rng.randint(1, 4)))
        possible = can_cover(grants, [(a, t, "s") for t, a in spends])
        events = sorted([(g[3], ADD, g[2], g[0]) for g in grants]
                        + [(t, SPEND, a, 0) for t, a in spends])
        account, all_paid = CreditAccount(), True
        for at, kind, amount, end in events:
            if kind == ADD:
                account.add(amount, at, end)
            else:
                all_paid = account.spend(amount, at) and all_paid
        assert all_paid == possible
        seen_yes += possible
        seen_no += not possible
    assert seen_yes > 100 and seen_no > 100


def test_the_rule_does_not_promise_the_largest_total():
    """Paying an early request can leave less for a later one."""
    # The same requests, paid with another split at time 1.
    ours = CreditAccount()
    ours.add(1, 0, 5)                    # short
    ours.add(1, 0, 10)                   # long
    assert ours.spend(1, 1)              # our rule uses the short one
    ours.add(2, 6, 20)
    assert ours.spend(3, 6)              # paid: long + 2 new ones
    ours.add(5, 7, 8)
    assert not ours.spend(7, 7)          # only 5 left; paid 4 in all

    other = CreditAccount()              # used the long one at time 1
    other.add(1, 0, 5)
    other.add(2, 6, 20)
    assert not other.spend(3, 6)
    other.add(5, 7, 8)
    assert other.spend(7, 7)             # paid 1 + 7 = 8 in all


def test_a_tie_uses_the_older_grant_first():
    account = CreditAccount()
    account.add(5, 0, 50)
    account.add(5, 1, 50)
    assert account.spend(5, 2)
    assert [g.seq for g in account._heap] == [2]


# ---------- stage 2 ----------
def test_stage2_late_event_changes_the_past():
    # [region test2]
    ledger = CreditLedger()
    ledger.add("g1", 10, at=0, expires_at=100)
    ledger.spend("s1", 8, at=50)
    assert ledger.balance(at=60) == 2
    ledger.spend("s2", 5, at=20)             # late: it happened at 20
    assert ledger.balance(at=30) == 5
    assert ledger.balance(at=60) == 5        # now s1 does not fit
    assert ledger.refused(at=60) == ["s1"]
    ledger.add("g2", 4, at=40, expires_at=90)            # also late
    assert ledger.refused(at=60) == []
    assert ledger.balance(at=60) == 1
    ledger.spend("s2", 5, at=20)             # the same message again
    assert ledger.balance(at=60) == 1
    # [end test2]
    assert ledger.balance(at=-1) == 0
    with pytest.raises(ValueError):
        ledger.spend("s2", 6, at=20)


def test_stage2_same_time_add_first():
    ledger = CreditLedger()
    ledger.spend("a", 5, at=10)
    ledger.add("z", 5, at=10, expires_at=11)
    assert ledger.refused(at=10) == [] and ledger.balance(at=10) == 0


def random_events(rng, scopes=(ANY,)):
    events = []
    for number in range(rng.randint(0, 25)):
        at, amount = rng.randint(0, 20), rng.randint(1, 9)
        name = f"e{number:02}"
        if rng.random() < 0.5:
            end = at + rng.randint(1, 15)
            events.append((at, ADD, name, amount, end, rng.choice(scopes)))
        else:
            real = [s for s in scopes if s != ANY] or ["s"]
            events.append((at, SPEND, name, amount, 0, rng.choice(real)))
    return events


def test_stage2_any_arrival_order_gives_the_same_answer():
    # [region random2]
    for seed in range(300):
        rng = random.Random(seed)
        events = random_events(rng)      # (at, kind, id, amount, end, _)
        rng.shuffle(events)
        ledger = CreditLedger()
        for at, kind, name, amount, end, _ in events:
            if kind == ADD:
                ledger.add(name, amount, at, end)
            else:
                ledger.spend(name, amount, at)
        for now in range(0, 40, 3):
            slow, refused = SlowAccount(), []
            for at, kind, name, amount, end, _ in sorted(events):
                if at <= now and kind == ADD:
                    slow.add(amount, at, end)
                elif at <= now and not slow.spend(amount, at):
                    refused.append(name)
            assert ledger.balance(now) == slow.balance(now)
            assert ledger.refused(now) == refused
    # [end random2]


# ---------- stage 3 ----------
def test_stage3_scopes():
    # [region test3]
    account = ScopedAccount()
    account.add(10, now=0, expires_at=50)                  # for all
    account.add(10, now=0, expires_at=90, scope="image")
    assert account.balance(0, "image") == 20
    assert account.balance(0, "text") == 10
    assert account.spend(10, 1, "image")     # uses the general grant,
    assert account.balance(1, "text") == 0   # because it expires first
    assert not account.spend(1, 2, "text")
    # [end test3]


def test_stage3_tie_uses_the_narrow_scope_first():
    account = ScopedAccount()
    account.add(5, 0, 50)
    account.add(5, 0, 50, "image")
    assert account.spend(5, 1, "image")
    assert account.balance(1, "text") == 5


def test_stage3_needs_a_real_scope():
    account = ScopedAccount()
    account.add(5, 0, 50)
    for call in (lambda: account.balance(0, ANY),
                 lambda: account.spend(1, 0, ANY)):
        with pytest.raises(ValueError):
            call()


def test_with_scopes_the_rule_is_not_always_the_best():
    grants = [[50, ANY, 10, 0], [90, "image", 10, 0]]
    assert can_cover(grants, [(10, 1, "image"), (10, 2, "text")])


def test_stage3_random():
    for seed in range(300):
        rng = random.Random(seed)
        events = random_events(rng, (ANY, "image", "text"))
        rng.shuffle(events)
        ledger = ScopedLedger()
        for at, kind, name, amount, end, scope in events:
            if kind == ADD:
                ledger.add(name, amount, at, end, scope)
            else:
                ledger.spend(name, amount, at, scope)
        for now in range(0, 40, 3):
            slow, refused = SlowAccount(), []
            for at, kind, name, amount, end, scope in sorted(events):
                if at <= now and kind == ADD:
                    slow.add(amount, at, end, scope)
                elif at <= now and not slow.spend(amount, at, scope):
                    refused.append(name)
            assert ledger.replay(now)[1] == refused
            for scope in ("image", "text"):
                assert ledger.balance(now, scope) == slow.balance(now, scope)
