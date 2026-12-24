"""Job queue in one process: priorities, retries, dead letters."""
import heapq
import itertools
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


# [region types]
@dataclass
class Job:
    id: str
    data: Any
    priority: int                 # 0 is the most important
    submitted: float
    attempts: int = 0
    last_error: str = ""

@dataclass(frozen=True)
class Lease:
    """The right to work on a job until a fixed time."""
    job: Job
    number: int                   # which attempt this lease belongs to
    until: float
# [end types]


# [region public]
class JobQueue:
    def __init__(self, *, max_attempts: int = 3, lease_time: float = 60,
                 base_delay: float = 1.0,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.max_attempts, self.lease_time = max_attempts, lease_time
        self.base_delay, self.clock = base_delay, clock
        self.known: set[str] = set()
        self.ready: list[tuple] = []          # heap: (rank, order, job)
        self.later: list[tuple] = []          # heap: (time, order, job)
        self.leases: dict[str, Lease] = {}
        self.dead: list[Job] = []
        self.order = itertools.count()        # first in, first out
        self.lock = threading.Lock()

    def rank(self, job: Job) -> float:
        return job.priority

    def submit(self, job_id: str, data: Any, priority: int = 5) -> bool:
        """False means: this id was submitted before."""
        with self.lock:
            if job_id in self.known:
                return False
            self.known.add(job_id)
            self._make_ready(Job(job_id, data, priority, self.clock()))
            return True

    def claim(self) -> Lease | None:
        """Give the best ready job to a worker."""
        with self.lock:
            self._wake_up()
            if not self.ready:
                return None
            *_, job = heapq.heappop(self.ready)
            job.attempts += 1
            lease = Lease(job, job.attempts, self.clock() + self.lease_time)
            self.leases[job.id] = lease
            return lease

    def done(self, lease: Lease) -> bool:
        """False means: too late, another worker has the job now."""
        with self.lock:
            return self._give_back(lease)

    def failed(self, lease: Lease, error: str, retry: bool = True) -> bool:
        with self.lock:
            if not self._give_back(lease):
                return False
            self._retry_or_bury(lease.job, error, retry)
            return True

    def pending(self) -> bool:
        """True while a job is ready, waiting or in work."""
        with self.lock:
            return bool(self.ready or self.later or self.leases)
    # [end public]

    # [region private]
    # These methods are called with the lock held.
    def _make_ready(self, job: Job) -> None:
        heapq.heappush(self.ready, (self.rank(job), next(self.order), job))

    def _give_back(self, lease: Lease) -> bool:
        current = self.leases.get(lease.job.id)
        if current is None or current.number != lease.number:
            return False
        del self.leases[lease.job.id]
        return True

    def _retry_or_bury(self, job: Job, error: str, retry: bool) -> None:
        job.last_error = error
        if not retry or job.attempts >= self.max_attempts:
            self.dead.append(job)
            return
        when = self.clock() + self.base_delay * 2 ** (job.attempts - 1)
        heapq.heappush(self.later, (when, next(self.order), job))

    def _wake_up(self) -> None:
        now = self.clock()
        for lease in list(self.leases.values()):
            if lease.until <= now:            # the worker is lost
                self._give_back(lease)
                self._retry_or_bury(lease.job, "lease expired", True)
        while self.later and self.later[0][0] <= now:
            self._make_ready(heapq.heappop(self.later)[2])
    # [end private]


# [region aging]
class FairJobQueue(JobQueue):
    """One priority step is worth 60 seconds of waiting."""

    def rank(self, job: Job) -> float:
        return job.submitted + 60 * job.priority
# [end aging]


# [region worker]
class PermanentError(Exception):
    """Trying again cannot help, for example: broken input."""

def work_until_empty(queue: JobQueue, handler: Callable[[Any], None],
                     sleep: Callable[[float], None] = time.sleep) -> None:
    while queue.pending():
        lease = queue.claim()
        if lease is None:                     # jobs wait for a retry, or
            sleep(0.1)                        # another worker has them
            continue
        try:
            handler(lease.job.data)
        except PermanentError as error:
            queue.failed(lease, str(error), retry=False)
        except Exception as error:            # the worker must survive
            queue.failed(lease, repr(error))
        else:
            queue.done(lease)
# [end worker]
