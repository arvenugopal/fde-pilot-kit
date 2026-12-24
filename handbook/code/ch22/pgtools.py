"""Run the SQL files of this chapter on a throw-away PostgreSQL server.

HANDBOOK_PG_DSN can point to an existing empty test database instead.
"""
import glob
import os
import re
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import psycopg

HERE = Path(__file__).parent


@contextmanager
def server():
    """Yield a DSN. Start a temporary server when no DSN is given."""
    if dsn := os.environ.get("HANDBOOK_PG_DSN"):
        yield dsn
        return
    bins = sorted(glob.glob("/usr/lib/postgresql/*/bin"))
    found = shutil.which("initdb")
    folder = Path(found).parent if found else Path(bins[-1])
    home = Path(tempfile.mkdtemp(prefix="pgbook"))
    as_user = {}
    if os.geteuid() == 0:           # PostgreSQL refuses to run as root
        shutil.chown(home, "postgres", "postgres")
        as_user = {"user": "postgres", "group": "postgres", "cwd": home}
    run = dict(check=True, stdout=subprocess.DEVNULL, **as_user)
    subprocess.run([folder / "initdb", "-D", home / "data", "-U",
                    "postgres", "--auth=trust", "-E", "UTF8",
                    "--locale=C.UTF-8"], **run)
    options = f"-k {home} -c listen_addresses='' -c timezone=UTC"
    subprocess.run([folder / "pg_ctl", "-D", home / "data", "-o", options,
                    "-l", home / "log", "-w", "start"], **run)
    try:
        yield f"host={home} user=postgres dbname=postgres"
    finally:
        subprocess.run([folder / "pg_ctl", "-D", home / "data", "-m",
                        "immediate", "-w", "stop"], **run)
        shutil.rmtree(home, ignore_errors=True)


def region(file: str, name: str) -> str:
    text = (HERE / file).read_text()
    found = re.search(rf"^-- \[region {name}\]\n(.*?)^-- \[end {name}\]",
                      text, re.S | re.M)
    if not found:
        raise KeyError(f"{file}: {name}")
    return found.group(1)


def fresh(conn: psycopg.Connection, file: str) -> None:
    """New empty schema, then the tables and rows of this problem."""
    conn.execute("DROP SCHEMA IF EXISTS play CASCADE")
    conn.execute("CREATE SCHEMA play")
    conn.execute("SET search_path TO play")
    conn.execute("SET TIME ZONE 'UTC'")
    conn.execute(region(file, "setup"))


def query(conn, file: str, name: str) -> tuple[list[str], list[tuple]]:
    cur = conn.execute(region(file, name))
    return [c.name for c in cur.description], cur.fetchall()


def show(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M")
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value)


def as_table(columns: list[str], rows: list[tuple]) -> str:
    cells = [columns] + [[show(v) for v in row] for row in rows]
    width = [max(len(r[i]) for r in cells) for i in range(len(columns))]
    lines = ["  ".join(c.ljust(w) for c, w in zip(r, width)).rstrip()
             for r in cells]
    lines.insert(1, "  ".join("-" * w for w in width))
    if not rows:
        lines.append("(no rows)")
    return "\n".join(lines) + "\n"
