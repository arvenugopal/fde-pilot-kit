import random
import struct
import zlib

import pytest

import ch19_kv_stage1 as s1
import ch19_kv_stage2 as s2
import ch19_kv_stage3 as s3
from ch19_kv_history import HistoryStore
from ch19_kv_parts import load_parts, save_parts
from ch19_kv_stage1 import CorruptData
from test_ch19_lru import FakeClock

ODD = ["", " ", "a:b", "\n", "\x00", "ü", "u\u0308", "😀", "日本語", "KV1\n",
       "سلام", "x" * 1000]


# ---------- stage 1 ----------
def test_round_trip():
    # [region test1]
    store = s1.KVStore()
    store.set("city", "Köln")            # 4 characters, 5 bytes
    store.set("", "empty key")
    store.set("a:b\n", "😀")             # separators are harmless
    copy = s1.KVStore()
    copy.loads(store.dumps())
    assert copy.get("city") == "Köln"
    assert copy.get("") == "empty key"
    assert copy.get("a:b\n") == "😀"
    assert copy.get("unknown") is None
    # [end test1]


def test_exact_bytes():
    store = s1.KVStore()
    store.set("k", "ü")
    body = b"KV1\n" + b"\0\0\0\1k" + b"\0\0\0\2\xc3\xbc"
    assert store.dumps() == body + struct.pack(">I", zlib.crc32(body))


@pytest.mark.parametrize("module", [s1, s2, s3])
def test_every_damage_is_found(module):
    # [region damage]
    store = module.KVStore()
    store.set("name", "Zoë")
    store.set("x", "1")
    good = store.dumps()
    for cut in range(len(good)):             # cut off at every place
        with pytest.raises(CorruptData):
            store.loads(good[:cut])
    for pos in range(len(good)):             # change every single byte
        bad = bytearray(good)
        bad[pos] ^= 0xFF
        with pytest.raises(CorruptData):
            store.loads(bytes(bad))
    with pytest.raises(CorruptData):
        store.loads(good + b"\0")            # extra bytes at the end
    assert store.get("name") == "Zoë"        # the old state survived
    # [end damage]


def with_checksum(body):
    return body + struct.pack(">I", zlib.crc32(body))


@pytest.mark.parametrize("body", [
    b"KV1\n\0\0", b"KV1\n\0\0\0\5ab", b"KV1\n\0\0\0\1a",
    b"KV1\n\xff\xff\xff\xffab", b"KV1\n\0\0\0\1\xff\0\0\0\0"])
@pytest.mark.parametrize("module", [s1, s2, s3])
def test_bad_content_with_a_correct_checksum(module, body):
    with pytest.raises(CorruptData):
        module.KVStore().loads(with_checksum(body))


def test_text_that_utf8_cannot_hold():
    store = s1.KVStore()
    with pytest.raises(UnicodeEncodeError):
        store.set("a", "\ud800")             # half of a surrogate pair
    assert store.get("a") is None


def test_random_round_trips():
    for seed in range(300):
        rng = random.Random(seed)
        store, want = s1.KVStore(), {}
        for _ in range(rng.randint(0, 30)):
            key, value = rng.choice(ODD), rng.choice(ODD)
            if rng.random() < 0.8:
                store.set(key, value)
                want[key] = value
            else:
                assert store.delete(key) == (key in want)
                want.pop(key, None)
        copy = s1.KVStore()
        copy.set("old", "must disappear")
        copy.loads(store.dumps())
        assert copy._data == want


def test_files_and_chunks(tmp_path):
    store = s1.KVStore()
    store.set("k", "v" * 5000)
    store.save(tmp_path / "state.kv")
    copy = s1.KVStore()
    copy.load(tmp_path / "state.kv")
    assert copy.get("k") == "v" * 5000
    assert [p.name for p in tmp_path.iterdir()] == ["state.kv"]
    parts = s1.split(store.dumps(), 1024)
    assert len(parts) == 5 and max(map(len, parts)) == 1024
    copy.loads(b"".join(parts))
    assert s1.split(b"", 4) == []


def test_parts_survive_a_crash_at_every_step(tmp_path, monkeypatch):
    """The checker's attack: a crash after k of the new parts."""
    old, new = s1.KVStore(), s1.KVStore()
    for i in range(100):
        old.set(f"key{i}", "old" * 10)
        new.set(f"key{i}", "NEW" * 10)
    save_parts(old.dumps(), tmp_path, number=1)
    real = type(tmp_path).write_bytes

    class Crash(Exception):
        pass

    total = -(-len(new.dumps()) // 1024)
    assert total >= 4
    for good_writes in range(total):
        left = [good_writes]

        def write(path, data):
            if left[0] == 0:
                raise Crash
            left[0] -= 1
            return real(path, data)

        monkeypatch.setattr(type(tmp_path), "write_bytes", write)
        with pytest.raises(Crash):
            save_parts(new.dumps(), tmp_path, number=2)
        monkeypatch.undo()
        check = s1.KVStore()
        check.loads(load_parts(tmp_path))
        assert check._data == old._data             # still complete
    save_parts(new.dumps(), tmp_path, number=2)
    check = s1.KVStore()
    check.loads(load_parts(tmp_path))
    assert check._data == new._data
    assert not list(tmp_path.glob("s1-part-*"))     # old parts are gone
    assert all(p.stat().st_size <= 1024 for p in tmp_path.iterdir())


def test_checksum_part_by_part():
    data, crc = bytes(range(256)) * 20, 0
    for part in s1.split(data, 1000):
        crc = zlib.crc32(part, crc)
    assert crc == zlib.crc32(data)


# ---------- stage 2 ----------
def test_ttl_survives_a_restart():
    # [region test2]
    clock = FakeClock(1000)
    store = s2.KVStore(clock)
    store.set("token", "abc", ttl_ms=500)        # until 1500
    store.set("name", "Lena")
    saved = store.dumps()

    clock.now = 1499
    later = s2.KVStore(clock)
    later.loads(saved)
    assert later.get("token") == "abc"           # 1 ms left, not 500
    clock.now = 1500
    assert later.get("token") is None
    assert later.get("name") == "Lena"
    # [end test2]
    assert store.get("token") is None and store.delete("token") is False
    again = s2.KVStore(clock)
    again.loads(later.dumps())
    assert list(again._data) == ["name"]


@pytest.mark.parametrize("module", [s2, s3])
def test_old_files_can_still_be_read(module):
    old = s1.KVStore()
    old.set("k", "v")
    new = module.KVStore(FakeClock())
    new.loads(old.dumps())
    assert new.get("k") == "v"
    assert new.dumps().startswith(b"KV2\n")


# ---------- stage 3 ----------
def test_transactions():
    store = s3.KVStore(FakeClock())
    store.set("a", "1")
    store.begin()
    store.set("a", "2")
    store.begin()
    assert store.delete("a")
    assert store.get("a") is None            # deleted in this layer
    store.rollback()
    assert store.get("a") == "2"             # the inner change is gone
    store.commit()
    assert store.get("a") == "2"


def test_expired_key_hides_the_old_value():
    # [region test3]
    clock = FakeClock()
    store = s3.KVStore(clock)
    store.set("a", "old")
    store.begin()
    store.set("a", "short", ttl_ms=5)
    clock.now = 5
    assert store.get("a") is None            # not "old"!
    store.rollback()
    assert store.get("a") == "old"
    # [end test3]


def test_transaction_errors():
    store = s3.KVStore(FakeClock())
    for action in (store.commit, store.rollback):
        with pytest.raises(RuntimeError):
            action()
    store.begin()
    with pytest.raises(RuntimeError):
        store.loads(s3.KVStore().dumps())
    store.set("a", "1")
    assert b"a" not in store.dumps()[4:-4]       # not committed
    store.commit()
    copy = s3.KVStore(FakeClock())
    copy.loads(store.dumps())
    assert copy.get("a") == "1"


def test_dead_keys_stay_in_memory_until_the_next_save():
    clock = FakeClock()
    store = s3.KVStore(clock)
    for i in range(1000):
        store.set(str(i), "v", ttl_ms=5)
    clock.now = 5
    assert all(store.get(str(i)) is None for i in range(1000))
    assert len(store._layers[0]) == 1000
    store.loads(store.dumps())
    assert len(store._layers[0]) == 0


def test_transactions_random():
    """Reference: a stack of full copies of a plain dict."""
    for seed in range(400):
        rng, clock = random.Random(seed), FakeClock()
        store, stack = s3.KVStore(clock), [{}]

        def look(key):
            value, end = stack[-1].get(key, (None, 0))
            return value if clock.now < end else None

        for step in range(150):
            clock.now += rng.choice([0, 0, 1])
            key, what = rng.choice("abcd"), rng.random()
            if what < 0.3:
                ttl = rng.choice([None, 1, 3, 9])
                store.set(key, str(step), ttl)
                end = float("inf") if ttl is None else clock.now + ttl
                stack[-1][key] = (str(step), end)
            elif what < 0.45:
                assert store.delete(key) == (look(key) is not None)
                stack[-1].pop(key, None)
            elif what < 0.6:
                store.begin()
                stack.append(dict(stack[-1]))
            elif what < 0.7 and len(stack) > 1:
                store.commit()
                top = stack.pop()
                stack[-1] = top
            elif what < 0.8 and len(stack) > 1:
                store.rollback()
                stack.pop()
            for k in "abcd":
                assert store.get(k) == look(k), (seed, step)
        assert None not in store._layers[0].values()


# ---------- stage 4 ----------
def test_history():
    # [region test4]
    store = HistoryStore()
    store.set("price", "10", at=100)
    store.set("price", "12", at=200)
    store.set("price", None, at=300)             # deleted
    assert store.get("price", at=99) is None     # not there yet
    assert store.get("price", at=100) == "10"
    assert store.get("price", at=250) == "12"
    assert store.get("price", at=300) is None
    store.set("price", "11", at=150)             # a late write
    assert store.get("price", at=199) == "11"
    # [end test4]
    assert store.get("unknown", at=5) is None
    assert "unknown" not in store._times


def test_history_random():
    for seed in range(300):
        rng, store, log = random.Random(seed), HistoryStore(), []
        for step in range(60):
            key, at = rng.choice("ab"), rng.randint(0, 20)
            value = rng.choice([None, str(step)])
            store.set(key, value, at)
            log.append((key, value, at))
            look, now = rng.choice("abz"), rng.randint(-1, 21)
            want, best = None, -1
            for k, v, t in log:                  # the last one wins ties
                if k == look and best <= t <= now:
                    want, best = v, t
            assert store.get(look, now) == want
