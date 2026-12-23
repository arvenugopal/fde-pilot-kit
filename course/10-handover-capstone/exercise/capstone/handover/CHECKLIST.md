# Handover checklist: toolkit-docs-assistant

Tick each line with the customer team before the pilot changes hands.

## Ownership
- [ ] Business owner named and agrees the success metric- [ ] Technical owner named, has run `fde eval` and `fde serve` on their own machine
- [ ] Repository, CI and cloud account access moved to the customer; our access removed

## Quality and safety
- [ ] Eval items reviewed by a subject expert (no item left at `review: pending`)
- [ ] Baseline saved after sign-off (`evals/baseline.json`)
- [ ] Release gate runs in the customer's CI on every change
- [ ] Red-team items added from the customer's own threat model
- [ ] PII patterns cover the customer's identifiers (`guardrails.extra_pii_patterns`)

## Operations
- [ ] Model API keys created in the customer's own accounts and stored in the secret store
- [ ] Alerts set up for the signals in RUNBOOK.md
- [ ] Audit log retention agreed with security and compliance
- [ ] Cost budget alarm set at the forecast in COST_FORECAST.md

## Business
- [ ] ROI assumptions replaced with numbers measured during the pilot
- [ ] Next use case from the discovery shortlist agreed, or the decision not to continue recorded
