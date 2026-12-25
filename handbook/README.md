# The Forward Deployed Engineer Handbook: Enhanced Community Edition

**From the basics to the final round, with four clouds, DevOps, LLMOps and production AI labs.**

> This edition builds on **[The Forward Deployed Engineer Interview Handbook](https://github.com/lilyanAhmetoglu/fde-interview-handbook)**
> (843 pages) by **Lilyan Aldimashki**, GitHub user [lilyanAhmetoglu](https://github.com/lilyanAhmetoglu).
> Her 32 chapters are kept and marked. **Enhanced and polished for the community by Venugopal A.R.**
> Lilyan Aldimashki does not endorse this edition.

📘 **[Download the book (PDF)](FDE-Handbook-Enhanced-Edition.pdf)** · 🖥️ **[Overview deck](deck/fde-handbook-overview.pptx)** · 🌐 **[Read it online](https://arvenugopal.github.io/fde-pilot-kit/)**

## Description

A forward deployed engineer (FDE) builds software together with one or a few customers, inside their systems,
until it works for real users. The original handbook takes a software engineer from the basics of this job to
the final interview round. This edition keeps all of it and adds the hands-on path from a laptop to production:

- **24 new chapters**: lab setup, LoRA fine-tuning, quantization, vLLM serving, red-teaming, tracing, cost and
  routing, guardrails and prompt versioning, four cloud tracks (AWS, GCP, Azure, Oracle), Terraform,
  containers, Kubernetes on EKS/GKE/AKS/OKE, GitOps and native CI/CD, Singapore and Malaysia rules (PDPA, MAS),
  system design on four clouds, a capstone and four production AI tracks.
- **A "Start here" box in every original chapter**: plain words, time needed, the command to run first and the
  output you should see.
- **24 labs with 500 automatic checks**: every command shown, expected output shown, a "What went wrong?" table.
- **Four production AI tracks, six labs each**: a production RAG service, production agents with MCP, your own
  fine-tuned and served model, and an LLMOps platform (gateway, budgets, routing, registry, rollback).

## Objective

Anyone who can open a terminal should be able to read a chapter, run the lab and see it work. Every lab runs on a
laptop for free: models are fake and deterministic by default, or a local model with Ollama. Cloud labs write
secure Terraform and prove it with `terraform test` on mocked providers, so no cloud account is needed and
nothing is billed. You may run `terraform plan` with your own account. The course never applies.

## Start in five minutes

```bash
git clone https://github.com/arvenugopal/fde-pilot-kit
cd fde-pilot-kit
python3 -m venv .venv && source .venv/bin/activate
pip install -r handbook/requirements.txt
python3 handbook/labs/00-start-here/solution.py      # checks your laptop
python3 -m pytest handbook/labs/10a-lora              # your exercise: fails until you finish starter.py
LAB=solution python3 -m pytest handbook/labs/10a-lora # the worked answer: passes
```

Then read [How to use this enhanced edition](chapters/00-start-here.md) and pick one of the three study paths:
a two-week interview sprint, an eight-week full course, or the cloud AI architect path.

## How a lab works

| File | What it is |
|---|---|
| `starter.py` | Your exercise. A few functions say `TODO` and raise `NotImplementedError` with a hint. |
| `solution.py` | The worked answer. `python3 solution.py` prints the same as `expected_output.txt`. |
| `test_<id>_*.py` | The checks. They test `starter.py`, or `solution.py` when you set `LAB=solution`. |
| `terraform/` | Cloud labs only. Run `terraform init -backend=false`, `terraform validate`, `terraform test`. |

## Contents

### Part 1: The FDE job

Start here, set up your laptop, then learn what a forward deployed engineer does, the skills, the interviews and the customer side of the work.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 1 | [How to use this enhanced edition](chapters/00-start-here.md) | **New** | [labs/00-start-here](labs/00-start-here) |
| 2 | [Set up your laptop for the labs](chapters/00b-lab-setup.md) | **New** | [labs/00b-lab-setup](labs/00b-lab-setup) |
| 3 | [How to use this handbook](chapters/01-how-to-use.md) | Original | Practice task |
| 4 | [What a forward deployed engineer does](chapters/02-the-role.md) | Original | [code/ch02](code/ch02) |
| 5 | [The skills companies ask for](chapters/03-skills.md) | Original | [code/ch03](code/ch03) |
| 6 | [How the interviews work](chapters/04-interview-process.md) | Original | Practice task |
| 7 | [Discovery, scoping and business value](chapters/15-discovery-scoping-value.md) | Original | [code/ch15](code/ch15) |
| 8 | [Difficult customer conversations](chapters/16-difficult-conversations.md) | Original | [code/ch16](code/ch16) |
| 9 | [Industry basics](chapters/17-industry-basics.md) | Original | [code/ch17](code/ch17) |
| 10 | [Real customer projects](chapters/18-real-projects.md) | Original | [code/ch18](code/ch18) |

### Part 2: LLM core

How language models work and how to build with them: prompts, RAG, agents, evaluation, model choice, fine-tuning, quantization, serving and red-teaming.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 11 | [How language models work](chapters/05-how-llms-work.md) | Original | [code/ch05](code/ch05) |
| 12 | [Prompts, context and structured output](chapters/06-prompts-context.md) | Original | [code/ch06](code/ch06) |
| 13 | [Retrieval (RAG)](chapters/07-rag.md) | Original | [code/ch07](code/ch07) |
| 14 | [Agents, tools and MCP](chapters/08-agents-tools-mcp.md) | Original | [code/ch08](code/ch08) |
| 15 | [Evaluation](chapters/09-evaluation.md) | Original | [code/ch09](code/ch09) |
| 16 | [Model choice, fine-tuning, cost and speed](chapters/10-model-choice-cost-speed.md) | Original | [code/ch10](code/ch10) |
| 17 | [Fine-tuning with LoRA](chapters/10a-lora.md) | **New** | [labs/10a-lora](labs/10a-lora) |
| 18 | [Quantization: run big models on small machines](chapters/10b-quantization.md) | **New** | [labs/10b-quantization](labs/10b-quantization) |
| 19 | [Serving models with vLLM](chapters/10c-serving-vllm.md) | **New** | [labs/10c-serving-vllm](labs/10c-serving-vllm) |
| 20 | [Red-teaming LLM apps](chapters/10d-red-teaming.md) | **New** | [labs/10d-red-teaming](labs/10d-red-teaming) |

### Part 3: LLMOps

Running AI every day: production practice, tracing, cost, latency, routing, guardrails and prompt versioning.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 21 | [Running AI in production](chapters/14-running-ai-in-production.md) | Original | [code/ch14](code/ch14) |
| 22 | [Tracing and observability for AI apps](chapters/14a-tracing-observability.md) | **New** | [labs/14a-tracing](labs/14a-tracing) |
| 23 | [Cost, latency and model routing](chapters/14b-cost-latency-routing.md) | **New** | [labs/14b-routing](labs/14b-routing) |
| 24 | [Guardrails and prompt versioning](chapters/14c-guardrails-prompt-versioning.md) | **New** | [labs/14c-guardrails](labs/14c-guardrails) |

### Part 4: Four clouds: AWS, GCP, Azure and Oracle

Cloud basics, then one track per cloud with the same structure: identity, private networking, RAG, deploy, cost and governance, each with a Terraform lab.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 25 | [Cloud, networks and login](chapters/12-cloud-networks-login.md) | Original | [code/ch12](code/ch12) |
| 26 | [AWS track: Bedrock and SageMaker](chapters/12a-aws.md) | **New** | [labs/12a-aws](labs/12a-aws) |
| 27 | [GCP track: Vertex AI](chapters/12b-gcp.md) | **New** | [labs/12b-gcp](labs/12b-gcp) |
| 28 | [Azure track: Microsoft Foundry](chapters/12c-azure.md) | **New** | [labs/12c-azure](labs/12c-azure) |
| 29 | [Oracle track: OCI Generative AI](chapters/12d-oracle.md) | **New** | [labs/12d-oracle](labs/12d-oracle) |

### Part 5: DevOps

Terraform, containers, Kubernetes on four managed services, GitOps and each cloud's native CI/CD.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 30 | [Terraform from zero](chapters/12e-terraform.md) | **New** | [labs/12e-terraform](labs/12e-terraform) |
| 31 | [Containers for AI apps](chapters/12f-containers.md) | **New** | [labs/12f-containers](labs/12f-containers) |
| 32 | [Kubernetes on EKS, GKE, AKS and OKE](chapters/12g-kubernetes.md) | **New** | [labs/12g-kubernetes](labs/12g-kubernetes) |
| 33 | [GitOps and native CI/CD on four clouds](chapters/12h-gitops-cicd.md) | **New** | [labs/12h-gitops-cicd](labs/12h-gitops-cicd) |

### Part 6: Enterprise, security and Singapore rules

Enterprise systems, security and law, and the Singapore and Malaysia rules a bank project must follow.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 34 | [Enterprise systems and data](chapters/11-enterprise-systems.md) | Original | [code/ch11](code/ch11) |
| 35 | [Security, privacy and law](chapters/13-security-privacy-law.md) | Original | [code/ch13](code/ch13) |
| 36 | [Singapore and Malaysia rules for AI projects: PDPA, MAS and more](chapters/13a-singapore-pdpa-mas.md) | **New** | [labs/13a-pdpa-mas](labs/13a-pdpa-mas) |

### Part 7: The interview rounds, with solutions

Real reported questions and practice questions, solved step by step, with system design on four clouds.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 37 | [Coding round: build in stages](chapters/19-coding-stages.md) | Original | [code/ch19](code/ch19) |
| 38 | [Algorithm round](chapters/19b-algorithm-round.md) | Original | [code/ch19b](code/ch19b) |
| 39 | [Coding round: messy data, APIs and bugs](chapters/20-coding-practical.md) | Original | [code/ch20](code/ch20) |
| 40 | [AI coding round](chapters/21-ai-coding-round.md) | Original | [code/ch21](code/ch21) |
| 41 | [SQL and data round](chapters/22-sql-data-round.md) | Original | [code/ch22](code/ch22) |
| 42 | [Decomposition cases](chapters/23-decomposition-cases.md) | Original | [code/ch23](code/ch23) |
| 43 | [System design cases](chapters/24-system-design-cases.md) | Original | [code/ch24](code/ch24) |
| 44 | [System design on four clouds](chapters/24a-cloud-system-design.md) | **New** | [labs/24a-cloud-design](labs/24a-cloud-design) |
| 45 | [The take-home project](chapters/25-take-home.md) | Original | [code/ch25](code/ch25) |
| 46 | [Project, behavioural and values rounds](chapters/26-project-behaviour-values.md) | Original | [code/ch26](code/ch26) |
| 47 | [Company guides](chapters/27-company-guides.md) | Original | Practice task |
| 48 | [Question bank](chapters/28-question-bank.md) | Original | Practice task |
| 49 | [Mock interviews](chapters/29-mock-interviews.md) | Original | [code/ch29](code/ch29) |

### Part 8: Capstone

One end-to-end project for a Singapore bank, built and measured on the cloud you pick.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 50 | [Capstone: a policy assistant for a Singapore bank](chapters/30a-capstone-singapore-bank.md) | **New** | [labs/30a-capstone-singapore-bank](labs/30a-capstone-singapore-bank) |

### Part 9: Production AI tracks

Four production-grade builds, six labs each: a RAG service, an agent with MCP, your own fine-tuned and served model, and an LLMOps platform.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 51 | [Track 1: Production RAG service](chapters/31a-production-rag.md) | **New** | [labs/31a-production-rag](labs/31a-production-rag) |
| 52 | [Track 2: Production agents and MCP](chapters/31b-production-agents-mcp.md) | **New** | [labs/31b-production-agents-mcp](labs/31b-production-agents-mcp) |
| 53 | [Track 3: Fine-tune and serve your own model](chapters/31c-finetune-and-serve.md) | **New** | [labs/31c-finetune-and-serve](labs/31c-finetune-and-serve) |
| 54 | [Track 4: An LLMOps platform](chapters/31d-llmops-platform.md) | **New** | [labs/31d-llmops-platform](labs/31d-llmops-platform) |

### Part 10: Appendices

Short sheets for the last days and a glossary.

| # | Chapter | Source | Hands-on |
|---|---|---|---|
| 55 | [Cheat sheets for the last days](chapters/A-cheat-sheets.md) | Original | [code/chA](code/chA) |
| 56 | [Glossary](chapters/B-glossary.md) | Original | [code/chB](code/chB) |
## Build the PDF, the website and the deck

```bash
pip install weasyprint mkdocs-material python-pptx    # and pandoc from your package manager
python3 handbook/build/build.py --all                 # PDF in handbook/out/ (about two minutes)
python3 handbook/build/site.py && mkdocs build -f handbook/mkdocs.yml   # website in handbook/out/site/
python3 handbook/build/deck.py                        # deck in handbook/deck/
```

The website is live at https://arvenugopal.github.io/fde-pilot-kit/ . The CI builds it on every push and keeps it as an
artifact. The workflow
`.github/workflows/handbook-pages.yml` publishes it to GitHub Pages when you run it by hand, once Pages is turned
on in the repository settings (Settings, Pages, Source: GitHub Actions).

## Run all checks

```bash
LAB=solution python3 -m pytest handbook/labs     # 500 lab checks
bash handbook/build/test_original_code.sh         # the original book's code tests that need no database
```

## Licence

- **Text, figures and cover** (`chapters/`, `build/art/`, `build/mmd/`, the PDF, the website and the deck):
  [CC BY-NC-SA 4.0](LICENSE), as the original. Share it, translate it and build on it. Name the source, do not
  sell it, and use the same licence. The text cannot be put under a more open licence, because the original is
  share-alike.
- **Code** in `code/` and `build/`: [MIT](code/LICENSE), copyright Lilyan Aldimashki, changes noted in
  [CHANGES.md](CHANGES.md).
- **Labs** in `labs/`: [MIT](labs/LICENSE), copyright Venugopal A.R. Use them for anything.
- The rest of this repository (the `fde` toolkit) stays under Apache-2.0.

## Accuracy

- The original author notes that her text was written by an AI model (Claude), that a second AI model checked
  each chapter, that customers, people and numbers in the cases are invented, and that no real model API was
  called. Her chapters are unchanged apart from the added box.
- Facts in the new chapters were checked on 24 December 2026 against the sources at the end of each chapter.
  Prices, laws, model availability by region and service names change often: check them again before you use them.
- Customers, banks and numbers in the new examples are invented and marked as such.
- Company and product names belong to their owners. This edition is not connected to any of these companies.

## Help to make it better

Found a mistake? Open an issue with the chapter and the sentence. For a mistake in an original chapter, please
also tell the original author in [her repository](https://github.com/lilyanAhmetoglu/fde-interview-handbook).
