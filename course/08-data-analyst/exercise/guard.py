"""Module 08 exercise: a stricter SQL guard for the analyst app."""

from __future__ import annotations

import csv
import re
import sqlite3

from fdekit.apps.analyst import SQLRejected, guard_sql

BAD_FUNCS = re.compile(r"\b(randomblob|zeroblob|load_extension)\s*\(", re.I)
WIDE_PRINTF = re.compile(r"\bprintf\s*\(\s*'%-?(\d{4,})", re.I)


def strict_guard(sql: str, tables: set[str], pii_columns: dict[str, set[str]], limit: int) -> str:
    if re.search(r"\bsqlite_\w+", sql, re.I):
        raise SQLRejected("the database catalogue is not available")
    if re.search(r"\bwith\s+recursive\b", sql, re.I):
        raise SQLRejected("recursive queries are not allowed")
    if BAD_FUNCS.search(sql):
        raise SQLRejected("that function is not allowed")
    wide = WIDE_PRINTF.search(sql)
    if wide and int(wide.group(1)) > 1000:
        raise SQLRejected("printf width too large")
    safe = guard_sql(sql, tables, limit)  # one SELECT, known tables, LIMIT added if missing
    used = {t.lower() for t in re.findall(r"\b(?:from|join)\s+([A-Za-z_]\w*)", safe, re.I)}
    if re.search(r"(^|[\s,(])(\w+\.)?\*", safe) and any(pii_columns.get(t) for t in used):
        raise SQLRejected("name the columns you need; this table has personal data")
    m = re.search(r"\blimit\s+(\d+)\s*$", safe, re.I)
    if m and int(m.group(1)) > limit:
        safe = safe[: m.start()] + f"LIMIT {limit}"
    return safe


def scoped_connection(csv_path, region: str):
    """Read-only connection where `sales` holds only one region's rows."""
    with open(csv_path, newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["region"] == region]
    con = sqlite3.connect(":memory:")
    cols = list(rows[0].keys())
    numeric = {"units", "revenue"}
    con.execute(
        "CREATE TABLE sales (" + ", ".join(f'"{c}" {"REAL" if c in numeric else "TEXT"}' for c in cols) + ")"
    )
    con.executemany(
        f"INSERT INTO sales VALUES ({','.join('?' * len(cols))})", [[r[c] for c in cols] for r in rows]
    )
    con.execute("PRAGMA query_only = ON")
    return con
