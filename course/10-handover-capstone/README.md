# 10. Handover, ROI and capstone

## Reading

The pilot isn't done when it works. It's done when the customer's team runs it without you, and when the person
paying for it can defend the next budget line. Both need documents, and both documents should be generated from what
was built and measured, so they never drift from the truth.

`fde handover` writes the pack from `pilot.yaml` and the latest reports:

- **Architecture** with the actual flow, guardrail settings and hosting.
- **Runbook**: how to run, change the model, add documents, release through the gate, monitor and recover.
- **Cost forecast** at the real volume, with half and double scenarios.
- **ROI**: hours saved, value, run cost, net and payback, with every assumption in a table and who agreed it.
- **Eval evidence**: the numbers and the known failures, in the open.
- **Checklist** of what must be true before the customer owns it.

On ROI, be the most careful person in the room. Minutes saved per task is the number everyone wants to inflate.
Measure it during the pilot (time a few people with and without the assistant) and write down who agreed it.
Time saved only counts if it's used for other work, so say that too. A payback of four months that holds up beats
a payback of four weeks that finance takes apart.

The steering committee reads one page. Mine always has four parts: the recommendation in one sentence, the evidence
(eval score, holdout, attacks stopped, cost, payback), the risks that remain and what's in place for them, and the
decision I need from them.

Then hand over properly. Their engineer runs the gate, the deploy and an incident drill while you watch. Access
moves to them and yours is removed. Agree the next use case from the discovery shortlist, or record the decision to
stop. Both are good outcomes.

## Exercise

After a good pilot, Selangor General Insurance wants the agent assistant for the whole company. Their numbers:
2,000 staff, 3 lookups each a month, 40% adoption, 5 minutes saved per lookup (measured in the pilot), loaded cost
RM 35 an hour, build cost RM 25,000, support RM 500 a month, hosting RM 120 a month, and the chosen model costs
RM 1.20 per 1,000 requests.

1. Write `exercise/business.yaml` with a `business:` block and a `deploy:` block (`infra_monthly_estimate`) that
   capture these numbers, in RM.
2. Write `exercise/steering-note.md`, at most 250 words, with the headings `Recommendation`, `Evidence`, `Risks` and
   `Ask`. Quote the payback period in months to one decimal place, the way `fde handover` computes it.

## Capstone

Build a pilot from scratch on a new, openly licensed dataset you choose, in `exercise/capstone/`:
`fde new docqa course/10-handover-capstone/exercise/capstone`, replace the data, write at least 20 eval items
(at least 2 refusals and 2 attacks), get `fde eval --gate` to pass, and run `fde handover`. Note the dataset's
source and licence in `data/README.md`. The check runs your gate.
