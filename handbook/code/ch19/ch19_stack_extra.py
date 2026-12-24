"""A simpler noise filter: only a start needs n samples in a row.

It is not printed in the book. An end is reported at once.
"""
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from ch19_stack_trace import Event, Sample, common_prefix


@dataclass
class Frame:
    name: str
    first_seen: int
    count: int = 0                      # samples in a row


def to_events_min(samples: Iterable[Sample],
                  n: int) -> Iterator[Event]:
    """Report only frames that are in at least `n` samples in a row."""
    if n < 1:
        raise ValueError("n must be at least 1")
    last_time = 0
    frames: list[Frame] = []            # the last sample, as frames
    for time, stack in samples:
        keep = common_prefix([f.name for f in frames], stack)
        while len(frames) > keep:
            gone = frames.pop()
            if gone.count >= n:         # it was reported, so close it
                yield time, "end", gone.name
        frames += [Frame(name, time) for name in stack[keep:]]
        for frame in frames:
            frame.count += 1
            if frame.count == n:        # now we are sure: report late
                yield frame.first_seen, "start", frame.name
        last_time = time
    for frame in reversed(frames):
        if frame.count >= n:
            yield last_time, "end", frame.name
