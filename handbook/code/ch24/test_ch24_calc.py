"""The numbers in the chapter text must be the computed numbers."""
import importlib
import re
from pathlib import Path

import pytest

TEXT = next((Path(__file__).parents[2] / "chapters").glob("24-*.md"))

# module, result name, how the text writes it, places after the point
CLAIMS = [
    ("calc_method", "rps_1m_per_day", "11.6 per second", 1),
    ("calc_method", "million_vectors_gb", "4.1 GB, plus", 1),
    ("calc_method", "down_min_999", "43 minutes down", 0),
    ("calc_method", "five_services_down_h", "3.6 hours down", 1),
    ("calc_method", "example_open", "93 are open", 0),
    ("calc_method", "example_day_cost", "3,000 dollars", 0),
    ("calc_method", "check_question_1", "174 open requests", 0),
    ("calc_case1", "human_hours_today", "900 hours", 0),
    ("calc_case1", "tokens_in_m", "144 million tokens", 0),
    ("calc_case1", "tokens_out_m", "9 million out", 0),
    ("calc_case1", "model_cost_day", "159 dollars", 0),
    ("calc_case1", "model_cost_chat_cents", "2.7 cents", 1),
    ("calc_case1", "no_cache_day", "378 dollars", 0),
    ("calc_case1", "open_chats_peak", "216 are open", 0),
    ("calc_case1", "human_cost_contact", "4.80 euros", 2),
    ("calc_case1", "chats_per_wrong_refund", "2,300 chats", -2),
    ("calc_case1", "hours_saved_day", "560 hours", -1),
    ("calc_case1", "test_run_cost", "40 dollars", 0),
    ("calc_case2", "chunks_m", "200 million chunks", 0),
    ("calc_case2", "float_total_gb", "850 GB", 0),
    ("calc_case2", "int8_total_gb", "236 GB", 0),
    ("calc_case2", "bits_total_gb", "56 GB", 0),
    ("calc_case2", "tokens_per_patient_at_most", "20,000 tokens", 0),
    ("calc_case2", "doctor_200_patients_chunks", "10,000 chunks", 0),
    ("calc_case2", "int8_only_gb", "205 GB", 0),
    ("calc_case2", "text_gb", "320 GB", 0),
    ("calc_case2", "big_patient_multiplications_m",
     "8 million multiplications", 0),
    ("calc_case2", "questions_per_second_peak", "2.5 per second", 1),
    ("calc_case2", "embed_tokens_bn", "68 billion tokens", 0),
    ("calc_case2", "embed_cost_at_0_02", "1,350 to", 0),
    ("calc_case2", "embed_cost_at_0_15", "10,100 dollars", -2),
    ("calc_case2", "scan_pages_m", "30 million pages", 0),
    ("calc_case2", "ocr_days_100_workers", "7 days", 0),
    ("calc_case3", "replicas", "43 replicas", 0),
    ("calc_case3", "open_streams", "3,200 open streams", 0),
    ("calc_case3", "open_per_replica", "74 per replica", 0),
    ("calc_case3", "kv_mb_per_token", "0.33 MB", 2),
    ("calc_case3", "normal_gb", "0.6 GB", 1),
    ("calc_case3", "long_gb", "33 GB", 0),
    ("calc_case3", "free_gb", "436 GB", 0),
    ("calc_case3", "fit_normal", "739 normal", 0),
    ("calc_case3", "fit_long", "13 long ones", 0),
    ("calc_case3", "long_vs_normal", "56 normal requests", 0),
    ("calc_case3", "max_queue_2s", "800 requests", 0),
    ("calc_case3", "kv_now_gb", "44 GB", 0),
    ("calc_case3", "long_prompt_read_s", "1.7 seconds", 1),
    ("calc_case3", "cost_hour", "1,032 dollars", 0),
    ("calc_case3", "load_weights_s", "70 seconds", 0),
    ("calc_case4", "on_time", "315 late deliveries", 0),
    ("calc_case4", "penalty_avoided", "26,775 euros", 0),
    ("calc_case4", "extra_freight", "13,500", 0),
    ("calc_case4", "net_day", "13,275 euros", 0),
    ("calc_case4", "storm_seats_short", "300 bookings fail", 0),
    ("calc_case5", "sales_lines_m", "13 million sales lines", 0),
    ("calc_case5", "gb_day", "2.6 GB a day", 1),
    ("calc_case5", "series_m", "10.8 million series", 1),
    ("calc_case5", "full_table_bn_3y", "11.8 billion rows", 1),
    ("calc_case5", "nonzero_rows_bn_3y", "3.5 billion", 1),
    ("calc_case5", "late_shops", "18 shops", 0),
    ("calc_case6", "avg_per_s", "23 jobs", 0),
    ("calc_case6", "peak_per_s", "at peak 93", 0),
    ("calc_case6", "workers_peak", "3,700 jobs", -2),
    ("calc_case6", "capacity_per_s", "50 jobs per second", 0),
    ("calc_case6", "backlog", "307,000 jobs", -3),
    ("calc_case6", "drain_h", "2.6 hours after", 1),
    ("calc_case6", "longest_wait_no_priorities_h", "1.7 hours", 1),
    ("calc_case6", "db_writes_per_s_peak", "300 small writes", -2),
    ("calc_case6", "wait_normal_step_2.00h", "0.6 hours", 1),
    ("calc_case6", "wait_bulk_step_2.00h", "up to 2.6", 1),
    ("calc_case7", "runs_m", "1.2 million runs", 1),
    ("calc_case7", "open_streams", "667 streams", 0),
    ("calc_case7", "gb_day", "9.6 GB", 1),
    ("calc_case7", "cost_day_middle", "7,700 dollars", -2),
    ("calc_case8", "calls_busy_hour", "3,300 calls", 0),
    ("calc_case8", "open_calls_outage", "1,155", 0),
    ("calc_case8", "in_scope", "10,500 calls", 0),
    ("calc_case8", "solved", "6,300 calls", 0),
    ("calc_case8", "hours_saved", "735 hours", 0),
    ("calc_case8", "bot_cost_day", "2,205 euros", 0),
    ("calc_case8", "bot_cost_day_all_calls", "6,300 euros", 0),
    ("calc_case8", "money_saved", "22,000", -3),
    ("calc_case8", "wait_ms", "1,350 ms", 0),
    ("calc_case9", "today_typical", "1,400 ms", -2),
    ("calc_case9", "today_sum_p95", "2,400 ms", 0),
    ("calc_case9", "new_sum_p95_10", "114 ms", 0),
    ("calc_case9", "tokens_per_s_needed", "1,500 tokens per second", 0),
    ("calc_case9", "far_user_ms", "65 ms", 0),
]


@pytest.mark.parametrize("module,name,phrase,places", CLAIMS)
def test_number_in_text(module, name, phrase, places):
    text = " ".join(TEXT.read_text().split())
    assert phrase in text
    written = float(re.search(r"\d[\d,]*\.?\d*", phrase)[0].replace(",", ""))
    value = importlib.import_module(module).results()[name]
    assert abs(value - written) <= 0.5 * 10 ** -places + 1e-9


def test_shares_and_cents():
    method = importlib.import_module("calc_method").results()
    assert method["plan_45"] == 45 and method["plan_60"] == 60
    assert method["call_small"] * 100 == pytest.approx(0.075)
    assert method["call_middle"] * 100 == pytest.approx(1.5)
    assert method["call_large"] * 100 == pytest.approx(3)
    case3 = importlib.import_module("calc_case3").results()
    assert round(case3["cost_request_peak"] * 100, 2) == 0.07
    assert round(case3["cost_request_40"] * 100, 2) == 0.18
    case4 = importlib.import_module("calc_case4").results()
    assert round(case4["break_even_success"], 2) == 0.35
    assert round(case4["model_cost_decision"], 2) == 0.26
    case5 = importlib.import_module("calc_case5").results()
    assert 0.28 < case5["share_with_sale_zipf"] < 0.33
    case6 = importlib.import_module("calc_case6").results()
    assert case6["wait_urgent_step_2.00h"] == 0
    assert 1.4 < case6["wait_urgent_step_0.17h"] < 1.5
    case9 = importlib.import_module("calc_case9").results()
    assert round(case9["slow_with_20_shards"], 2) == 0.18
    assert round(case9["slow_with_100_shards"], 2) == 0.63
