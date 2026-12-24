"""A small debugging exercise: count open tickets per customer."""
from collections import Counter

Event = tuple[str, int, str]      # customer, ticket number, new status


# [region broken]
def open_tickets_old(events: list[Event]) -> dict[str, int]:
    """Events are sorted by time, the oldest is first."""
    counts, last = {}, {}
    for customer, ticket, status in events:
        if status == "open" and last.get(ticket) != "open":
            counts[customer] = counts.get(customer, 0) + 1
        elif status == "closed":
            counts[customer] -= 1
        last[ticket] = status
    return counts
# [end broken]


# [region fixed]
def open_tickets(events: list[Event]) -> dict[str, int]:
    """A ticket is open if its last status is not 'closed'."""
    last = {(customer, ticket): status
            for customer, ticket, status in events}
    return dict(Counter(customer for (customer, _), status in last.items()
                        if status != "closed"))
# [end fixed]
