"""Start a throw-away PostgreSQL server for the SQL tests."""
import glob
import os
import re
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).parent


@contextmanager
def server():
    if dsn := os.environ.get("HANDBOOK_PG_DSN"):
        yield dsn
        return
    folder = Path(sorted(glob.glob("/usr/lib/postgresql/*/bin"))[-1])
    home = Path(tempfile.mkdtemp(prefix="pg24"))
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
    return re.search(rf"^-- \[region {name}\]\n(.*?)^-- \[end {name}\]",
                     text, re.S | re.M).group(1)
