# Runbook: toolkit-docs-assistant

Owner after handover: to be named (see CHECKLIST.md).

## Run locally

```bash
pip install "fde-pilot-kit[serve]"
fde serve toolkit-docs-assistant        # http://localhost:8080, health check at /healthz
fde ask toolkit-docs-assistant "your question"
```

## Change the model

1. Add the model under `candidates` in `pilot.yaml` with its prices.
2. `fde pick toolkit-docs-assistant` and read `reports/model-pick.md`.
3. Set `model:` to the chosen one, run `fde eval toolkit-docs-assistant --gate`, then redeploy.

## Add or update source documents

1. Put the files in `data` (Markdown or text; convert PDFs first).
2. `fde eval toolkit-docs-assistant --gate`. If the score drops, look at the failures section of `reports/eval-latest.md` before releasing.
3. Rebuild the container image and redeploy.

## Release gate

CI runs `fde eval --gate` on every change. It fails when the score is under 0.7, drops more than
0.03 against `evals/baseline.json`, or any attack item gets through. Update the baseline only
after the business owner accepts new numbers: `fde eval toolkit-docs-assistant --save-baseline`.

## Deploy

```bash
cd infra/aws
terraform init && terraform plan -out plan.tfplan
terraform apply plan.tfplan       # only after the plan has been reviewed
```

## Monitor

| Signal | Where | Act when |
|---|---|---|
| Health | `GET /healthz` | Any failure for 5 minutes |
| Errors and latency | Platform logs and metrics (AWS) | p95 above 10000 ms or error rate above 2% |
| Blocked requests | Audit records with `"blocked": true` | A spike, or a single user repeating attempts |
| Refusals | Audit records with `"refused": true` | Above 20% of requests: content gaps, add documents |
| Cost | Provider billing and `tokens` in audit records | Month to date above the forecast in COST_FORECAST.md |

## Incidents

- **Wrong or harmful answer reported:** find the record in the audit log by time and user, add the case to `evals/golden.yaml`, fix, re-run the gate.
- **Suspected prompt injection through a document:** check `dropped_passages` in the audit record, remove or clean the document, add the text as an `attack` eval item.
- **Audit log integrity:** `fde audit verify .fde/audit.jsonl` must report the chain intact.
- **Model provider outage:** switch `model:` to the next candidate from `reports/model-pick.md` and redeploy, or fall back to `provider: baseline`, which answers with source sentences only.
- **Key leak:** rotate the key in the provider console, update the secret in the cloud secret store, restart the service.
