"""Track 4: a small internal LLM gateway that every team's app calls.

Auth per team, quotas and budgets, rate limits, PII masking, routing
with fallback, retries, circuit breakers, a cache, traces, metrics,
and a prompt registry with canary and automatic rollback.

Providers are fake by default: set latency, price and failure rate.
All teams, keys and prices here are invented.
"""

__version__ = "1.0.0"
