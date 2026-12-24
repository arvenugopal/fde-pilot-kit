import random
import threading
import time
from graphlib import CycleError

import pytest

from alg_installer import NotAvailable, ask_all, install, plan


class FakeRepo:
    """Packages in a dict. It also watches what happens."""

    def __init__(self, packages, broken=(), pause=0.0, no_needs=()):
        self.packages, self.broken = packages, set(broken)
        self.no_needs = set(no_needs)    # needs() fails once for these
        self.pause, self.asked, self.finished = pause, [], []
        self.now = self.most = 0
        self.lock = threading.Lock()

    def needs(self, name):
        if name in self.no_needs:
            self.no_needs.remove(name)
            raise OSError("network problem")
        return self.packages[name]

    def fetch(self, name):
        with self.lock:
            self.asked.append(name)
            self.now += 1
            self.most = max(self.most, self.now)
            for need in self.packages[name] if name in self.packages else []:
                assert need in self.finished, f"{name} came before {need}"
        time.sleep(self.pause)
        with self.lock:
            self.now -= 1
            if name in self.broken:
                raise OSError("network problem")
            size = len(self.packages[name])
            self.finished.append(name)
            return b"x" * size


def test_stage1():
    first = FakeRepo({"a": []}, broken=["a"])
    second = FakeRepo({"a": [], "b": []})
    assert ask_all([first, second], "fetch", "a") == b""
    assert second.finished == ["a"]      # the first repository was broken
    assert ask_all([first, second], "fetch", "b") == b""
    with pytest.raises(NotAvailable):
        ask_all([first, second], "fetch", "c")


def test_examples():
    # [region tests]
    repo = FakeRepo({"app": ["web"], "web": ["net"], "net": [],
                     "tool": ["bad"], "bad": []}, broken=["bad"])
    assert plan(["app"], [repo]) == (
        {"app": ["web"], "web": ["net"], "net": []}, set())
    assert install(["app", "tool"], [repo]) == {
        "app": "ok", "web": "ok", "net": "ok",
        "bad": "failed", "tool": "skipped"}
    # [end tests]
    assert install([], [repo]) == {}
    assert install(["ghost"], [repo]) == {"ghost": "failed"}
    with pytest.raises(CycleError):
        install(["x"], [FakeRepo({"x": ["y"], "y": ["x"]})])


def test_never_install_a_package_whose_needs_are_unknown():
    packages = {"app": ["lib"], "lib": [], "tool": ["app"]}
    repo = FakeRepo(packages, no_needs=["app"])
    assert install(["tool"], [repo]) == {"app": "failed", "tool": "skipped"}
    assert repo.asked == []              # nobody tried to download it
    mirror = FakeRepo(packages)          # a second repository helps
    assert set(install(["tool"], [FakeRepo(packages, no_needs=["app"]),
                                  mirror]).values()) == {"ok"}


def test_parallel_but_limited():
    repo = FakeRepo({str(i): [] for i in range(12)}, pause=0.02)
    report = install([str(i) for i in range(12)], [repo], workers=3)
    assert set(report.values()) == {"ok"} and repo.most == 3


def test_random():
    for seed in range(200):
        rng = random.Random(seed)
        names = "abcdefgh"
        packages = {n: [m for m in names[:i] if rng.random() < 0.3]
                    for i, n in enumerate(names)}
        broken = {n for n in names if rng.random() < 0.15}
        want = {}
        for n in names:                  # slow: names are already in order
            good = all(want[m] == "ok" for m in packages[n])
            want[n] = ("skipped" if not good else
                       "failed" if n in broken else "ok")
        report = install(list(names), [FakeRepo(packages, broken)],
                         workers=rng.randint(1, 5))
        assert report == want, seed
