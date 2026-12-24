"""Several servers share one limit. A small simulation of the race."""
from collections import Counter, deque
from collections.abc import Callable, Generator


# [region shared]
class SharedStore:
    """Plays the role of Redis: each single call is atomic."""

    def __init__(self) -> None:
        self.counts: Counter[str] = Counter()

    def add_if_all_below(self, limits: dict[str, int]) -> bool:
        """Stands for a script: check all keys, then change all."""
        if any(self.counts[k] >= limits[k] for k in limits):
            return False
        for key in limits:
            self.counts[key] += 1
        return True


Request = Generator[None, None, bool]


def two_calls(store: SharedStore, limits: dict[str, int]) -> Request:
    """Wrong: first read, then write, in separate calls."""
    seen = {key: store.counts[key] for key in limits}
    yield                               # another server runs here
    if any(seen[key] >= limits[key] for key in limits):
        return False
    for key in limits:
        store.counts[key] = seen[key] + 1
    return True


def one_script(store: SharedStore, limits: dict[str, int]) -> Request:
    """Right: check and change in one atomic step."""
    yield
    return store.add_if_all_below(limits)
# [end shared]


def run_in_turns(requests: list[Request]) -> int:
    """Run one step of each request in turn. Count the allowed ones."""
    allowed, waiting = 0, deque(requests)
    while waiting:
        request = waiting.popleft()
        try:
            next(request)
            waiting.append(request)
        except StopIteration as end:    # the generator has returned
            allowed += end.value
    return allowed


def demo(kind: Callable[..., Request]) -> tuple[int, Counter[str]]:
    store = SharedStore()
    limits = {"user:lena": 10, "global": 100}
    allowed = run_in_turns([kind(store, limits) for _ in range(20)])
    return allowed, store.counts


if __name__ == "__main__":
    print("20 requests at the same time, limit 10 for this user")
    for kind in (two_calls, one_script):
        allowed, counts = demo(kind)
        print(f"{kind.__name__:>10}: {allowed} allowed, "
              f"counter says {counts['user:lena']}")
