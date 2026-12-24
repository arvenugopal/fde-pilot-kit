# Runbook: llm-gateway

One OpenAI-style endpoint for every team's app. All teams, keys and
prices in this lab are invented. Owner: the platform team.

## What runs

| Part | Where | Notes |
|---|---|---|
| Gateway | Deployment `llm-gateway`, 2 to 10 pods (HPA) | `/v1/chat/completions` |
| Teams, routes, limits | ConfigMap `llm-gateway-routes` (`gateway.yaml`) | key hashes only |
| Prompts | `service/prompts.yaml` in the image | versions, eval cases |
| Admin key | Secret `llm-gateway-admin` | sha256 hash only |

## Targets (SLO)

| What | Target | Measured from |
|---|---|---|
| Availability | 99.5% of requests not 5xx, 30 days | `gateway_requests_total` |
| Speed, chat-small | p95 under 2.5 s inside the gateway | `gateway_request_seconds` |
| Cost | no team over its daily budget | `gateway_budget_used_ratio` |

99.5% over 30 days allows about 216 bad minutes. A 429 is not an
error here: it is the gateway doing its job.

## Alerts

| Alert | Rule | First step |
|---|---|---|
| Error budget burn | 5xx above 2.5% for 1 hour (5x the allowed rate) | Which provider? `gateway_provider_attempts_total` |
| Breaker open | `gateway_circuit_open == 1` for 10 minutes | Check the provider's status page; traffic is on the fallback |
| Budget | `gateway_budget_used_ratio > 0.8` | Tell the team owner before they hit 429 |
| Latency | p95 above 2.5 s for 15 minutes | Fallback to a slow model? Check `attempts` in logs |
| Canary rolled back | log line `canary rolled back` | Read the reason; fix the prompt or model; new version |

## Procedures

**Add a team.** Make a long random key (32 bytes or more), give it to
the team through your secret store, put its sha256 in `gateway.yaml`
with models and limits, update the ConfigMap, restart.

**Change a limit.** Edit `gateway.yaml`, update the ConfigMap, then
`kubectl rollout restart deployment/llm-gateway`. Note: buckets and
the daily ledger live in each pod's memory (see "Known limits").

**Release a prompt.** Add a new version (stage `draft`). Start a
canary: `POST /admin/prompts/<id>/canary?version=N&percent=10`. The
eval runs first; a low score returns 409 and nothing changes. Watch
`gateway_prompt_requests_total`. After 20 or more good requests,
`POST /admin/prompts/<id>/promote`.

**Roll back a prompt.** It is automatic when the canary's error rate
is over 5% after 20 requests, or 3 points worse than production. To
do it by hand: restart with the version set back to `draft` in
`prompts.yaml`, or start a canary of the old version and promote it.

**Provider outage.** The breaker opens after 5 failures in a row and
skips the provider for 30 s. Nothing to do unless the fallback is
also failing (then 502s burn the error budget: tell the teams).

**Rotate a team key.** Add a second team entry with the new hash and
the same limits, move the app, remove the old entry. Each restart
resets the in-memory counters, so do it at a quiet time.

## Known limits (fix before real use)

| Limit | Why it matters | Fix |
|---|---|---|
| Rate limits and budgets are per pod | 3 pods give a team 3 times its limit | Redis or a database for counters |
| Traces stay in memory | lost on restart | export with OpenTelemetry |
| Exact-match cache per pod | low hit rate with many pods | shared cache; semantic cache only after an eval |
| Prompt stages live in memory | a restart forgets a rollback | keep the registry in a database |

## Deploy on a managed Kubernetes

The same manifests work on all four. Differences are around them:

| | Image registry | Secrets | Identity for provider calls |
|---|---|---|---|
| EKS (AWS) | ECR | Secrets Manager | EKS Pod Identity (or IRSA) |
| GKE (GCP) | Artifact Registry | Secret Manager | Workload Identity Federation for GKE |
| AKS (Azure) | ACR | Key Vault | Microsoft Entra Workload ID |
| OKE (Oracle) | OCIR | OCI Vault | OKE workload identity (enhanced clusters only) |

Steps, same on each: build and push the image, create the ConfigMap
and Secret, `kubectl apply -f k8s/`, check `kubectl get hpa`, scrape
`/metrics` with the cloud's managed Prometheus or your own. The cloud
tracks in this course cover each managed model service.
