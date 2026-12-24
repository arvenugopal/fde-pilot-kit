# Quantization: run big models on small machines

After this chapter you can calculate how much memory a model needs at 16, 8 and 4 bits. You can explain absmax, zero-point and group-wise quantization with a worked example. You can say what GGUF, GPTQ, AWQ and bitsandbytes NF4 are. You can also check whether a quantized model is still good enough for a customer.

::: {.added title="Start here"}
**In plain words:** A model is billions of numbers. Quantization stores each number with fewer bits, so the model needs less memory and often runs faster. The price is a small error that you must measure.

**Time:** about 40 minutes reading, 30 minutes lab.

**You need:** Python 3.10+ and numpy (from `handbook/requirements.txt`). No GPU.

**Lab:** `handbook/labs/10b-quantization/`
:::

## The idea

The first limit you hit with open models is memory. An 8B model in 16 bits needs 16 GB just for its weights. A 70B model needs 140 GB. Many customer GPUs and most laptops have far less.

**Quantization** stores the weights with fewer bits. At 4 bits, the 8B model needs about 4 GB and the 70B model about 35 GB. Now the small model fits on a laptop, and the large one fits on one big GPU instead of two. Less memory to read per token often also means faster answers.

For an FDE this comes up in three kinds of projects:

- **On-premises.** A bank or a hospital wants to run the model on its own GPUs, inside its own network. The GPUs are fixed, so the model must fit.
- **Cost.** A smaller memory footprint means a cheaper GPU or more users per GPU.
- **Edge and laptops.** A field engineer needs a model that runs offline on a laptop.

Quantization is not free. Each weight is rounded, so each one carries a small error. Usually the model still works well. Sometimes it gets worse in ways a quick demo does not show. Your job is to pick the format and prove the quality with the customer's own tests.

::: say
"Quantization trades a little accuracy for a lot of memory. I decide the bits with numbers: memory sums first, then the customer's evaluation set on both versions."
:::

## Bits, bytes and number formats

A **bit** is a 0 or a 1. A **byte** is 8 bits. A number format says how many bits store one number, and what those bits mean.

| Format | Bits | Bytes | What it is |
|---|---|---|---|
| FP32 | 32 | 4 | Normal floating point. Training uses it for exact updates |
| FP16 | 16 | 2 | Half precision. Smaller range than FP32 |
| BF16 | 16 | 2 | "Brain float". The same range as FP32, but less precision. Common for LLM weights |
| INT8 | 8 | 1 | Whole numbers from -128 to 127, plus a scale |
| INT4 | 4 | 0.5 | Whole numbers from -8 to 7, plus a scale |

**Floating point** formats store a number like 0.000123 or 45,000 with an exponent, so they cover small and large values. **Integer** formats store only whole numbers. To store a weight like 0.0213 as an integer, we divide it by a **scale** first and round. To read it back, we multiply by the scale again.

Two words help here. **Range** is how far from zero a format can go. **Precision** is how fine the steps between values are. FP16 and BF16 both use 16 bits. BF16 spends more bits on range and fewer on precision. LLM weights and activations sometimes have very large values, so the larger range of BF16 avoids overflow.

::: key
Memory for the weights = parameters × bits ÷ 8 bytes. Learn this one line. Every sizing question starts with it.
:::

## Memory math for 8B and 70B models

Use 1 GB = 1,000,000,000 bytes. Then 1 billion parameters at 8 bits is exactly 1 GB.

| Model | FP32 | BF16 or FP16 | INT8 | INT4 |
|---|---|---|---|---|
| 8B | 8 × 4 = 32 GB | 8 × 2 = 16 GB | 8 GB | 4 GB |
| 70B | 70 × 4 = 280 GB | 140 GB | 70 GB | 35 GB |

The weights are not all. At run time you also need memory for the **KV cache**, which stores the attention keys and values of every token in the conversation. You also need memory for activations and for the runtime itself. The KV cache grows with the context length and the number of users at the same time.

For a first answer, many engineers add a fixed overhead. This book's lab uses 20%, an assumption for quick sums, not a rule:

| Model and bits | Weights | × 1.2 overhead |
|---|---|---|
| 8B at 16 bits | 16 GB | 19.2 GB |
| 8B at 4 bits | 4 GB | 4.8 GB |
| 70B at 16 bits | 140 GB | 168 GB |
| 70B at 4 bits | 35 GB | 42 GB |

So a 70B model at 4 bits fits on one GPU with 48 GB or more, for short contexts. At 16 bits it needs several GPUs. For long contexts or many users, calculate the KV cache properly. The LLMOps part shows how.

### A real check with Ollama

Ollama publishes the download size of each quantized version of a model. For `llama3.2` at 1B parameters, the tag list showed these sizes [S8]:

| Ollama tag | Format | Size |
|---|---|---|
| `1b-instruct-fp16` | 16-bit floats | 2.5 GB |
| `1b-instruct-q8_0` | 8-bit | 1.3 GB |
| `1b-instruct-q4_K_M` | 4-bit, K-quant, medium | 808 MB |
| `1b-instruct-q2_K` | 2-bit, K-quant | 581 MB |

The 8-bit file is about half of the 16-bit file, as the sums predict. The 4-bit file is about a third, not a quarter. There are two reasons. The scales take space, and some tensors may be kept at higher precision. The plain `llama3.2:1b` tag had the same size as the 8-bit version [S8].

## Absmax quantization

**Absmax** (absolute maximum) quantization is the simplest method. It is **symmetric**: zero stays exactly zero.

For `bits` bits, the largest integer we use is `qmax = 2^(bits-1) - 1`. That is 127 for 8 bits and 7 for 4 bits. Then:

```text
scale = max(|w|) / qmax
q     = round(w / scale)          stored as small integers
w'    = q × scale                 what the model uses
```

### A worked example

Take four weights, `[0.5, -1.0, 0.25, 0.0]`, and quantize them to 4 bits.

1. The largest absolute value is 1.0. With qmax = 7, the scale is 1.0 / 7 = 0.1429.
2. Divide by the scale: `[3.5, -7.0, 1.75, 0.0]`.
3. Round: `[4, -7, 2, 0]`. numpy rounds 3.5 to the nearest even number, 4.
4. Multiply back: `[0.571, -1.0, 0.286, 0.0]`.
5. The errors are `[0.071, 0.0, 0.036, 0.0]`.

The largest value and zero come back exactly. The others are off by up to half a step. One step is the scale, 0.1429. This is the core idea: **the error depends on the scale, and the scale depends on the largest value.**

The lab's code:

```{.python include="labs/10b-quantization/solution.py" region="absmax"}
```

We clip to `[-qmax, qmax]`, so we use -7 to 7 for 4 bits and never -8. This keeps the range symmetric. We store `q` as `int8` in numpy for simplicity. Real 4-bit formats pack two values into each byte.

## Zero-point quantization

Absmax wastes levels when the values are not centred on zero. Think of values between -0.1 and 0.9. Absmax uses a range from -0.9 to 0.9, so almost half of the levels cover values that never occur.

**Zero-point** quantization is **asymmetric**. It maps the real minimum to 0 and the real maximum to the top integer:

```text
scale = (max(w) - min(w)) / (2^bits - 1)
zero  = round(-min(w) / scale)
q     = round(w / scale) + zero        unsigned, 0 .. 255 at 8 bits
w'    = (q - zero) × scale
```

`zero` is the integer that stands for the real value 0. The lab tests both methods on 4,096 values between -0.1 and 0.9, at 8 bits:

```text
Skewed [-0.1, 0.9] 8-bit: absmax 0.001781, zero-point 0.000970 (zero=25)
```

Zero-point halves the error here, because it uses all 256 levels. Activations after some layers are often skewed like this. Weights are usually centred near zero, so symmetric methods work well for weights.

## Outliers and group-wise quantization

Real LLM weight matrices are not perfectly well behaved. A few values can be far larger than the rest. The LLM.int8() paper showed that large models develop such **outlier features**, and that they matter a lot for quality [S6]. Its fix keeps the outlier dimensions in 16 bits and the rest in 8 bits [S6].

Why are outliers a problem? Look again at the scale. One weight of 0.5 in a matrix of values around 0.02 makes the scale 25 times bigger. At 4 bits that leaves only a few levels for all normal weights. Most of them round to zero.

**Group-wise** quantization fixes this cheaply. It splits each row into groups of, say, 32 or 64 weights. Each group gets its own scale. An outlier then spoils only its own group.

The lab builds a 256 × 256 matrix of normal weights with a standard deviation of 0.02. Then it plants 8 outliers of size 0.5. It measures two errors. The **mean absolute error** is the average difference of the weights. The **output error** is how much the layer's output `y = x · Wᵀ` moves, as a share of its size. We test it on 64 random inputs.

```text
method                  mean abs error  output error
int8 per-tensor               0.000988         5.53%
int4 per-tensor               0.014762        85.90%
int4 groups of 64             0.001936        12.98%
int4 groups of 32             0.001690        10.84%
```

With one scale for the whole matrix, int4 destroys the layer: the output is 86% wrong. Groups of 64 cut that to 13%. With 8 bits, even one scale is acceptable. Smaller groups help more, but each group adds a scale to store.

What do the scales cost? One 16-bit scale per group of 64 weights adds 16 ÷ 64 = 0.25 bits per weight. Per group of 32 it adds 0.5 bits. This is why real "4-bit" formats use a little more than 4 bits. GGUF's Q4_K type, for example, is listed at 4.5 bits per weight [S3].

```{.python include="labs/10b-quantization/solution.py" region="group"}
```

::: mistake
Do not test a quantization method on random normal numbers only. Real weights have outliers. A method that looks fine on clean data can fail badly on a real layer. That is why the lab plants outliers.
:::

## The formats you will meet

Four names come up in almost every project. They solve different parts of the problem.

| Name | What it is | Calibration data? | Where you meet it |
|---|---|---|---|
| GGUF | A file format that holds the tensors and a standard set of metadata [S3] | Not for basic types | llama.cpp, Ollama, local and CPU inference |
| GPTQ | A one-shot weight quantization method that uses approximate second-order information [S4] | Yes, a small dataset [S1] | GPU inference with pre-quantized models |
| AWQ | Activation-aware weight quantization: protects the most important weights [S5] | Uses activation statistics [S5] | GPU inference with pre-quantized models |
| bitsandbytes NF4 | 4-bit NormalFloat, applied while the model loads [S2] | No | QLoRA training and quick experiments |

**Calibration data** is a small sample of real text that the method runs through the model. It uses the results to choose better scales or rounding.

### GGUF

**GGUF** is a binary file format from the author of llama.cpp. It is built for quick loading and saving and for inference [S3]. Unlike tensor-only formats, it stores the tensors and their metadata together [S3]. It has many quantization types. Q8_0 is a legacy 8-bit type with blocks of 32 weights and one scale each [S3]. The "K" types, like Q4_K at 4.5 bits per weight and Q6_K at 6.5625 bits per weight, use larger super-blocks [S3]. The Ollama tags above, like `q4_K_M`, name these types.

One trap: the Hugging Face Transformers library can load a GGUF file, but it dequantizes most models to full precision first. Memory use is then the same as an unquantized model [S1]. Use llama.cpp or Ollama to get the memory savings.

### GPTQ

**GPTQ** quantizes weights to 3 or 4 bits in one pass [S4]. It uses approximate second-order information, which estimates how much each rounding error hurts the output. Then it adjusts the remaining weights to make up for it. The paper reports quantizing a 175B model in about four GPU hours [S4]. Transformers calibrates GPTQ on a dataset while the model loads [S1].

### AWQ

**AWQ** starts from a simple finding. Protecting only about 1% of the most important weights greatly reduces the error [S5]. It finds those weights by looking at the activations, not at the weights themselves [S5]. Then it scales those weight channels up before quantization, which protects them [S5]. In Transformers, you load AWQ models that were quantized beforehand with their own library [S1].

### bitsandbytes and NF4

**bitsandbytes** quantizes while the model loads, so you need no prepared file [S1]. It offers two main modes [S2]:

- **LLM.int8()**, 8-bit quantization for inference, with little loss in quality.
- **4-bit NF4 or FP4**, the formats behind QLoRA.

**NF4** is a 4-bit type designed for weights that follow a normal distribution [S7]. Its 16 levels sit closer together near zero, where most weights are. bitsandbytes also offers **nested** or **double quantization**, which quantizes the scales again. It saves about 0.4 bits per parameter more [S2]. Check hardware support first: NF4 needs an NVIDIA Pascal GPU or newer, and there are also Intel and CPU backends [S2].

::: say
"For local or CPU serving I use GGUF with llama.cpp or Ollama. For GPU serving I use a pre-quantized GPTQ or AWQ model. For fine-tuning on a small GPU I load the base in NF4 with bitsandbytes and train LoRA on top."
:::

## Quality checks: is it still good enough?

Never accept a quantized model on a few chat messages. Measure it like any other model change. The Evaluation chapter has the method. Here is what to add for quantization.

### Perplexity

**Perplexity** is the exponent of the average negative log-likelihood of a text [S9]. In plain words, it measures how surprised the model is by real text. Lower is better. A quantized model with much higher perplexity on the same text has lost something.

It is a good quick check, but it has limits. It applies to causal language models, which predict the next token [S9]. And the tokenizer affects it, so do not compare perplexity across models with different tokenizers [S9]. Compare the 16-bit and 4-bit versions of the **same** model on the **same** text.

### Your own evaluation set

Perplexity does not tell you if the customer's task still works. Run the customer's evaluation set on both versions, with the same prompts and settings:

| Check | 16-bit | 4-bit | Accept if |
|---|---|---|---|
| Task score on the customer's 200 questions | measure | measure | 4-bit is within the agreed margin |
| Format errors, like broken JSON | measure | measure | No increase |
| "I don't know" on unanswerable questions | measure | measure | No drop |
| Time to first token, tokens per second | measure | measure | Meets the target |
| Peak memory | measure | measure | Fits the GPU with room for the KV cache |

The numbers in the table are for you to fill in. Agree the margin with the customer before you test, not after.

### When quantization hurts

Test these cases with special care. They are where problems tend to show first:

- **Very low bits.** 3-bit and 2-bit types lose much more than 4-bit types. The lab shows the same pattern from 8 to 4 bits.
- **Small models.** A 1B model has fewer weights to spread the error over. Measure it, do not assume.
- **Exact outputs.** Maths, code, IDs and JSON. A small shift can turn a right answer into a wrong one.
- **Rare languages and long contexts.** These are often missing from calibration data and quick tests.
- **Outlier-heavy layers.** Per-tensor schemes fail here, as the lab shows. Use group-wise or outlier-aware methods.

::: warn
Do not mix up model versions in a regulated project. A 4-bit model is a different artefact from its 16-bit parent. Give it its own version name, its own evaluation report and its own approval.
:::

## Lab: quantize a weight matrix

You will write absmax and group-wise quantization, size models, and measure the error on a matrix with outliers.

1. Run the worked answer:

```bash
python3 handbook/labs/10b-quantization/solution.py
```

```text
Weights: (256, 256), std 0.0207, max |w| 0.50
method                  mean abs error  output error
int8 per-tensor               0.000988         5.53%
int4 per-tensor               0.014762        85.90%
int4 groups of 64             0.001936        12.98%
int4 groups of 32             0.001690        10.84%
Same size, no outliers: int4 per-tensor output error 19.82%
Skewed [-0.1, 0.9] 8-bit: absmax 0.001781, zero-point 0.000970 (zero=25)
Memory for weights x 1.2 overhead (GB)
  8B: 16-bit 19.2, 8-bit 9.6, 4-bit 4.8
  70B: 16-bit 168.0, 8-bit 84.0, 4-bit 42.0
```

Read it from the top. The matrix has a standard deviation of 0.02 but a maximum of 0.50: those are the outliers. Per-tensor int4 fails, and groups fix most of it. Even without outliers, per-tensor int4 moves the output by about 20%. The last lines are the memory sums of this chapter.

2. Run the tests on your starter file. All eight fail with hints:

```bash
python3 -m pytest handbook/labs/10b-quantization
```

```text
E   NotImplementedError: TODO model_memory_gb: billions x bits / 8 x overhead
E   NotImplementedError: TODO quantize_absmax: return (q, scale)
E   NotImplementedError: TODO quantize_groupwise: one scale per group
...
8 failed in 0.07s
```

3. Open `handbook/labs/10b-quantization/starter.py`. Write `quantize_absmax` and `dequantize` first. Check yourself with the worked example: `[0.5, -1.0, 0.25, 0.0]` at 4 bits must give `[4, -7, 2, 0]`. One test checks exactly this.

4. Write `quantize_groupwise`. Reshape each row into groups, then take the maximum inside each group with `keepdims=True`. That keeps the scales in a shape that numpy can broadcast. **Broadcasting** means numpy repeats the smaller array to match the bigger one.

5. Write `model_memory_gb`. It is one line: billions × bits ÷ 8 × overhead.

6. Run the tests again until all pass. Then check the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/10b-quantization
```

```text
........ [100%]
8 passed in 0.08s
```

7. Try it without outliers. The `--outliers` flag sets how many large weights the lab plants:

```bash
python3 handbook/labs/10b-quantization/solution.py --outliers 0
```

```text
Weights: (256, 256), std 0.0200, max |w| 0.09
method                  mean abs error  output error
int8 per-tensor               0.000187         1.08%
int4 per-tensor               0.003381        19.82%
int4 groups of 64             0.001838        10.92%
int4 groups of 32             0.001639         9.87%
```

Compare with step 1. Without outliers, int8 error drops from 5.5% to 1.1%. Group-wise int4 is about 10 to 11% in both cases. So groups make int4 robust to outliers, which is the whole point.

## On your own machine (optional, not part of the tests)

If you installed Ollama in the lab setup chapter, compare two real versions of the same model. These commands download about 3.3 GB. They were not run for this book:

```bash
ollama pull llama3.2:1b-instruct-fp16
ollama pull llama3.2:1b-instruct-q4_K_M
ollama list
```

`ollama list` shows the size of each. Then ask both the same questions with the client from the lab setup chapter:

```bash
OLLAMA_MODEL=llama3.2:1b-instruct-fp16 \
  python3 handbook/labs/00b-lab-setup/solution.py
OLLAMA_MODEL=llama3.2:1b-instruct-q4_K_M \
  python3 handbook/labs/00b-lab-setup/solution.py
```

Three questions are not an evaluation. They only show you the workflow. For a real decision, run the customer's full evaluation set on both.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| All dequantized values are 0 | The scale is far too big, often because of one outlier | Use group-wise scales, or check for a broken weight |
| `RuntimeWarning: invalid value encountered in divide`, then `nan` | A tensor or a group is all zeros, so the scale is 0 | Use a scale of 1.0 when the maximum is 0, as the lab does |
| Values wrap around, like 130 becoming -126 | You cast to `int8` before clipping | Clip to `[-qmax, qmax]` first, then cast |
| `ValueError: 256 columns do not split into 48s` | The group size does not divide the row length | Use 32, 64 or 128, or pad the row |
| The GGUF model uses as much memory as the 16-bit one | Transformers dequantized it on load [S1] | Serve GGUF with llama.cpp or Ollama |
| A 70B model at 4 bits still runs out of memory | You forgot the KV cache and the runtime overhead | Shorten the context, serve fewer users at a time, or use a bigger GPU |
| The 4-bit model breaks JSON more often | Exact outputs are sensitive to rounding | Try 8 bits or a better method, and add a JSON check with retry |
| bitsandbytes fails to load on a Mac | The backend does not support that hardware [S2] | Use MLX or GGUF on a Mac |

## In the interview

::: say
"Weights take parameters times bits divided by eight bytes. An 8B model is 16 GB at 16 bits and 4 GB at 4 bits. Then I add the KV cache, which depends on context length and concurrent users."
:::

::: say
"The scale comes from the largest value, so one outlier can ruin a whole tensor at 4 bits. Group-wise scales limit the damage to one group, at a cost of a fraction of a bit per weight."
:::

::: say
"I accept a quantized model only after it passes the customer's evaluation set within an agreed margin. Perplexity is a quick check, but it does not prove the task still works."
:::

::: {.practice title="Fit a 70B model on the customer's GPU"}
A customer (invented) has one GPU with 80 GB. They want a 70B model for 50 staff, with conversations of up to 8,000 tokens. What do you propose?
:::

::: answer
At 16 bits the weights alone are 140 GB, so that does not fit. At 8 bits they are 70 GB, which leaves only 10 GB for the KV cache and the runtime. That is tight for 50 users with 8,000-token conversations. At 4 bits the weights are 35 GB, which leaves about 45 GB for the cache. So I would propose a 4-bit version, group-wise, from a method like AWQ or GPTQ, or a GGUF K-quant if they serve with llama.cpp. Then I would calculate the KV cache for their real concurrency, not for all 50 at once. Finally I would run their evaluation set on the 4-bit model and on a 16-bit reference in the cloud. We agree the acceptable gap before the test. If the gap is too large, I would compare a smaller model at 8 bits.
:::

## Check yourself

1. How much memory do the weights of an 8B model need at 4 bits?

::: answer
8 × 4 ÷ 8 = 4 GB, before scales, the KV cache and runtime overhead.
:::

2. Quantize `[0.5, -1.0, 0.25, 0.0]` to 4 bits with absmax. What are q and the scale?

::: answer
The scale is 1.0 / 7 ≈ 0.143, and q is `[4, -7, 2, 0]`.
:::

3. Why does one outlier hurt per-tensor quantization so much?

::: answer
The scale is set by the largest value. A big outlier makes the steps so wide that most normal weights round to zero or to one level.
:::

4. What does a group size of 64 cost in storage, with 16-bit scales?

::: answer
One 16-bit scale per 64 weights, so 16 ÷ 64 = 0.25 extra bits per weight.
:::

5. When should you use zero-point instead of absmax?

::: answer
When the values are not centred on zero, like many activations. Zero-point uses all levels for the real range from minimum to maximum.
:::

6. Why is perplexity not enough to accept a quantized model?

::: answer
It shows how well the model predicts general text, not whether the customer's task still works. You also need the customer's evaluation set, run on both versions with the same settings.
:::

## Sources

S1. Quantization overview, Hugging Face Transformers docs. https://huggingface.co/docs/transformers/main/en/quantization/overview (read 24 Dec 2026)
S2. bitsandbytes, Hugging Face Transformers docs. https://huggingface.co/docs/transformers/main/en/quantization/bitsandbytes (read 24 Dec 2026)
S3. GGUF, Hugging Face Hub docs. https://huggingface.co/docs/hub/gguf (read 24 Dec 2026)
S4. GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers, Frantar and others, 2022. https://arxiv.org/abs/2210.17323 (read 24 Dec 2026)
S5. AWQ: Activation-aware Weight Quantization for LLM Compression and Acceleration, Lin and others, 2023. https://arxiv.org/abs/2306.00978 (read 24 Dec 2026)
S6. LLM.int8(): 8-bit Matrix Multiplication for Transformers at Scale, Dettmers and others, 2022. https://arxiv.org/abs/2208.07339 (read 24 Dec 2026)
S7. QLoRA: Efficient Finetuning of Quantized LLMs, Dettmers and others, 2023. https://arxiv.org/abs/2305.14314 (read 24 Dec 2026)
S8. llama3.2 tags, Ollama library. https://ollama.com/library/llama3.2/tags (read 24 Dec 2026)
S9. Perplexity of fixed-length models, Hugging Face Transformers docs. https://huggingface.co/docs/transformers/perplexity (read 24 Dec 2026)
