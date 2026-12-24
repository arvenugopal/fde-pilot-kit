#!/usr/bin/env bash
# Run the tests of the original book's code, one chapter folder at a time
# (some chapters use the same file names). Only tests that need nothing more
# than handbook/requirements.txt are listed: no PostgreSQL, Redis, Node or
# vendor SDKs. ch20 test_bisect.py is left out: its expected text depends on the
# git version. Run from the repo root: bash handbook/build/test_original_code.sh
set -euo pipefail
cd "$(dirname "$0")/../code"
run() { local dir=$1; shift; echo "== $dir"; (cd "$dir" && python3 -m pytest -q -p no:cacheprovider "$@"); }
run ch02 test_ch02_calc.py
run ch05 test_ch05.py
run ch06 test_ch06_code.py test_ch06_practice.py
run ch07 test_ch07_rag.py test_ch07_search.py
run ch08 test_ch08_agent_loop.py test_ch08_checkpoint.py test_ch08_tools_memory.py
run ch09 test_ch09.py
run ch10 test_ch10.py
run ch11 .
run ch12 test_doc_access.py test_manifest.py
run ch13 test_ch13.py
run ch14 test_breaker.py test_canary.py test_fallback.py test_idempotent.py test_retry.py
run ch15 test_calc_roi.py
run ch16 test_calc_numbers.py
run ch17 test_calc_industry.py
run ch18 test_calc_projects.py
run ch19 .
run ch19b .
run ch20 test_api_client.py test_crawler.py test_dedupe.py test_fee.py \
  test_job_queue.py test_jump_loop.py test_messy_csv.py test_shrink.py \
  test_stream_consumer.py test_tickets.py
run ch21 test_ch21_agent_stages.py test_ch21_bugs.py test_ch21_doc_qa.py \
  test_ch21_extract.py test_ch21_gateway.py test_ch21_long_summary.py \
  test_ch21_mini_eval.py test_ch21_paged_report.py test_ch21_stream.py test_ch21_triage.py
run ch23 test_ch23_calc.py
run ch24 test_ch24_calc.py test_ch24_code.py
run ch25 tests
run ch26 test_calc_examples.py
run ch29 .
run chA .
run chB .
echo "all original code tests passed"
