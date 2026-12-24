"""Polite concurrent crawler for one web site."""
import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser


@dataclass
class Page:
    status: int
    html: str = ""
    url: str = ""                 # final address after redirects


Fetch = Callable[[str], Awaitable[Page]]


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        href = dict(attrs).get("href")
        if tag == "a" and href:
            self.links.append(href)


def links_of(html: str) -> list[str]:
    parser = LinkParser()
    parser.feed(html)
    return parser.links


async def load_rules(site: str, fetch: Fetch,
                     seconds: float) -> RobotFileParser:
    """No answer or a 5xx answer: nothing is allowed. 4xx: everything."""
    rules = RobotFileParser()
    try:
        async with asyncio.timeout(seconds):
            page = await fetch(site + "/robots.txt")
    except Exception:
        page = Page(503)
    if page.status >= 500:
        rules.parse(["User-agent: *", "Disallow: /"])
    else:
        rules.parse(page.html.splitlines() if page.status == 200 else [])
    return rules


# [region normalise]
def normalise(base: str, link: str) -> str | None:
    """Absolute address in one form. None if it is not a web page."""
    try:
        parts = urlsplit(urldefrag(urljoin(base, link.strip())).url)
        port = parts.port
    except ValueError:                        # for example http://[broken
        return None
    host = parts.hostname
    if parts.scheme not in ("http", "https") or not host:
        return None
    if ":" in host:                           # IPv6 address
        host = f"[{host}]"
    if port and port != {"http": 80, "https": 443}[parts.scheme]:
        host = f"{host}:{port}"
    return urlunsplit((parts.scheme, host, parts.path or "/",
                       parts.query, ""))
# [end normalise]


def site_of(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}"


# [region crawl]
async def crawl(start: str, fetch: Fetch, *, workers: int = 2,
                delay: float = 0.5, max_pages: int = 1000,
                seconds: float = 10.0) -> dict[str, str]:
    """Return a status or an error text for each address."""
    first = normalise(start, "")
    if first is None:
        raise ValueError(f"not a web address: {start}")
    clock = asyncio.get_running_loop().time
    site = site_of(first)
    rules = await load_rules(site, fetch, seconds)
    next_start = clock() + delay
    found: dict[str, str] = {}
    seen: set[str] = set()
    queue: asyncio.Queue[str] = asyncio.Queue()

    def add(url: str | None) -> None:
        if (url and url not in seen and site_of(url) == site
                and rules.can_fetch("study-bot", url)
                and len(seen) < max_pages):
            seen.add(url)                     # now, not after the download
            queue.put_nowait(url)

    async def visit(url: str) -> str:
        nonlocal next_start
        begin = max(clock(), next_start)
        next_start = begin + delay            # reserve before waiting
        await asyncio.sleep(begin - clock())
        async with asyncio.timeout(seconds):
            page = await fetch(url)
        final = normalise(page.url, "") or url
        if site_of(final) != site:
            return f"redirect to {final}"
        if page.status == 200:
            for link in links_of(page.html):
                add(normalise(final, link))
        return str(page.status)

    async def work() -> None:
        while True:
            url = await queue.get()
            try:
                found[url] = await visit(url)
            except Exception as error:        # one bad page, not the end
                found[url] = repr(error)
            finally:
                queue.task_done()

    add(first)
    tasks = [asyncio.create_task(work()) for _ in range(workers)]
    try:
        await queue.join()                    # all added pages are done
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    return found
# [end crawl]
