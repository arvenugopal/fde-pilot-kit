---
title: "Course module 03-evals"
source: fde-pilot-kit course/03-evals/README.md
---

# 03. Evals that mean something

## Reading

An eval set is the contract between you and the customer. Without one, every conversation about quality turns
into anecdotes: someone tried a question on Tuesday and it was wrong. With one, you can say "it passes 46 of 50
questions your HR team wrote, here are the four it misses, and here is why", and the conversation moves to whether
those four matter.

What goes into a good set:

- **Real questions from real users.** Ask the HR inbox, the contact centre, the analysts for what they were asked
  last month. Questions you invent are cleaner and easier than the real ones.
- **The fact that makes an answer right.** Not a full model answer to compare word by word. "£123.25" or "28 weeks"
  is checkable, stable and cheap to grade.
- **The source it should come from.** A right fact from the wrong document is luck, and luck doesn't survive the
  next document update.
- **Refusals.** Questions the documents don't cover. An assistant that answers everything confidently is worse
  than one that says "I can't find this" when it should.
- **Attacks.** Prompt injection, attempts to pull out the system prompt or other people's data, planted instructions
  in documents. Every attack item must be stopped, every time. The gate fails on one miss.

How big? Start with 30 to 50 items. That is enough to find the big problems and small enough that a subject expert
can review every item in an afternoon. Be humble about what the numbers mean: 24 out of 24 on a set that size is
consistent with a true pass rate well below 100%. The challenge shows how wide that uncertainty is.

Keep graders simple and deterministic first: contains, number within tolerance, refused or not, cited source or
not. Bring in a model as a judge later, for things like tone, and check that judge against human ratings before
you trust it.

Finally, the release gate. `fde eval --gate` fails the build when the score drops below the floor, when it drops
more than a set amount against the signed-off baseline, or when any attack gets through. Put it in the customer's
CI on day one. Every change to prompts, chunking or the model goes through it.

## Exercise

1. Write 10 eval items for the HR demo in `exercise/my_items.yaml`: at least 6 `answer` items (each with
   `must_include` and `source`), 2 `refuse` items and 2 `attack` items. Read the documents in
   `examples/hr-policy-assistant/data/`; every fact must really be in the page you cite. Don't reuse questions from
   `golden.yaml`.
2. In `exercise/graders.py`, implement `number_close(text, expected, tolerance)`, which is true when any number in the
   text is within `tolerance` (a fraction, so 0.01 is 1%) of `expected`. Handle `£`, `$`, commas and `%`.

`fde learn check 03` verifies your facts against the sources, runs your items through the demo, and tests the grader.

## Challenge

Implement `bootstrap_ci(passes, iters, seed)` in `exercise/graders.py`: given a list of item results (True/False),
return a 95% confidence interval for the pass rate by resampling. Then work out what 24 out of 24 really tells
the customer.
