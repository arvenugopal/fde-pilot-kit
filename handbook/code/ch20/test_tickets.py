import random

import pytest

from shrink import shrink
from tickets import Event, open_tickets, open_tickets_old


def big_log(seed: int = 5) -> list[Event]:
    """5,000 events for 1,200 tickets, some wait and open again."""
    rng = random.Random(seed)
    status: dict[int, str] = {}
    events: list[Event] = []
    while len(events) < 5_000:
        ticket = rng.randrange(1_200)
        now = status.get(ticket)
        after = {None: ["open"], "open": ["closed", "waiting", "open"],
                 "waiting": ["open", "waiting"], "closed": ["open"]}[now]
        status[ticket] = rng.choice(after)
        events.append((f"C{ticket % 40}", ticket, status[ticket]))
    return events


# [region shrink]
def too_many(events: list[Event]) -> bool:
    """More open tickets than tickets: this can never be right."""
    try:
        counts = open_tickets_old(events)
    except KeyError:
        return False              # a different problem, look at it later
    return any(count > len({t for c, t, _ in events if c == customer})
               for customer, count in counts.items())


def test_smallest_failing_log():
    small = shrink(big_log(), too_many)
    assert [status for _, _, status in small] == ["open", "waiting", "open"]
    assert len({ticket for _, ticket, _ in small}) == 1
# [end shrink]


# [region regression]
@pytest.mark.parametrize("states, expected", [
    (["open", "waiting", "open"], 1),         # the bug from the customer
    (["open", "open"], 1), (["open", "closed"], 0),
    (["open", "closed", "closed"], 0), (["closed"], 0),
    (["open", "closed", "open"], 1), (["waiting"], 1)])
def test_open_tickets(states, expected):
    events = [("A", 1, status) for status in states]
    assert open_tickets(events).get("A", 0) == expected
# [end regression]


def test_old_version_is_really_broken():
    states = ["open", "waiting", "open"]
    events = [("A", 1, status) for status in states]
    assert open_tickets_old(events) == {"A": 2}
    with pytest.raises(KeyError):
        open_tickets_old([("A", 1, "closed")])


def test_fixed_version_on_the_big_log():
    events = big_log()
    final = {ticket: status for _, ticket, status in events}
    wanted = sum(status != "closed" for status in final.values())
    assert sum(open_tickets(events).values()) == wanted
    assert open_tickets([]) == {}


def test_same_ticket_number_at_two_customers():
    events = [("A", 1, "open"), ("B", 1, "open"), ("A", 1, "closed")]
    assert open_tickets(events) == {"B": 1}
