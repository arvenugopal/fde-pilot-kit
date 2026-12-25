# fde-pilot-kit

🌐 **[Read the FDE handbook online](https://arvenugopal.github.io/fde-pilot-kit/)**: 56 chapters and 24 free hands-on labs, on any phone or laptop.

## Description

A toolkit for forward deployed engineering on AI projects. It takes a customer's use case and their own documents
or data, and gets to a working pilot that is measured, guarded and ready to hand over, in days rather than months.

One command scaffolds the pilot. The same folder then runs the app, scores it against an eval set built from the
customer's material, compares models on quality, speed and cost, deploys to AWS, GCP or Azure, and writes the
handover pack the customer's team keeps.

## Objective

Most AI pilots stall between the demo and production for the same reasons: nobody can say how good it is, nobody
knows what it will cost, the security review starts too late, and the customer's team can't run it when we leave.
This kit makes each of those a command with evidence behind it:

| Question the customer asks | Command | Evidence it produces |
|---|---|---|
| Which use case should we start with? | `fde discover score` | Ranked shortlist with value, data readiness, risk and effort |
| Does it work on our content? | `fde eval --gate` | Score, pass rate, failures, regression gate in CI |
| Which model should we pay for? | `fde pick` | Same eval across models: accuracy, p95 latency, cost per 1,000 requests |
| Is it safe? | on by default | PII masking, prompt-injection screening (input and retrieved content), hash-chained audit log |
| What will it cost and return? | `fde handover` | Cost forecast, ROI and payback from the measured numbers |
| Can our team run it? | `fde handover` | Architecture, runbook, eval evidence, handover checklist |

## The FDE handbook: enhanced community edition

The [`handbook/`](handbook/) folder holds a full course and interview guide for forward deployed engineers: 56
chapters in nine parts, 24 hands-on labs with 500 automatic checks, four cloud tracks (AWS, GCP, Azure, Oracle),
DevOps, Singapore and Malaysia rules, a capstone and four production AI tracks. Every lab runs on a laptop for
free. Read the [PDF](handbook/FDE-Handbook-Enhanced-Edition.pdf) or start at
[handbook/README.md](handbook/README.md), or read it online at
[arvenugopal.github.io/fde-pilot-kit](https://arvenugopal.github.io/fde-pilot-kit/).

It builds on [The Forward Deployed Engineer Interview Handbook](https://github.com/lilyanAhmetoglu/fde-interview-handbook)
(843 pages) by Lilyan Aldimashki, and was enhanced and polished for the community by Venugopal A.R. The handbook
text is CC BY-NC-SA 4.0 and its code is MIT; see [handbook/README.md](handbook/README.md#licence).

## Quickstart (Mac or Linux, about two minutes)

```bash
git clone https://github.com/arvenugopal/fde-pilot-kit && cd fde-pilot-kit
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[serve]"

fde demo examples/hr-policy-assistant          # eval with gate, model comparison, handover pack
fde ask examples/hr-policy-assistant "How long is Statutory Sick Pay paid for?"
fde serve examples/hr-policy-assistant          # http://localhost:8080
```

No model, GPU or API key is needed for the first run. The `baseline` provider answers from the source sentences
with citations, which is also the floor every real model has to beat.

To try real models for free, install [Ollama](https://github.com/ollama/ollama) and pull the two candidates the
demo lists:

```bash
ollama pull llama3.2:3b && ollama pull qwen2.5:7b
fde pick examples/hr-policy-assistant          # now compares baseline and both local models
```

Hosted models (OpenAI-compatible endpoints including Azure OpenAI, vLLM and LiteLLM, or Claude through the
official SDK with `pip install -e ".[anthropic]"`) are listed in `pilot.yaml` under `candidates` and are reported
as unavailable until a key is set.

## Start a pilot for a customer

```bash
fde discover template intake.yaml               # fill it in during the first workshop
fde discover score intake.yaml --out shortlist.md
fde new docqa acme-hr --cloud aws               # docqa | extractor | support | analyst
```

Then replace `acme-hr/data` with the customer's documents and `acme-hr/evals/golden.yaml` with real questions from
their people, and work the loop:

```bash
fde evals draft acme-hr                         # drafts eval items from the documents for an expert to review
fde eval acme-hr                                # reports/eval-latest.md lists every failure
fde pick acme-hr                                # reports/model-pick.md
fde eval acme-hr --save-baseline                # once the business owner accepts the numbers
fde handover acme-hr                            # handover/ holds the pack
```

The generated folder already has a `Dockerfile`, a CI workflow that runs the release gate, and the Terraform for
the cloud you chose. [docs/PLAYBOOK.md](docs/PLAYBOOK.md) is the two-week plan I follow.

## Learn it: a ten-module course

[course/](course/README.md) teaches forward deployed AI engineering with this toolkit: the first customer
workshop, retrieval, evals, model choice, guardrails, extraction, agents, text-to-SQL, deployment and handover,
ending with a capstone pilot on a dataset you choose. Each module has a short reading, a hands-on exercise with
automatic checks (`fde learn check 05`), a harder challenge, and worked answers on the `answers` branch.

## The four starter apps

| App | For | How it stays safe |
|---|---|---|
| `docqa` | Questions over policies, manuals, contracts, with citations | Refuses when the documents don't cover it; drops retrieved passages that carry planted instructions |
| `extractor` | Invoices, claims, forms into validated fields | Typed schema, required-field check; a document with planted instructions is blocked |
| `support` | Customer messages with order lookup, tickets and hand-off | Narrow read-only tools, no refund tool; refunds over a limit and legal threats go to a person, enforced in code |
| `analyst` | Plain-English questions over CSV extracts | One read-only SELECT over known tables, row limit, SQL shown with every answer |

Every app works with no model (rules and retrieval), with a local model through Ollama, or with a hosted model.

## Worked demo: HR policy assistant

`examples/hr-policy-assistant` uses 18 pages of UK Government employment guidance (holiday entitlement, Statutory
Sick Pay, paternity leave, maximum working hours) from GOV.UK under the Open Government Licence v3.0, plus one
planted intranet note that tries to hijack the assistant. Measured on the baseline provider, no model:

| Set | Items | Score | Pass rate |
|---|---|---|---|
| `evals/golden.yaml` (answers, refusals, three direct attacks, one planted document) | 24 | 1.000 | 100% |
| `evals/holdout.yaml` (written after tuning, never used for it) | 12 | 0.917 | 92% |

The holdout set is there on purpose. If the golden set passes and the holdout drops sharply, the pilot is tuned
to its own test. The one holdout miss is a paraphrase ("share of earnings" for "80% of earnings") that keyword
retrieval can't bridge, which is exactly where a model earns its cost. Run `fde pick` with Ollama to see by how much.

`reports/` and `handover/` in the example are the real output of `fde demo`. The hosting and support figures in
the cost forecast are example inputs from `pilot.yaml`, labelled as such.

## What is real and what is not

- Real: every command, the guardrails, the evals and gate, the generated documents, the Terraform (validated and
  tested with mocked providers in CI), the Docker image (built and smoke-tested in CI).
- Not run here: no cloud deployment has been applied, and no hosted model was called. Model-path code is tested
  with scripted fake models; numbers for real models come from running `fde pick` with Ollama or your own keys.
- Sample data in the starter templates (invoices, orders, sales) is synthetic and generated for this repo.

## Repository layout

```
src/fdekit/
  apps/          docqa, extractor, support, analyst
  guardrails/    pii.py (checksummed IDs for SG, MY, IN, UK), injection.py, audit.py (hash chain)
  evals/         runner and release gate, graders, draft builder
  llm/           baseline, ollama, openai-compatible, anthropic
  picker.py      model comparison and recommendation
  discovery.py   use case scoring
  handover/      pack generator and templates
  templates/     the four starter apps and the intake form
deploy/          Dockerfile for a pilot, docker-compose with Ollama, Terraform for AWS, GCP and Azure
examples/        the worked demo
docs/            playbook, references
course/          ten modules: reading, exercise, checks, challenge
tests/           unit and end-to-end tests
```

## Development

```bash
pip install -e ".[dev]"
make check        # ruff, tests, demo gate
make terraform    # fmt, validate and mocked-provider tests for all three clouds (needs terraform 1.7+)
```

## References

[docs/REFERENCES.md](docs/REFERENCES.md) lists the articles, papers, open-source tools and governance documents I
use for this work, each with a line on why it matters.

## Licence and credits

Apache-2.0, see [LICENSE](LICENSE). Demo corpus: GOV.UK content under the
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/), see
[NOTICE](NOTICE).

Author: Venugopal A.R.
