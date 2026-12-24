"""Every bug is shown twice: the symptom, then the correct result."""
import asyncio
import time
from datetime import UTC, date, datetime
from decimal import Decimal

import pandas as pd
import pytest

import bugs_broken as broken
import bugs_fixed as fixed
from jump_loop import run_fast


def test_1_default():
    assert broken.add_tag("a") == ["a"]
    assert broken.add_tag("b") == ["a", "b"]            # symptom
    assert fixed.add_tag("a") == ["a"] and fixed.add_tag("b") == ["b"]
    mine = ["x"]
    assert fixed.add_tag("y", mine) == ["x", "y"] and mine == ["x"]
    assert fixed.add_tag("y", []) == ["y"]


def test_2_closure():
    names = ["home", "cart", "help"]
    assert [b() for b in broken.make_buttons(names)] == ["open help"] * 3
    assert [b() for b in fixed.make_buttons(names)] == [
        "open home", "open cart", "open help"]


def test_3_copy():
    broken.config_for(["mail"])
    assert broken.config_for([])["tools"] == ["search", "mail"]
    fixed.config_for(["mail"])
    assert fixed.config_for([])["tools"] == ["search"]


def test_4_chunks():
    text = "abcdefghij"
    assert broken.chunks(text, 4, 1) == ["abcd", "defg"]     # hij is lost
    assert fixed.chunks(text, 4, 1) == ["abcd", "defg", "ghij"]
    assert broken.chunks("abcd", 4, 1) == []
    assert fixed.chunks("abcd", 4, 1) == ["abcd"]


def test_4_chunks_never_lose_or_repeat_text():
    for length in range(0, 40):
        text = "".join(chr(97 + n % 26) for n in range(length))
        for size in range(1, 12):
            for overlap in range(size):
                parts = fixed.chunks(text, size, overlap)
                joined = "".join(parts[:1] + [
                    part[overlap:] for part in parts[1:]])
                assert joined == text
                assert all(len(p) <= size for p in parts)
                assert all(len(p) > overlap for p in parts[1:])
    assert fixed.chunks("", 5, 2) == []
    with pytest.raises(ValueError):
        fixed.chunks("abc", 3, 3)


def test_5_money():
    assert round(sum(broken.split_bill(100.00, 3)), 2) == 99.99
    parts = fixed.split_bill(Decimal("100.00"), 3)
    assert parts == [Decimal("33.34"), Decimal("33.33"), Decimal("33.33")]
    for cents in range(0, 500, 7):
        for people in range(1, 9):
            total = Decimal(cents) / 100
            assert sum(fixed.split_bill(total, people)) == total
    with pytest.raises(ValueError):
        fixed.split_bill(Decimal("0.019"), 1)
    assert 0.1 + 0.2 != 0.3
    assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
    assert round(2.675, 2) == 2.67


def test_6_time_zone():
    late = datetime(2026, 7, 1, 22, 30, tzinfo=UTC)     # 00:30 in Berlin
    assert broken.orders_on(date(2026, 7, 2), [late]) == 0
    assert fixed.orders_on(date(2026, 7, 2), [late]) == 1
    winter = datetime(2026, 1, 1, 22, 30, tzinfo=UTC)   # 23:30 in Berlin
    assert fixed.orders_on(date(2026, 1, 1), [winter]) == 1
    with pytest.raises(ValueError):
        fixed.orders_on(date(2026, 7, 2), [datetime(2026, 7, 1)])


def test_7_blocking():
    texts = list("abcdefgh")

    def seconds(module) -> float:
        started = time.monotonic()
        assert asyncio.run(module.handle_all(texts)) == list("ABCDEFGH")
        return time.monotonic() - started

    assert seconds(broken) >= 0.4                       # 8 x 0.05, one by one
    assert seconds(fixed) < 0.4


def test_8_race():
    async def sold(shop) -> int:
        return sum(await asyncio.gather(*(shop.buy() for _ in range(5))))

    shop = broken.Shop(stock=1)
    assert run_fast(sold(shop)) == 5 and shop.stock == -4
    shop = fixed.Shop(stock=1)
    assert run_fast(sold(shop)) == 1 and shop.stock == 0


def test_8_failed_payment_gives_the_item_back():
    class NoMoney(fixed.Shop):
        async def pay(self):
            raise ConnectionError("payment failed")

    shop = NoMoney(stock=1)
    with pytest.raises(ConnectionError):
        run_fast(shop.buy())
    assert shop.stock == 1


ORDERS = pd.DataFrame({"customer_id": [1, 1, 2, 9],
                       "amount": [100, 50, 30, 20]})
CUSTOMERS = pd.DataFrame({"customer_id": [1, 1, 2],
                          "region": ["South", "South", "North"]})


def test_9_join():
    assert broken.revenue_by_region(ORDERS, CUSTOMERS) == {
        "North": 30, "South": 300}                      # 150 twice, 20 lost
    assert fixed.revenue_by_region(ORDERS, CUSTOMERS) == {
        "North": 30, "South": 150, "unknown": 20}
    conflict = pd.concat([CUSTOMERS, pd.DataFrame(
        {"customer_id": [2], "region": ["West"]})])
    with pytest.raises(pd.errors.MergeError):
        fixed.revenue_by_region(ORDERS, conflict)


def test_9_null_keys_match_each_other():
    left = pd.DataFrame({"k": [None, "a"], "x": [1, 2]})
    right = pd.DataFrame({"k": [None, "a"], "y": [3, 4]})
    assert len(left.merge(right, on="k")) == 2


def test_10_silent():
    records = [{"score": "0.5"}, {"score": "0,9"}, {"Score": "0.9"}]
    assert broken.average_score(records) == 0.5         # 2 of 3 are ignored
    with pytest.raises(ValueError, match="2 of 3 records are bad"):
        fixed.average_score(records)
    assert fixed.average_score([{"score": 1}] * 99 + [{}]) == 1
    assert fixed.average_score([]) is None
    assert fixed.average_score(iter([{"score": 2}])) == 2


def test_11_iterator():
    lines = ["ok", "ERROR x", "ok", "ok"]
    assert broken.share_of_errors(lines) == 0.25        # a list works
    assert broken.share_of_errors(iter(lines)) == 0.0   # a generator not
    assert fixed.share_of_errors(iter(lines)) == 0.25
    assert fixed.share_of_errors(iter([])) == 0.0


# Facts for the short table "more traps"
def test_more_traps():
    assert sorted(["9", "10", "2"]) == ["10", "2", "9"]
    numbers = [1, 2, 2, 3]
    for n in numbers:
        if n == 2:
            numbers.remove(n)
    assert numbers == [1, 2, 3]                         # one 2 is left
    counts = pd.Series([1, 2, None])
    assert counts.dtype == "float64"
    codes = pd.DataFrame({"zip": ["01067", "68159"]})
    left = codes.assign(zip=codes["zip"].astype(int))
    with pytest.raises(ValueError):                     # int against text
        left.merge(codes, on="zip")
    assert bool("False") is True


@pytest.mark.filterwarnings("ignore")
def test_chained_assignment_changes_nothing_in_pandas_3():
    table = pd.DataFrame({"x": [1, 2], "y": [0, 0]})
    table[table["x"] > 1]["y"] = 5
    assert table["y"].tolist() == [0, 0]
    table.loc[table["x"] > 1, "y"] = 5
    assert table["y"].tolist() == [0, 5]
