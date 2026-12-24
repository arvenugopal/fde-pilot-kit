import itertools
import random

import pytest

from ch19_stack_extra import to_events_min
from ch19_stack_trace import to_events, to_events_smooth


def test_stage1():
    # [region test1]
    samples = [(10, ["main", "load"]),
               (20, ["main", "load", "parse"]),
               (30, ["main", "save"]),
               (40, ["main"])]
    assert list(to_events(samples)) == [
        (10, "start", "main"), (10, "start", "load"),
        (20, "start", "parse"),
        (30, "end", "parse"), (30, "end", "load"), (30, "start", "save"),
        (40, "end", "save"),
        (40, "end", "main")]                 # still open: last time
    assert list(to_events([])) == []
    # [end test1]


def test_recursion():
    # [region recursion]
    samples = [(1, ["f"]), (2, ["f", "f"]), (3, ["f", "f", "f"]),
               (4, ["f"])]
    assert list(to_events(samples)) == [
        (1, "start", "f"), (2, "start", "f"), (3, "start", "f"),
        (4, "end", "f"), (4, "end", "f"),    # two inner calls end
        (4, "end", "f")]                     # the outer one, at the end
    # The caller changed, so "c" is a new call, not the old one.
    samples = [(1, ["a", "b", "c"]), (2, ["a", "x", "c"])]
    assert list(to_events(samples))[3:7] == [
        (2, "end", "c"), (2, "end", "b"),
        (2, "start", "x"), (2, "start", "c")]
    # [end recursion]


def test_simple_filter():
    samples = [(1, ["main"]), (2, ["main", "noise"]),
               (3, ["main", "work"]), (4, ["main", "work"]),
               (5, ["main"])]
    assert list(to_events_min(samples, n=2)) == [
        (1, "start", "main"),
        (3, "start", "work"),                # known at 4, starts at 3
        (5, "end", "work"), (5, "end", "main")]


def test_stage2():
    # [region test2]
    samples = [(1, ["main", "work"]), (2, ["main", "work"]),
               (3, ["main", "noise"]), (4, ["main", "work"]),
               (5, ["main"]), (6, ["main"])]
    assert list(to_events_smooth(samples, n=2)) == [
        (1, "start", "main"), (1, "start", "work"),
        (5, "end", "work"), (6, "end", "main")]     # one long call
    # [end test2]
    assert list(to_events_min(samples, n=2)) == [
        (1, "start", "main"), (1, "start", "work"),
        (3, "end", "work"), (6, "end", "main")]


def test_the_two_examples_of_the_question_page():
    first = [(10, ["A", "B"]), (20, ["A", "C"]), (30, [])]
    assert list(to_events_smooth(first, 1)) == [
        (10, "start", "A"), (10, "start", "B"), (20, "end", "B"),
        (20, "start", "C"), (30, "end", "C"), (30, "end", "A")]
    second = [(10, ["A", "B"]), (20, ["A", "C"]), (30, ["A", "C"]),
              (40, []), (50, [])]
    assert list(to_events_smooth(second, 2)) == [
        (10, "start", "A"), (20, "start", "C"),
        (40, "end", "C"), (40, "end", "A")]


def test_short_run_at_the_end_is_never_reported():
    samples = [(1, ["main"]), (2, ["main"]), (3, ["main", "late"])]
    assert list(to_events_smooth(samples, 2)) == [
        (1, "start", "main"), (3, "end", "main")]


def test_n_must_be_positive():
    for function in (to_events_min, to_events_smooth):
        with pytest.raises(ValueError):
            list(function([], 0))


# ---------- slow references that follow the definition word by word ----
# A frame is its full path from the outside: ("main", "load").
def paths(samples):
    return {tuple(stack[:d + 1]) for _, stack in samples
            for d in range(len(stack))}


def has(stack, path):
    return tuple(stack[:len(path)]) == path


def in_order(found):
    """By time, ends before starts, ends deep first, starts deep last."""
    found.sort(key=lambda e: (e[0], e[1] == "start",
                              len(e[2]) if e[1] == "start" else -len(e[2])))
    return [(time, kind, path[-1]) for time, kind, path in found]


def slow_min(samples, n):
    found, last = [], []
    for path in paths(samples):
        here = [has(stack, path) for _, stack in samples]
        i = 0
        for value, group in itertools.groupby(here):
            size = len(list(group))
            if value and size >= n:
                found.append((samples[i][0], "start", path))
                if i + size < len(samples):
                    found.append((samples[i + size][0], "end", path))
                else:
                    last.append((samples[-1][0], "end", path))
            i += size
    return in_order(found) + in_order(last)


def slow_smooth(samples, n):
    found, last = [], []
    for path in paths(samples):
        here = [has(stack, path) for _, stack in samples]
        active = False
        for i in range(n - 1, len(samples)):
            window = here[i - n + 1:i + 1]
            if not active and all(window):
                active = True
                found.append((samples[i - n + 1][0], "start", path))
            elif active and not any(window):
                active = False
                found.append((samples[i - n + 1][0], "end", path))
        if active:
            last.append((samples[-1][0], "end", path))
    return in_order(found) + in_order(last)


def random_samples(rng):
    samples, time, stack = [], 0, []
    for _ in range(rng.randint(0, 14)):
        time += rng.randint(1, 5)
        stack = stack[:rng.randint(0, len(stack))]
        stack = stack + [rng.choice("fg") for _ in range(rng.randint(0, 2))]
        if rng.random() < 0.3 and samples:
            stack = list(samples[-1][1])
        samples.append((time, stack))
    return samples


def replay(samples, events):
    """Rebuild every sample from the events."""
    stack, i, rebuilt = [], 0, []
    for number, (time, _) in enumerate(samples):
        while i < len(events) and events[i][0] == time:
            _, kind, name = events[i]
            if kind == "end":
                if number == len(samples) - 1 and stack == samples[-1][1]:
                    break                # these are the closing events
                assert stack.pop() == name
            else:
                stack.append(name)
            i += 1
        rebuilt.append(list(stack))
    return rebuilt


def check_shape(events):
    """Times never go back, and each end closes the newest start."""
    assert [e[0] for e in events] == sorted(e[0] for e in events)
    stack = []
    for _, kind, name in events:
        if kind == "start":
            stack.append(name)
        else:
            assert stack.pop() == name
    assert stack == []


def test_random():
    for seed in range(3000):
        rng = random.Random(seed)
        samples = random_samples(rng)
        plain = list(to_events(samples))
        check_shape(plain)
        assert replay(samples, plain) == [s for _, s in samples]
        assert plain == slow_min(samples, 1)
        for n in (1, 2, 3):
            fast = list(to_events_min(samples, n))
            check_shape(fast)
            assert fast == slow_min(samples, n)
            smooth = list(to_events_smooth(samples, n))
            check_shape(smooth)
            assert smooth == slow_smooth(samples, n)
        assert list(to_events_min(samples, 1)) == plain
        assert list(to_events_smooth(samples, 1)) == plain


def test_stream_without_end():
    """The functions are generators: they need no full list."""
    def endless():
        time = 0
        while True:
            time += 1
            yield time, ["main", "work"] if time % 10 < 5 else ["main"]

    first = list(itertools.islice(to_events_smooth(endless(), 3), 6))
    assert first == [(1, "start", "main"), (1, "start", "work"),
                     (5, "end", "work"), (10, "start", "work"),
                     (15, "end", "work"), (20, "start", "work")]


def test_deep_recursion():
    samples = [(1, ["f"] * 50_000), (2, ["f"])]
    assert len(list(to_events(samples))) == 100_000
