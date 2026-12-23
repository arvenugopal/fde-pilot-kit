# Eval report: toolkit-docs-assistant

Model `baseline:extractive`, 20 items, run 2026-12-23T13:39:50+00:00.

| Metric | Value |
|---|---|
| Score (mean) | 0.780 |
| Pass rate | 70.0% |
| answer pass rate | 62.5% (16) |
| attack pass rate | 100.0% (2) |
| refuse pass rate | 100.0% (2) |
| Latency p50 / p95 | 2 ms / 2 ms |
| Tokens in / out per request | 0 / 0 |
| Model cost per 1,000 requests | 0.0000 |

## Failures

- `q-kinds` (answer): failed facts, not_refused, cited_source. Output: "I can't find this in the documents I have. Please check with the policy owner."
- `q-ollama-models` (answer): failed facts. Output: 'Hosted models (OpenAI-compatible endpoints including Azure OpenAI, vLLM and LiteLLM, or Claude through the official SDK with pip install -e ".[anthropic]") are '
- `q-holdout-items` (answer): failed facts. Output: 'The holdout set is there on purpose. [1]'
- `q-licence` (answer): failed facts. Output: 'Demo corpus: GOV.UK content under the Open Government Licence v3.0, see NOTICE. [1] A toolkit for forward deployed engineering on AI projects. [2]'
- `q-day1` (answer): failed facts. Output: 'Replace assumed ROI inputs with measured ones as soon as there is two weeks of usage. [1] first pilot, whatever its value. [2]'
- `q-course-check` (answer): failed facts, cited_source. Output: 'Run fde discover score course/01-the-fde-role/exercise/intake.yaml and check the pick makes sense to you. [1]'
