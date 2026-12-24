import itertools
import sqlite3
from datetime import datetime, timezone

import pytest

from safe_writeback import SCHEMA, ChangeService, FakeErp

ORDER, FIELD, MINE = "0004500123", "requested_date", {"C-1"}
NOW = int(datetime(2026, 12, 16, 12, tzinfo=timezone.utc).timestamp())


@pytest.fixture
def svc():
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    ticks = itertools.count(NOW)
    return ChangeService(db, FakeErp(), lambda: next(ticks))


def propose(svc, value="2026-12-22"):
    return svc.propose(ORDER, FIELD, value, "customer asked", "agent",
                       MINE)


def test_happy_path_and_audit(svc):
    got = propose(svc)
    assert got["preview"] == (
        "0004500123 requested_date: '2026-12-18' -> '2026-12-22'")
    assert svc.erp.writes == 0                     # a dry run so far
    assert svc.execute(got["change_id"]) == "proposed"
    assert svc.erp.writes == 0                     # not without approval
    svc.approve(got["change_id"], "lena")
    assert svc.execute(got["change_id"]) == "done"
    assert svc.execute(got["change_id"]) == "done"
    assert svc.erp.writes == 1
    log = svc.db.execute("SELECT actor, event FROM audit").fetchall()
    assert log == [("agent", "proposed"), ("lena", "approved"),
                   ("system", "running"), ("system", "done")]


def test_forbidden_field_and_self_approval(svc):
    with pytest.raises(PermissionError):
        svc.propose(ORDER, "price", "1", "x", "agent", MINE)
    with pytest.raises(PermissionError):
        svc.approve(propose(svc)["change_id"], "agent")


def test_double_approval_and_unknown_id(svc):
    cid = propose(svc)["change_id"]
    svc.approve(cid, "lena")
    with pytest.raises(ValueError):
        svc.approve(cid, "omar")
    with pytest.raises(KeyError):
        svc.execute(99)


def test_no_change(svc):
    assert propose(svc, "2026-12-18")["status"] == "no_change"


def test_somebody_edited_in_between(svc):
    cid = propose(svc)["change_id"]
    svc.approve(cid, "lena")
    svc.erp.write(ORDER, FIELD, "2027-01-05", if_version=1)
    assert svc.execute(cid) == "conflict"      # we know: never sent
    assert svc.erp.read(ORDER, FIELD) == ("2027-01-05", 2)


@pytest.mark.parametrize("lost", ["lose_answer", "lose_request"])
def test_timeout_then_second_try_writes_once(svc, lost):
    cid = propose(svc)["change_id"]
    svc.approve(cid, "lena")
    setattr(svc.erp, lost, True)
    assert svc.execute(cid) == "running"
    assert svc.execute(cid) == "done"
    assert svc.erp.writes == 1
    assert svc.erp.read(ORDER, FIELD) == ("2026-12-22", 2)


def test_undo_is_a_new_proposal(svc):
    cid = propose(svc)["change_id"]
    with pytest.raises(ValueError):
        svc.undo(cid, "lena", MINE)                      # nothing done yet
    svc.approve(cid, "lena")
    svc.execute(cid)
    back = svc.undo(cid, "lena", MINE)
    svc.approve(back["change_id"], "omar")
    assert svc.execute(back["change_id"]) == "done"
    assert svc.erp.read(ORDER, FIELD) == ("2026-12-18", 3)


def test_undo_refused_when_value_changed_since(svc):
    cid = propose(svc)["change_id"]
    svc.approve(cid, "lena")
    svc.execute(cid)
    svc.erp.write(ORDER, FIELD, "2027-01-05", if_version=2)
    with pytest.raises(ValueError):
        svc.undo(cid, "lena", MINE)


@pytest.mark.parametrize("value,want", [("2026-12-22", "done"),
                                        ("2027-02-02", "unknown")])
def test_write_happens_between_our_read_and_our_write(svc, value, want):
    cid = propose(svc)["change_id"]
    svc.approve(cid, "lena")
    real_write = svc.erp.write

    def slow_write(order_no, field, new, if_version):
        svc.erp.write = real_write
        real_write(order_no, field, value, if_version)   # other worker
        real_write(order_no, field, new, if_version)     # then we

    svc.erp.write = slow_write
    assert svc.execute(cid) == want
    assert svc.erp.writes == 1


def test_other_customers_orders_are_hidden(svc):
    for order in ("0004500124", "999", ""):
        assert svc.propose(order, "delivery_note", "x", "r", "agent",
                           MINE) == {"status": "not_found"}
    assert svc.propose(ORDER, FIELD, "2026-12-22", "r", "agent",
                       set()) == {"status": "not_found"}
    assert svc.db.execute("SELECT count(*) FROM change").fetchone() == (0,)


@pytest.mark.parametrize("value", ["banana", "", "1900-01-01",
                                   "2026-12-15", "2027-06-15", "20261222",
                                   "2026-02-30"])
def test_bad_dates_are_refused(svc, value):
    assert propose(svc, value)["status"] == "invalid"


@pytest.mark.parametrize("value", ["2026-12-16", "2027-06-14"])
def test_first_and_last_allowed_day(svc, value):
    assert propose(svc, value)["status"] == "proposed"


def test_note_length_and_empty_approver(svc):
    long = svc.propose(ORDER, "delivery_note", "x" * 201, "r", "agent",
                       MINE)
    assert long["status"] == "invalid"
    with pytest.raises(PermissionError):
        svc.approve(propose(svc)["change_id"], "")


def test_lost_answer_then_a_person_edits(svc):
    """Our write arrived once. We must not say that it never happened."""
    cid = propose(svc)["change_id"]
    svc.approve(cid, "lena")
    svc.erp.lose_answer = True
    assert svc.execute(cid) == "running"
    svc.erp.write(ORDER, FIELD, "2027-02-02", if_version=2)
    assert svc.execute(cid) == "unknown"
    assert svc.db.execute("SELECT event FROM audit"
                          " ORDER BY rowid DESC").fetchone() == ("unknown",)


def test_undo_may_restore_a_date_in_the_past(svc):
    cid = propose(svc)["change_id"]
    svc.approve(cid, "lena")
    svc.execute(cid)
    svc.clock = lambda: NOW + 5 * 86_400           # 21 December
    assert svc.undo(cid, "lena", {"C-2"}) == {"status": "not_found"}
    assert svc.undo(cid, "lena", MINE)["status"] == "proposed"
