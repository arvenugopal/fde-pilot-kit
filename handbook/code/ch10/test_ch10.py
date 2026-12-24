"""Tests for the code of Chapter 10."""
import importlib
import sys
from math import isclose
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

import agent_cost as ac
import break_even as be
import capacity as cap
import cascade as cas
import gpu_memory as gpu
import latency as lat
from prices import PRICES, SMALL, dollars


# ---------- cost of the agent ----------
def test_run_shape_by_hand():
    run = ac.AgentRun()
    by_hand = 9_000 + 10_200 + 11_400 + 12_600 + 13_800
    assert run.total_input() == by_hand == 57_000
    assert run.new_input() == 1_000 + 4 * 1_200
    assert run.total_output() == 2_000


def test_cached_tokens_simulated_call_by_call():
    """A slow simulation: remember the longest prefix that was sent."""
    run = ac.AgentRun()
    known, sent = run.shared, run.shared + run.task
    read = write = 0
    for _ in range(run.calls):
        read += known
        write += sent - known
        known = sent
        sent += run.output + run.tool_result
    price = PRICES["claude-sonnet-5-6"]
    slow = dollars(price, write=write, read=read,
                   output=run.total_output())
    assert isclose(ac.cost_cached(run, price), slow)


def test_cost_per_day():
    run, day = ac.AgentRun(), ac.RUNS_PER_DAY
    claude, gemini = PRICES["claude-sonnet-5-6"], PRICES["gemini-helium"]
    assert round(ac.cost_plain(run, claude) * day) == 13_400
    assert round(ac.cost_cached(run, claude) * day) == 3_962
    assert round(ac.cost_plain(run, gemini) * day) == 10_050
    assert round(ac.cost_cached(run, gemini) * day) == 2_754


def test_no_hits_cost_more_than_no_cache():
    run, price = ac.AgentRun(), PRICES["gpt-6.2-sol"]
    assert ac.cost_cached(run, price, 0) > ac.cost_plain(run, price)


def test_one_call_run():
    run = ac.AgentRun(calls=1)
    assert run.total_input() == 9_000
    assert run.new_input() == 1_000


def test_bad_run_and_bad_hit_rate():
    with pytest.raises(ValueError):
        ac.AgentRun(calls=0)
    for hit in (-1, 1.5):
        with pytest.raises(ValueError):
            ac.cost_cached(ac.AgentRun(), PRICES["gpt-6.2-sol"], hit)


def test_dollars_zero_and_million():
    price = PRICES["gpt-6.2-sol"]
    assert dollars(price) == 0
    assert dollars(price, fresh=1_000_000) == 2.0


# ---------- GPU memory ----------
def test_gpu_memory():
    assert gpu.weights_gb(70, 16) == 140
    assert gpu.weights_gb(70, 4) == 35
    assert gpu.gpus_needed(140, 83.9) == 4
    assert gpu.gpus_needed(72, 0) == 1
    assert gpu.gpus_needed(73, 0) == 2


# ---------- break-even ----------
def test_break_even():
    own = be.own_cost_per_month(2, 3.77, 2_500)
    assert round(own) == 8_004
    price = PRICES["gpt-6.2-sol"]
    n = be.break_even_requests(own, price, 3_000, 400)
    assert isclose(n * dollars(price, fresh=3_000, output=400), own)
    assert round(n / 1e6, 1) == 0.8
    small = be.break_even_requests(own, SMALL["gpt-6-luna"], 3_000, 400)
    assert round(small / 1e6, 1) == 16.0
    assert round(be.per_second(small * 400)) == 2437
    assert round(be.per_second(small * 3_000)) == 18_274
    assert round(be.per_second(small), 1) == 6.1


# ---------- cascade ----------
def test_cascade_against_counting():
    """Count 10,000 imagined requests one group at a time."""
    n = 10_000
    wrong, right = 1_200, 8_800
    easy_errors = (400 - wrong * 0.10) / right     # 4% wrong in total
    for easy_wrong, easy in ((easy_errors, None), (0.10, 0.90)):
        result, large = cas.example(easy)
        up_hard, up_easy = wrong * 0.75, right * 0.10
        left = wrong * 0.25 + up_hard * 0.10 + up_easy * easy_wrong
        assert isclose(result["escalated"] * n, up_hard + up_easy)
        assert isclose(result["wrong"] * n, left)
        assert result["cost"] < large


def test_large_model_alone_is_wrong_in_four_percent():
    easy = cas.right_on_easy(0.88, 0.90)
    assert isclose(0.12 * 0.10 + 0.88 * (1 - easy), 0.04)


def test_cascade_limits():
    perfect = cas.cascade(1, 0, 10, 1.0, 1.0, 0.0, 1.0, 1.0)
    assert perfect == {"escalated": 0, "cost": 1, "wrong": 0}
    always = cas.cascade(1, 0, 10, 0.0, 1.0, 0.0, 1.0, 1.0)
    assert always["cost"] == 11          # worse than the large model alone
    with pytest.raises(ValueError):
        cas.cascade(1, 0, 10, 1.2, 0.75, 0.1, 0.9, 0.9)


# ---------- latency ----------
def test_budgets():
    assert sum(lat.TODAY.values()) == 1_500
    assert sum(lat.TARGET.values()) == 95


def test_percentile():
    assert lat.percentile([5], 0.95) == 5
    assert lat.percentile(list(range(1, 101)), 0.95) == 95
    assert lat.percentile([3, 1, 2], 0.5) == 2
    assert lat.percentile([3, 1, 2], 1) == 3
    for values, share in (([], 0.95), ([1], 0), ([1], 1.5)):
        with pytest.raises(ValueError):
            lat.percentile(values, share)


def test_percentile_has_no_rounding_error():
    """0.07 * 100 is a little above 7 in floating point."""
    hundred = list(range(1, 101))
    for percent in range(1, 101):
        assert lat.percentile(hundred, percent / 100) == percent


def test_cache_moves_the_average_before_p95():
    assert lat.with_cache(60, 20, 1_500) == (612, 1_500)
    assert lat.with_cache(90, 20, 1_500)[1] == 1_500
    assert lat.with_cache(94, 20, 1_500)[1] == 1_500
    assert lat.with_cache(95, 20, 1_500)[1] == 20


def test_agent_run_time():
    by_hand = 5 * 0.8 + 5 * 5.0 + 4 * 0.5
    assert isclose(lat.run_seconds(5, 0.8, 400, 80, 0.5), by_hand)
    assert by_hand == 31


def test_p95_values_do_not_add_up():
    added, real = lat.sum_of_p95(runs=5_000)
    assert real < added


# ---------- capacity ----------
def test_littles_law_with_a_simulation():
    """One arrival every 0.5 s, each stays 20 s: 40 are inside."""
    arrivals = [i * 0.5 for i in range(400)]
    inside = sum(1 for a in arrivals if a <= 100 < a + 20)
    assert inside == cap.in_progress(2, 20) == 40


def test_job_minutes():
    job = cap.job_minutes(2_000_000, 1_500, 200, rpm=13_000,
                          itpm=10_000_000, otpm=2_000_000)
    assert max(job, key=job.get) == "input tokens"
    assert job["input tokens"] == 300
    cached = cap.job_minutes(2_000_000, 500, 200, rpm=13_000,
                             itpm=10_000_000, otpm=2_000_000)
    assert max(cached, key=cached.get) == "output tokens"
    assert cached["output tokens"] == 200


def test_wait_factor():
    assert isclose(cap.wait_factor(0.9), 9)
    assert cap.wait_factor(0) == 0
    for load in (1.0, 1.5, -0.1):
        with pytest.raises(ValueError):
            cap.wait_factor(load)


@pytest.mark.parametrize("name", ["agent_cost", "break_even", "calc_ch10",
                                  "capacity", "cascade", "gpu_memory",
                                  "latency"])
def test_printed_output_is_fresh(name, capsys):
    importlib.import_module(name).main()
    saved = Path(__file__).parent / f"out_{name}.txt"
    assert capsys.readouterr().out == saved.read_text()
