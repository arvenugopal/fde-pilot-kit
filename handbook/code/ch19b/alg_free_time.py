"""Free time between bookings, and how many servers we need."""

# [region solution]
Slot = tuple[int, int]                   # [start, end), in minutes


def merge(slots: list[Slot]) -> list[Slot]:
    merged: list[Slot] = []
    for start, end in sorted(slots):
        if end < start:
            raise ValueError(f"ends before it starts: {start}, {end}")
        if start == end:
            continue                     # an empty slot blocks nothing
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def free_time(slots: list[Slot], opens: int, closes: int,
              at_least: int = 1) -> list[Slot]:
    gaps = []
    free_from = opens
    for start, end in merge(slots):
        gaps.append((free_from, min(start, closes)))
        free_from = max(free_from, end)
    gaps.append((free_from, closes))
    return [(a, b) for a, b in gaps if b - a >= at_least]
# [end solution]


# [region servers]
def servers_needed(jobs: list[Slot]) -> int:
    events = []
    for start, end in jobs:
        events.append((start, 1))
        events.append((end, -1))
    running = most = 0
    for _, change in sorted(events):     # at the same time, -1 comes first
        running += change
        most = max(most, running)
    return most
# [end servers]


# [region greedy]
def most_bookings(slots: list[Slot]) -> list[Slot]:
    """Accept as many slots as possible for one room."""
    accepted: list[Slot] = []
    for start, end in sorted(slots, key=lambda slot: (slot[1], slot[0])):
        if not accepted or start >= accepted[-1][1]:
            accepted.append((start, end))
    return accepted
# [end greedy]
