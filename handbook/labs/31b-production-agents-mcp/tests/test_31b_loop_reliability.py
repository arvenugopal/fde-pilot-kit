"""Lab 2 and 4: loop stop conditions, retries, breaker, timeouts."""

import random

import pytest
from agent_service.agent import Agent, Limits
from agent_service.audit import AuditTrail
from agent_service.config import DATA
from agent_service.planner import ScriptedPlanner
from agent_service.policy import ApprovalStore
from agent_service.reliability import (CircuitBreaker, CircuitOpen,
                                       ToolTimeout, backoff_delays,
                                       call_with_policy)
from agent_service.tools import Backend, Context, FaultyBackend, TransientError

AMIR = Context("amir", "employee", "c1")


def agent(planner=None, backend=None, **limits):
    return Agent(planner or ScriptedPlanner(), backend or Backend.load(DATA),
                 ApprovalStore(3600), AuditTrail(), Limits(**limits),
                 tool_timeout_s=0.1, sleep=lambda s: None)


class Wanderer:
    """Calls search_kb with new arguments forever."""
    name = "wanderer"

    def __init__(self):
        self.n = 0

    def next(self, messages, tools):
        self.n += 1
        return {"type": "tool_calls", "calls": [{
            "id": f"c{self.n}", "name": "search_kb",
            "arguments": {"query": f"vpn question {self.n}"}}]}


def test_done_and_trace():
    r = agent().run("How do I connect to the VPN?", AMIR)
    assert r.status == "done" and "KB-001" in r.answer
    assert [t["kind"] for t in r.trace] == ["model", "tool", "model"]


def test_parallel_reads_in_one_step():
    r = agent().run("Check INC-10001 and INC-10002", AMIR)
    tools = [t for t in r.trace if t["kind"] == "tool"]
    assert len(tools) == 2 and {t["step"] for t in tools} == {1}


@pytest.mark.parametrize("limits,status", [
    ({"max_steps": 3}, "step_limit"),
    ({"max_tool_calls": 2}, "tool_limit"),
    ({"max_tokens": 400}, "token_budget"),
])
def test_budgets(limits, status):
    r = agent(Wanderer(), **limits).run("anything", AMIR)
    assert r.status == status
    assert "stopped before finishing" in r.answer


def test_time_limit():
    t = [0.0]

    class Slow(Wanderer):
        def next(self, messages, tools):
            t[0] += 10
            return super().next(messages, tools)

    a = agent(Slow(), max_seconds=15)
    a.clock = lambda: t[0]
    assert a.run("anything", AMIR).status == "time_limit"


def test_stuck_and_unknown_tool():
    assert agent().run("Keep checking the VPN", AMIR).status == "stuck"
    r = agent().run("Please delete the user account of wei", AMIR)
    assert "unknown tool 'delete_user'" in r.answer


def test_backoff_is_seeded_and_capped():
    a = backoff_delays(4, 0.1, 0.5, random.Random(1))
    b = backoff_delays(4, 0.1, 0.5, random.Random(1))
    assert a == b and len(a) == 4
    assert all(0 <= d <= min(0.5, 0.1 * 2 ** i) for i, d in enumerate(a))


def test_breaker_states():
    t = [0.0]
    br = CircuitBreaker(threshold=2, reset_s=10, clock=lambda: t[0])
    br.failure()
    assert br.allow() and br.state == "closed"
    br.failure()
    assert br.state == "open" and not br.allow()
    t[0] = 10
    assert br.allow() and br.state == "half_open"
    br.failure()                                   # trial failed
    assert br.state == "open"
    t[0] = 20
    br.allow()
    br.success()
    assert br.state == "closed" and br.failures == 0


def test_retry_only_idempotent():
    calls = []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise TransientError("503")
        return "ok"

    br = CircuitBreaker(5, 10)
    rng = random.Random(0)
    assert call_with_policy(flaky, 1, 2, br, True, rng,
                            sleep=lambda s: None) == ("ok", 3)
    calls.clear()
    with pytest.raises(TransientError):
        call_with_policy(flaky, 1, 2, br, False, rng, sleep=lambda s: None)
    assert len(calls) == 1                         # no retry for writes


def test_timeout_and_open_circuit():
    import time
    br = CircuitBreaker(1, 60)
    with pytest.raises(ToolTimeout):
        call_with_policy(lambda: time.sleep(0.3), 0.05, 0, br, True,
                         random.Random(0))
    with pytest.raises(CircuitOpen):
        call_with_policy(lambda: "ok", 1, 0, br, True, random.Random(0))


def test_tool_errors_go_back_to_the_model():
    be = FaultyBackend(Backend.load(DATA), {"get_ticket": ["slow"] * 5},
                       slow_s=0.3)
    r = agent(backend=be).run("What is the status of INC-10001?", AMIR)
    assert r.status == "done" and "did not answer in time" in r.answer

    class Crash:
        def __getattr__(self, name):
            def boom(*a):
                raise RuntimeError("db password is hunter2")
            return boom

    r = agent(backend=Crash()).run("What is INC-10001?", AMIR)
    assert "internal error" in r.answer and "hunter2" not in r.answer
