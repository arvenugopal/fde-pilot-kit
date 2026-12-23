import csv
import sqlite3
from pathlib import Path

import pytest
from conftest import ROOT, load_module

from fdekit.apps.analyst import SQLRejected

HERE = Path(__file__).resolve().parents[1]
SALES = ROOT / "src" / "fdekit" / "templates" / "analyst" / "data" / "sales.csv"
TABLES = {"sales", "customers"}
PII = {"customers": {"email", "phone"}}


@pytest.fixture
def g():
    return load_module(HERE, "guard")


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT name FROM sqlite_master",
        "SELECT * FROM sqlite_schema",
        "WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c) SELECT x FROM c",
        "SELECT randomblob(1000000000) FROM sales",
        "SELECT zeroblob(1e9) FROM sales",
        "SELECT load_extension('x')",
        "SELECT printf('%5000d', 1) FROM sales",
        "SELECT * FROM customers",
        "SELECT c.* FROM customers c JOIN sales s ON 1=1",
        "DELETE FROM sales",
        "SELECT 1; SELECT 2",
    ],
)
def test_rejected(g, sql):
    with pytest.raises(SQLRejected):
        g.strict_guard(sql, TABLES, PII, 100)


@pytest.mark.parametrize(
    "sql,ends",
    [
        ("SELECT region, SUM(revenue) FROM sales GROUP BY region", "LIMIT 100"),
        ("SELECT * FROM sales", "LIMIT 100"),
        ("SELECT name, region FROM customers LIMIT 10", "LIMIT 10"),
        ("SELECT region FROM sales LIMIT 5000", "LIMIT 100"),
        ("SELECT printf('%.2f', revenue) FROM sales", "LIMIT 100"),
    ],
)
def test_allowed(g, sql, ends):
    assert g.strict_guard(sql, TABLES, PII, 100).endswith(ends)


def test_challenge_scoped_connection_if_present(g):
    try:
        con = g.scoped_connection(SALES, "West")
    except NotImplementedError:
        pytest.skip("challenge not attempted")
    with open(SALES, newline="") as fh:
        rows = list(csv.DictReader(fh))
    expected = round(sum(float(r["revenue"]) for r in rows if r["region"] == "West"), 2)
    got = con.execute("SELECT ROUND(SUM(revenue), 2) FROM sales").fetchone()[0]
    assert got == pytest.approx(expected)
    assert con.execute("SELECT COUNT(DISTINCT region) FROM sales").fetchone()[0] == 1
    with pytest.raises(sqlite3.Error):
        con.execute("DELETE FROM sales")
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master")}
    for name in names - {"sales"}:
        with pytest.raises(SQLRejected):
            g.strict_guard(f"SELECT * FROM {name}", {"sales"}, {}, 100)
