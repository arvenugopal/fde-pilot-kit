import pytest

from paged_report import open_tickets, open_tickets_suggested


# [region tests]
def t(number, customer, status="open"):
    return {"id": number, "customer": customer, "status": status}


def pages(*items):
    """A fake API with cursors: None, '1', '2', ..."""
    def get_page(cursor):
        i = int(cursor or 0)
        more = str(i + 1) if i + 1 < len(items) else None
        return {"items": items[i], "next": more}
    return get_page


def test_three_pages_with_an_empty_one_in_the_middle():
    api = pages([t(1, "Ana")], [], [t(2, "Ana"), t(3, "Jörg")])
    assert open_tickets(api) == {"Ana": 2, "Jörg": 1}


def test_ticket_that_changes_while_we_read():
    api = pages([t(1, "Ana")], [t(1, "Ana", "closed")])
    assert open_tickets(api) == {}
# [end tests]


def test_empty_and_endless():
    assert open_tickets(pages([])) == {}
    with pytest.raises(RuntimeError, match="1000 pages"):
        open_tickets(lambda cursor: {"items": [t(1, "A")], "next": "x"})


def test_the_suggestion_never_ends():
    calls = 0
    api = pages([t(1, "Ana")], [t(2, "Ana")])

    def counted(cursor):
        nonlocal calls
        calls += 1
        if calls > 50:
            raise TimeoutError
        return api(cursor)
    with pytest.raises(TimeoutError):
        open_tickets_suggested(counted)


def test_the_suggestion_stops_at_an_empty_page_and_counts_old_states():
    api = pages([t(1, "Ana")], [], [t(2, "Ana")])
    assert open_tickets_suggested(api) == {"Ana": 1}         # should be 2
    api = pages([t(1, "Ana")], [t(1, "Ana", "closed")], [])
    assert open_tickets_suggested(api) == {"Ana": 1}         # should be 0
