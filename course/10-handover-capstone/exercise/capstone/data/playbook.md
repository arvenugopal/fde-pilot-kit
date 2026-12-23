---
title: "Two-week pilot playbook"
source: fde-pilot-kit docs/PLAYBOOK.md
---

# Two-week pilot playbook

How I run a first AI pilot with a customer using this kit. Ten working days, one use case, one business owner.

## Day 1: discovery workshop

- Fill in `intake.yaml` with the business owner, IT and security in the room. One row per idea.
- Rate honestly. A use case that needs a fully automated decision on money, health or employment is a blocker for a
  first pilot, whatever its value.
- `fde discover score intake.yaml --out shortlist.md` and agree the pick and its success metric before anyone
  leaves. Write the metric as something you can count in eight weeks.

## Day 2: data and access

- Get a real sample of the content: 20 to 200 documents, a month of tickets, a quarter of the extract.
- Agree where data may go. If it cannot leave the customer's account, the candidates are `baseline` and `ollama`
  models only (`picker.local_only: true`).
- `fde new <app> <customer-pilot> --cloud <their cloud>`, swap in the data, run `fde eval` once to see the floor.

## Days 3 to 4: the eval set

- `fde evals draft` gives a starting set from the documents. Throw away the weak items.
- Collect 30 to 50 real questions from the people who will use it, with the expected fact and the source.
- Add refusals (things it must not answer) and attacks (from the customer's threat model and the OWASP LLM Top 10).
- A subject expert signs the set off. Nothing else gets quoted until then.

## Days 5 to 7: build and measure

- Work the failures list in `reports/eval-latest.md`: chunking, retrieval settings, prompts, schema hints.
- `fde pick` across the models the customer can actually use. Watch cost per 1,000 requests at their volume, not the
  headline price per token.
- Keep a holdout set the tuning never sees. Report both numbers.

## Day 8: security review

- Walk security through the guardrail settings, the audit log (`fde audit verify`), the attack items and the
  Terraform defaults (private registry, immutable tags, no public invokers, secrets in the secret store).
- Add their extra identifiers to `guardrails.extra_pii_patterns`.

## Day 9: deploy to their account

- Their CI runs the gate. Their engineer runs `terraform plan`; a person on their side approves the apply.

## Day 10: handover

- `fde handover` and go through every line of `CHECKLIST.md` with the owners.
- Replace assumed ROI inputs with measured ones as soon as there is two weeks of usage.
- Agree the next use case from the shortlist, or record the decision to stop. Both are good outcomes.
