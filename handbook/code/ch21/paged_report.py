"""The task of the sample session: count open tickets per customer."""
from collections import Counter
from collections.abc import Callable
from typing import Any

GetPage = Callable[[str | None], dict[str, Any]]


# [region suggested]
def open_tickets_suggested(get_page: GetPage) -> Counter[str]:
    tickets, cursor = [], None
    while True:
        page = get_page(cursor)
        if not page["items"]:
            break
        for ticket in page["items"]:
            if ticket not in tickets:
                tickets.append(ticket)
        cursor = page["next"]
    return Counter(t["customer"] for t in tickets
                   if t["status"] == "open")
# [end suggested]


# [region accepted]
def open_tickets(get_page: GetPage, max_pages: int = 1000) -> Counter[str]:
    latest: dict[int, dict[str, Any]] = {}
    cursor = None
    for _ in range(max_pages):
        page = get_page(cursor)
        for ticket in page["items"]:
            latest[ticket["id"]] = ticket       # the last state wins
        cursor = page["next"]
        if cursor is None:
            return Counter(t["customer"] for t in latest.values()
                           if t["status"] == "open")
    raise RuntimeError(f"more than {max_pages} pages")
# [end accepted]
