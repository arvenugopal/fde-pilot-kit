# Track 3: Fine-tune and serve your own model

After this chapter you can take a narrow task from raw messages to a served, versioned model. You build the dataset, prove a baseline and train a small adapter. You compare it with the base and shrink it to int8. Then you put it behind an OpenAI-style endpoint with a registry, a canary and a rollback. Everything runs on a laptop with no GPU, no paid API and no cloud account.

::: {.added title="Start here"}
**In plain words:** you teach a small model one job: read a bank customer message and fill in a support ticket as JSON. Then you run it like a real service, with tests, metrics and a safe way to change versions.

**Time:** about 60 minutes reading, 90 minutes lab.

**You need:** Python 3.10+, numpy, fastapi, uvicorn, httpx and pytest (all in `handbook/requirements.txt`). Docker and kubectl are optional.

**Lab:** `handbook/labs/31c-finetune-and-serve/`
:::

## The idea

A bank (invented, like every customer, message and number in this chapter) gets thousands of messages a day. "My card was stolen on the MRT." "Why was I charged SGD 120?" An agent reads each one. Then the agent fills in four fields: category, priority, product and a short summary. The bank wants a model to pre-fill the ticket, so the agent only checks it.

This is a good task for fine-tuning. The output has a fixed shape. The labels are stable. There are many past examples. And a small tuned model is cheaper and faster than a big general one with a long prompt. The model choice chapter explains when tuning beats a prompt or retrieval. This track does not repeat that. It shows what a tuning *project* looks like when you must hand it over to a customer's operations team.

For a forward deployed engineer (FDE), the training step is the easy part. The hard parts are around it:

- Where do the examples come from, and do they contain personal data?
- How do you know the tuned model is better, and better at what?
- Who decides that a new version may go live, and how do you undo it at 2 a.m.?
- How does the customer notice that the world has changed since training?

The customer cares about one sentence. "The model fills 89% of tickets fully right, never breaks the format, and we can roll back in one minute." This track builds the system behind that sentence, in six labs.

| Lab | You build | Proof you keep |
|---|---|---|
| 1. Dataset | JSONL chat data, cleaned and split | dataset card, file hashes |
| 2. Baseline | rules and a prompt-only model, an eval gate | baseline scores |
| 3. Train | a low-rank adapter on frozen weights | checkpoints, experiment log |
| 4. Evaluate | base vs tuned on the test split | regression report, model card |
| 5. Quantize | int8 and int4 copies of the weights | size and quality table |
| 6. Serve | API, registry, canary, metrics, deploy files | runbook |

### The shape of a tuning project

Every tuning project, from our numpy toy to a 70-billion-parameter model on a cloud cluster, has the same pipeline:

```text
[Collect] -> [Clean] -> [Split] -> [Baseline] -> [Train] -> [Evaluate]
   -> [Compress] -> [Register] -> [Canary] -> [Production] -> [Watch]
        ^                                                        |
        +---------------- new labelled examples -----------------+
```

Each arrow leaves a file behind. This is the main habit to learn. If a step leaves no file, nobody can check it later, and nobody can repeat it.

| Step | File it writes | Why you keep it |
|---|---|---|
| Clean, split | `train.jsonl`, `val.jsonl`, `test.jsonl`, `dataset_card.md` | The test set must never change silently |
| Train | `checkpoints/best/` with `manifest.json` | Hashes prove which weights you tested |
| Train | `experiments/<run>.json` | Settings and losses of the run |
| Evaluate | `MODEL_CARD.md` | What the model is for and not for |
| Register | `registry.json` | Which version is live, and the one before it |

A **hash** is a short fingerprint of a file (here SHA-256). If one byte changes, the hash changes. We store the hash of every weight file in a **manifest**. The server checks the hashes before it loads anything.

## Data is the product

In a tuning project, most of your time goes into data. That is normal. Three rules matter more than any training setting.

**Rule 1: remove duplicates before you split.** Customers send the same message twice. Templates create the same text. If one copy lands in training and the other in test, the test score is too high. The model has seen the answer. Our generator makes 252 rows. 39 are duplicates after we lower the case, drop punctuation and squeeze spaces. We keep 213.

**Rule 2: split by a hash of the text, not at random.** A random split changes every time you add rows. Then a test row can move into training next week, and your old scores mean nothing. We hash the normalised text and take the hash modulo 100. Buckets 0 to 19 go to test, 20 to 34 to validation, the rest to training. The same text always lands in the same split, today and next year.

```{.python include="labs/31c-finetune-and-serve/pipeline/data.py" region="split"}
```

In a real project, also split by *customer* or by *conversation*, not by message. Ten messages from one angry customer are not ten independent examples.

**Rule 3: mask personal data before anything else.** The model must not learn phone numbers. It will repeat them to other customers later. We replace e-mail addresses, card numbers, account numbers and Singapore phone numbers with tags like `[PHONE]`. The order matters. Card numbers must go before phone numbers, or the phone pattern eats the middle of a card number.

```{.python include="labs/31c-finetune-and-serve/pipeline/data.py" region="pii"}
```

Regular expressions are a start, not a finish. They miss names, addresses and numbers written in words. In a bank project you would add a named-entity model and a human sample check. The security and privacy chapter covers the legal side.

::: warn
The server must clean input *exactly* as training did. Our model learned the tag `[PHONE]`. If the server sends raw digits instead, the model sees words it never saw. This is called **train-serve skew**. It is a common reason why a model scores well offline and badly in production. In the lab, `serve.py` calls the same `scrub_pii` function as `data.py`.
:::

### The chat format

Most tuning tools take one JSON object per line (JSONL) with a list of messages. The assistant message is the answer you want:

```text
{"id": "m002", "messages": [
  {"role": "system", "content": "You turn a bank customer message ..."},
  {"role": "user", "content": "How do I change the monthly ..."},
  {"role": "assistant", "content": "{\"category\": \"loan\", ...}"}]}
```

Some services want two fields instead, `prompt` and `completion`. OCI Generative AI is one of them [S8]. The lab has a converter, `to_prompt_completion`. Keep one clean source and convert it for each service. Never edit the converted copies by hand.

### The dataset card

A **dataset card** is one page that says what the data is. Ours says how it was made, how many rows were removed, what personal data was masked, the hash of each split and its limits. Write it while you build the data, not later. Six months on, nobody remembers which seed made the test set.

## Measure before you train

Before you train anything, you need two things: a way to score any model, and a number to beat.

### The eval harness

Our harness treats every model the same way. It sends the messages and gets text back. Then a strict parser decides if the text is a valid ticket:

```{.python include="labs/31c-finetune-and-serve/pipeline/schema.py" region="parse"}
```

A chatty model may write "Sure! Here is the ticket:" before the JSON. A human can read that. A program cannot. So it counts as invalid, and an invalid answer scores zero on every field. This is the honest way to score a model whose output feeds other software.

We report five numbers:

| Metric | Meaning |
|---|---|
| `json_valid` | Share of answers that parse as a valid ticket |
| `category_macro_f1` | F1 for each category, then the mean |
| `priority_exact`, `product_exact` | Share of answers with that field right |
| `all_fields_exact` | Share with every field right: the number the agent feels |

**F1** combines precision (of the tickets marked "fraud", how many are fraud?) and recall (of the real fraud tickets, how many did we mark?). **Macro** means each category counts the same, however rare. Fraud is rare and important. A plain accuracy number would hide a model that never says "fraud".

```{.python include="labs/31c-finetune-and-serve/pipeline/evaluate.py" region="f1"}
```

### The gate

A **gate** is a written rule that a model must pass before it may go live. Write it down before you train, with the customer. Otherwise you move the bar after you see the score.

```{.python include="labs/31c-finetune-and-serve/pipeline/evaluate.py" region="gate"}
```

There are two kinds of checks. **Floors** are absolute: macro F1 at least 0.90. **No regression** is relative: no metric may fall more than 0.02 below the version in production. The second check catches the new model that is "good enough" but worse than today's.

### Two baselines

A **baseline** is the simplest thing that could work. We have two. The rules model is keyword lists, the kind a support team writes in an afternoon. The prompt-only model stands in for a general LLM with a good prompt and no tuning. It is a fake, but a realistic one: about one answer in seven breaks the format. In Lab 2 both fail the gate. Rules get categories mostly right (macro F1 0.804) but priority badly (0.514). The prompt-only model also loses 5.7% of answers to bad JSON.

Now we know what tuning must fix: priority, and the format. If the rules had passed the gate, the right answer would be "ship the rules". That happens more often than vendors like to admit.

## LoRA in thirty lines

**LoRA** (low-rank adaptation) freezes the big weight matrix of a model and learns a small correction beside it [S1]. Take a matrix *W0* with *d × k* numbers. LoRA does not change it. It learns two thin matrices instead: *A* with *d × r* and *B* with *r × k*. The rank *r* is small, often 8 to 64. The model then uses *W0 + s · A · B*, where *s = alpha / r* is a scale.

Our model is small enough to read in full. The input is a bag of words: one count per known word, scaled to length 1. The base matrix *W0* holds what a "general model" knows: a short lexicon, such as "stolen" pointing to a lost card. It never changes. Only *A*, *B* and a bias learn.

```{.python include="labs/31c-finetune-and-serve/pipeline/train.py" region="lora"}
```

Three details are the same in real LoRA:

1. **B starts at zero.** So at step 0, *A · B* is zero and the tuned model is *exactly* the base model. Training starts from what the base knows. A test checks this.
2. **The adapter is a separate file.** Our adapter checkpoint has `lora_A.npy` (2,752 bytes) and `lora_B.npy` (384 bytes). The base is not in it. With a real model, the adapter is megabytes and the base is gigabytes.
3. **You can merge it.** *W0 + s · A · B* is one normal matrix. The served model in Lab 6 is merged, so it runs as fast as the base.

How much does LoRA save? On our tiny matrix (164 words × 16 outputs), it trains 736 numbers instead of 2,640. That is 27.9%, not impressive. The saving grows with size. On a 4,096 × 4,096 matrix with rank 16, full tuning changes 16.8 million numbers; LoRA trains 2 × 4,096 × 16 = 131,072. That is 0.78%. The LoRA paper reports up to 10,000 times fewer trainable parameters on GPT-3 175B, and about a third of the GPU memory [S1].

### Training that you can repeat

The training loop is plain gradient descent with the Adam optimiser. Three habits make it production grade:

- **Fixed seeds.** The same seed gives the same adapter, byte for byte. A test trains twice and compares the manifest hashes.
- **Early stopping.** After each epoch (one pass over the training data), we compute the loss on the validation split. When it has not improved for 25 epochs, we stop and keep the best checkpoint. In Lab 3 the best epoch is 79 and training stops at 104. Training loss keeps falling after 79; validation loss does not. That gap is **overfitting**: the model learns the training rows by heart.
- **An experiment log.** One JSON file per run, with the settings, data sizes, losses every 25 epochs, the best epoch and the adapter's hash. With a real tool you would use MLflow or the cloud's experiment tracking. A JSON file in the repo is enough to start, and it never goes down.

::: mistake
"The validation loss went up, so I will train longer." No. Rising validation loss with falling training loss means the model memorises. Stop, keep the best checkpoint, and get more varied data.
:::

### The real path on a laptop

Our numpy model shows the idea. To tune a real open model, two free tools are common. Both are optional for this track.

**Hugging Face PEFT** (parameter-efficient fine-tuning) wraps a Transformers model. You set the rank `r`, the scale `lora_alpha` and `target_modules`, the layers that get adapters [S2]. After training, `save_pretrained` writes only the adapter. `merge_and_unload()` folds it into the base, and you must use the model it returns, because the call is not in place [S2]. With LoRA, a small open model of 1 to 3 billion parameters often fits on one consumer GPU.

**MLX** runs on Apple silicon. Its LoRA tool takes a folder with `train.jsonl` and an optional `valid.jsonl` in the same chat format as ours [S3]:

```bash
pip install "mlx-lm[train]"
mlx_lm.lora --model <model-path> --train \
  --data handbook/labs/31c-finetune-and-serve/data --iters 600
mlx_lm.fuse --model <model-path>
```

`--mask-prompt` makes the loss count only the answer, not the question [S3]. That is what you want for a ticket model. Our split files are named `train.jsonl` and `val.jsonl`; copy `val.jsonl` to `valid.jsonl` for MLX.

Then run the same eval harness on the tuned model. The harness only needs `complete(messages) -> str`. That is the point of the shared interface.

### Managed tuning in the four clouds

When the customer will not run GPUs, each cloud tunes for you. The offers change often, so check the pages before you promise anything. This is what the official pages said when we read them:

| Cloud | Service | What the docs say |
|---|---|---|
| AWS | Amazon Bedrock custom models | Fine-tuning for Amazon Nova, Claude 3 Haiku and Llama 3.1, 3.2 and 3.3 models, each in a listed Region (us-east-1 or us-west-2) [S4]. Serve with Provisioned Throughput, or with an on-demand custom model deployment called by its ARN [S5] |
| Google Cloud | Vertex AI tuning (the docs now say Gemini Enterprise Agent Platform) | Supervised, preference and reinforcement fine-tuning for Gemini; supervised and distillation tuning for open models [S6] |
| Azure | Microsoft Foundry (formerly Azure AI Foundry) | SFT, DPO and RFT; Standard training keeps data in the region, Global and Developer do not guarantee residency; serve serverless or on managed compute with LoRA adapters (preview) [S7] |
| Oracle | OCI Generative AI | JSONL with at least 32 prompt and completion pairs, split 80/20 for you [S8]; LoRA on `meta.llama-3.3-70b-instruct` [S9]; one dedicated AI cluster to train and another to host [S8] |

We give no prices. They change, and tuning prices have several parts: training per token or per hour, storage, and hosting. Some hosting options reserve dedicated capacity, such as Provisioned Throughput on Bedrock [S5] or a hosting cluster on OCI [S8]. Ask how that capacity is billed when nobody calls it. Check each pricing page for the customer's region.

::: say
"For a narrow, stable task with a fixed output, I would test a small tuned model against a prompted large one. I would build the dataset and the eval gate first, because they work with any training option. After that, the choice of Bedrock, Vertex, Foundry, OCI or our own GPUs is about region, residency and the hosting bill. It is not about the training code."
:::

## Smaller weights, same answers

**Quantization** stores each weight with fewer bits. The "Quantization: run big models on small machines" chapter covers the methods. Here we do the simplest one by hand, to see the trade-off on our own model.

Our scheme is symmetric and per output column. For each column, the scale is the largest absolute weight divided by 127. Each weight becomes a whole number from -127 to 127 in one byte. To use it, multiply back by the scale.

```{.python include="labs/31c-finetune-and-serve/pipeline/quantize.py" region="int8"}
```

Why per column? Say one column has a weight of 11, and another only has weights near 0.1. One shared scale would round the small column to zeros. Each column gets its own scale, at a cost of 4 bytes per column.

In Lab 5, int8 gives the same answer as float32 on 100% of test rows at 26% of the size. Int4 keeps only 15 levels. It agrees on 94.3% of rows, at 13% of the size. Look at its scores: priority went *up* to 1.000, product went down to 0.914. Rounding noise flipped a few answers, and on 35 test rows one lucky flip looks like a gain. This is why you judge a compressed model by **agreement with the original**, not only by its score. A score can rise by chance. Agreement tells you how much changed.

## Serve it like a product

The served system has three parts. A registry knows the versions. A server loads them. Deploy files run the server safely.

### The registry

Our registry is one JSON file. Each version has a path, the hash of its manifest, its test metrics and a **stage**:

| Stage | Meaning |
|---|---|
| `staging` | Registered, may take canary traffic |
| `production` | Takes all traffic not in the canary; only one |
| `archived` | Was production; the rollback target |
| `rejected` | Failed the gate |
| `rolled_back` | Was production, was pulled; never reuse the name |

Promotion runs the gate against the current production version. Rollback puts back the version that production replaced. Neither needs a new build or a new training run. The registry remembers which version came before, so a rollback at night is one command.

```{.python include="labs/31c-finetune-and-serve/pipeline/registry.py" region="promote"}
```

### Canary routing

A **canary** sends a small share of traffic to the new version. The same customer must always land on the same version, or their tickets flip between two models. We hash the customer ID and send buckets below the canary percent to the new version:

```{.python include="labs/31c-finetune-and-serve/pipeline/registry.py" region="canary"}
```

In Lab 6, a 20% canary sends 43 of 200 customers to v2. Expect 40, give or take: hashes are fair but not exact.

### The server

The server speaks the OpenAI chat API shape. Any client library that can call `/v1/chat/completions` can call it. The model name `ticket-tagger` means "route by canary". The name `ticket-tagger@v2` pins one version, which you need for tests and for debugging one customer.

```{.python include="labs/31c-finetune-and-serve/pipeline/serve.py" region="chat"}
```

The production checklist, and where each item lives in the lab:

| Item | Where |
|---|---|
| Config from env, checked at start, all errors at once | `config.py` |
| API keys as SHA-256 hashes, compared in constant time | `serve.py`, `authorised` |
| Input limits: roles, length, number of messages | `ChatRequest`, `max_input_chars` |
| Same PII masking as training | `scrub_pii` in `chat` |
| Timeout around the model call (504) | `asyncio.wait_for` |
| `/healthz` (alive) and `/readyz` (models loaded) | two endpoints, two probes |
| Hash check of every model file before load | `ModelSet`, `train.verify` |
| JSON logs with no message text | `logs.py`, `finish` |
| Prometheus metrics by route and version | `metrics.py`, `/metrics` |
| Safe reload: a bad registry keeps the old models | `/admin/reload` returns 409 |
| Drift signal | `/admin/drift` |

**Liveness and readiness are not the same.** `/healthz` says "the process runs". `/readyz` says "I can answer". If the model fails to load, the pod stays alive but not ready. Kubernetes sends it no traffic and does not restart it in a loop. You can then read the log line that says why.

### Drift

**Drift** means the live traffic no longer looks like the training data. We compare the mix of predicted categories with the mix in training, using the **population stability index (PSI)**. Below 0.1 is stable, 0.1 to 0.25 is worth a look, above 0.25 needs action. In Lab 6, normal traffic gives 0.24. Then a "fraud wave" of 150 fraud messages pushes PSI to 0.82.

But note what PSI says and what it does not say. A fraud wave is a real change in the world. The model may handle it perfectly. PSI is a reason to *look*: label 100 recent messages and run the gate on them. Retrain only when that sample fails.

### From our server to vLLM

Our server is small, but the shape is the same as a real LLM server. The "Serving models with vLLM" chapter goes deeper. vLLM loads a base model with `--enable-lora` and adapters with `--lora-modules name=path` [S10]. Each adapter then appears in `/v1/models`, and a client picks it with the `model` field, as our `ticket-tagger@v2` does [S10]. Settings such as `max_loras` and `max_lora_rank` limit how many adapters run at once [S10].

| Our lab | vLLM with a real adapter |
|---|---|
| `models/v1/W.npy` (merged) | adapter folder from PEFT or MLX, base model shared |
| `ticket-tagger@v1` | `--lora-modules ticket-v1=/models/ticket-v1` |
| registry picks production and canary | your gateway or router picks the `model` name |
| `/admin/reload` | `/v1/load_lora_adapter`, behind `VLLM_ALLOW_RUNTIME_LORA_UPDATING` |

vLLM's docs warn that loading adapters at runtime is a security risk outside a fully trusted environment [S10]. So in production, prefer adapters fixed at start-up, like our image with its baked-in model files. One base model with many adapters is the big win: one GPU can serve a different adapter per customer.

### The handover

An FDE leaves. The system stays. Before you go, the customer's team must own four things, and each one is a file in the lab:

| They own | File | The question it answers |
|---|---|---|
| The data | `dataset_card.md`, `data.py` | Where did the examples come from, and how do we add more? |
| The bar | `DEFAULT_GATE` in `evaluate.py` | When is a new version good enough? |
| The switch | `registry.json` | What is live, and what was live before? |
| The night | `RUNBOOK.md` | What do we do when an alert fires? |

Walk through the runbook with the person who will be on call. Let them do one canary and one rollback themselves, on a test cluster, while you watch. A rollback that nobody has practised is a rollback that fails. Also agree who labels new examples each month. Without new labels, nobody can tell drift from a real drop in quality, and the gate stops meaning anything.

## Lab 1: Build the dataset

You build the JSONL files, check them against the shipped copies, and read the dataset card. Run every command from the repo root, `fde-pilot-kit/`.

1. Run the first lab. `--clean` deletes earlier output, so you start fresh.

```bash
python3 handbook/labs/31c-finetune-and-serve/demo.py --clean --lab 1
```

```text
== Lab 1: dataset ==
raw rows 252, duplicates removed 39, kept 213
pii masked: ACCOUNT=15, CARD=21, EMAIL=14, PHONE=15
sizes: {'train': 147, 'val': 31, 'test': 35} leaks: 0
test categories: {'access': 2, 'card_lost': 6, 'fee_dispute': 4, 'fraud': 7,
    'loan': 7, 'transfer': 9}
matches shipped data/: yes
before scrub: I forgot my password for the mobile app. This is urgent!
    Account number 123-456789-0.
after scrub:  I forgot my password for the mobile app. This is urgent!
    Account number [ACCOUNT].
wrote artifacts/data/dataset_card.md
```

"leaks: 0" means no normalised text is in two splits. "matches shipped data/: yes" means your generator made the same bytes as the files in `data/`. The test split has only 2 "access" rows. Remember that when you read its score later: one mistake is 50% of that category.

2. Look at one training line and the card.

```bash
head -c 400 handbook/labs/31c-finetune-and-serve/data/train.jsonl; echo
cat handbook/labs/31c-finetune-and-serve/artifacts/data/dataset_card.md
```

3. Run the data tests.

```bash
python3 -m pytest handbook/labs/31c-finetune-and-serve/tests/test_31c_data.py
```

```text
...........                                                         [100%]
11 passed in 0.05s
```

Your time will differ. The count must match.

**Your turn.** Open `handbook/labs/31c-finetune-and-serve/exercises/starter.py` and fill in `scrub_pii` and `split_of`. Then run:

```bash
python3 -m pytest handbook/labs/31c-finetune-and-serve/exercises \
  -k "scrub or split"
```

Before you start, both tests fail with `NotImplementedError` and a hint. When both pass, try a harder case. Add a pattern for Singapore NRIC numbers (a letter, seven digits, a letter) and a test for it.

## Lab 2: Baselines and the gate

1. Score the two baselines on the test split and run the gate.

```bash
python3 handbook/labs/31c-finetune-and-serve/demo.py --lab 2
```

```text
== Lab 2: baselines on the test split ==
model           json_valid category_ma priority_ex product_exa all_fields_
rules                1.000       0.804       0.514       1.000       0.457
prompt-only          0.943       0.800       0.400       0.943       0.343
gate rules: FAIL
    category_macro_f1 0.804 < 0.90
    priority_exact 0.514 < 0.85
gate prompt-only: FAIL
    json_valid 0.943 < 0.99
    category_macro_f1 0.800 < 0.90
    priority_exact 0.400 < 0.85
an invalid answer: "Sure! Here is the ticket:\n{\"category\": \"loan\",
    \"priority\": \"m
```

Columns are cut to fit: `category_ma` is `category_macro_f1`, and so on. Notice the prompt-only model's product score: 0.943, below the rules' 1.000. That is the format failures. A broken answer scores zero everywhere.

2. Run the eval tests. They check the parser on eight kinds of bad answer.

```bash
python3 -m pytest handbook/labs/31c-finetune-and-serve/tests/test_31c_eval.py
```

```text
................                                                    [100%]
16 passed in 0.12s
```

**Your turn.** Fill in `macro_f1` in the starter and run `python3 -m pytest handbook/labs/31c-finetune-and-serve/exercises -k macro`. Then answer on paper: if a model always says "fraud", what is its macro F1 on the test split? (Hint: fraud gets some F1, every other category gets 0.)

## Lab 3: Train the adapter

1. Train. The run takes well under a second.

```bash
python3 handbook/labs/31c-finetune-and-serve/demo.py --lab 3
```

```text
== Lab 3: train a LoRA-style adapter ==
vocab 164 words, rank 4, alpha 8.0
trainable params 736 of 2640 (27.9%)
  epoch   1  train 4.2966  val 4.1874
  epoch  25  train 0.4559  val 0.9119
  epoch  50  train 0.0876  val 0.5267
  epoch  75  train 0.0338  val 0.4208
  epoch 100  train 0.0219  val 0.4248
early stop at epoch 104, best epoch 79, val loss 0.4143
model           json_valid category_ma priority_ex product_exa all_fields_
tuned (val)          1.000       1.000       0.871       0.935       0.839
  checkpoint lora_A.npy    2752 bytes sha256 d476be9d9036
  checkpoint lora_B.npy     384 bytes sha256 f3431612f717
  checkpoint bias.npy       192 bytes sha256 4c886033a060
  checkpoint vocab.json    1477 bytes sha256 e43040ae98ec
experiment log: artifacts/experiments/lora-r4-s7.json
```

Read the loss lines. Between epoch 75 and 100, training loss falls from 0.0338 to 0.0219. Validation loss *rises* from 0.4208 to 0.4248. Early stopping saw this and kept epoch 79. We round the weights before we hash them, so the hashes should match on most machines. If yours differ, check your numpy version first.

2. Read the experiment log.

```bash
python3 -m json.tool \
  handbook/labs/31c-finetune-and-serve/artifacts/experiments/lora-r4-s7.json \
  | head -20
```

3. Run the training tests. One of them checks the gradients against finite differences. It nudges a weight a tiny bit and compares the change in loss with the computed gradient.

```bash
python3 -m pytest handbook/labs/31c-finetune-and-serve/tests/test_31c_train.py
```

```text
...........                                                         [100%]
11 passed in 0.15s
```

**Your turn.** Fill in `lora_forward` in the starter and run its test with `-k lora`. Then try `TrainConfig(rank=1)` and `TrainConfig(rank=16)` in a copy of `demo.py` or a Python shell. Write down the best epoch and the validation scores. Which rank would you ship, and why?

## Lab 4: Base against tuned

1. Compare the rules, the frozen base and the tuned model on the test split. This also writes the model card.

```bash
python3 handbook/labs/31c-finetune-and-serve/demo.py --lab 4
```

```text
== Lab 4: base vs tuned on the test split ==
model           json_valid category_ma priority_ex product_exa all_fields_
rules                1.000       0.804       0.514       1.000       0.457
base                 1.000       0.730       0.429       1.000       0.371
tuned-lora           1.000       0.974       0.971       0.943       0.886
deltas tuned - base: {'json_valid': 0.0, 'category_macro_f1': 0.2435,
    'category_exact': 0.1143, 'priority_exact': 0.5429, 'product_exact':
    -0.0571, 'all_fields_exact': 0.5143}
better rows 20, worse rows 2 ['m006', 'm024']
worse than rules: ['m006', 'm024']
  m006: My credit card was stolen in a taxi, can you freeze 
       gold vs tuned: {'category': ('card_lost', 'fraud')}
  m024: My atm card was stolen on the MRT, can you freeze it
       gold vs tuned: {'priority': ('high', 'medium')}
gate tuned: PASS
wrote artifacts/models/v1/MODEL_CARD.md
```

The tuned model passes, and all fields are right on 88.6% of rows, against 45.7% for the rules. But look at the **regression report**. Two rows got worse, and both are about a *stolen* card. Product also fell from 1.000 to 0.943. A gate that only looks at averages would miss this. Show the customer these two rows by name. A support lead will tell you at once whether "stolen card, medium priority" is acceptable. In a bank, it probably is not. The next step is more stolen-card examples, not a bigger model.

2. Read the model card.

```bash
cat handbook/labs/31c-finetune-and-serve/artifacts/models/v1/MODEL_CARD.md
```

**Your turn.** Add five new stolen-card messages to the templates in `pipeline/data.py`, rerun Labs 1 to 4, and see if m006 and m024 are fixed. Note: the test split changes when the data changes. Explain to yourself why that is acceptable here but would need a new dataset version in a real project.

## Lab 5: Quantize

1. Make int8 and int4 copies and compare.

```bash
python3 handbook/labs/31c-finetune-and-serve/demo.py --lab 5
```

```text
== Lab 5: quantize the tuned weights ==
model           json_valid category_ma priority_ex product_exa all_fields_
tuned-lora           1.000       0.974       0.971       0.943       0.886
int8                 1.000       0.974       0.971       0.943       0.886
int4                 1.000       0.974       1.000       0.914       0.886
int8: agrees with float32 on 100.0% of rows, max weight error 0.0918
int4: agrees with float32 on 94.3% of rows, max weight error 1.6697
  W as float32   10496 bytes (100% of float32)
  W as int8       2688 bytes (26% of float32)
  W as int4       1376 bytes (13% of float32)
saved int8 model artifacts/models/v2 W_q.npy sha256 6f4da3413962
```

Int4 has the same `all_fields_exact` as float32, yet it disagrees on 2 of 35 rows. One got better by luck, one got worse. On a larger test set, the luck averages out and the loss shows.

2. Run the quantization tests.

```bash
python3 -m pytest handbook/labs/31c-finetune-and-serve/tests/test_31c_quant.py
```

```text
.....                                                               [100%]
5 passed in 0.11s
```

**Your turn.** Fill in `quantize_int8` in the starter (`-k quantize`). Then change it to use one scale for the whole matrix instead of one per column, and measure the agreement. How much worse is it?

## Lab 6: Serve, canary and roll back

1. Run the serving lab. It registers three versions, tries to promote each, starts a 20% canary and sends traffic through the real FastAPI app, in process.

```bash
python3 handbook/labs/31c-finetune-and-serve/demo.py --lab 6
```

```text
== Lab 6: registry, canary and serving ==
promote v0: refused
    category_macro_f1 0.730 < 0.90
    priority_exact 0.429 < 0.85
promote v1: ok
canary_percent=20
v0   rejected     f1=0.730 prio=0.429  base, no adapter
v1   production   f1=0.974 prio=0.971  LoRA r4 float32
v2   staging      f1=0.974 prio=0.971  LoRA r4 int8
GET /healthz {'status': 'ok'}
GET /readyz {'status': 'ready', 'production': 'v1', 'staging': 'v2',
    'canary_percent': 20}
no key -> 401
chat -> 200 route production version v1
  content: {"category": "fraud", "priority": "high", "product":
    "credit_card", "summary": "Possible fraud on credit card"}
200 users -> {'canary': 43, 'production': 157}
cust-0007 three times -> ['production', 'production', 'production'] bucket
    20
too long -> 413
metrics:
   ticket_pii_masked_total{kind="PHONE"} 4
   ticket_requests_total{route="canary",status="200",version="v2"} 43
   ticket_requests_total{route="production",status="200",version="v1"} 161
drift after 204 requests: psi 0.2425 -> watch
drift after a fraud wave: psi 0.8214 -> act
after promote v2: v2
rollback -> v1 | reload: {'production': 'v1', 'canary_percent': 0}
canary_percent=0
v0   rejected     f1=0.730 prio=0.429  base, no adapter
v1   production   f1=0.974 prio=0.971  LoRA r4 float32
v2   rolled_back  f1=0.974 prio=0.971  LoRA r4 int8
```

Customer `cust-0007` has bucket 20. The canary takes buckets 0 to 19, so this customer stays on production every time. Bucket 19 would be in the canary every time. That stickiness is the point.

2. Start the real server in one terminal. The key is invented and only for this lab; the server gets its hash, never the key.

```bash
LABDIR=handbook/labs/31c-finetune-and-serve
export TICKET_REGISTRY=$LABDIR/artifacts/registry.json
export TICKET_API_KEY_SHA256=$(printf %s tk-demo-key-not-secret \
  | sha256sum | cut -d" " -f1)
uvicorn --app-dir handbook/labs/31c-finetune-and-serve \
  --factory pipeline.serve:create_app_from_env --port 8080
```

3. In a second terminal, send a message.

```bash
MSG="I sent SGD 380 to the wrong account from my savings account."
curl -s localhost:8080/v1/chat/completions \
  -H "Authorization: Bearer tk-demo-key-not-secret" \
  -H "Content-Type: application/json" \
  -d "{\"model\": \"ticket-tagger\", \"messages\":
       [{\"role\": \"user\", \"content\": \"$MSG\"}]}"
```

The answer has `"model":"ticket-tagger@v1"` and this content:

```text
{"category": "transfer", "priority": "high", "product": "savings",
 "summary": "Transfer problem on savings account"}
```

The first terminal prints one JSON log line with the request ID, route, version, status, latency and category. It has no message text.

4. Run all tests of the track, including the deploy checks. Docker and kubectl are not needed. The deploy tests read the Dockerfile and the YAML. They check the rules: non-root user, probes, limits, read-only file system, key from a Secret.

```bash
LAB=solution python3 -m pytest handbook/labs/31c-finetune-and-serve
```

```text
79 passed in 0.80s
```

5. Optional, with Docker and a cluster. Build from the track folder after the demo has made `artifacts/`, then apply the manifests. We could not run these here; check `kubectl rollout status` yourself.

```bash
cd handbook/labs/31c-finetune-and-serve
docker build -t ticket-tagger:1.0.0 .
kubectl create configmap ticket-registry \
  --from-file=registry.json=artifacts/registry.json
kubectl apply -f k8s/
```

The secret in `k8s/secret.example.yaml` is a placeholder. Create the real one with `kubectl create secret`, as its comment shows. Then read `RUNBOOK.md`: it has the alerts, the release steps, and the rollback in four lines.

**Your turn.** Fill in `canary_route` in the starter (`-k canary`). Then change the salt and show that a different set of customers lands in the canary. Why does every new experiment need a new salt?

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| Test score is near 100% on the first try | Duplicates sit in train and test | Dedupe on normalised text before the split; check "leaks: 0" |
| Scores change every time you rebuild the data | Random split, or no seed | Split by hash; fix every seed |
| Great offline, poor in the API | Server cleans input differently from training | Call the same function in both; test it |
| `json_valid` below 1.0 for a tuned LLM | Answer has extra words or a code fence | Train on answers that are only JSON; use the strict parser; use the server's JSON mode if it has one |
| Validation loss rises while training loss falls | Overfitting | Early stopping; more varied data; lower rank |
| `hash mismatch` when loading | A model file changed after registration | Never edit model files; rebuild and register a new version |
| `/readyz` returns 503 after a deploy | No production version, or a manifest changed | Read the `model load failed` log line; fix the registry |
| Int4 "improved" a score | Rounding noise on a small test set | Judge by agreement with float32, on more rows |
| Canary customers flip between versions | Routing by request ID, not customer ID | Send `user`, hash a stable key |
| `ModuleNotFoundError: pipeline` | uvicorn started from the wrong folder | Use `--app-dir handbook/labs/31c-finetune-and-serve` |

## In the interview

::: say
"I build the eval and the gate before I train anything, and I agree the gate with the customer. Then 'is the tuned model better?' has an answer that does not depend on my opinion."
:::

::: say
"I never report only the average. I show the rows that got worse. In the ticket lab, all-fields accuracy rose by 51 points, and still two stolen-card tickets got worse. A support lead cares more about those two rows than about the average."
:::

::: say
"A rollback must not need a build or a training run. The registry keeps the previous production version, and the server reloads it. If the reload fails, the old model keeps serving."
:::

::: {.practice title="The tuned model is better on the test set, but agents complain"}
A customer tuned a model for ticket routing. The test score went from 82% to 94%. Two weeks after launch, agents say it is worse than before. What do you check, in order?
:::

::: answer
First, train-serve skew: does the server clean and format input exactly like the training data? Compare ten raw production requests with training rows. Second, leakage: were duplicates or near-duplicates in train and test? Rebuild the split by hash and by customer and rescore. Third, drift: compare the live category mix with training (PSI), and label 100 recent messages to score on fresh data. Fourth, the regression rows: which kinds of ticket got worse? Agents remember the bad cases, not the average. Only then consider more data or a bigger model.
:::

::: {.practice title="Design the release of version 2"}
You have v1 in production. v2 is an int8 copy, half the cost to host. How do you release it safely?
:::

::: answer
Run the eval gate on v2 against v1: floors and no drop over 0.02, and check agreement with v1 on the test set. Register it in staging. Start a canary at 5%, sticky by customer ID, and watch errors, latency and the category mix by version on the metrics. Raise to 20% and then promote. Keep v1 archived as the rollback target, and write the rollback steps in the runbook before the canary starts.
:::

## Check yourself

1. Why do we split by a hash of the text and not at random?

::: answer
The same text always lands in the same split, even after you add rows. So a test row can never move into training later, and old scores stay comparable.
:::

2. Why does LoRA start with B equal to zero?

::: answer
Then A · B is zero, and the tuned model starts exactly as the base model. Training only adds what the task needs.
:::

3. The int4 model scores higher than float32 on one field. Do you ship it?

::: answer
Not because of that. On 35 rows, one lucky flip looks like a gain. Look at agreement with float32 (94.3%) on a larger test set, and decide on size against the changed answers.
:::

4. What is the difference between `/healthz` and `/readyz`?

::: answer
`/healthz` says the process is alive. `/readyz` says it can answer, here: a production model is loaded. A pod that fails to load stays alive but gets no traffic.
:::

5. PSI says "act" during a fraud wave. Do you retrain?

::: answer
Not yet. PSI says the mix changed, not that the model is wrong. Label a recent sample and run the gate on it. Retrain only if it fails.
:::

6. Name the two parts of a promotion gate.

::: answer
Floors (absolute minimums, such as macro F1 at least 0.90) and no regression against the current production version (no metric down more than 0.02).
:::

## Sources

S1. LoRA: Low-Rank Adaptation of Large Language Models, Hu and others, 2021. https://arxiv.org/abs/2106.09685 (read 24 Dec 2026, stored copy from 28 Nov 2026)
S2. LoRA developer guide, Hugging Face PEFT docs. https://huggingface.co/docs/peft/main/en/developer_guides/lora (read 24 Dec 2026, stored copy from 3 Dec 2026)
S3. Fine-tuning with LoRA or QLoRA (LORA.md), mlx-lm, Apple ML Explore. https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md (read 24 Dec 2026, stored copy from 2 Dec 2026)
S4. Supported models and Regions for fine-tuning and continued pre-training, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/custom-model-supported.html (read 24 Dec 2026, stored copy from 21 Dec 2026)
S5. Set up inference for a custom model, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-use.html (read 24 Dec 2026, stored copy from 8 Dec 2026)
S6. Introduction to tuning, Google Cloud documentation (Gemini Enterprise Agent Platform). https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/tune-models (read 24 Dec 2026, stored copy from 23 Dec 2026)
S7. Training in Microsoft Foundry, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/fine-tuning/overview (read 24 Dec 2026, stored copy from 12 Dec 2026)
S8. Fine-Tuning the Base Models in Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/fine-tune-models.htm (read 24 Dec 2026, stored copy from 6 Nov 2026)
S9. Fine-Tuning Method in Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/choose-method.htm (read 24 Dec 2026, stored copy from 4 Dec 2026)
S10. LoRA Adapters, vLLM docs. https://docs.vllm.ai/en/latest/features/lora.html (read 24 Dec 2026)
