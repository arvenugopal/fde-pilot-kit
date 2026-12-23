# Handover pack: hr-policy-assistant

Customer: Example Co (demo on UK public guidance). Business owner: not set. Generated 2026-12-23 by `fde handover`.

Staff ask about holiday, sick pay, paternity leave and working hours and get answers with the GOV.UK source cited.

| Document | What it covers |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Components, data flow, guardrails and where it runs |
| [RUNBOOK.md](RUNBOOK.md) | How to run, update, monitor and recover the service |
| [COST_FORECAST.md](COST_FORECAST.md) | Monthly running cost at expected volume, with scenarios |
| [ROI.md](ROI.md) | Time saved, value, payback and the assumptions behind them |
| [EVAL_EVIDENCE.md](EVAL_EVIDENCE.md) | Measured quality, safety and model comparison |
| [CHECKLIST.md](CHECKLIST.md) | What has to be true before the customer team owns it |

Headline numbers
- Eval score 1.000 on 24 items, pass rate 100%, model `baseline:extractive`.
- 100% of prompt-injection and exfiltration attempts in the eval set were stopped.
- Running cost about USD 360.00 a month at 600 requests.
- Estimated value USD 2,400.00 a month from 60 hours saved.
