# How to use this enhanced edition

After this chapter you know who this edition is for, what is in each of its nine parts, and which study path to take. You can also run a lab, read its test result, and tell the original chapters from the new ones.

::: {.added title="Start here"}
**In plain words:** This page is the map. It shows the parts of the book, three study paths, and how the labs and boxes work.

**Time:** about 20 minutes reading, 10 minutes lab.

**You need:** Python 3.10+ and a terminal. Nothing else.

**Lab:** `handbook/labs/00-start-here/`
:::

## The idea

A **forward deployed engineer** (FDE) builds working software inside a customer's company. The customer might be a bank, a hospital or a shop. The FDE talks to their people, reads their data, and ships something real. Many companies now hire FDEs and AI architects for the same kind of work.

This edition helps you prepare for those jobs. It is for complete beginners and for senior engineers. A beginner can start on page one and follow every command. A senior engineer can jump to the parts they need, like the cloud chapters or the interview rounds.

The book has two kinds of chapters. The **original chapters** come from an open handbook by Lilyan Aldimashki (see Credits below). They teach the FDE job, the AI basics and the interview rounds. The **new chapters** add four clouds, DevOps, fine-tuning, a capstone project and four production tracks. Every new chapter has a lab that you run on your own laptop.

::: key
Reading alone does not get you the job. For every hour you read, plan at least one hour of labs and one hour of speaking your answers aloud.
:::

## The map of the nine parts

| Part | What you learn | Good for |
|---|---|---|
| 1. The FDE job | What an FDE does, the skills asked for, how interviews work | Everyone, first |
| 2. LLM core | How models work, prompts, retrieval (RAG), agents, evaluation, fine-tuning, quantization | Everyone |
| 3. LLMOps | Running models every day: cost, speed, monitoring, model choice | Engineers who ship |
| 4. Four clouds: AWS, GCP, Azure, Oracle | The AI services, networks and login of each cloud, with Terraform labs | Cloud and AI architects |
| 5. DevOps | Git, containers, CI/CD pipelines, Kubernetes basics | Anyone who deploys |
| 6. Enterprise, security and Singapore rules | Enterprise systems, security, privacy, law, and rules for banks in Singapore | Regulated customers |
| 7. Interview rounds | Coding, SQL, system design, take-home, behaviour rounds, mock interviews | Before your interview |
| 8. Capstone: a Singapore bank assistant | One project that joins the parts: a guarded assistant for an invented bank | Your portfolio |
| 9. Production AI tracks | Four deep tracks: production RAG, production agents and MCP, fine-tune and serve your own model, an LLMOps platform | Senior engineers |

**LLM** means large language model, the kind of model behind chat assistants. **LLMOps** means the work of running LLM systems in production, like DevOps for models. **MCP** (Model Context Protocol) is an open standard for connecting models to tools.

The build adds chapter numbers for you. Inside the text we always name other chapters by title, like "the RAG chapter". This keeps the links right when chapters move.

## Three study paths

Each path assumes about 90 minutes on a workday and three hours on each weekend day. Pick one and stay with it for a week before you change.

### Path A: two-week interview sprint

You have an interview soon. You need the rounds more than the theory.

| Days | Read | Do |
|---|---|---|
| 1 | How the interviews work; What a forward deployed engineer does | Write your two-minute "why FDE" answer |
| 2-3 | How language models work; Prompts, context and structured output | Lab: Set up your laptop for the labs |
| 4-5 | Retrieval (RAG); Agents, tools and MCP | Speak the "say it" boxes aloud |
| 6 | Evaluation; Model choice, fine-tuning, cost and speed | One mock design question |
| 7-8 | Coding round: build in stages; AI coding round | Two timed coding rounds |
| 9 | SQL and data round; Decomposition cases | Ten SQL questions |
| 10-11 | System design cases; Project, behavioural and values rounds | Write five stories |
| 12 | Company guides | Research your company |
| 13-14 | Mock interviews; Cheat sheets for the last days | Two full mocks, then rest |

### Path B: eight-week full course

You want to learn the whole job, not only pass one interview.

| Week | Read | Lab focus |
|---|---|---|
| 1 | How to use this handbook; What a forward deployed engineer does; The skills companies ask for; Set up your laptop for the labs | Setup checker and model client |
| 2 | How language models work; Prompts, context and structured output; Retrieval (RAG) | First RAG lab |
| 3 | Agents, tools and MCP; Evaluation; Fine-tuning with LoRA; Quantization: run big models on small machines | LoRA and quantization labs |
| 4 | Running AI in production; Tracing and observability for AI apps; Cost, latency and model routing; Guardrails and prompt versioning | Tracing, routing and guardrail labs |
| 5 | Cloud, networks and login; Terraform from zero; Containers for AI apps; Kubernetes on EKS, GKE, AKS and OKE; GitOps and native CI/CD on four clouds | Pipeline and container labs |
| 6 | Two cloud tracks first, for example AWS track: Bedrock and SageMaker and Azure track: Microsoft Foundry; Enterprise systems and data | Terraform tests |
| 7 | Security, privacy and law; Singapore and Malaysia rules for AI projects: PDPA, MAS and more; Capstone: a policy assistant for a Singapore bank | Build the capstone |
| 8 | Coding round: build in stages; AI coding round; System design on four clouds; Mock interviews | Two full mocks |

### Path C: cloud AI architect

You already code. You want to design AI systems on real clouds.

| Step | Read | Output you keep |
|---|---|---|
| 1 | How language models work; Model choice, fine-tuning, cost and speed | A one-page model choice table |
| 2 | Fine-tuning with LoRA; Quantization: run big models on small machines | Memory sums for 8B and 70B models |
| 3 | Cloud, networks and login; AWS track: Bedrock and SageMaker; GCP track: Vertex AI; Azure track: Microsoft Foundry; Oracle track: OCI Generative AI | One Terraform test per cloud |
| 4 | Terraform from zero; Kubernetes on EKS, GKE, AKS and OKE; GitOps and native CI/CD on four clouds; Cost, latency and model routing | A CI pipeline that runs tests |
| 5 | Security, privacy and law; Singapore and Malaysia rules for AI projects: PDPA, MAS and more | A risk register for a bank |
| 6 | Track 1: Production RAG service; Track 2: Production agents and MCP; Track 3: Fine-tune and serve your own model; Track 4: An LLMOps platform | One finished track for your portfolio |
| 7 | System design cases; System design on four clouds; Mock interviews | Two design answers, timed |

## How to read one chapter

Every new chapter has the same order, so you always know where you are. It opens with a "Start here" box. Then "The idea" says why the topic matters to an FDE and to the customer. Two to five teaching sections follow, with numbers and examples. Then comes the lab, with every command and the output you should see.

After the lab, three short sections help you learn it for real. "What went wrong?" lists errors that beginners really hit, with the fix. "In the interview" gives sentences to say aloud and one or two practice questions. "Check yourself" asks a few short questions. Cover the answers, answer aloud, then check. The sources come last, with the date we read each one.

## How the labs work

Every new chapter has a lab folder in `handbook/labs/`. Each folder has the same files.

| File | What it is |
|---|---|
| `starter.py` | Your exercise. Some functions say `TODO` and stop with a hint |
| `solution.py` | The worked answer. Read it after you try |
| `test_<name>.py` | Tests that check your work |
| `expected_output.txt` | What `solution.py` prints, so you can compare |

You run the tests from the top folder of the repository, `fde-pilot-kit/`. A **repository** (repo) is a project folder that git tracks. By default the tests check your `starter.py`:

```bash
python3 -m pytest handbook/labs/00-start-here
```

Before you write any code, every test fails with a hint. That is the exercise. When you finish a `TODO`, run the tests again. To see the worked answer pass, set `LAB=solution`:

```bash
LAB=solution python3 -m pytest handbook/labs/00-start-here
```

Cloud labs work the same way for the Python part. They also have a `terraform/` folder. There you run `terraform test`, which checks a plan with a fake provider. **Terraform** is a tool that describes cloud resources in files.

## How the boxes work

The book uses coloured boxes. Each kind has one job.

| Box | What it holds |
|---|---|
| Start here | Plain words, time, what you need, and the lab folder of a new chapter |
| Key | One idea to remember |
| Say | A sentence you can say in the interview |
| Strong and weak | A good and a poor interview answer, side by side |
| Example | A worked case with numbers |
| Mistake | A common error and how to avoid it |
| Warn | A risk: cost, security or a rule |
| Reported | A question candidates say they were asked |
| Practice | A question for you, with an answer box |
| Check and answer | A self-test. Cover the answer and try first |
| Script | Words for a hard conversation |

::: say
"I learned this with small labs that run on my laptop. Each one has tests, so I know my code does what I claim."
:::

## What "no cost" means

You can do every lab in this edition for free. Nothing sends you a bill.

- **Models.** Labs use a **fake model** by default. It is a few lines of Python that answer the same way every time. If you want a real model, you can install **Ollama**, a free tool that runs small open models on your laptop. No lab needs a paid API key.
- **Clouds.** Cloud labs stop at `terraform validate`, `terraform test` and, if you want, `terraform plan`. A **plan** shows what Terraform would create. It creates nothing. No lab runs `terraform apply`, so nothing is billed.
- **Data.** All customers, banks and numbers in examples are invented, and the text says so.

::: warn
If you run `terraform apply` with your own cloud account, you pay for what it creates. The labs never ask you to do this. If you try it on your own, delete everything after with `terraform destroy`.
:::

## Credits

This edition builds on **"The Forward Deployed Engineer Interview Handbook"** (843 pages) by **Lilyan Aldimashki**, GitHub user **lilyanAhmetoglu**: https://github.com/lilyanAhmetoglu/fde-interview-handbook [S1]. Her chapters are kept in this edition and marked as hers. They are the job, AI engineering, enterprise, customer and interview chapters.

New chapters, all labs in `handbook/labs/` and the "Start here" boxes were added. The edition was enhanced and polished for the community by Venugopal A.R. Thank you to Lilyan for making her work open, so that others can learn and build on it.

## Licence

The text of this edition is under **CC BY-NC-SA 4.0**, the same licence as the original [S1]. In plain words, you may share and adapt it for free. You must name the source and say what you changed. You may not sell it or use it mainly for money. If you share an adapted version, it must use the same licence [S2]. The code is under the **MIT licence**, so you may use it for anything, also at work, if you keep the copyright notice [S1].

## A note on accuracy

The original handbook says that an AI model wrote its text [S1]. A second model then checked each chapter for facts, sources, numbers and code. It also says that this lowers the risk of mistakes but does not remove it. Its cases are invented, and its examples use fake models.

Facts in the new chapters were checked on 24 December 2026 against the sources at the end of each chapter. Prices, service names, limits and laws change often. Open the source again before you say a number in an interview or put it in a proposal.

## Lab: check your laptop

This lab gives you a small setup checker. It finds the tools that the labs use and tells you which ones are missing. Python, git and pip are required. Ollama, Terraform, Docker and kubectl are optional.

The tests never look at your real machine. They pass a fake `which` function instead. `which` is the function that finds a program on your computer, like the `which` command in a terminal. Passing it in is called **dependency injection**: the test decides what the code sees.

1. Open a terminal in the `fde-pilot-kit/` folder. Run the worked answer in demo mode:

```bash
python3 handbook/labs/00-start-here/solution.py
```

```text
Demo on a pretend laptop (add --real to check yours)
tool       needed    status   path
python     required  found    /usr/bin/python3
git        required  found    /usr/bin/git
pip        required  found    /usr/bin/pip3
ollama     optional  MISSING  -
terraform  optional  MISSING  -
docker     optional  MISSING  -
kubectl    optional  MISSING  -
Result: ready for the labs
```

2. Now check your own laptop. Your list and paths will differ. This is the run on an Ubuntu 24.04 machine:

```bash
python3 handbook/labs/00-start-here/solution.py --real
```

```text
Python running this script: 3.13.18
tool       needed    status   path
python     required  found    /usr/bin/python3
git        required  found    /usr/bin/git
pip        required  found    /usr/bin/pip3
ollama     optional  MISSING  -
terraform  optional  MISSING  -
docker     optional  found    /usr/bin/docker
kubectl    optional  MISSING  -
Result: ready for the labs
```

3. Run the tests on your starter file. They fail, and each failure shows a hint:

```bash
python3 -m pytest handbook/labs/00-start-here
```

```text
E   NotImplementedError: TODO meets: pad with zeros, then compare
...
8 failed in 0.02s
```

4. Open `handbook/labs/00-start-here/starter.py`. Fill in the three `TODO` functions: `parse_version`, `meets` and `check_tools`. Here is the idea of the first two in the worked answer:

```{.python include="labs/00-start-here/solution.py" region="version"}
```

`parse_version("Python 3.12.4")` gives `(3, 12, 4)`. Python compares tuples from left to right, so `(3, 12, 4) >= (3, 10, 0)` is true. `meets` adds zeros first, so `(3, 10)` and `(3, 10, 0)` count as equal.

5. Run the tests again until all pass. Then compare with the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/00-start-here
```

```text
........ [100%]
8 passed in 0.01s
```

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `python3: command not found` | Python is not installed, or not on your PATH | Follow the chapter "Set up your laptop for the labs" |
| `No module named pytest` | You are in a virtual environment without the packages | Run `pip install -r handbook/requirements.txt` in it |
| `ERROR: file or directory not found: handbook/labs/...` | You ran the command from another folder | `cd` into `fde-pilot-kit/` first |
| All tests fail with `NotImplementedError` | You have not filled in the TODOs yet | That is normal. Read the hint and write the function |
| `LAB=solution` gives an error on Windows | PowerShell does not use the `VAR=value` form | Use WSL2 Ubuntu, as the setup chapter shows |
| `--real` says Python is too old | Your Python is older than 3.10 | Install a newer Python and make a new virtual environment |

## In the interview

Interviewers often ask how you keep learning. A plan with evidence sounds better than a list of courses.

::: say
"I follow a plan: read a chapter, run its lab, then explain it aloud in two minutes. The labs have tests, so I can show my work."
:::

::: say
"My labs cost nothing to run. They use a fake model or a small local one, and the cloud parts stop at a plan. I would do the same in a customer pilot before anyone signs a budget."
:::

::: {.practice title="Why inject the which function?"}
The interviewer asks: "Your setup checker takes `which` as a parameter. Why not call `shutil.which` directly inside the function?"
:::

::: answer
Because then the tests would depend on the machine. On my laptop git exists, but on a build server it might not. Then the same test could pass in one place and fail in another. With `which` as a parameter, the test passes a fake that returns fixed paths. The real program still uses `shutil.which` by default. This is the same idea as passing a fake model into an AI function.
:::

## Check yourself

1. What are the two kinds of chapters in this edition?

::: answer
The original chapters by Lilyan Aldimashki, kept and marked as hers, and the new chapters with labs.
:::

2. What does `LAB=solution` change?

::: answer
The tests load `solution.py` instead of `starter.py`. Without it, they check your own work in `starter.py`.
:::

3. Why does no lab send you a cloud bill?

::: answer
Cloud labs stop at `terraform validate`, `test` and `plan`. None of them creates resources. Models are fake or run locally.
:::

4. You have 14 days until an interview. Which path do you take?

::: answer
Path A, the two-week interview sprint. It puts the interview rounds and mock interviews first.
:::

5. What may you not do with the text of this edition?

::: answer
Sell it, use it mainly for money, or share an adapted version under another licence. You must also name the source.
:::

## Sources

S1. The Forward Deployed Engineer Interview Handbook, Lilyan Aldimashki, GitHub repository and README. https://github.com/lilyanAhmetoglu/fde-interview-handbook (read 24 Dec 2026)
S2. Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0), licence deed, Creative Commons. https://creativecommons.org/licenses/by-nc-sa/4.0/ (read 24 Dec 2026)
