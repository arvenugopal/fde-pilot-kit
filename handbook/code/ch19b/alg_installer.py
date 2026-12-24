"""Learning round exercise: a package installer with threads."""
from collections.abc import Sequence
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from graphlib import TopologicalSorter
from typing import Protocol


# [region repo]
class Repo(Protocol):
    """KeyError: not in this repository. OSError: network problem."""

    def needs(self, name: str) -> list[str]:
        """The names of the direct dependencies."""

    def fetch(self, name: str) -> bytes:
        """The package itself."""
# [end repo]


# [region stage1]
class NotAvailable(Exception):
    pass


def ask_all(repos: Sequence[Repo], method: str, name: str):
    """Ask the repositories in order. The first answer wins."""
    for repo in repos:
        try:
            return getattr(repo, method)(name)
        except (KeyError, OSError):
            continue                     # not here, or down: try the next
    raise NotAvailable(name)
# [end stage1]


# [region stage2]
def plan(wanted: list[str], repos: Sequence[Repo]
         ) -> tuple[dict[str, list[str]], set[str]]:
    """Package -> its direct needs, and the packages we cannot read."""
    graph: dict[str, list[str]] = {}
    unknown: set[str] = set()
    todo = list(wanted)
    while todo:
        name = todo.pop()
        if name in graph:
            continue
        try:
            graph[name] = ask_all(repos, "needs", name)
        except NotAvailable:
            graph[name] = []
            unknown.add(name)            # never install without its needs
        todo += graph[name]
    return graph, unknown
# [end stage2]


# [region stage3]
def install(wanted: list[str], repos: Sequence[Repo],
            workers: int = 4) -> dict[str, str]:
    graph, unknown = plan(wanted, repos)
    order = TopologicalSorter(graph)
    order.prepare()                      # CycleError if there is a cycle
    report: dict[str, str] = {}
    running = {}                         # future -> package name
    with ThreadPoolExecutor(max_workers=workers) as pool:
        while order.is_active():
            for name in order.get_ready():
                if name in unknown:
                    report[name] = "failed"
                elif any(report[need] != "ok" for need in graph[name]):
                    report[name] = "skipped"
                else:
                    job = pool.submit(ask_all, repos, "fetch", name)
                    running[job] = name
                    continue
                order.done(name)
            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            for job in finished:
                name = running.pop(job)
                report[name] = "failed" if job.exception() else "ok"
                order.done(name)
    return report
# [end stage3]
