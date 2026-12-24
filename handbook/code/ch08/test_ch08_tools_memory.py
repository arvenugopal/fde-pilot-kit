import asyncio
from datetime import datetime

import pytest

import tool_design as td
from agent_loop import ToolProblem, check_args
from memory_store import Fact, FactStore


@pytest.fixture(autouse=True)
def orders():
    td.ORDERS.clear()
    for i in range(7):
        td.ORDERS[f"A-{i}"] = {"email": "ü@x.example", "item": f"lamp {i}",
                               "status": "open"}
    td.ORDERS["A-9"] = {"email": "b@x.example", "item": "desk",
                        "status": "shipped"}


def run(coroutine):
    return asyncio.run(coroutine)


def test_search_is_small_and_says_that_more_exists():
    out = run(td.search_orders(" Ü@x.example "))
    assert len(out["orders"]) == 5 and out["total"] == 7 and out["hint"]
    assert set(out["orders"][0]) == {"order_id", "item", "status"}
    out = run(td.search_orders("ü@x.example", limit=7))
    assert "hint" not in out
    assert run(td.search_orders("nobody"))["orders"] == []
    for bad in (0, 21, -1):
        with pytest.raises(ToolProblem):
            run(td.search_orders("x", limit=bad))
    check_args(td.SEARCH_ORDERS.schema, {"customer_email": "a"})
    with pytest.raises(ToolProblem, match="one of"):
        check_args(td.SEARCH_ORDERS.schema,
                   {"customer_email": "a", "status": "lost"})


def test_cancel_twice_is_safe():
    assert run(td.cancel_order("A-1"))["changed_now"] is True
    assert run(td.cancel_order("A-1"))["changed_now"] is False
    with pytest.raises(ToolProblem, match="return"):
        run(td.cancel_order("A-9"))
    with pytest.raises(ToolProblem, match="search_orders"):
        run(td.cancel_order("A-77"))


def at(text):
    return datetime.fromisoformat(text)


NOW = at("2026-12-23T12:00+00:00")


def fact(value, said_at, user="ana", **more):
    return Fact(user, "city", value, "chat 1", at(said_at), **more)


def test_newest_statement_wins_even_if_it_arrives_first():
    store = FactStore()
    store.remember(fact("Dresden", "2026-12-20T10:00+00:00"))
    store.remember(fact("Mannheim", "2024-05-01T10:00+00:00"))  # old mail
    store.remember(fact("Dresden", "2026-12-20T10:00+00:00"))   # twice
    assert store.current("ana", "city", NOW).value == "Dresden"
    assert [f.value for f in store.history("ana", "city")] == [
        "Mannheim", "Dresden"]


def test_two_statements_on_the_same_day():
    store = FactStore()
    store.remember(fact("Leipzig", "2026-12-20T16:00+00:00"))
    store.remember(fact("Dresden", "2026-12-20T09:00+00:00"))
    assert store.current("ana", "city", NOW).value == "Leipzig"


def test_time_zones_are_compared_correctly():
    store = FactStore()
    store.remember(fact("new", "2026-12-20T16:30+00:00"))
    store.remember(fact("old", "2026-12-20T17:00+01:00"))   # 16:00 UTC
    assert store.current("ana", "city", NOW).value == "new"


def test_expired_fact_does_not_bring_the_old_value_back():
    store = FactStore()
    store.remember(fact("Mannheim", "2024-05-01T10:00+00:00"))
    store.remember(fact("Hotel", "2026-12-20T10:00+00:00",
                        expires_at=at("2026-12-22T00:00+00:00")))
    before = at("2026-12-21T23:59+00:00")
    assert store.current("ana", "city", before).value == "Hotel"
    assert store.current("ana", "city", NOW) is None


def test_users_are_separate_and_can_be_deleted():
    store = FactStore()
    store.remember(fact("Dresden", "2026-12-20T10:00+00:00"))
    store.remember(fact("Oslo", "2026-12-20T10:00+00:00", user="ben"))
    store.forget_user("ana")
    assert store.current("ana", "city", NOW) is None
    assert store.history("ana", "city") == []
    assert store.current("ben", "city", NOW).value == "Oslo"
