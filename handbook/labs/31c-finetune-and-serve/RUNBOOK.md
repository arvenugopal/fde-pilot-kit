# Runbook: ticket-tagger

Turns one bank customer message into a JSON ticket. All data in this
lab is invented. Owner: the support desk platform team.

## What runs

| Part | Where | Notes |
|---|---|---|
| API | Deployment `ticket-tagger`, 2 pods | `/v1/chat/completions` |
| Models | in the image, `/app/artifacts/models/vN` | each with a manifest of sha256 hashes |
| Registry | ConfigMap `ticket-registry` | says which version is production, staging, canary % |
| Keys | Secret `ticket-tagger-keys` | sha256 hashes only, never the keys |

## Targets (SLO)

| What | Target | Measured from |
|---|---|---|
| Availability | 99.9% of requests not 5xx, 30 days | `ticket_requests_total` |
| Speed | p95 under 100 ms | `ticket_request_seconds` |
| Format | 100% valid JSON tickets | eval gate and served answers |
| Quality | category macro F1 at least 0.90 on the weekly labelled sample | eval job |

## Alerts

| Alert | Rule | First step |
|---|---|---|
| Not ready | `/readyz` 503 for 2 minutes | Read the pod log for `model load failed` |
| Errors | 5xx above 1% for 10 minutes | Check `version` label: is it only the canary? |
| Slow | p95 above 100 ms for 15 minutes | CPU limit hit? Scale out |
| Drift | `/admin/drift` says `act` | See "Drift" below |

## Release a new version

1. Train, evaluate and quantize (`demo.py --lab 5`). Read the model card.
2. Register it. It starts in `staging`.
3. Set the canary to 5%, then 20%. Watch errors and latency by version.
4. Promote. `promote` runs the gate: floors and no drop over 0.02.
5. Update the ConfigMap and restart: see "Apply a registry change".

## Roll back

A rollback is a registry change. No new image, no new training.

1. `Registry(path).rollback()` (or edit `registry.json` by hand: set
   the bad version to `rolled_back`, the old one to `production`,
   `canary_percent` to 0).
2. Apply the registry change (below).
3. Check: `GET /readyz` shows the old version on every pod.
4. Write down why. The bad version stays `rolled_back`; never reuse
   its name.

To stop a canary only: set `canary_percent` to 0 and apply.

## Apply a registry change

```bash
kubectl create configmap ticket-registry \
  --from-file=registry.json=artifacts/registry.json \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment/ticket-tagger
kubectl rollout status deployment/ticket-tagger
```

A pod that cannot load the registry stays not ready, and the rollout
stops. The old pods keep serving. Outside Kubernetes, call
`POST /admin/reload`; a failed reload returns 409 and keeps the old
models.

## Drift

`/admin/drift` compares the live category mix with the training mix
(population stability index, PSI).

| PSI | Meaning | Action |
|---|---|---|
| under 0.1 | stable | nothing |
| 0.1 to 0.25 | watch | look at the live mix; a campaign or outage? |
| over 0.25 | act | label 100 recent messages, run the eval on them |

A fraud wave moves the mix without any model fault. Drift is a reason
to look, not a reason to retrain at once. Retrain when the labelled
sample fails the gate.

## Common problems

| You see | Cause | Fix |
|---|---|---|
| Pod restarts, log says `ConfigError` | bad env value | the message lists every bad setting |
| `manifest changed` in the log | model files differ from the registry | rebuild the image; never edit model files |
| 401 for a client | key not in the Secret | add its sha256, restart |
| 413 | message over `TICKET_MAX_INPUT_CHARS` | expected; the client must shorten |
| 504 | model slower than `TICKET_TIMEOUT_S` | CPU throttled? raise the limit |

## Rotate a key

Add the new hash next to the old one (comma), restart, move the
client, remove the old hash, restart.
