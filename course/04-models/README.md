# 04. Local and hosted models

## Reading

Model choice is a business decision with a technical test attached. The customer asks "which model?", and the
right answer is "the cheapest one that passes your eval at your volume, inside your data rules". Everything in
that sentence is measurable.

Start from the constraints, not the leaderboard:

- **Where can the data go?** Some customers will not send a document outside their own account. That leaves local
  models (Ollama on a laptop for the pilot, vLLM or a managed endpoint in their cloud later) or a hosted model in
  their own cloud tenancy. Set `picker.local_only: true` and the picker drops everything else.
- **What volume?** Users × tasks per month × adoption. A model that costs 20 times more per token can still be the
  right pick at 600 requests a month and the wrong one at 600,000.
- **What latency can the workflow absorb?** An agent on a live call needs an answer in two or three seconds. A
  nightly batch of invoices does not care.

Then measure, on the customer's own eval set, every candidate the constraints allow, plus the no-model baseline.
`fde pick` runs the same items through each one and reports score, p95 latency and cost per 1,000 requests.

How I read the result:

1. Throw out anything below the quality floor or over the latency limit.
2. Among the rest, compare cost per month at the real volume, not price per token. Retrieved passages dominate the
   input tokens, so prompt size drives cost more than the model's list price suggests.
3. If a cheap model is close but not quite there, look at the failures before upgrading. Often it is two or three
   item types (paraphrase, multi-step questions) and a better retriever or prompt fixes them for free.
4. Write down the runner-up. When the provider has an outage or changes a price, the runbook already names the fallback.

Use p95 latency, not the average. Users remember the slow answers.

A cascade is the next step up: send everything to the cheap model, and only the requests it can't handle (it
refuses, or a check fails) to the strong one. The challenge has you work out when that pays.

## Exercise

Implement in `exercise/costs.py`:

1. `monthly_cost(avg_in, avg_out, price_in_per_mtok, price_out_per_mtok, requests)`
2. `p95(samples)`: nearest-rank 95th percentile
3. `pick_within_budget(rows, requests, budget, min_quality)`: from picker-style rows
   (`{"label", "score", "avg_in", "avg_out", "price_in", "price_out", "p95_ms"}`) return the label with the best score
   whose monthly cost fits the budget and whose score meets the floor; on equal scores pick the cheaper; `None` if
   nothing fits.

If Ollama is running with `llama3.2:3b` pulled, the check also runs `fde pick` on the demo for you.

## Challenge

In `exercise/costs.py`, implement `cascade_cost(cheap, strong, requests, escalation_rate)`: the monthly cost when
every request goes to the cheap model first and `escalation_rate` of them also go to the strong one. Then find the
escalation rate at which the cascade costs the same as sending everything to the strong model.
