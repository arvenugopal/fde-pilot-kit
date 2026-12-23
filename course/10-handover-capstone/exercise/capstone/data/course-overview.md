---
title: "Course overview"
source: fde-pilot-kit course/README.md
---

# Forward deployed AI engineering: the course

Ten modules that take you from the first customer workshop to a handed-over pilot, using this toolkit and its
worked demo. It is written for engineers who already code and want to do customer-facing AI delivery well:
platform and cloud engineers, solution architects, data engineers, and anyone moving into an FDE role.

Each module has four parts:

| Part | What you do | Time |
|---|---|---|
| Reading | The notes I use on customer sites, in `README.md` | 10 to 15 minutes |
| Exercise | A hands-on task in `exercise/`, checked automatically | 30 to 60 minutes |
| Challenge | A harder, open task for people who want to go further | 1 to 2 hours |
| Answers | My worked answers, on the `answers` branch | when you're stuck or done |

## Modules

| # | Module | You leave with |
|---|---|---|
| 01 | [The FDE role and the first workshop](01-the-fde-role/README.md) | A scored use case shortlist for a sample insurer |
| 02 | [Retrieval and the no-model baseline](02-retrieval-baseline/README.md) | A tuning grid and the held-out score that keeps you honest |
| 03 | [Evals that mean something](03-evals/README.md) | Your own answer, refusal and attack items, verified against the source |
| 04 | [Local and hosted models](04-models/README.md) | Cost and latency maths that picks a model inside a budget |
| 05 | [Guardrails](05-guardrails/README.md) | A new national ID detector and attacks that got past the screen, then fixed |
| 06 | [Extraction](06-extraction/README.md) | A claims form schema at 90%+ field accuracy with no model |
| 07 | [Support agent](07-support-agent/README.md) | A new tool with a business rule the model can't talk around |
| 08 | [Data analyst](08-data-analyst/README.md) | A stricter SQL guard, tested against hostile queries |
| 09 | [Deploy](09-deploy/README.md) | A reviewed Terraform variables file and your own plan-time test |
| 10 | [Handover, ROI and capstone](10-handover-capstone/README.md) | A steering note, and a full pilot on a new dataset |

## Setup

```bash
git clone https://github.com/arvenugopal/fde-pilot-kit && cd fde-pilot-kit
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
fde learn list
```

Work through the modules in order. When you think an exercise is done:

```bash
fde learn check 03        # runs that module's checks
```

A check that fails tells you what is missing. Module 4 and the capstone are better with
[Ollama](https://github.com/ollama/ollama) installed, but every check passes without it. Module 9's Terraform
test runs only when `terraform` (1.7 or later) is on your PATH.

## Answers

```bash
git fetch origin answers
git diff main origin/answers -- course/05-guardrails     # see one module's answers
```

Try the exercise first. Reading an answer you didn't need teaches less than getting stuck for twenty minutes.
