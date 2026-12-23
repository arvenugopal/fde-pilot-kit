# Agent knowledge assistant: company rollout

## Recommendation

Roll the assistant out to all 2,000 staff in Q1, starting with the contact centre.

## Evidence

- Eval: 46 of 50 questions written by contact-centre leads answered correctly with the right source; 11 of 12 on a
  held-out set; every prompt-injection test stopped.
- Time saved: 5 minutes per lookup, measured with 12 agents over two weeks.
- Cost: about RM 623 a month to run (model RM 3, hosting RM 120, support RM 500) against RM 7,000 a month of time saved.
- Payback on the RM 25,000 build: 3.9 months.

## Risks

- Answers are only as current as the guides. The documents team owns a monthly refresh, and the release gate
  re-runs on every update.
- Adoption could stall below 40%. We will report weekly use from the audit log and adjust training.
- Personal data in questions is masked before it reaches the model, and the audit log is retained for 12 months as
  compliance asked.

## Ask

Approve the RM 25,000 build and name an owner in the contact centre for the monthly content refresh.
