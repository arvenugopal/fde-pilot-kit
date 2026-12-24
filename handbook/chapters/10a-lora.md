# Fine-tuning with LoRA

After this chapter you can decide when a customer needs fine-tuning and when a prompt or RAG is enough. You can explain LoRA and QLoRA with real numbers and size the memory for 7B and 8B models. You can also prepare clean training data and name the managed fine-tuning services of AWS, Google Cloud, Azure and Oracle. In the lab you build LoRA from zero in numpy and watch it learn.

::: {.added title="Start here"}
**In plain words:** Fine-tuning teaches an existing model new habits with your own examples. LoRA does this cheaply: it freezes the big model and trains two small matrices next to it.

**Time:** about 45 minutes reading, 30 minutes lab.

**You need:** Python 3.10+ and numpy (from `handbook/requirements.txt`). No GPU.

**Lab:** `handbook/labs/10a-lora/`
:::

## The idea

Sooner or later a customer asks if they can train the model on their data. They often mean "Can it know our documents?" That is usually a retrieval job, not a training job. Sometimes they mean something else. They want the model to answer in their format, use their labels, or work like a much bigger model at a lower price. That is where fine-tuning helps.

**Fine-tuning** means you continue training a model that already exists. You show it examples of the input and the output you want. It changes its weights a little, so it gives outputs like your examples. **Weights** are the numbers inside the model that it learned in training. A model with 8 billion parameters has 8 billion such numbers.

The cost problem is simple. Full fine-tuning changes all 8 billion weights. You need a lot of GPU memory to hold them, their gradients and the optimizer state. **LoRA** (low-rank adaptation) freezes all of them. It trains a small extra part instead, often well under one percent of the size. The LoRA paper reports 10,000 times fewer trainable parameters and 3 times less GPU memory than full fine-tuning of GPT-3 175B [S1].

For an FDE this matters in two ways. First, you must stop the customer from fine-tuning when it will not help. Second, when it will help, you must size it, price it and run it safely. A wrong choice costs weeks.

::: say
"Before we train anything, I want to see where the current system fails. If it lacks facts, we fix retrieval. If it knows the facts but answers in the wrong shape, fine-tuning can help."
:::

## Prompt, RAG or fine-tune?

Start with the cheapest tool that could work. Move to the next one only when you can show that the cheaper one failed on your evaluation set. The table gives a first answer for common needs. All cases are invented examples.

| What the customer needs | Try first | Why |
|---|---|---|
| Answers from policies that change every month | RAG | New facts arrive by updating the index. Each answer can show its source |
| Answers in a fixed JSON format | Prompt with schema and examples | Structured output often solves it without training |
| Sort tickets into 40 internal labels | Prompt, then fine-tune a small model | A small tuned model can beat a long prompt on cost and speed |
| The same quality as a big model at a tenth of the price | Fine-tune a small model on the big model's good answers | This is called distillation |
| A bank's tone and wording in every reply | Prompt with examples, then fine-tune if it drifts | Tone is a habit, and habits are what fine-tuning teaches |
| Knowledge of new products from last week | RAG | Fine-tuning learns facts slowly and they go stale |
| Rules that must never break, like "never give a PIN" | Code checks and guardrails | No training makes a model 100% reliable |
| The model does not understand internal codes | Glossary in the prompt or in retrieval | Cheap, and you can update it daily |

The relation to the other chapters is simple. The Prompts, context and structured output chapter covers the first tool. The Retrieval (RAG) chapter covers the second. The Model choice, fine-tuning, cost and speed chapter compares the business side. This chapter shows how fine-tuning works inside.

::: key
Fine-tuning changes **how** a model answers. RAG changes **what it knows** at the moment of the answer. Most enterprise projects need RAG first.
:::

## What fine-tuning changes, and what it does not

Fine-tuning moves the model towards your examples. Good examples teach it a format, a style, a label set or a narrow skill. It learns these well, because the same pattern appears in every example.

It is weak at four things:

- **Fresh facts.** A fact that appears once or twice in training may not stick. When the fact changes, you must train again.
- **Sources.** A tuned model cannot point to the page where it learned a fact. Regulated customers often need that.
- **Access rights.** Everything in the training data can come out for every user. Never train on data that some users may not see.
- **Old skills.** Training hard on one task can make the model worse at others. This is called **forgetting**. You catch it with a second evaluation set of general tasks.

There is also an operations cost. A tuned model is a new artefact. Someone must store it, version it, test it, and train it again when the base model gets an update. Ask the customer who will own this after you leave.

::: mistake
Do not train a model on customer support chats to "teach it our products". The model learns the tone of the chats, including the wrong answers in them. Clean the data first, or use RAG for the product facts.
:::

## Full fine-tuning, LoRA and QLoRA

There are three common ways to fine-tune an open model.

| Method | What trains | What stays frozen | Typical use |
|---|---|---|---|
| Full fine-tuning | All weights | Nothing | Large budgets, big changes, a team that trains models |
| LoRA | Two small matrices per chosen layer | All original weights | The default for most projects |
| QLoRA | Two small matrices per chosen layer | All original weights, stored in 4 bits | LoRA on a small GPU or a laptop |

### The LoRA idea

A model is mostly big matrices. Take one layer with a weight matrix **W**. It has `d_out` rows and `d_in` columns. Full fine-tuning learns a change ΔW of the same size, so the new matrix is `W + ΔW`.

The LoRA paper assumes that the useful change has a low **rank** [S1]. Rank is how many independent directions a matrix has. A low-rank matrix can be written as a product of two thin matrices. So LoRA writes the change as `B · A`:

```text
W' = W + (alpha / r) · B · A

W : d_out x d_in   frozen
B : d_out x r      trained, starts at zero
A : r x d_in       trained, starts small and random
```

`r` is the rank, a small number like 8 or 16. `alpha` is a scaling number. The change is multiplied by `alpha / r`, which is the default in the PEFT library [S4]. **PEFT** (parameter-efficient fine-tuning) is the Hugging Face library that implements LoRA. PEFT also offers rank-stabilised LoRA, which scales by `alpha / sqrt(r)` instead [S4].

B starts at zero. So at the first step `B · A` is zero, and the model behaves exactly like the base model. PEFT does the same by default: the adapter is a "no-op" before training [S4]. Training then moves B and A away from zero.

### Count the parameters

One square layer of 4096 × 4096 has 16,777,216 weights. LoRA adds `r × (4096 + 4096)` weights:

| Rank r | LoRA weights | Share of the layer |
|---|---|---|
| Full | 16,777,216 | 100% |
| 8 | 8 × 8,192 = 65,536 | 0.39% |
| 16 | 16 × 8,192 = 131,072 | 0.78% |

Now a whole model. Llama 3.1 8B has 32 layers, a hidden size of 4096, an MLP size of 14336 and 8 key-value heads [S6]. Its key and value matrices are 4096 × 1024, because 8 of the 32 heads of 128 numbers give 1024. Put LoRA with r = 16 on all seven linear layers of each block. The lab computes it:

| Matrix per block | Shape | LoRA weights at r = 16 |
|---|---|---|
| q and o | 4096 × 4096 | 131,072 each |
| k and v | 4096 × 1024 | 81,920 each |
| gate, up, down | 4096 × 14336 | 294,912 each |
| One block | | 1,310,720 |
| 32 blocks | | 41,943,040 |

So about 42 million trained weights next to 8 billion frozen ones. That is about 0.5%.

The code for the counts is short:

```{.python include="labs/10a-lora/solution.py" region="counts"}
```

### Memory: the arithmetic

Training memory has four parts: the weights, the gradients, the optimizer state and the activations. **Gradients** say which way each weight should move. The **optimizer state** is extra memory that the optimizer keeps per weight. **Activations** are the numbers that a forward pass stores for the backward pass.

The Hugging Face memory guide gives rules of thumb for mixed-precision training with the Adam optimizer [S3]. **Mixed precision** keeps a 16-bit copy for speed and a 32-bit copy for exact updates:

| Part | Bytes per trained parameter |
|---|---|
| Weights: 16-bit copy + 32-bit copy | 2 + 4 = 6 |
| Adam state: momentum + variance, both 32-bit | 4 + 4 = 8 |
| Gradients, 32-bit | 4 |
| Total, before activations | 18 |

A frozen weight needs only its own storage: 2 bytes in BF16, or 0.5 bytes in 4 bits. **BF16** is a 16-bit number format that many GPUs use for AI. Now the sums. We use 1 GB = 1,000,000,000 bytes, and about 42 million adapter weights for both models:

| Model | Full fine-tuning | LoRA (base in BF16) | QLoRA (base in 4 bits) |
|---|---|---|---|
| 7B | 7e9 × 18 = 126 GB | 7e9 × 2 + 42e6 × 18 = 14.0 + 0.76 ≈ 14.8 GB | 7e9 × 0.5 + 0.76 = 3.5 + 0.76 ≈ 4.3 GB |
| 8B | 8e9 × 18 = 144 GB | 16.0 + 0.76 ≈ 16.8 GB | 4.0 + 0.76 ≈ 4.8 GB |

Activations come on top. They grow with batch size and sequence length. So treat these numbers as the floor, not the total.

The 4-bit format also stores scales for each block of weights. QLoRA's double quantization shrinks those scales. bitsandbytes says it saves about 0.4 bits per parameter more [S7]. On 8 billion weights that is 0.4 GB.

What does this mean in practice? Full fine-tuning of an 8B model needs several large data-centre GPUs. By the same sums, LoRA of that model should fit on one GPU with 24 GB or more, with small batches. QLoRA fits on a much smaller GPU or a laptop with enough unified memory. The QLoRA paper fine-tuned a 65B model on one 48 GB GPU [S2].

### QLoRA in one paragraph

**QLoRA** stores the frozen base model in 4 bits and trains LoRA adapters on top [S2]. It uses a 4-bit data type called **NF4** (4-bit NormalFloat). NF4 is designed for weights that follow a normal distribution, which model weights roughly do [S2]. During the forward pass, each block is turned back into 16 bits for the maths. Gradients flow through the frozen 4-bit weights into the adapters. The quantization chapter explains how 4-bit storage works.

::: say
"LoRA trains about half a percent of an 8B model. The frozen base needs 16 GB in BF16, or about 4 GB in 4 bits with QLoRA. Full fine-tuning would need about 144 GB before activations, at 18 bytes per parameter."
:::

### Serving the result

You can serve a LoRA result in two ways. **Merge** the adapter into the base: compute `W + (alpha/r) · B · A` once and save one normal model. Or keep the **adapter separate** and load it next to the base model at run time. PEFT's `merge_and_unload()` does the first, and it removes the extra latency of the adapter path [S4].

Separate adapters are useful when you serve many customers or tasks from one base model. Each adapter is small. The 42 million weights of the 8B example above are about 84 MB in BF16. Microsoft Foundry, for example, can run a base model with one or more compatible LoRA adapters on dedicated GPUs, as a preview feature [S18]. An adapter only works with the exact base model that it was trained on [S18].

## Data: format, size, splits and leakage

The data decides the result. A small set of clean examples beats a big set of messy ones. Google's tuning guide says the same: quality matters far more than quantity [S16].

### Format

Most tools take **JSONL**: one JSON object per line. For chat models, each line is one conversation in the chat message format. The lab's data looks like this (shortened):

```text
{"messages": [
  {"role": "system", "content": "You are the help desk of Merlion Bank..."},
  {"role": "user", "content": "How do I reset my app PIN?"},
  {"role": "assistant", "content": "Open the app, tap Profile, then ..."}
]}
```

The bank is invented. Each cloud uses its own variant, so convert the data at the end, not at the start:

| Service | Format it expects |
|---|---|
| Microsoft Foundry | `training.jsonl` and `validation.jsonl`, one conversation per line in the chat format with system, user and assistant roles [S19] |
| Amazon Bedrock | Prompt and completion pairs, or a conversation format with `schemaVersion` "bedrock-conversation-2024", depending on the model [S13] |
| Google (Gemini tuning) | JSONL with `contents`, each with a `role` and `parts`, plus an optional `systemInstruction` [S16] |
| OCI Generative AI | JSONL with `prompt` and `completion` on each line, at least 32 pairs [S21] |
| MLX on a Mac | `train.jsonl`, and optional `valid.jsonl` and `test.jsonl`, in the chat format [S8] |

### How many examples?

There is no magic number. Google recommends starting with 100 examples and scaling to thousands if needed [S16]. OCI requires at least 32 [S21]. A useful plan for a pilot:

1. Write 50 to 100 excellent examples with the customer's experts.
2. Train, then test on held-out questions.
3. Look at the failures and add examples that cover them.
4. Stop when the curve flattens on your evaluation set.

### Splits

Split the data into three sets:

| Split | Used for | Rule |
|---|---|---|
| Train | The model learns from it | The biggest set |
| Validation | Watch the loss during training, choose when to stop | Never trained on |
| Test | The final score that you report | Opened once, at the end |

Some services split for you. OCI takes one dataset and splits it into 80% training and 20% validation [S21]. Microsoft asks you to keep validation and test examples out of the training set [S19].

### Leakage

**Leakage** means test questions, or near copies of them, are also in the training data. Then the test score looks great, and real users see much worse results. Leakage is common in FAQ data, because the same question appears in many forms.

Check at least for exact copies after you normalise case and punctuation. The lab's `find_leaks` does this. For real projects also check near copies, for example with embeddings and a similarity threshold. Split by **time** or by **customer** when you can. A test set from last month is closer to real use than a random sample.

### Evaluate before and after

Always score the **base model** on the same test set before you train. Without this number, you cannot prove that training helped. Use the same prompt, the same settings and the same scoring. Also run a small **general** test set, so you notice forgetting. The Evaluation chapter shows how to build both sets.

| Run | Task score | General score | Cost per 1,000 answers |
|---|---|---|---|
| Base model, short prompt | measure | measure | measure |
| Base model, long prompt with examples | measure | measure | measure |
| Tuned model | measure | measure | measure |

The tuned model must beat the long prompt, not only the short one. Otherwise the prompt was enough.

## Where you can run it

### On your own machine

Two good options cost nothing but your own hardware.

- **MLX on a Mac with Apple silicon.** The `mlx-lm` package fine-tunes with LoRA in one command [S9]. If the model you point it at is already quantized, it trains with QLoRA [S8]. It can also fuse the adapter into the model [S8].
- **Hugging Face PEFT on an NVIDIA GPU.** PEFT is tested on Python 3.9 and newer [S10]. It works with the `transformers` library. For QLoRA it uses bitsandbytes for the 4-bit base [S7].

The section "On your own machine" after the lab shows exact commands. They are optional and not part of the tests.

### Managed services on the four clouds

Each cloud can fine-tune for you, so you do not manage GPUs. They differ in methods, models, regions and how you serve the result. Check prices on each pricing page. We give no prices here.

| Cloud | Service | What it offers | Notes for an FDE |
|---|---|---|---|
| AWS | Amazon Bedrock custom models | Supervised fine-tuning, reinforcement fine-tuning and distillation [S12] | You pay for training by tokens and for model storage per month [S12]. On-demand serving of custom models was listed for some Nova models and Llama 3.3 70B, in US East (N. Virginia) and US West (Oregon) only [S14] |
| Google Cloud | Tuning in Vertex AI, now delivered through Gemini Enterprise Agent Platform [S17] | Supervised fine-tuning, preference tuning and reinforcement learning fine-tuning for Gemini; supervised and distillation tuning for open models; a guide on LoRA and QLoRA [S15] | Google calls Agent Platform the evolution of Vertex AI [S17]. Older docs and code still say Vertex AI |
| Azure | Fine-tuning in Microsoft Foundry (before: Azure AI Foundry) | SFT, DPO and RFT, depending on the model; GPT, Llama, Qwen, gpt-oss and Mistral families [S18] | Standard training keeps data in the resource's region. Global training copies data and weights to another region. Developer training uses spare capacity with no SLA [S18] |
| Oracle | OCI Generative AI | Custom models with LoRA, for example from `meta.llama-3.3-70b-instruct` [S20] | You create a dedicated AI cluster for fine-tuning and another one for hosting, then an endpoint [S21] |

**SFT** is supervised fine-tuning with input and output pairs. **DPO** (direct preference optimization) trains on a preferred and a rejected answer to the same input. **RFT** (reinforcement fine-tuning) trains with a grader that scores the model's answers [S18]. **SLA** means service level agreement, a promise about uptime.

::: warn
Watch where the data goes. A Singapore bank may require that training data stays in Singapore. On the day we checked, Bedrock's on-demand serving of custom models was only in two US regions [S14]. Foundry's Global and Developer training may move data to other regions [S18]. Confirm the region rules with the customer's risk team before you upload one example.
:::

## Lab: LoRA from zero in numpy

You will build LoRA on one layer, train it with plain gradient descent, and prove that merging gives the same output. Everything runs on a laptop CPU in under a second.

The task is synthetic. We make a frozen matrix W of 32 × 32. The "right" answer is W plus a hidden change of rank 2. LoRA must find that change from 256 examples. **Gradient descent** means: compute the error, find which way each trained number should move to reduce it, and move it a small step. The step size is the **learning rate**.

1. Run the worked answer and read the output:

```bash
python3 handbook/labs/10a-lora/solution.py
```

```text
Data: train 16, valid 4, test 4; bad rows 0; leaks train/test 0
Trainable weights for one 4096 x 4096 layer
  full   :   16,777,216
  r=8    :       65,536  (0.39%)
  r=16   :      131,072  (0.78%)
LoRA r=16 on all linear layers of an 8B model: 41,943,040
Memory for weights + optimizer (GB, before activations)
  8B full  :  144.0
  8B lora  :   16.8
  8B qlora :    4.8
Training: loss 0.2860 -> 0.000546 (99.8% lower)
Merged weights give the same output: True
Rank sweep (alpha = 2r, 300 steps): loss lower by
  r=1:  52.1%
  r=2:  91.9%
  r=4:  99.8%
  r=8:  99.9%
```

The first line checks the chat data in `data/`. The middle lines are the numbers from this chapter. The last lines show training. Look at the rank sweep. With r = 1, LoRA cannot express a rank-2 change, so the loss only halves. From r = 2 it can. A higher rank adds capacity, but only up to what the task needs.

2. Run the tests on your starter file. Seven fail with hints:

```bash
python3 -m pytest handbook/labs/10a-lora
```

```text
E   NotImplementedError: TODO lora_forward: base output + scale * x A^T B^T
E   NotImplementedError: TODO lora_param_count: count the numbers in A and B
E   NotImplementedError: TODO train_lora: gradient descent on A and B only
...
7 failed, 4 passed in 0.07s
```

3. Open `handbook/labs/10a-lora/starter.py`. Write `lora_param_count` first. It is one line.

4. Write `lora_forward` and `merge`. A batch of inputs `x` has one row per example, so we multiply by the transposes. This is the worked answer:

```{.python include="labs/10a-lora/solution.py" region="lora"}
```

5. Write `train_lora`. The loss is the mean squared error. The gradients come from the chain rule. Notice two things. W never changes. And at the first step `grad_A` is zero, because B is zero. B moves first, then A starts to move:

```{.python include="labs/10a-lora/solution.py" region="train"}
```

6. Run the tests again until all pass. Then check the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/10a-lora
```

```text
........... [100%]
11 passed in 0.13s
```

The tests check four promises of LoRA. The counts are right. A fresh adapter does not change the output. Training cuts the loss by more than 90% while W stays frozen. And the merged matrix gives the same output as the adapter path.

7. Try it yourself. In `main`, change `lr=0.1` to `lr=1.0` in the line that calls `train_lora`, and run the solution again. The loss falls much faster on this easy task. Now try `lr=8.0`:

```text
RuntimeWarning: overflow encountered in matmul
Training: loss 0.2860 -> nan (nan% lower)
Merged weights give the same output: False
```

The steps are now so big that the numbers grow without limit. `nan` means "not a number". A real training run fails the same way. Change the value back to `0.1`.

## On your own machine (optional, not part of the tests)

These commands fine-tune a real small model. They download models and packages, so they are not part of the tests or CI. They were not run for this book.

### MLX on a Mac with Apple silicon

Install the package [S9], then train on the lab's data for 50 steps [S8]. `Qwen/Qwen2.5-0.5B-Instruct` is a model of about 0.5 billion parameters under the Apache 2.0 licence [S11]:

```bash
pip install mlx-lm
mlx_lm.lora --model Qwen/Qwen2.5-0.5B-Instruct --train \
  --data handbook/labs/10a-lora/data --iters 50
```

The adapter is saved in `adapters/`. Score it on `test.jsonl`, then fuse it into one model [S8]:

```bash
mlx_lm.lora --model Qwen/Qwen2.5-0.5B-Instruct \
  --adapter-path adapters --data handbook/labs/10a-lora/data --test
mlx_lm.fuse --model Qwen/Qwen2.5-0.5B-Instruct
```

`mlx_lm.fuse` writes the result to `fused_model/` by default [S8].

### PEFT on an NVIDIA GPU or a fast CPU

The file `handbook/labs/10a-lora/on_your_machine_peft.py` runs a tiny training loop with PEFT. Its core is these lines [S4] [S5]:

```{.python include="labs/10a-lora/on_your_machine_peft.py" region="peft"}
```

`target_modules="all-linear"` puts LoRA on every linear layer, as QLoRA does [S4]. `print_healthcheck()` prints the trainable and total weights [S5]. Without the packages, the script tells you what to install:

```bash
python3 handbook/labs/10a-lora/on_your_machine_peft.py
```

```text
Install first: pip install torch transformers peft
```

After `pip install torch transformers peft`, it trains for three passes over the 16 examples. It saves the adapter in `lora-adapter/` and a merged model in `merged-model/`. Sixteen examples only prove that the pipeline works. They do not make a useful model.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| Loss goes up or becomes `nan` | The learning rate is too high | Lower it by 10 times and run again |
| Loss does not move at all | A and B are both zero, or the learning rate is 0 | Start A small and random, and B at zero |
| Loss falls but stops at about half | The rank is too low for the change you need | Raise r, as the rank sweep shows |
| `ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0` | You multiplied by A instead of `A.T`, or mixed up B's shape | Write the shapes next to each line: x (n, d_in), A (r, d_in), B (d_out, r) |
| Merged output differs from the adapter output | You forgot `alpha / r` in `merge` or in `lora_forward` | Use the same scale in both places |
| Great test score, angry users | Test questions leaked into the training data | Run a leak check, and split by time or customer |
| The tuned model is worse at general questions | Forgetting from too many steps or a narrow dataset | Fewer steps, lower learning rate, mix in some general examples, and track a general test set |
| `CUDA out of memory` with PEFT | Batch or sequence too long for the GPU | Smaller batch, shorter sequences, or QLoRA |

## In the interview

::: say
"Fine-tuning teaches habits, not fresh facts. For a policy assistant I start with RAG. I fine-tune only when evaluation shows a format or style problem that prompts cannot fix."
:::

::: say
"LoRA freezes W and learns B times A with a small rank. B starts at zero, so the first step is exactly the base model. At serving time I can merge the adapter, or keep many adapters on one base model."
:::

::: say
"I always score the base model with a good prompt first. The tuned model has to beat that, on a test set that I check for leakage, and it must not lose general skills."
:::

::: {.practice title="Fine-tune for a Singapore insurer"}
An insurer (invented) wants a model that writes claim summaries in its house style. They have 20,000 old summaries written by staff. Data must stay in Singapore. They ask: "Should we fine-tune, and how?"
:::

::: answer
First I would test a prompt with five good examples on 100 held-out claims, scored by their claim experts. If the style is still wrong, fine-tuning fits, because style is a habit. I would not use all 20,000 summaries. I would sample 500 to 1,000 of the best and remove personal data that the summary does not need. Then I would split by date, so the test set is the newest month. I would train a LoRA adapter on a small open model, and score it against the base model and the prompt. For the residency rule, I would check each managed service's training and serving regions with their risk team. If no managed option keeps data in Singapore, we train on their own GPUs in a Singapore region, for example with PEFT. I would also plan who retrains it when the base model changes.
:::

::: {.practice title="The memory question"}
"How much GPU memory do I need to fine-tune a 7B model?" Answer with numbers.
:::

::: answer
It depends on the method. Full fine-tuning with mixed precision and Adam needs about 18 bytes per parameter, so 126 GB before activations. With LoRA the base is frozen in BF16 at 2 bytes, so 14 GB. The adapter and its optimizer state add well under 1 GB. With QLoRA the base is 4-bit, so about 3.5 GB plus the adapter and the block scales. Activations come on top and depend on batch size and sequence length. So LoRA fits on one 24 GB GPU with small batches, and QLoRA fits on much less.
:::

## Check yourself

1. A customer's product list changes every week. Should they fine-tune on it?

::: answer
No. Fine-tuning learns facts slowly and they go stale. Use RAG, so a change is only an index update.
:::

2. Why does B start at zero in LoRA?

::: answer
So that `B · A` is zero at the start. The model then behaves exactly like the base model, and training moves away from that safe point.
:::

3. How many LoRA weights does one 4096 × 4096 layer get at r = 16?

::: answer
16 × (4096 + 4096) = 131,072, which is 0.78% of the 16,777,216 weights of the layer.
:::

4. What is the difference between LoRA and QLoRA?

::: answer
Both train small adapters on a frozen base. QLoRA stores the frozen base in 4 bits (NF4), so it needs about a quarter of the memory for the base weights.
:::

5. Why must you evaluate the base model before you fine-tune?

::: answer
Without the base score you cannot prove that training helped. The tuned model must also beat a good prompt on the same test set.
:::

6. What is leakage, and how do you check for it?

::: answer
Leakage is when test questions, or near copies, are also in the training data. Check for exact copies after normalising text, check near copies with embeddings, and split by time or customer.
:::

## Sources

S1. LoRA: Low-Rank Adaptation of Large Language Models, Hu and others, 2021. https://arxiv.org/abs/2106.09685 (read 24 Dec 2026)
S2. QLoRA: Efficient Finetuning of Quantized LLMs, Dettmers and others, 2023. https://arxiv.org/abs/2305.14314 (read 24 Dec 2026)
S3. Model training anatomy, Hugging Face Transformers docs. https://huggingface.co/docs/transformers/main/en/model_memory_anatomy (read 24 Dec 2026)
S4. LoRA developer guide, Hugging Face PEFT docs. https://huggingface.co/docs/peft/main/en/developer_guides/lora (read 24 Dec 2026)
S5. Quicktour, Hugging Face PEFT docs. https://huggingface.co/docs/peft/main/en/quicktour (read 24 Dec 2026)
S6. config.json of Meta-Llama-3.1-8B, copy published by Unsloth on Hugging Face. https://huggingface.co/unsloth/Meta-Llama-3.1-8B/blob/main/config.json (read 24 Dec 2026)
S7. bitsandbytes, Hugging Face Transformers docs. https://huggingface.co/docs/transformers/main/en/quantization/bitsandbytes (read 24 Dec 2026)
S8. Fine-tuning with LoRA or QLoRA (LORA.md), mlx-lm, Apple ml-explore on GitHub. https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md (read 24 Dec 2026)
S9. mlx-lm README, Apple ml-explore on GitHub. https://github.com/ml-explore/mlx-lm (read 24 Dec 2026)
S10. Installation, Hugging Face PEFT docs. https://huggingface.co/docs/peft/install (read 24 Dec 2026)
S11. Qwen2.5-0.5B-Instruct model card, Qwen on Hugging Face. https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct (read 24 Dec 2026)
S12. Customize your model to improve its performance for your use case, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/custom-models.html (read 24 Dec 2026)
S13. Prepare your training datasets for fine-tuning and continued pre-training, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/model-customization-prepare.html (read 24 Dec 2026)
S14. Deploy a custom model for on-demand inference, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/deploy-custom-model-on-demand.html (read 24 Dec 2026)
S15. Tuning overview, Google Cloud documentation (Gemini platform). https://docs.cloud.google.com/gemini/platform/models/capabilities/tuning (read 24 Dec 2026)
S16. Prepare supervised fine-tuning data for Gemini models, Google Cloud documentation. https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini-supervised-tuning-prepare (read 24 Dec 2026)
S17. Introducing Gemini Enterprise Agent Platform, Google Cloud blog, 22 April 2026. https://cloud.google.com/blog/products/ai-machine-learning/introducing-gemini-enterprise-agent-platform (read 24 Dec 2026)
S18. Fine-tuning overview, Microsoft Foundry documentation, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/fine-tuning/overview (read 24 Dec 2026)
S19. Fine-tune a model with supervised fine-tuning, Microsoft Foundry documentation, Microsoft Learn. https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning (read 24 Dec 2026)
S20. Selecting a fine-tuning method in Generative AI, Oracle Cloud Infrastructure documentation. https://docs.oracle.com/en-us/iaas/Content/generative-ai/choose-method.htm (read 24 Dec 2026)
S21. Fine-tuning the base models in Generative AI, Oracle Cloud Infrastructure documentation. https://docs.oracle.com/iaas/Content/generative-ai/fine-tune-models.htm (read 24 Dec 2026)
