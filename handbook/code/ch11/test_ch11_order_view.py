import subprocess
import sys
from pathlib import Path

import pytest

from order_view import demo_db, find_customer, get_order, sap_key

NOW = 1_800_000_000


@pytest.mark.parametrize("raw,want", [
    ("4500123", "0004500123"), (" 0004500123 ", "0004500123"),
    ("", None), ("abc", None), ("12345678901", None), ("٤٥", None),
    ("1' OR '1'='1", None), ("-1", None)])
def test_sap_key(raw, want):
    assert sap_key(raw) == want


def test_other_customers_order_looks_like_a_missing_order():
    db = demo_db(NOW)
    hidden = get_order(db, "4500124", {"C-1"}, NOW)
    assert hidden == get_order(db, "999", {"C-1"}, NOW)
    assert hidden["found"] is False
    assert get_order(db, "4500124", {"C-2"}, NOW)["found"]


def test_unmapped_customer_is_not_shown():
    assert not get_order(demo_db(NOW), "4500125", {"C-1"}, NOW)["found"]
    assert not get_order(demo_db(NOW), "4500123", set(), NOW)["found"]


def test_two_shipments_and_stale_warning():
    got = get_order(demo_db(NOW), "4500123", {"C-1"}, NOW)
    assert [s["status"] for s in got["shipments"]] == [
        "delivered", "in_transit"]
    assert got["warnings"] == ["crm data is old (age: 95 min)"]


def test_missing_sync_run_is_a_warning():
    db = demo_db(NOW)
    db.execute("DELETE FROM sync_run WHERE system = 'postgres'")
    got = get_order(db, "4500123", {"C-1"}, NOW)
    assert "postgres data is old (age: unknown)" in got["warnings"]


NAMES = {"C-1": "Müller Maschinenbau GmbH", "C-3": "Mueller Logistik",
         "C-4": "Müller Secret AG"}


@pytest.mark.parametrize("text", ["Müller", "mueller", " MU\u0308LLER "])
def test_find_customer_never_guesses(text):
    got = find_customer(NAMES, {"C-1", "C-3"}, text)
    assert got == {"status": "ask_user", "not_shown": 0, "candidates": [
        ("C-1", "Müller Maschinenbau GmbH"), ("C-3", "Mueller Logistik")]}


def test_find_customer_one_none_and_many():
    allowed = {"C-1", "C-3"}
    assert find_customer(NAMES, allowed, "LOGISTIK")["status"] == "one"
    assert find_customer(NAMES, allowed, "secret")["status"] == "none"
    for text in ("", " ", "Muller"):       # "Muller": a known limit
        assert find_customer(NAMES, allowed, text)["status"] == "none"
    many = {f"C-{i}": f"Müller {i}" for i in range(40)}
    got = find_customer(many, set(many), "müller")
    assert (len(got["candidates"]), got["not_shown"]) == (5, 35)


def test_none_in_allowed_does_not_open_unmatched_orders():
    got = get_order(demo_db(NOW), "4500125", {None}, NOW)
    assert not got["found"]


def test_sync_time_in_the_future_is_a_warning():
    db = demo_db(NOW)
    db.execute("UPDATE sync_run SET last_ok = ? WHERE system = 'sap'",
               (NOW + 3600,))
    got = get_order(db, "4500123", {"C-1"}, NOW)
    assert any(w.startswith("sap") for w in got["warnings"])


def test_printed_output_is_current():
    here = Path(__file__).parent
    out = subprocess.run([sys.executable, "order_view.py"], cwd=here,
                         capture_output=True, text=True, check=True)
    assert out.stdout == (here / "out_order.txt").read_text()
