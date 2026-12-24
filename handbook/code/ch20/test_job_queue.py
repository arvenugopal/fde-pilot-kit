import threading
from collections import Counter

from job_queue import (FairJobQueue, JobQueue, PermanentError,
                       work_until_empty)


class Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


def make(kind=JobQueue, **options):
    clock = Clock()
    return kind(clock=clock, **options), clock


def claimed(queue) -> str | None:
    lease = queue.claim()
    return lease.job.id if lease else None


# [region test]
def test_priority_first_then_oldest():
    queue, _ = make()
    for job_id, priority in [("a", 5), ("b", 1), ("c", 5), ("d", 1)]:
        assert queue.submit(job_id, None, priority)
    assert not queue.submit("a", None)        # same id: ignored
    assert [claimed(queue) for _ in range(5)] == ["b", "d", "a", "c", None]


# [region waiting]
def test_waiting_retry_does_not_block_other_jobs():
    queue, clock = make()
    queue.submit("urgent", None, 0)
    queue.submit("normal", None, 5)
    queue.failed(queue.claim(), "time-out")   # urgent waits 1 second
    assert claimed(queue) == "normal"
    assert claimed(queue) is None
    clock.now = 1.0
    assert claimed(queue) == "urgent"
# [end waiting]


def test_dead_letter_after_three_attempts():
    queue, clock = make(max_attempts=3)
    queue.submit("x", None)
    for wait in (1, 2, 0):
        queue.failed(queue.claim(), "boom")
        clock.now += wait
    assert claimed(queue) is None
    assert [(j.id, j.attempts, j.last_error) for j in queue.dead] == [
        ("x", 3, "boom")]


# [region lost]
def test_lost_worker_cannot_finish_a_job_of_somebody_else():
    queue, clock = make(lease_time=60)
    queue.submit("x", None)
    slow = queue.claim()
    clock.now = 60                            # the lease is over
    assert queue.claim() is None              # retry waits 1 second
    clock.now = 61
    fast = queue.claim()
    assert not queue.done(slow)               # too late, ignored
    assert queue.done(fast)
    assert not queue.done(fast)
# [end lost]
# [end test]


def test_job_that_kills_every_worker_is_buried():
    queue, clock = make(max_attempts=2, lease_time=10)
    queue.submit("killer", None)
    for _ in range(10):
        queue.claim()
        clock.now += 20
    assert [job.id for job in queue.dead] == ["killer"]
    assert queue.dead[0].last_error == "lease expired"


def test_permanent_error_is_not_retried():
    queue, _ = make()
    queue.submit("bad", "bad")
    queue.submit("ok", "ok")
    seen = []

    def handler(data):
        seen.append(data)
        if data == "bad":
            raise PermanentError("no such customer")

    work_until_empty(queue, handler)
    assert seen == ["bad", "ok"]
    assert [job.attempts for job in queue.dead] == [1]
    assert queue.leases == {}


def test_worker_waits_for_the_retry():
    """The first version of this worker stopped after the first error."""
    queue, clock = make(base_delay=5)
    queue.submit("a", "a")
    seen = []

    def handler(data):
        seen.append(clock.now)
        if len(seen) < 3:
            raise ConnectionError("not now")

    def sleep(seconds: float) -> None:
        clock.now += seconds

    work_until_empty(queue, handler, sleep)
    assert len(seen) == 3 and seen[1] >= 5 and seen[2] >= seen[1] + 10
    assert not queue.pending() and not queue.dead


def test_worker_takes_over_the_job_of_a_dead_worker():
    queue, clock = make(lease_time=60)
    queue.submit("a", "a")
    queue.claim()                             # this worker never comes back
    seen = []

    def sleep(seconds: float) -> None:
        clock.now += seconds

    work_until_empty(queue, seen.append, sleep)
    assert seen == ["a"] and 61 <= clock.now < 62


def test_aging_stops_starvation():
    for kind, expected in ((JobQueue, "new_urgent"), (FairJobQueue, "old")):
        queue, clock = make(kind)
        queue.submit("old", None, 5)
        clock.now = 301                       # 5 steps x 60 s, plus 1
        queue.submit("new_urgent", None, 0)
        assert claimed(queue) == expected


def test_backoff_times():
    queue, clock = make(max_attempts=5, base_delay=1.0)
    queue.submit("x", None)
    waits = []
    for _ in range(4):
        queue.failed(queue.claim(), "e")
        start = clock.now
        while claimed_lease_missing(queue):
            clock.now += 0.5
        waits.append(clock.now - start)
    assert waits == [1, 2, 4, 8]


def claimed_lease_missing(queue) -> bool:
    """True while the job still waits. Looks only, claims nothing."""
    with queue.lock:
        queue._wake_up()
        return not queue.ready


def test_eight_threads_do_every_job_exactly_once():
    queue = JobQueue()
    for n in range(4_000):
        queue.submit(str(n), n, n % 3)
    seen: Counter[int] = Counter()
    lock = threading.Lock()

    def handler(n: int) -> None:
        with lock:
            seen[n] += 1

    threads = [threading.Thread(target=work_until_empty,
                                args=(queue, handler)) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(seen) == 4_000 and set(seen.values()) == {1}
    assert not queue.dead and not queue.leases
