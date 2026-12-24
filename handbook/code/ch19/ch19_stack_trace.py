"""Turn sampled call stacks into start and end events."""
from collections import deque
from collections.abc import Iterable, Iterator

# [region stage1]
Sample = tuple[int, list[str]]          # time, stack (outermost first)
Event = tuple[int, str, str]            # time, "start" or "end", name


def common_prefix(a: list[str], b: list[str]) -> int:
    """How many frames, from the outside, are the same."""
    count = 0
    for x, y in zip(a, b):
        if x != y:
            break
        count += 1
    return count


def to_events(samples: Iterable[Sample]) -> Iterator[Event]:
    last_time, open_stack = 0, []
    for time, stack in samples:
        keep = common_prefix(open_stack, stack)
        for name in reversed(open_stack[keep:]):     # innermost first
            yield time, "end", name
        for name in stack[keep:]:                    # outermost first
            yield time, "start", name
        last_time, open_stack = time, list(stack)
    for name in reversed(open_stack):       # still open at the end
        yield last_time, "end", name
# [end stage1]


# [region stage2]
def to_events_smooth(samples: Iterable[Sample],
                     n: int) -> Iterator[Event]:
    """A start and an end both need `n` samples in a row."""
    if n < 1:
        raise ValueError("n must be at least 1")
    times: deque[int] = deque(maxlen=n)  # the last n sample times
    raw: list[str] = []                 # the last sample
    present: list[int] = []             # per raw frame: seen in a row
    active: list[str] = []              # frames that we have reported
    absent: list[int] = []              # per active frame: missed in a row
    for time, stack in samples:
        times.append(time)
        keep = common_prefix(raw, stack)
        present = [c + 1 for c in present[:keep]]
        present += [1] * (len(stack) - keep)
        raw = list(stack)
        same = common_prefix(active, stack)
        absent = [0] * same + [c + 1 for c in absent[same:]]
        # Everything confirmed now began n - 1 samples ago: times[0].
        while absent and absent[-1] >= n:
            absent.pop()
            yield times[0], "end", active.pop()
        while len(active) < len(raw) and present[len(active)] >= n:
            yield times[0], "start", raw[len(active)]
            active.append(raw[len(active)])
            absent.append(0)
    for name in reversed(active):
        yield times[-1], "end", name
# [end stage2]
