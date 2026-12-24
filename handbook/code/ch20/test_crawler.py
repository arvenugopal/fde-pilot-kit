import asyncio

import pytest

from crawler import Page, crawl, normalise
from jump_loop import run_fast

SHOP = "https://shop.test"


class FakeSite:
    """A web site in a dictionary. Every answer takes two seconds."""

    def __init__(self, pages: dict[str, str], robots: str = "") -> None:
        self.pages = {"/robots.txt": robots, **pages}
        self.starts: list[tuple[float, str]] = []
        self.active = self.max_active = 0

    async def fetch(self, url: str) -> Page:
        path = url.removeprefix(SHOP)
        self.starts.append((asyncio.get_running_loop().time(), path))
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        try:
            if path == "/hangs":
                await asyncio.sleep(1_000_000)
            await asyncio.sleep(2)
        finally:
            self.active -= 1
        if path == "/broken":
            raise ConnectionError("no answer")
        if path.startswith("/calendar"):      # a trap without an end
            day = int(path.rpartition("=")[2])
            return Page(200, f'<a href="/calendar?day={day + 1}">next</a>')
        if path not in self.pages:
            return Page(404)
        return Page(200, self.pages[path])


def links(*targets: str) -> str:
    return " ".join(f'<a href="{target}">x</a>' for target in targets)


def test_crawls_each_page_once_and_stays_on_the_site():
    site = FakeSite({
        "/": links("/a", "a#top", "HTTPS://SHOP.test:443/a", "/b",
                   "https://other.test/", "mailto:x@y.z", "/private/x",
                   "http://shop.test/a", "https://shop.test:8443/a"),
        "/a": links("/", "b", "/missing", "/broken", "/hangs"),
        "/b": links("/a", "/b", "https://shop.test.evil.test/")},
        robots="User-agent: *\nDisallow: /private")
    found = run_fast(crawl(SHOP, site.fetch))
    assert {url.removeprefix(SHOP): text for url, text in found.items()} == {
        "/": "200", "/a": "200", "/b": "200", "/missing": "404",
        "/broken": "ConnectionError('no answer')", "/hangs": "TimeoutError()"}
    paths = [path for _, path in site.starts]
    assert len(paths) == len(set(paths)) == 7


@pytest.mark.parametrize("workers, delay, expected_speed", [
    (2, 0.5, 1.0), (10, 0.5, 2.0), (1, 0.0, 0.5)])
def test_polite_and_as_fast_as_the_text_says(workers, delay, expected_speed):
    names = [f"/p{n}" for n in range(200)]
    site = FakeSite({"/": links(*names), **{name: "" for name in names}})
    found = run_fast(crawl(SHOP, site.fetch, workers=workers, delay=delay))
    assert len(found) == 201
    times = [time for time, _ in site.starts]
    assert min(b - a for a, b in zip(times, times[1:])) >= delay - 1e-9
    assert site.max_active <= workers
    assert 200 / times[-1] == pytest.approx(expected_speed, rel=0.05)


def test_endless_calendar_stops():
    site = FakeSite({"/": links("/calendar?day=1")})
    assert len(run_fast(crawl(SHOP, site.fetch, max_pages=20))) == 20


@pytest.mark.parametrize("answer, allowed", [
    (Page(404), True), (Page(403), True), (Page(500), False),
    (ConnectionError("no network"), False), (None, False)])
def test_robots_answers(answer, allowed):
    async def fetch(url: str) -> Page:
        if not url.endswith("robots.txt"):
            return Page(200)
        if answer is None:
            await asyncio.sleep(1_000_000)
        if isinstance(answer, Exception):
            raise answer
        return answer

    found = run_fast(crawl(SHOP, fetch))
    assert found == ({SHOP + "/": "200"} if allowed else {})


def test_robots_rules_with_the_specific_rule_first():
    site = FakeSite({"/": links("/a/b", "/a/c"), "/a/b": ""},
                    robots="User-agent: *\nAllow: /a/b\nDisallow: /a")
    found = run_fast(crawl(SHOP, site.fetch))
    assert list(found) == [SHOP + "/", SHOP + "/a/b"]


def test_redirects():
    async def fetch(url: str) -> Page:
        if url.endswith("robots.txt"):
            return Page(404)
        if url == SHOP + "/":
            return Page(200, links("/more"), "https://www.shop.test/")
        if url == SHOP + "/old":
            return Page(200, links("part"), SHOP + "/new/")
        return Page(200)

    # to another host: visible in the result, and not followed
    assert run_fast(crawl(SHOP, fetch)) == {
        SHOP + "/": "redirect to https://www.shop.test/"}
    # on the same site: links start from the final address
    assert list(run_fast(crawl(SHOP + "/old", fetch))) == [
        SHOP + "/old", SHOP + "/new/part"]


@pytest.mark.parametrize("link, expected", [
    ("", "https://h.test/a/b"), ("c", "https://h.test/a/c"),
    ("/c", "https://h.test/c"), ("../c", "https://h.test/c"),
    ("?q=1", "https://h.test/a/b?q=1"), ("#x", "https://h.test/a/b"),
    ("//H.TEST", "https://h.test/"), (" /c ", "https://h.test/c"),
    ("http://h.test:80/", "http://h.test/"),
    ("http://h.test:8080/", "http://h.test:8080/"),
    ("javascript:void(0)", None), ("mailto:a@b.c", None),
    ("tel:123", None), ("http://[broken", None),
    ("http://h.test:99999/", None), ("https://", "https://h.test/a/b"),
    ("http://[::1]:8000/x", "http://[::1]:8000/x")])
def test_normalise(link, expected):
    assert normalise("https://h.test/a/b", link) == expected


def test_bad_start_and_strange_html():
    site = FakeSite({"/": "<a><a href><A HREF=/x>x</a><p <b <a href='"})
    assert run_fast(crawl(SHOP, site.fetch))[SHOP + "/x"] == "404"
    with pytest.raises(ValueError):
        run_fast(crawl("not a url", site.fetch))


def test_cancel_leaves_no_worker_behind():
    async def main() -> None:
        site = FakeSite({"/": links("/hangs")})
        task = asyncio.create_task(crawl(SHOP, site.fetch, seconds=1e6))
        await asyncio.sleep(10)
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        assert asyncio.all_tasks() == {asyncio.current_task()}
        assert site.active == 0

    run_fast(main())
