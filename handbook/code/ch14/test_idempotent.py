import sqlite3
import threading

import pytest

from idempotent import LeaseLost, StillRunning, ToolRunner


class TicketSystem:
    """The other system. It can lose the answer after it did the work."""

    def __init__(self):
        self.tickets, self.lose_next_answer, self.down = {}, False, False

    def create(self, key):
        if self.down:
            raise TimeoutError("no connection")
        ticket = f"T-{len(self.tickets) + 1}"
        self.tickets.setdefault(key, []).append(ticket)
        if self.lose_next_answer:
            self.lose_next_answer = False
            raise TimeoutError("no answer")
        return ticket

    def find(self, key):
        return self.tickets.get(key, [None])[0]


@pytest.fixture
def runner():
    return ToolRunner(sqlite3.connect(":memory:"))


def test_second_run_returns_the_saved_result(runner):
    system = TicketSystem()
    first = runner.run("run-1/step-2", system.create, system.find)
    again = runner.run("run-1/step-2", system.create, system.find)
    assert first == again == "T-1"
    assert system.tickets == {"run-1/step-2": ["T-1"]}


def test_answer_lost_after_the_work_was_done(runner):
    system = TicketSystem()
    system.lose_next_answer = True
    with pytest.raises(TimeoutError):
        runner.run("k", system.create, system.find)
    assert runner.run("k", system.create, system.find) == "T-1"
    assert system.tickets == {"k": ["T-1"]}  # still one ticket


def test_failure_before_the_work(runner):
    system = TicketSystem()
    system.down = True
    with pytest.raises(TimeoutError):
        runner.run("k", system.create, system.find)
    system.down = False
    assert runner.run("k", system.create, system.find) == "T-1"


def test_other_keys_are_other_steps(runner):
    system = TicketSystem()
    for key in ("a", "ä", ""):
        runner.run(key, system.create, system.find)
    assert len(system.tickets) == 3


def test_crashed_worker_is_replaced_after_the_lease():
    now = [1000.0]
    db = sqlite3.connect(":memory:")
    runner = ToolRunner(db, lease_s=120, clock=lambda: now[0])
    # A worker took the step at 1000 and crashed.
    db.execute("INSERT INTO steps VALUES ('k', 'dead', 1120, NULL)")
    system = TicketSystem()
    with pytest.raises(StillRunning):
        runner.run("k", system.create, system.find)
    now[0] = 990.0  # the clock goes back: still safe
    with pytest.raises(StillRunning):
        runner.run("k", system.create, system.find)
    now[0] = 1120.0
    assert runner.run("k", system.create, system.find) == "T-1"


def test_clock_that_starts_near_zero():
    runner = ToolRunner(sqlite3.connect(":memory:"), clock=lambda: 0.5)
    system = TicketSystem()
    system.down = True
    with pytest.raises(TimeoutError):
        runner.run("k", system.create, system.find)
    system.down = False
    assert runner.run("k", system.create, system.find) == "T-1"


def two_workers(tmp_path):
    now, path = [1000.0], str(tmp_path / "steps.db")
    return now, [ToolRunner(sqlite3.connect(path), 120, lambda: now[0])
                 for _ in range(3)]


def test_limit_action_slower_than_the_lease_acts_twice(tmp_path):
    """The code cannot stop this. But it tells us."""
    now, (one, two, three) = two_workers(tmp_path)
    acted = []

    def slow(key):
        acted.append("one")
        now[0] += 130  # longer than the lease of 120 seconds
        two.run(key, lambda k: acted.append("two") or "T-2", lambda k: None)
        return "T-1"
    with pytest.raises(LeaseLost):
        one.run("k", slow, lambda k: None)
    assert acted == ["one", "two"]
    # The saved result is still the one that the second worker returned.
    assert three.run("k", slow, lambda k: None) == "T-2"


def test_late_failure_does_not_free_the_step_of_another(tmp_path):
    now, (one, two, three) = two_workers(tmp_path)
    acted = []

    def slow_failure(key):
        now[0] += 130
        # A second worker takes the step and is still busy with it.
        two._write("UPDATE steps SET owner = 'two', busy_until = ?",
                   now[0] + 120)
        raise TimeoutError
    with pytest.raises(TimeoutError):
        one.run("k", slow_failure, lambda k: None)
    with pytest.raises(StillRunning):
        three.run("k", lambda k: acted.append("three") or "T", lambda k: None)
    assert acted == []


class SlowSystem:
    """It shows a new ticket only after a while."""

    def __init__(self, checks_keys):
        self.tickets, self.checks_keys = [], checks_keys
        self.lose_next_answer = True

    def create(self, key):
        if not (self.checks_keys and key in self.tickets):
            self.tickets.append(key)
        if self.lose_next_answer:
            self.lose_next_answer = False
            raise TimeoutError
        return "T-1"


@pytest.mark.parametrize("checks_keys, tickets", [(False, 2), (True, 1)])
def test_lookup_too_early(runner, checks_keys, tickets):
    """Only a system that checks the key itself is really safe."""
    system = SlowSystem(checks_keys)
    with pytest.raises(TimeoutError):
        runner.run("k", system.create, lambda k: None)
    runner.run("k", system.create, lambda k: None)
    assert len(system.tickets) == tickets


def test_many_workers_one_ticket(tmp_path):
    path, system = str(tmp_path / "steps.db"), TicketSystem()
    ToolRunner(sqlite3.connect(path))  # create the table first
    outcomes, barrier = [], threading.Barrier(16)

    def work():
        runner = ToolRunner(sqlite3.connect(path, timeout=30))
        barrier.wait()
        try:
            outcomes.append(runner.run("k", system.create, system.find))
        except StillRunning:
            outcomes.append("later")
    threads = [threading.Thread(target=work) for _ in range(16)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(outcomes) == 16
    assert set(outcomes) <= {"T-1", "later"} and "T-1" in outcomes
    assert system.tickets == {"k": ["T-1"]}
