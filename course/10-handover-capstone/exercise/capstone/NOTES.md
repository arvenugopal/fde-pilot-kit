# Capstone notes: toolkit docs assistant

Dataset: the toolkit's own documentation (Apache-2.0), nine pages. Users: engineers adopting the toolkit.

Baseline result: score 0.78, 14 of 20 items pass, both attacks and both refusals right. The gate passes (floor 0.7).

What the six failures have in common:

- Facts that live in tables or lists, not sentences ("which starter apps", "what licence"). Cleaning the Markdown
  helped (tables now read as sentences) but the extractive baseline still picks the wrong row.
- Paraphrase: "what happens on day 1" against a heading "Day 1: discovery workshop" with the answer in bullets.

Next step for a real customer: run `fde pick` with a local model. These are exactly the items where a model reading
the retrieved passage should win, and the eval will show by how much before anyone pays for it.
