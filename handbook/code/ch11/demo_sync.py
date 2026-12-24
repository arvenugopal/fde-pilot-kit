"""Shows the lost-row bug and the fix. Output: out_sync.txt"""
import sqlite3

from incremental_sync import SCHEMA, FakeSource, Row, naive_fetch_all, sync

same_second = [Row(f"A-{i}", 1000, "new") for i in range(1, 6)]
naive = naive_fetch_all(same_second, since=0, limit=2)
print("5 rows with the same timestamp, page size 2")
print("  naive  :", [r.id for r in naive])

db = sqlite3.connect(":memory:")
db.executescript(SCHEMA)
source = FakeSource(same_second)
sync(db, source, now=1010, page_size=2)
ids = [r[0] for r in db.execute("SELECT id FROM copy ORDER BY id")]
print("  cursor :", ids)

source.put(Row("B-1", 2000, "new"))
sync(db, source, now=2010)
print("watermark is now",
      db.execute("SELECT watermark FROM sync_state").fetchone()[0])

source.put(Row("LATE", 1900, "committed late, older timestamp"))
read = sync(db, source, now=2020)
late = db.execute("SELECT count(*) FROM copy WHERE id = 'LATE'")
print(f"late row found: {late.fetchone()[0] == 1} (rows read: {read})")
