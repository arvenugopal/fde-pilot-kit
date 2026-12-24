import random
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from incremental_sync import (SCHEMA, FakeSource, Row, naive_fetch_all,
                              reconcile, sync)


@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA)
    return conn


def copy(db):
    return {r[0]: (r[1], r[2]) for r in db.execute("SELECT * FROM copy")}


def keys(src):
    return [(r.id, r.updated_at) for r in src.rows.values()]


def mark(db):
    row = db.execute("SELECT watermark FROM sync_state").fetchone()
    return row and row[0]


def test_empty_source(db):
    assert sync(db, FakeSource(), now=100) == 0
    assert copy(db) == {} and mark(db) is None


@pytest.mark.parametrize("size", [1, 2, 3, 7, 100])
def test_equal_timestamps_across_pages(db, size):
    rows = [Row(f"r{i:03}", 1000, "x") for i in range(50)]
    assert sync(db, FakeSource(rows), 1000, page_size=size) == 50
    assert len(copy(db)) == 50


def test_naive_version_loses_rows():
    rows = [Row(f"r{i}", 1000, "x") for i in range(5)]
    assert len(naive_fetch_all(rows, 0, 2)) == 2


def test_late_row_inside_overlap_is_found(db):
    src = FakeSource([Row("a", 5000, "x")])
    sync(db, src, 5000)
    src.put(Row("late", 4400 + 1, "y"))
    sync(db, src, 5010)
    assert "late" in copy(db)


def test_row_later_than_overlap_needs_reconcile(db):
    src = FakeSource([Row("a", 5000, "x"), Row("gone", 4000, "x")])
    sync(db, src, 5000)
    del src.rows["gone"]
    src.put(Row("very-late", 4000, "y"))
    sync(db, src, 5010)
    assert reconcile(db, keys(src)) == {
        "missing": {"very-late"}, "changed": set(), "deleted": {"gone"}}


def test_very_late_update_is_found_by_reconcile(db):
    src = FakeSource([Row("a", 100, "old"), Row("b", 5000, "x")])
    sync(db, src, 5000)
    src.put(Row("a", 4000, "new, committed late"))
    sync(db, src, 5010)
    assert copy(db)["a"] == (100, "old")           # the overlap is short
    assert reconcile(db, keys(src))["changed"] == {"a"}


def test_corrected_clock_moves_a_row_back_in_time(db):
    src = FakeSource([Row("a", 4_070_908_800, "wrong clock")])
    sync(db, src, now=1000)
    src.put(Row("a", 1005, "corrected"))
    sync(db, src, now=1010)
    assert copy(db)["a"] == (1005, "corrected")


def test_two_updates_in_the_same_second(db):
    src = FakeSource([Row("a", 5000, "first")])
    sync(db, src, 5000)
    src.put(Row("a", 5000, "second"))
    sync(db, src, 5010)
    assert copy(db)["a"] == (5000, "second")


def test_future_timestamp_does_not_block_later_rows(db):
    src = FakeSource([Row("future", 9_999_999, "x")])
    sync(db, src, now=5000)
    assert mark(db) == 5000
    src.put(Row("normal", 5100, "y"))
    sync(db, src, now=5200)
    assert "normal" in copy(db)


def test_time_going_backwards_keeps_watermark(db):
    src = FakeSource([Row("a", 5000, "x")])
    sync(db, src, now=5000)
    sync(db, src, now=1)
    assert mark(db) == 5000


def test_crash_in_the_middle_then_restart(db):
    rows = [Row(f"r{i:02}", 1000 + i, "x") for i in range(10)]

    class Crashing(FakeSource):
        calls = 0

        def fetch(self, after, limit):
            self.calls += 1
            if self.calls == 3:
                raise ConnectionError
            return super().fetch(after, limit)

    with pytest.raises(ConnectionError):
        sync(db, Crashing(rows), 2000, page_size=3)
    assert len(copy(db)) == 6 and mark(db) == 1005
    sync(db, FakeSource(rows), 2000, page_size=3)
    assert len(copy(db)) == 10


def test_random_history_matches_source(db):
    rnd = random.Random(7)
    src, now = FakeSource(), 10_000
    for _ in range(200):
        now += rnd.randint(0, 30)
        for _ in range(rnd.randint(0, 5)):
            key = f"k{rnd.randint(0, 40)}"
            late = now - rnd.randint(0, 300)
            src.put(Row(key, late, str(rnd.random())))   # also back
        sync(db, src, now, page_size=rnd.randint(1, 5))
        want = {r.id: (r.updated_at, r.data) for r in src.rows.values()}
        assert copy(db) == want


def test_printed_output_is_current():
    here = Path(__file__).parent
    out = subprocess.run([sys.executable, "demo_sync.py"], cwd=here,
                         capture_output=True, text=True, check=True)
    assert out.stdout == (here / "out_sync.txt").read_text()
