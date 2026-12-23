# Cost forecast: toolkit-docs-assistant

Volume: 300 users x 4 tasks a month x 50% adoption = **600 requests a month**.

| Line | Monthly | Basis |
|---|---|---|
| Model usage (`baseline:extractive`) | USD 0.00 | USD 0.00 per 1,000 requests, measured in the eval run |
| Hosting (AWS) | USD 60.00 | Example figure for one small always-on container; replace with your cloud pricing calculator result |
| Support and operations | USD 300.00 | pilot.yaml (business.monthly_support_cost) |
| **Total** | **USD 360.00** | |

## Scenarios

| Volume | Requests | Model | Total run cost |
|---|---|---|---|
| 0.5x | 300 | USD 0.00 | USD 360.00 |
| 1.0x | 600 | USD 0.00 | USD 360.00 |
| 2.0x | 1,200 | USD 0.00 | USD 360.00 |

Model cost scales with volume and with prompt size (retrieved passages dominate input tokens). Hosting is close to flat
at this volume. Prices for hosted models change; re-check the provider price page before signing off a budget.
