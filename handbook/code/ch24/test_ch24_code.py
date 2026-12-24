import random
import shutil
import subprocess
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import pytest

from batching_sim import continuous, lengths, report as batch_report
from batching_sim import static
from fair_queue import FairQueue, Request, demo
from latency_sim import report as latency_report, run
from returns_policy import Decision, Line, decide

HERE = Path(__file__).parent
TODAY = date(2026, 12, 23)


# ---------- return rules ----------
def line(**change) -> Line:
    base = dict(paid_cents=6200, refunded_cents=0,
                delivered=TODAY - timedelta(days=10))
    return Line(**{**base, **change})


def test_normal_return():
    assert decide(line(), "changed_mind", TODAY) == Decision(
        "allow", "inside the return period", 6200)


@pytest.mark.parametrize("days,wanted", [(0, "allow"), (30, "allow"),
                                         (31, "refuse")])
def test_last_day_counts(days, wanted):
    item = line(delivered=TODAY - timedelta(days=days))
    assert decide(item, "no_reason", TODAY).result == wanted


def test_limit_and_partial_refund():
    assert decide(line(paid_cents=100_00), "no_reason", TODAY).result == "allow"
    assert decide(line(paid_cents=100_01), "no_reason", TODAY).result == "person"
    part = line(paid_cents=150_00, refunded_cents=60_00)
    assert decide(part, "no_reason", TODAY) == Decision(
        "allow", "inside the return period", 90_00)


def test_nothing_left():
    done = Decision("refuse", "nothing left to refund")
    assert decide(line(refunded_cents=6200), "no_reason", TODAY) == done
    assert decide(line(paid_cents=0), "no_reason", TODAY) == done


@pytest.mark.parametrize("reason", ["defect", "damaged", "DAMAGED",
                                    "damaged ", "broken", "injury", ""])
def test_everything_but_a_plain_return_goes_to_a_person(reason):
    old = line(delivered=TODAY - timedelta(days=400), custom_made=True)
    for item in (line(), old, line(refunded_cents=6200)):
        assert decide(item, reason, TODAY).result == "person"
    assert decide(line(refunded_cents=9900), reason, TODAY
                  ).amount_cents == 0


def test_custom_and_unclear_date():
    assert decide(line(custom_made=True), "no_reason", TODAY).result == "refuse"
    assert decide(line(delivered=None), "no_reason", TODAY).result == "person"
    late = line(delivered=TODAY + timedelta(days=1))
    assert decide(late, "no_reason", TODAY).result == "person"


# ---------- fair queue ----------
def drain(queue: FairQueue) -> list[Request]:
    out = []
    while (item := queue.next()) is not None:
        out.append(item)
    return out


def test_empty_and_full():
    queue = FairQueue(100, max_waiting=1)
    assert queue.next() is None
    assert queue.add(Request("a", "t", 50)) == 202
    assert queue.add(Request("b", "t", 50)) == 429
    assert queue.add(Request("c", "other", 50)) == 202
    assert [r.id for r in drain(queue)] == ["a", "c"]
    assert queue.waiting == queue.credit == {} and not queue.turn


def test_bad_settings_are_refused():
    for credit, waiting in ((0, 5), (5, 0), (-1, 5)):
        with pytest.raises(ValueError):
            FairQueue(credit, waiting)


def test_total_limit_and_bad_tokens():
    queue = FairQueue(100, max_waiting=5, max_total=3)
    status = [queue.add(Request(str(i), f"t{i}", 1)) for i in range(5)]
    assert status == [202, 202, 202, 503, 503]
    queue.next()
    assert queue.add(Request("again", "t9", 1)) == 202
    for tokens in (0, -1_000_000):
        with pytest.raises(ValueError):
            queue.add(Request("bad", "t", tokens))


def test_big_request_still_runs_and_order_is_kept():
    queue = FairQueue(100, 10)
    for i, tokens in enumerate((100_000, 1, 1)):
        queue.add(Request(str(i), "t", tokens))
    assert [r.id for r in drain(queue)] == ["0", "1", "2"]


def test_tokens_are_shared_not_requests():
    queue = FairQueue(1_000, 10_000)
    for i in range(200):
        queue.add(Request(f"b{i}", "big", 10_000))
    for i in range(4_000):
        queue.add(Request(f"s{i}", "small", 500))
    used = Counter()
    while used.total() < 1_000_000:
        item = queue.next()
        used[item.tenant] += item.tokens
    assert abs(used["big"] - used["small"]) <= 20_000


def test_quiet_tenant_is_served_early():
    assert "first in, first out:  1005" in demo()
    assert "fair queue:             10" in demo()


def test_random_nothing_lost():
    rng = random.Random(1)
    queue = FairQueue(700, 1_000)
    items = [Request(str(i), rng.choice("abcd"), rng.randint(0, 5_000))
             for i in range(800)]
    assert all(queue.add(item) == 202 for item in items)
    out = drain(queue)
    assert Counter(r.id for r in out) == Counter(r.id for r in items)
    for tenant in "abcd":
        wanted = [r.id for r in items if r.tenant == tenant]
        assert [r.id for r in out if r.tenant == tenant] == wanted


# ---------- simulations ----------
def test_batching():
    assert static([3, 1, 1, 1], 2) == 4
    assert continuous([3, 1, 1, 1], 2) == 3
    assert static([], 4) == 0 and continuous([], 4) == 0
    tokens = lengths(500)
    assert continuous(tokens, 16) <= static(tokens, 16)
    assert continuous(tokens, 1) == static(tokens, 1) == sum(tokens)


def test_saved_outputs_are_current():
    for name, text in (("out_batching.txt", batch_report()),
                       ("out_latency.txt", latency_report())):
        assert (HERE / name).read_text() == text


def test_latency_claims():
    data = run()
    assert data["today, with answer|p95"] < data["sum of p95, today"]
    assert data["new path, rerank 20|p95"] > 100
    assert data["new path, rerank 10|p95"] < 100
    assert data["search with 40% cache hits|p95"] > 700


# ---------- TypeScript ----------
@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_typescript_reducer():
    done = subprocess.run(["node", "--test", "runReducer.test.ts"],
                          cwd=HERE, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout


@pytest.mark.skipif(not shutil.which("tsc"), reason="needs tsc")
def test_typescript_types():
    done = subprocess.run(["tsc", "--strict", "--noEmit", "--target",
                           "es2022", "runReducer.ts"], cwd=HERE,
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stdout
