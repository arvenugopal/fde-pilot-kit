---
title: "Course module 01-the-fde-role"
source: fde-pilot-kit course/01-the-fde-role/README.md
---

# 01. The FDE role and the first workshop

## Reading

A forward deployed engineer sits between a product and a customer's real problem. You write production code, but
you write it on the customer's data, inside their security rules, against their deadline, and you stay until it
works for the people who will use it. The job is half engineering and half judgement about what to build first.

The first workshop decides most of the outcome. Customers arrive with a list of ideas ranked by excitement. My job
in that room is to rank them by what can actually go live, and to say no to the wrong first pilot politely and
with reasons.

I rate every idea on four things, 1 to 5:

- **Value.** If it works, what changes? Hours saved, revenue protected, risk reduced. Ask for a number, even a rough one.
- **Data readiness.** Does the data exist, can we get access this month, and is it clean enough? A great idea on
  data that sits behind a six-month access request is not a first pilot.
- **Risk.** What happens when the AI is wrong? An internal policy assistant that cites its source is low risk. A
  system that approves claims or moves money is high risk. Higher counts against it.
- **Effort.** Integration, change management, number of systems touched. Higher counts against it.

Then blockers, which override the score. A fully automated decision on money, health, employment or legal status is
a blocker for a first pilot. So is "no business owner": if nobody on the customer side will sign off the success
metric, nobody will sign off the go-live either.

Two habits that save weeks later:

1. Write the success metric before anyone leaves the room, as something you can count in eight weeks: "30% fewer
   policy tickets to the HR inbox", not "better employee experience".
2. Record what you rejected and why. The rejected ideas come back in month three, and you want the reasoning to hand.

`fde discover score` does the arithmetic and the sorting. The judgement is still yours: the weights should reflect
the customer. A bank under regulatory scrutiny weights risk higher than a retailer racing a competitor.

## Exercise

Read [scenario.md](scenario.md): a Malaysian general insurer with five ideas from its first workshop.

1. Fill in `exercise/intake.yaml` with all five ideas. Use the scenario's facts for the ratings and blockers.
2. Give each idea a `pattern` so the scorer can suggest a starter app, and a `success_metric` you could count.
3. Run `fde discover score course/01-the-fde-role/exercise/intake.yaml` and check the pick makes sense to you.
4. `fde learn check 01`

The checks look for: five use cases with valid ratings, a blocker on the idea that automates a regulated decision,
a measurable success metric on every idea, and a first pick that is not blocked and maps to a starter app.

## Challenge

The insurer's risk committee asks you to re-rank for a cautious first year. Write
`exercise/risk_averse_weights.yaml` with weights that add up to 1.0 and change the order of the top two. Then add a
short `exercise/notes.md` (under 150 words) on what you would tell the committee about the trade-off.
