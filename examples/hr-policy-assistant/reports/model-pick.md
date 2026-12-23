# Model comparison

Same eval set for every model. Monthly cost assumes 600 requests a month and covers model usage only (hosting is in the cost forecast).

| Model | Status | Score | Pass rate | p95 latency | Cost per 1k requests | Monthly model cost | Rank |
|---|---|---|---|---|---|---|---|
| `baseline:extractive` | ok | 1.000 | 100% | 2 ms | USD 0.0000 | USD 0.00 | 1.000 |
| `ollama:llama3.2:3b` | unavailable: Ollama not reachable at http://localhost:11434 (ConnectError) | | | | | | |
| `ollama:qwen2.5:7b` | unavailable: Ollama not reachable at http://localhost:11434 (ConnectError) | | | | | | |

**Recommendation:** `baseline:extractive`. Highest weighted rank (1.000) with score 1.000, p95 2 ms and about USD 0.00 a month in model cost.
