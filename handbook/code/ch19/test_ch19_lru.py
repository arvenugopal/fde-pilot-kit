import random
import sys
import threading

import pytest

import ch19_lru_final as final
import ch19_lru_stage1 as s1
import ch19_lru_stage2 as s2
import ch19_lru_stage3 as s3


# [region clock]
class FakeClock:
    """A clock that moves only when the test says so."""

    def __init__(self, now: float = 0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now
# [end clock]


# ---------- stage 1 ----------
@pytest.mark.parametrize("cls", [s1.LRUCache, s1.LinkedLRU])
def test_stage1_example(cls):
    # [region test1]
    cache = cls(2)
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1          # "a" is now the most recent
    cache.put("c", 3)                   # full, so "b" must go
    assert cache.get("b") is None
    assert cache.get("a") == 1 and cache.get("c") == 3
    cache.put("a", 10)                  # update, nothing is dropped
    assert cache.get("a") == 10 and cache.get("c") == 3
    # [end test1]


@pytest.mark.parametrize("cls", [s1.LRUCache, s1.LinkedLRU])
def test_stage1_edges(cls):
    with pytest.raises(ValueError):
        cls(0)
    one = cls(1)
    one.put("a", None)
    assert one.get("a", "missing") is None      # stored None is a hit
    assert one.get("b", "missing") == "missing"
    one.put("b", 1)
    assert one.get("a", "missing") == "missing"
    one.put("b", 2)
    assert one.get("b") == 2


# [region slow]
class SlowLRU:
    """Very simple and slow: a list, oldest item first."""

    def __init__(self, capacity: int) -> None:
        self.capacity, self.items = capacity, []

    def get(self, key):
        for item in self.items:
            if item[0] == key:
                self.items.remove(item)
                self.items.append(item)
                return item[1]
        return None

    def put(self, key, value):
        self.items = [i for i in self.items if i[0] != key]
        self.items.append((key, value))
        self.items = self.items[-self.capacity:]
# [end slow]


@pytest.mark.parametrize("cls", [s1.LRUCache, s1.LinkedLRU])
def test_stage1_random(cls):
    # [region random]
    for seed in range(300):
        rng = random.Random(seed)          # a failure can be repeated
        capacity = rng.randint(1, 5)
        fast, slow = cls(capacity), SlowLRU(capacity)
        for step in range(200):
            key = rng.choice("abcdefg")
            if rng.random() < 0.5:
                fast.put(key, step)
                slow.put(key, step)
            else:
                assert fast.get(key) == slow.get(key), (seed, step)
    # [end random]


# ---------- stage 2 ----------
def test_stage2_ttl():
    # [region test2]
    clock = FakeClock()
    cache = s2.LRUCache(2, clock)
    cache.put("a", 1, ttl=10)
    cache.put("b", 2)                   # lives for ever
    clock.now = 9.9
    assert cache.get("a") == 1
    clock.now = 10                      # exactly at the limit: gone
    assert cache.get("a") is None

    cache.put("a", 1, ttl=5)            # expires at 15
    cache.get("b")
    cache.put("a", 2)                   # new value without a TTL
    clock.now = 100
    assert cache.get("a") == 2          # the old TTL must not kill it
    # [end test2]


def test_stage2_expired_goes_before_live():
    clock = FakeClock()
    cache = s2.LRUCache(2, clock)
    cache.put("old", 1)
    cache.put("short", 2, ttl=5)
    clock.now = 6
    cache.put("new", 3)
    assert cache.get("old") == 1 and cache.get("new") == 3


def test_stage2_bad_ttl_changes_nothing():
    cache = s2.LRUCache(1, FakeClock())
    cache.put("a", 1)
    for bad in (0, -1):
        with pytest.raises(ValueError):
            cache.put("a", 2, ttl=bad)
    assert cache.get("a") == 1


# ---------- the slow model for all later stages ----------
class SlowModel:
    """List of [key, value, expires_at, size], oldest first."""

    def __init__(self, limit, size_of):
        self.limit, self.size_of, self.items = limit, size_of, []
        self.hits = self.misses = self.evicted = self.expired = 0

    def used(self):
        return sum(i[3] for i in self.items)

    def purge(self, now):
        live = [i for i in self.items if i[2] > now]
        self.expired += len(self.items) - len(live)
        self.items = live

    def get(self, key, now):
        self.purge(now)
        for item in self.items:
            if item[0] == key:
                self.items.remove(item)
                self.items.append(item)
                self.hits += 1
                return item[1]
        self.misses += 1
        return None

    def put(self, key, value, ttl, now):
        self.purge(now)
        self.items = [i for i in self.items if i[0] != key]
        size = self.size_of(key, value)
        if size > self.limit:
            return False
        while self.used() + size > self.limit:
            self.items.pop(0)
            self.evicted += 1
        end = float("inf") if ttl is None else now + ttl
        self.items.append([key, value, end, size])
        return True


def test_stage2_random():
    for seed in range(300):
        rng, clock = random.Random(seed), FakeClock()
        cap = rng.randint(1, 5)
        fast = s2.LRUCache(cap, clock)
        slow = SlowModel(cap, lambda k, v: 1)
        for step in range(200):
            clock.now += rng.choice([0, 0, 1, 2])
            key = rng.choice("abcdefg")
            if rng.random() < 0.5:
                ttl = rng.choice([None, 1, 2, 5, 9])
                fast.put(key, step, ttl)
                slow.put(key, step, ttl, clock.now)
            else:
                assert fast.get(key) == slow.get(key, clock.now)
            slow.purge(clock.now)
            assert len(fast) == len(slow.items)


# ---------- stage 3 ----------
def test_stage3_bytes():
    # [region test3]
    cache = s3.LRUCache(max_bytes=10, clock=FakeClock())
    assert cache.put("a", b"1234")          # 1 + 4 = 5 bytes
    assert cache.put("b", b"1234")          # 10 bytes, exactly full
    assert cache.put("c", b"1")             # needs 2, so "a" goes
    assert cache.get("a") is None and cache.get("b") == b"1234"
    assert cache.put("ü", b"12345678")      # "ü" is 2 bytes: 10 in all
    assert len(cache) == 1
    assert not cache.put("ü", b"x" * 100)   # too big for this cache
    assert cache.get("ü") is None           # and no old value is left
    # [end test3]


@pytest.mark.parametrize("module", [s3, final])
def test_bytes_random(module):
    for seed in range(300):
        rng, clock = random.Random(seed), FakeClock()
        limit = rng.randint(3, 25)
        fast = module.LRUCache(limit, clock)
        slow = SlowModel(limit, module.item_size)
        for _ in range(200):
            clock.now += rng.choice([0, 0, 1, 2])
            key = rng.choice(["a", "b", "ü", "😀", "", "long"])
            if rng.random() < 0.5:
                value = bytes(rng.randint(0, 12))
                ttl = rng.choice([None, 1, 2, 5, 9])
                assert (fast.put(key, value, ttl)
                        == slow.put(key, value, ttl, clock.now))
            else:
                assert fast.get(key) == slow.get(key, clock.now)
        slow.purge(clock.now)
        if module is final:
            got = fast.stats()
            assert (got.hits, got.misses) == (slow.hits, slow.misses)
            assert got.evictions == slow.evicted
            assert got.expirations == slow.expired
            assert got.used_bytes == slow.used()


# ---------- stages 4 and 5 ----------
def test_stats():
    # [region test5]
    clock = FakeClock()
    cache = final.LRUCache(max_bytes=4, clock=clock)
    assert cache.stats().hit_rate == 0.0         # no division by zero
    cache.put("a", b"1", ttl=5)
    cache.put("b", b"1")
    cache.get("a")                               # hit
    cache.put("c", b"1")                         # evicts "b"
    cache.get("b")                               # miss
    clock.now = 5
    cache.get("a")                               # expired and a miss
    stats = cache.stats()
    assert (stats.hits, stats.misses) == (1, 2)
    assert (stats.evictions, stats.expirations) == (1, 1)
    assert stats.used_bytes == 2                 # only "c" is left
    # [end test5]
    stats.hits = 999
    assert cache.stats().hits == 1               # we got a copy


def test_heap_does_not_grow_for_ever():
    cache = final.LRUCache(1000, FakeClock())
    for _ in range(10_000):
        cache.put("same", b"x", ttl=1_000_000)
    assert len(cache._expiry) <= 2 * 1 + 17


def run_threads(work, count=8):
    errors = []

    def guarded(n):
        try:
            work(n)
        except Exception as err:            # noqa: BLE001
            errors.append(err)

    old = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)             # switch threads very often
    try:
        threads = [threading.Thread(target=guarded, args=(n,))
                   for n in range(count)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    finally:
        sys.setswitchinterval(old)
    return errors


def test_threads():
    # [region threads]
    cache = final.LRUCache(max_bytes=60)

    def work(n: int) -> None:
        rng = random.Random(n)
        for _ in range(3000):
            key = str(rng.randint(0, 30))
            if rng.random() < 0.5:
                cache.put(key, bytes(rng.randint(0, 9)), ttl=0.0005)
            else:
                cache.get(key)

    errors = run_threads(work, count=8)
    assert errors == []
    stats = cache.stats()
    real = sum(e.size for e in cache._data.values())
    assert stats.used_bytes == real <= 60
    # [end threads]


def test_every_read_is_counted_once():
    cache = final.LRUCache(max_bytes=60)
    cache.put("a", b"1")

    def work(n):
        for i in range(3000):
            cache.get("a" if i % 3 else "nope")

    assert run_threads(work) == []
    stats = cache.stats()
    assert stats.hits == 8 * 2000 and stats.misses == 8 * 1000
