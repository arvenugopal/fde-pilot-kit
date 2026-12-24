import subprocess
import sys
from pathlib import Path

from order_view import demo_db
from quality_checks import CHECKS, run_checks


def test_warning_does_not_stop():
    ok, lines = run_checks(demo_db(0), CHECKS)
    assert ok and [ln[:5].strip() for ln in lines] == [
        "ok", "warn", "ok", "ok", "ok"]


def test_orphan_shipment_and_empty_table_stop():
    db = demo_db(0)
    db.execute("DELETE FROM sap_order")
    ok, lines = run_checks(db, CHECKS)
    assert not ok
    assert [ln[:4] for ln in lines] == ["ok  ", "ok  ", "STOP", "ok  ",
                                        "STOP"]
    assert run_checks(db, []) == (True, [])


def test_printed_output_is_current():
    here = Path(__file__).parent
    out = subprocess.run([sys.executable, "quality_checks.py"], cwd=here,
                         capture_output=True, text=True, check=True)
    assert out.stdout == (here / "out_quality.txt").read_text()
