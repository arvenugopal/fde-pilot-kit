# 02. Retrieval and the no-model baseline

## Reading

Most document assistants that disappoint a customer fail at retrieval, not at the model. If the right passage
never reaches the model, the best model in the world will either refuse or make something up. So I measure
retrieval before I spend a cent on model calls.

The toolkit's `baseline` provider makes that easy. It uses no model at all: BM25 finds the passages, and the app
returns the best supported sentences with their citations, or refuses when the question's key words aren't in the
evidence. On the HR demo it already answers most questions. That number is the floor. A model has to beat it by
enough to justify its cost and its risk.

Three settings matter most:

- **Chunk size.** Too small and a fact loses its context ("it's paid for up to 28 weeks": what is "it"?). Too big
  and the passage carries several topics, so the retriever and the model both get distracted. Policy documents
  usually like 600 to 1,200 characters, split on headings first.
- **Overlap.** A little overlap keeps a sentence that straddles a boundary findable from both sides.
- **Top k.** How many passages go to the model. More passages raise recall and cost, and give a model more room to
  be confused or misled.

BM25 is a 30-year-old ranking function and it is still a strong first retriever on policy, legal and product text,
where the user's words often match the document's words. It struggles with paraphrase: "share of my earnings"
against a document that says "80% of your normal weekly earnings". That gap is where embeddings or a model help, and
you should be able to show the customer the gap with numbers before you add either.

The discipline that keeps you honest: tune on one set, report on another. The demo has `golden.yaml` (24 items)
and `holdout.yaml` (12 items written after tuning). If you tune chunking until golden hits 100% and holdout drops,
you have fitted your test, not improved the assistant. Pick settings by the golden score; look at holdout only to
report.

## Exercise

Implement two functions in `exercise/tune.py`:

1. `grid(pilot_dir, chunk_sizes, top_ks)` runs the demo's golden and holdout sets for every combination and
   returns one row per combination: `{"chunk_size", "top_k", "golden", "holdout"}` (scores from 0 to 1).
2. `pick_best(rows)` picks the row with the highest golden score, using holdout only to break an exact tie.

Use `fdekit.config.load`, change `pilot.raw["data"]["chunk_size"]` and `pilot.raw["retrieval"]["top_k"]`, and call
`fdekit.evals.runner.run_eval(pilot, dataset=...)`. Keep `chunk_overlap` below the chunk size.

`fde learn check 02` runs a small grid on a copy of the demo.

## Challenge

Write three questions the baseline gets wrong into `exercise/hard_questions.yaml`, in the eval format, each with a
fact that really is in the cited GOV.UK page. The check confirms the facts exist and that the baseline fails at
least two of them. Keep them: module 4 uses them to show what a model adds.
