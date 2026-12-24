"""The simulation, and the Lua script on a real local Redis server."""
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path

import pytest

from ch19_shared_limit import demo, one_script, two_calls

HERE = Path(__file__).parent


def test_simulation():
    # [region test]
    allowed, counts = demo(two_calls)
    assert allowed == 20 and counts["user:lena"] == 1      # broken
    allowed, counts = demo(one_script)
    assert allowed == 10 and counts["user:lena"] == 10     # correct
    # [end test]


class MiniRedis:
    """Just enough of the Redis protocol for this test."""

    def __init__(self, port):
        self.sock = socket.create_connection(("127.0.0.1", port))
        self.file = self.sock.makefile("rb")

    def call(self, *args):
        parts = [str(a).encode() for a in args]
        out = b"*%d\r\n" % len(parts)
        for p in parts:
            out += b"$%d\r\n%s\r\n" % (len(p), p)
        self.sock.sendall(out)
        return self.read()

    def read(self):
        line = self.file.readline()[:-2]
        kind, rest = line[:1], line[1:]
        if kind == b"-":
            raise RuntimeError(rest.decode())
        if kind == b":":
            return int(rest)
        if kind == b"+":
            return rest.decode()
        if kind == b"$":
            size = int(rest)
            return None if size < 0 else self.file.read(size + 2)[:-2]
        if kind == b"*":
            return [self.read() for _ in range(int(rest))]
        raise RuntimeError(line)


@pytest.fixture(scope="module")
def port():
    if not shutil.which("redis-server"):
        pytest.skip("redis-server is not installed")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        number = s.getsockname()[1]
    proc = subprocess.Popen(
        ["redis-server", "--port", str(number), "--bind", "127.0.0.1",
         "--save", "", "--appendonly", "no", "--dir", "/tmp"],
        stdout=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                MiniRedis(number).call("PING")
                break
            except OSError:
                time.sleep(0.05)
        yield number
    finally:
        proc.terminate()
        proc.wait()


SCRIPT = (HERE / "ch19_take_tokens.lua").read_text()
SLOW = 3600                       # refill so slow that we can ignore it


def ask(client, user, user_limit, all_limit, cost=1, tag="t"):
    return client.call("EVAL", SCRIPT, 2, f"{{{tag}}}:user:{user}",
                       f"{{{tag}}}:global", cost, *user_limit, *all_limit)


def test_lua_two_limits_with_many_clients(port):
    passed, lock = [], threading.Lock()

    def server(user):
        client = MiniRedis(port)
        for _ in range(200):
            if ask(client, user, (50, 1, SLOW), (120, 1, SLOW)) == 0:
                with lock:
                    passed.append(user)

    threads = [threading.Thread(target=server, args=(u,))
               for u in "aabbccdd"]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(passed) == 120
    assert all(passed.count(u) <= 50 for u in "abcd")


def test_lua_refusal_takes_nothing_and_wait_is_right(port):
    c = MiniRedis(port)
    assert ask(c, "a", (3, 1, SLOW), (1, 1, 1), tag="r") == 0
    wait = ask(c, "b", (3, 1, SLOW), (1, 1, 1), tag="r")
    assert 0 < wait <= 1_000_000
    assert c.call("EXISTS", "{r}:user:b") == 0       # nothing written
    time.sleep(wait / 1e6 + 0.002)
    assert ask(c, "b", (3, 1, SLOW), (1, 1, 1), tag="r") == 0


def test_lua_refill_and_expiry(port):
    c = MiniRedis(port)
    for _ in range(5):
        assert ask(c, "a", (5, 100, 1), (1000, 1000, 1), tag="e") == 0
    ttl = c.call("PTTL", "{e}:user:a")
    assert 0 < ttl <= 1050 + 1
    time.sleep(0.1)                        # 100 a second: full again
    for _ in range(5):
        assert ask(c, "a", (5, 100, 1), (1000, 1000, 1), tag="e") == 0


def test_lua_burst_is_capped(port):
    c = MiniRedis(port)
    assert ask(c, "a", (3, 3, 1), (99, 99, 1), tag="b") == 0
    time.sleep(1.0)                        # 3 new tokens, but only 1 fits
    for _ in range(3):
        c_wait = ask(c, "a", (3, 3, 1), (99, 99, 1), tag="b")
        assert c_wait == 0
    assert ask(c, "a", (3, 3, 1), (99, 99, 1), tag="b") > 0


def test_lua_cost_and_exact_numbers(port):
    c = MiniRedis(port)
    assert ask(c, "a", (10, 1, SLOW), (100, 1, SLOW), 7, tag="c") == 0
    assert ask(c, "a", (10, 1, SLOW), (100, 1, SLOW), 4, tag="c") > 0
    assert ask(c, "a", (10, 1, SLOW), (100, 1, SLOW), 3, tag="c") == 0
    assert ask(c, "a", (10, 1, SLOW), (100, 1, SLOW), 1, tag="c") > 0
    # units and last are stored as exact whole numbers
    units, last = c.call("HMGET", "{c}:user:a", "units", "last")
    assert units.isdigit() and last.isdigit() and len(last) == 16


def test_lua_refuses_bad_input_and_writes_nothing(port):
    """Before this check, a negative cost added tokens."""
    c = MiniRedis(port)
    good, small = (10, 5, 1), (4, 5, 1)
    cases = [(-3, good, good), (0, good, good), (11, good, good),
             (5, good, small),                  # too big for global only
             (1, (10, 0, 1), good), (1, good, (10, 5, 0))]
    for cost, user, overall in cases:
        with pytest.raises(RuntimeError, match="bad cost or limit"):
            ask(c, "a", user, overall, cost, tag="x")
        assert c.call("EXISTS", "{x}:user:a", "{x}:global") == 0
    assert ask(c, "a", good, small, 4, tag="x") == 0


def test_redis_does_not_undo_a_failed_script(port):
    """The text says it: other clients see no half state, but there
    is no rollback. So a script must check first and write last."""
    c = MiniRedis(port)
    script = ("redis.call('SET', KEYS[1], 'written') "
              "redis.call('INCR', KEYS[1]) return 1")
    with pytest.raises(RuntimeError):
        c.call("EVAL", script, 1, "half")
    assert c.call("GET", "half") == b"written"


def test_lua_numbers_are_exact_up_to_the_stated_size(port):
    c = MiniRedis(port)
    capacity, period = 100_000, 86_400       # product 8.64 billion
    assert capacity * period * 10**6 < 2**53
    assert c.call("EVAL", SCRIPT, 1, "big", 1, capacity, 1, period) == 0
    units = int(c.call("HGET", "big", "units"))
    assert units == (capacity - 1) * period * 10**6
