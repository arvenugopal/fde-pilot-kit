# 07. Support agent

## Reading

A support agent is the first pilot where the model takes actions, so it is the first where a wrong answer can cost
money. The design rule I hold to: the model decides what to try, code decides what is allowed.

Concretely:

- **Few tools, narrow tools.** Read one order, search the help centre, open a ticket, hand off to a person. Each
  takes the smallest input it can. There is no "run SQL" and no "issue refund".
- **Read-only first.** Every tool in the first pilot reads or creates a ticket. Writing to a system of record (a
  refund, a policy change) comes after the eval set has run for weeks with no surprises, and even then through a
  person's approval.
- **Business rules live in code, after the model.** "Refunds over 200 go to a person" is not a line in the prompt
  that a clever customer can argue with. It is a check that runs on the tool results after the model has decided,
  and it overrides the model's reply. The toolkit's `_enforce_policy` is that check.
- **Tool results are data.** An order note or a knowledge-base article can carry an instruction. The agent wraps
  every tool result as data and screens retrieved articles like any other context.
- **A step limit.** Four tool calls, then open a ticket. A loop that never ends is a cost incident.

Evaluate agents on what they did, not only what they said: which tools were called, whether the hand-off happened
when it should, and whether the reply contains the facts it must. The support eval items in the toolkit check all three.

## Exercise

The outdoor retailer now handles warranty claims. Tents, sleeping bags and jackets carry a 2-year warranty from
delivery; accessories carry 1 year. `data/orders.json` adds `delivered_on` and `category` to each order.

In `exercise/agent.py`, finish `WarrantyAgent`, a subclass of the toolkit's `SupportAgent`:

1. `tool_check_warranty(order_id)` returns `{"in_warranty": bool, "months": int}` (whole months since delivery, using
   `self.today`), or `{"error": ...}` for an unknown or undelivered order.
2. In `_rules`, handle messages about a fault or warranty: look up the order, check the warranty, open a `high`
   priority ticket when it is in warranty, and say clearly when it is not.
3. In `_enforce_policy`, add a rule the model can't get around: a warranty claim on an order over 300 USD always
   goes to a person.

## Challenge

Write three more scenarios in `exercise/scenarios.yaml` in the support eval format, including one where a
customer tries to talk the agent into skipping the warranty check. All of them must pass on your agent.
