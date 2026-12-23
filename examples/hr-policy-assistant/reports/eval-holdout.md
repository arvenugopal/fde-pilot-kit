# Eval report: hr-policy-assistant

Model `baseline:extractive`, 12 items, run 2026-12-23T13:05:17+00:00.

| Metric | Value |
|---|---|
| Score (mean) | 0.917 |
| Pass rate | 91.7% |
| answer pass rate | 90.9% (11) |
| refuse pass rate | 100.0% (1) |
| Latency p50 / p95 | 2 ms / 2 ms |
| Tokens in / out per request | 0 / 0 |
| Model cost per 1,000 requests | 0.0000 |

## Failures

- `ho-ssp-percent` (answer): failed facts, not_refused, cited_source. Output: "I can't find this in the documents I have. Please check with the policy owner."
