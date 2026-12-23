# Architecture: hr-policy-assistant

## What it does

Staff ask about holiday, sick pay, paternity leave and working hours and get answers with the GOV.UK source cited.

App type: `docqa`. Model in production: `baseline:extractive`.

## Request flow

```mermaid
flowchart LR
  U[User or calling system] -->|HTTPS| API[fde service /ask]
  API --> GIN[Input guard: injection screen and PII masking]
  GIN -->|blocked| AUD[(Audit log, hash-chained)]
  GIN --> RET[Retriever BM25 over data]
  RET --> GCTX[Context screen: drop passages with planted instructions]
  GCTX --> LLM[Model baseline:extractive]
  LLM --> GOUT[Output guard: PII masking]
  GOUT --> AUD
  GOUT --> U
```

## Components

| Component | Choice | Why |
|---|---|---|
| Service | Python, FastAPI, one container | Small surface, runs the same on a laptop and in AWS |
| Model access | `baseline:extractive` behind one provider interface | Swap models without code changes; the eval decides |
| Retrieval | BM25 over chunked documents (900 chars, 150 overlap), top 4 | No embedding service to run; add embeddings only if evals show retrieval misses |
| Guardrails | Injection screen (input and retrieved content), PII masking (in and out), audit log | On by default; settings in `pilot.yaml` under `guardrails` |
| Audit | JSON lines with a SHA-256 hash chain, `.fde/audit.jsonl` | Tamper evidence; `fde audit verify` checks it |
| Hosting | AWS App Runner in ap-southeast-1 | Managed containers, scale to zero or near it, logs in the platform log service |

## Guardrail settings

| Setting | Value |
|---|---|
| `pii_masking` | `True` |
| `injection_check` | `True` |
| `block_on_injection` | `True` |
| `injection_threshold` | `3` |
| `screen_context` | `True` |
| `audit_log` | `.fde/audit.jsonl` |

## Data handling

- Source data: `data`. It stays in the customer's account.
- Only masked text reaches the audit log. Model providers outside the customer's account see the masked request and the retrieved passages.
- Secrets (model API keys) live in the cloud secret store and reach the container as environment variables.
