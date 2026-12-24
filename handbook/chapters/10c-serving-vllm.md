# Serving models with vLLM

After this chapter you can explain what an inference server does, and why it is fast or slow. You can work out the KV cache memory for a model by hand. You can size a GPU for a number of users, and explain continuous batching in an interview. You also run a small server with the same API as vLLM, and call it like a real one.

::: {.added title="Start here"}
**In plain words:** A model on a GPU needs a program that takes requests, shares the GPU between users and sends answers back. vLLM is the best-known open program for this. This chapter shows the memory maths and the scheduling ideas behind it, with a fake server you can run on a laptop.

**Time:** about 35 minutes reading, 30 minutes lab.

**You need:** Python 3.10+, the packages in `handbook/requirements.txt` (pytest, fastapi, httpx, uvicorn). No GPU.

**Lab:** `handbook/labs/10c-serving-vllm/`
:::

## The idea

An **inference server** is the program that runs a model for many users at once. It loads the weights onto the GPU, accepts requests over HTTP, puts them in a queue, runs the model and streams the tokens back. Without it, you have a model file and nothing that users can call.

Why should a forward deployed engineer care? Many customers cannot send data to a hosted API. Banks, hospitals and government teams often want the model inside their own network. Then somebody must choose the server, size the GPUs and explain the bill. That somebody is often you.

The customer usually asks three questions. How many users can one GPU serve? How fast is one answer? What happens at 9 a.m. when everybody logs in? You can answer all three with a few formulas and one simulation. The model choice chapter showed when your own GPUs pay off. This chapter goes one level lower: what happens inside the server.

::: say
"Before I pick a GPU, I need three numbers. How many people use it at the same time? How long are their prompts, and how long are the answers? The KV cache, not the weights, usually decides how many users fit."
:::

## Prefill and decode

A model makes text in two phases. They behave very differently, so learn the names.

**Prefill** reads the whole prompt in one go. The GPU processes all prompt tokens in parallel. This phase is limited by compute, so a big GPU helps a lot. Prefill ends with the first output token.

**Decode** makes the answer, one token per step. Each step needs the previous token, so the steps cannot run in parallel for one user. In every step the GPU reads all the weights from its memory. So decode is limited by **memory bandwidth**: how many bytes per second the GPU can read.

Three numbers describe the speed:

| Name | Meaning | What changes it |
|---|---|---|
| **TTFT** (time to first token) | Wait until the first word appears | Prompt length, queue, prefill speed |
| **TPOT** (time per output token) | Time between two tokens after the first | Memory bandwidth, batch size |
| **Throughput** | Output tokens per second for all users together | Batch size, scheduling |

TPOT is also called **inter-token latency**. vLLM reports both TTFT and inter-token latency on its metrics page [S3].

The total time of one answer is easy to estimate:

```text
total = TTFT + TPOT x (output tokens - 1)
      = 0.3 s + 0.025 s x 399      (400 output tokens)
      = 10.3 s
```

So for long answers, TPOT matters far more than TTFT. A user sees the first word after 0.3 seconds, but waits 10 seconds for the end. Streaming hides part of this, because people read while the model writes.

### Why decode is slow for one user

Take a model with about 8 billion parameters in 16-bit numbers. Two bytes per parameter gives about 16 GB of weights. An H100 SXM card can read 3.35 TB per second from its memory [S9]. An L4 card has 24 GB and reads 300 GB per second [S10].

```text
H100:  16 GB / 3,350 GB/s = 4.8 ms per step  -> at most ~208 tokens/s
L4:    16 GB /   300 GB/s =  53 ms per step  -> at most  ~19 tokens/s
```

These are upper limits for **one** user. The real numbers are lower, because the GPU also reads the KV cache. Now the key insight: if 32 users run in the same step, the weights are read **once** for all of them. Each user still gets about the same TPOT, but the GPU makes 32 tokens per step instead of one. This is why servers batch requests. Batching is almost free speed, until the memory for the KV cache runs out.

## The KV cache

During decode, each new token must look back at all earlier tokens. The model stores two vectors for every earlier token, in every layer: a **key** and a **value**. This store is the **KV cache**. Without it, the model would compute the whole history again for every new token.

The size follows one formula:

```text
bytes = 2 x layers x kv_heads x head_dim x tokens x batch x bytes_per
```

- The **2** is one key plus one value.
- **layers** is the number of transformer layers.
- **kv_heads** is the number of key and value heads. Many new models share one KV head between several query heads. This trick is called **grouped-query attention** (GQA). It makes the cache smaller.
- **head_dim** is the size of one head: hidden size divided by attention heads.
- **bytes_per** is 2 for 16-bit numbers and 1 for 8-bit numbers.

### A worked example for an 8B model

The configuration file of Llama 3 8B Instruct lists 32 layers, a hidden size of 4,096, 32 attention heads and 8 key-value heads [S5]. So the head size is 4,096 / 32 = 128.

```text
per token = 2 x 32 x 8 x 128 x 2 bytes = 131,072 bytes (128 KiB)
8,192 tokens, one user  = 1.07 GB
8,192 tokens, 32 users  = 34.4 GB
```

Read the last line slowly. The weights are 16 GB. The cache for 32 long chats is more than twice that. This surprises most people in an interview.

What would happen without GQA? With 32 KV heads instead of 8, the cache is four times larger: 4.3 GB per long chat. So always read `num_key_value_heads` from the config, not `num_attention_heads`.

In the lab you write the formula yourself:

```{.python include="labs/10c-serving-vllm/solution.py" region="kv"}
```

`max_concurrent` answers the customer's first question. It takes the GPU memory, keeps a reserve, subtracts the weights and divides the rest by the cache of one full-length request.

```text
L4,   24 GB:  24 x 0.9 - 16.1 = 5.5 GB free  ->  5 users at 8,192 tokens
H100, 80 GB:  80 x 0.9 - 16.1 = 55.9 GB free -> 52 users at 8,192 tokens
```

The reserve of 10% is not random. vLLM has a setting `--gpu-memory-utilization`. It is the share of GPU memory that vLLM may use for weights, activations and KV cache. The default is 0.9 [S4]. The other 10% is left for the driver and other work.

### Four ways to fit more users

On the L4, five users with long chats is not much. You have four levers:

| Lever | Effect on the L4 example | Price |
|---|---|---|
| Shorter context: `--max-model-len 2048` | 20 users instead of 5 | Long documents no longer fit |
| 8-bit KV cache | About twice the users | Small quality risk. Measure it |
| 8-bit weights (about 8 GB) | 12 users at 8,192 tokens | Quality risk. Test on your evaluation set |
| A bigger GPU, or two | Many more users | Money |

`--max-model-len` limits the context length of the model in tokens [S4]. Many teams leave the model default, for example 128,000 tokens. Then the server reserves room for very long requests that almost nobody sends. Ask the customer how long their prompts really are, and set this number on purpose.

::: mistake
"Each user needs a full context in memory" is a worst case, not the normal case. Most chats are much shorter than the limit. vLLM gives memory to a request only when its tokens exist, as the next section explains. So the real number of users is often higher than `max_concurrent`. Use the formula for the worst case. Use a load test for the real case.
:::

## Batching and PagedAttention

### Static batching

The simple way is **static batching**. The server takes, say, four requests and runs them together. It waits until all four are finished. Only then does the next group start.

The problem: answers have different lengths. One user wants a 12-token reply, three want 3 tokens. The three short ones finish after 3 steps. Their slots then sit empty for 9 steps, while the long one finishes. The GPU does a quarter of the possible work during that time.

### Continuous batching

**Continuous batching** decides after **every** step. When a request finishes, a waiting request takes its slot in the next step. The lab simulates both ways with eight requests and four slots:

```{.python include="labs/10c-serving-vllm/solution.py" region="batching"}
```

Do the continuous case by hand once. The output lengths are 12, 3, 3, 3, 10, 2, 2 and 9 tokens.

| Steps | Running (tokens left) | What happens |
|---|---|---|
| 1 to 3 | 12, 3, 3, 3 | Three short ones finish |
| 4 to 5 | 9, 10, 2, 2 | Two more finish |
| 6 to 14 | 7, 8, 9 | All finish by step 14 |

Static batching needs 12 + 10 = 22 steps. Continuous batching needs 14. The useful work is the same: 44 tokens. So the GPU is busy 79% of the time instead of 50%. The lab prints exactly these numbers.

### PagedAttention

Continuous batching has one hard part: memory. Requests come and go, and each one grows token by token. Older servers reserved one large block of memory per request, for the maximum length. Most of that block stayed empty. The rest of memory broke into pieces that did not fit a new request. This is called **fragmentation**.

The vLLM paper solved this with **PagedAttention**. The idea comes from how an operating system manages memory with pages [S1]. The KV cache is cut into small blocks of a fixed number of tokens. A request gets a new block only when it needs one. A table maps each request to its blocks, which can sit anywhere in memory. The paper reports near-zero waste in KV cache memory. It also reports 2 to 4 times more throughput than FasterTransformer and Orca at the same latency [S1].

Blocks bring a second gift. Two requests with the same start, such as the same system prompt, can share the same blocks. This is the base of **prefix caching** inside the server.

::: say
"Continuous batching refills a free slot after every token step, so short answers do not wait for long ones. PagedAttention makes that possible, because it gives KV cache memory in small blocks when a request needs them. Together they let one GPU serve many more users at the same speed."
:::

## The OpenAI-compatible API

vLLM can start a web server that speaks the same API as OpenAI. The documentation shows a command like this [S2]:

```bash
vllm serve NousResearch/Meta-Llama-3-8B-Instruct \
  --dtype auto --api-key token-abc123
```

The client then uses `http://localhost:8000/v1` as its base URL and the same key [S2]. The server offers the chat completions API, the older completions API, embeddings and more [S2]. So code written for OpenAI runs against your own GPU with two changes: the base URL and the model name.

This is a big win for an FDE. The customer's application talks to one standard API. Behind it you can swap a hosted model, vLLM on their GPUs, or a laptop model for tests. Ollama, a tool for local models, offers the same kind of API at `http://localhost:11434/v1/`. It needs an API key value in the client but ignores it [S6].

The lab has a tiny fake server with the same shape. It has no model inside. It only echoes the question, so you can test the client code without a GPU:

```{.python include="labs/10c-serving-vllm/solution.py" region="app"}
```

The client works with a real URL or with a test client:

```{.python include="labs/10c-serving-vllm/solution.py" region="client"}
```

Two details matter in real projects. First, the client sets a **timeout**. A stuck GPU should not freeze your application (see the chapter on running AI in production for retries). Second, the server checks the API key. vLLM without `--api-key` accepts every caller on the network. Always set a key, and put the server behind your normal network rules.

### What to watch on a running server

vLLM publishes metrics at `/metrics` in the Prometheus format [S3]. Five of them tell you most of the story:

| Metric | Type | What it tells you |
|---|---|---|
| `vllm:num_requests_running` | Gauge | Requests in the batch right now |
| `vllm:num_requests_waiting` | Gauge | Requests in the queue. Above 0 for long means too few GPUs |
| `vllm:kv_cache_usage_perc` | Gauge | How full the KV cache is |
| `vllm:time_to_first_token_seconds` | Histogram | TTFT, so you can see p95 |
| `vllm:inter_token_latency_seconds` | Histogram | TPOT |

A **gauge** is a number that goes up and down. A **histogram** counts values in buckets, so you can compute percentiles. The tracing chapter explains percentiles in detail.

## Which server, and how to scale it

### Ollama, vLLM, TGI or SGLang?

| Server | Fits best | Watch out |
|---|---|---|
| **Ollama** | One developer, a laptop, a demo, an offline test | Not built for many parallel users |
| **vLLM** | Production on NVIDIA or AMD GPUs, many users | Needs GPU and Linux skills |
| **SGLang** | Production, many agents, long shared prompts | Smaller community than vLLM |
| **TGI** (Hugging Face) | Existing setups only | In maintenance mode |

Hugging Face writes that TGI is now in maintenance mode. It recommends vLLM and SGLang going forward, and llama.cpp or MLX for local use [S7]. So do not start a new project on TGI. SGLang is an open-source framework under the Apache-2.0 licence. It aims at agent workloads and large-scale serving, and runs on many kinds of hardware [S8].

A simple rule for the customer: Ollama on the laptop, vLLM or SGLang on the server. Keep the OpenAI-style API between the app and the server, so the choice can change later.

### GPU sizing in five steps

1. **Weights.** Parameters times bytes. 8B at 16 bits is about 16 GB.
2. **Cache per request.** Use the formula with your real prompt and answer lengths, not the model maximum.
3. **Users at the same time.** Ask for the peak, not the daily total. Little's law from the model choice chapter turns arrivals into parallel users.
4. **Memory.** Weights + users x cache per request, then divide by 0.9.
5. **Speed.** Check that TPOT at that batch size meets the target. Only a load test shows this.

An example (invented): a Singapore insurer has 200 claims staff. At peak, 30 of them wait for an answer at the same time. Prompts with retrieved documents have about 3,000 tokens, and answers about 500. So each request needs 3,500 tokens of cache: 3,500 x 131,072 bytes = 0.46 GB. Thirty users need 13.8 GB. With 16.1 GB of weights the total is 29.9 GB, or 33.2 GB with the reserve. One L4 is too small. One 80 GB card fits, with room for growth.

### Autoscaling and cold starts

**Autoscaling** adds or removes servers when the load changes. For model servers, do not scale on CPU. The CPU is almost idle while the GPU works. Scale on the queue (`vllm:num_requests_waiting`) and on the KV cache usage [S3].

The hard part is the **cold start**: the time from "start a new server" to "first answer". Four steps add up. The timings below are invented, but realistic in shape:

| Step | Example time | How to shorten it |
|---|---|---|
| Get a GPU machine from the cloud | 1 to 5 minutes | Keep one spare warm, or reserve capacity |
| Pull a container image of several GB | 30 to 120 seconds | Keep the image on the machine image |
| Download 16 GB of weights | 30 to 300 seconds | Copy weights to a local disk or a cache close to the GPU |
| Load weights to the GPU and warm up | 20 to 60 seconds | Not much. Plan for it |

So a new server may need several minutes. A spike at 9 a.m. does not wait that long. Three habits help. Keep a minimum of one or two servers running. Scale up early, on a schedule, before known peaks. And cap the queue length, so users get a clear "busy, try again" instead of a two-minute wait.

::: warn
Scale-to-zero saves money for a demo, but it gives the first user of the day a cold start of minutes. Say this to the customer before they see it in a meeting.
:::

## Lab: Size a GPU and call an OpenAI-style server

All commands run from the repo root, `fde-pilot-kit/`.

**1. Run the worked example.**

```bash
python3 handbook/labs/10c-serving-vllm/solution.py
```

```text
KV cache per token: 131,072 bytes
KV cache per 8,192-token sequence: 1.07 GB
32 sequences of 8,192 tokens: 34.4 GB
24 GB GPU, 16.1 GB weights: 5 sequences of 8,192 tokens
80 GB GPU, 16.1 GB weights: 52 sequences of 8,192 tokens
Output lengths: [12, 3, 3, 3, 10, 2, 2, 9] with 4 slots
  static_steps: 22
  continuous_steps: 14
  static_util: 0.5
  continuous_util: 0.786
```

Check each line against the hand calculations above. The same numbers must come out.

**2. Run the tests on your starter file.** The starter has four functions with `TODO`. The tests fail until you write them. `tail -1` shows only the last line of the report.

```bash
python3 -m pytest handbook/labs/10c-serving-vllm | tail -1
```

```text
9 failed, 4 passed in 0.29s
```

Each failure shows `NotImplementedError` with a hint, for example `TODO kv_cache_bytes: 2 x layers x kv_heads x head_dim x tokens x batch x bytes`. The four passing tests use only the server, which is already written.

**3. Write the four functions** in `handbook/labs/10c-serving-vllm/starter.py`. Start with `kv_cache_bytes`, because `max_concurrent` uses its result. Run the tests after each function.

**4. Check the worked answer** if you are stuck:

```bash
LAB=solution python3 -m pytest handbook/labs/10c-serving-vllm | tail -1
```

```text
13 passed in 0.26s
```

**5. Start the fake server.** It listens on port 8000, like vLLM. Leave it running in its own terminal.

```bash
python3 handbook/labs/10c-serving-vllm/solution.py --serve
```

```text
INFO:     Started server process [18940]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

**6. Call it with curl** from a second terminal. This is the same request you would send to vLLM.

```bash
curl -s http://127.0.0.1:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "fake-8b",
       "messages": [{"role": "user", "content": "What is vLLM?"}]}' \
  | python3 -m json.tool
```

```text
{
    "id": "chatcmpl-fake-1",
    "object": "chat.completion",
    "model": "fake-8b",
    "choices": [
        {
            "index": 0,
            "finish_reason": "stop",
            "message": {
                "role": "assistant",
                "content": "You asked: What is vLLM?"
            }
        }
    ],
    "usage": {
        "prompt_tokens": 3,
        "completion_tokens": 5,
        "total_tokens": 8
    }
}
```

Our "tokens" are words, to keep the fake simple. A real server counts tokens with the model's tokenizer.

**7. Call it with the Python client.**

```bash
python3 handbook/labs/10c-serving-vllm/solution.py \
  --base-url http://127.0.0.1:8000
```

```text
You asked: Say hello.
took 0.03 s
```

Your time will differ a little. Stop the server with Ctrl+C when you are done.

**8. Optional: a real local model with Ollama.** If you have Ollama installed and a small model pulled, the same client works. Only the URL and the model name change:

```bash
ollama pull llama3.2:1b
python3 handbook/labs/10c-serving-vllm/solution.py \
  --base-url http://localhost:11434 --model llama3.2:1b
```

The answer text depends on the model, so there is no fixed output here.

**9. Optional: real vLLM on a Linux machine with an NVIDIA GPU.** This downloads about 16 GB of weights. Some models need you to accept a licence on Hugging Face first.

```bash
pip install vllm
vllm serve NousResearch/Meta-Llama-3-8B-Instruct \
  --max-model-len 8192 --gpu-memory-utilization 0.9 \
  --api-key token-abc123
curl -s http://localhost:8000/metrics | grep num_requests
```

Then point the client at the real server, with the same model name and key:

```bash
python3 handbook/labs/10c-serving-vllm/solution.py \
  --base-url http://localhost:8000 \
  --model NousResearch/Meta-Llama-3-8B-Instruct --api-key token-abc123
```

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `max_concurrent` returns 0 | The weights are larger than 90% of the GPU | Use a bigger GPU, two GPUs, or 8-bit weights |
| Your KV number is 4 times too big | You used `num_attention_heads` instead of `num_key_value_heads` | Read the KV heads from the config |
| Your KV number is half the right size | You forgot the 2 for keys and values | The formula starts with 2 |
| `curl: (7) Failed to connect to 127.0.0.1 port 8000` | The server is not running, or runs in a closed terminal | Start step 5 again and keep that terminal open |
| `{"detail":"model llama not found"}` with status 404 | The model name in the request does not match the server | Use the name from `GET /v1/models` |
| Status 401 from vLLM | The server has `--api-key` and the client sends another key | Send `Authorization: Bearer <key>` with the same key |
| vLLM stops at start with an out-of-memory error | The model default context is huge, so the cache plan does not fit | Set `--max-model-len` to what users really need |
| Every new pod takes minutes before the first answer | Cold start: image pull, weight download, GPU load | Keep a warm minimum and a local copy of the weights |

## In the interview

::: say
"The weights are fixed, but the KV cache grows with users and tokens. For an 8B model with grouped-query attention it is 128 KiB per token. A long chat of 8,000 tokens needs about one gigabyte. So on a 24 GB card the cache, not the model, limits us to a handful of long chats."
:::

::: say
"Decode reads all weights for every token step, so it is limited by memory bandwidth. Batching shares that read between users. That is why throughput grows with the batch size, while each user's speed stays almost the same, until the cache is full."
:::

::: say
"I keep the OpenAI-style API between the app and the model. Then the customer can start on a hosted model, move to vLLM inside their network, and test with Ollama on a laptop. The app code does not change."
:::

::: {.practice title="Size the GPU for a call centre"}
A call centre wants a summary after each call. At peak, 50 summaries run at the same time. Each prompt has 6,000 tokens, each summary 300 tokens. They want an 8B model in 16 bits, like the one above. Which card do you suggest: one 24 GB card or one 80 GB card? Show the numbers.
:::

::: answer
Cache per request: 6,300 tokens x 131,072 bytes = 0.83 GB. Fifty requests need 41.3 GB. Add 16.1 GB of weights: 57.4 GB. Divide by 0.9 for the reserve: 63.8 GB. One 24 GB card is far too small. One 80 GB card fits, with about 16 GB to spare. I would also ask whether summaries can wait a minute. If yes, a queue can lower the peak, and a smaller setup may be enough. Then a load test confirms the TPOT.
:::

## Check yourself

1. What is the difference between prefill and decode?

::: answer
Prefill reads the whole prompt in parallel and is limited by compute. Decode writes one token per step and is limited by memory bandwidth.
:::

2. Compute the KV cache for one token of a model with 40 layers, 8 KV heads, head size 128, in 16 bits.

::: answer
2 x 40 x 8 x 128 x 2 = 163,840 bytes, or 160 KiB.
:::

3. Why does batching raise throughput but not the speed of one user?

::: answer
The GPU reads the weights once per step for the whole batch. So more users share the same read, and the total tokens per second grow. Each user still gets one token per step.
:::

4. What problem does PagedAttention solve?

::: answer
Wasted and broken-up KV cache memory. It gives memory in small blocks when a request needs them, so more requests fit at the same time.
:::

5. Which metric do you use for autoscaling a vLLM server, and why not CPU?

::: answer
The queue length (`vllm:num_requests_waiting`) and the KV cache usage. The CPU is mostly idle while the GPU does the work, so it does not show the load.
:::

6. When would you choose Ollama over vLLM?

::: answer
For one developer, a laptop, a demo or an offline test. For many parallel users in production, choose vLLM or SGLang.
:::

## Sources

S1. Efficient Memory Management for Large Language Model Serving with PagedAttention, Kwon and others, 2023. https://arxiv.org/abs/2309.06180 (read 24 Dec 2026, stored copy from 8 Oct 2026)
S2. OpenAI-Compatible Server, vLLM docs (v0.7.3 page). https://docs.vllm.ai/en/v0.7.3/_sources/serving/openai_compatible_server.md (read 24 Dec 2026)
S3. Production Metrics, vLLM docs. https://docs.vllm.ai/en/stable/usage/metrics/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
S4. Key vLLM server arguments, Red Hat AI Inference 3.4 docs. https://docs.redhat.com/en/documentation/red_hat_ai_inference/3.4/html/vllm_server_arguments/key-server-arguments-server-arguments (read 24 Dec 2026, stored copy from 20 Dec 2026)
S5. config.json of Meta-Llama-3-8B-Instruct, NousResearch copy on Hugging Face. https://huggingface.co/NousResearch/Meta-Llama-3-8B-Instruct/raw/main/config.json (read 24 Dec 2026, stored copy from 4 Dec 2026)
S6. OpenAI compatibility, Ollama docs. https://docs.ollama.com/api/openai-compatibility (read 24 Dec 2026, stored copy from 27 Oct 2026)
S7. Text Generation Inference, Hugging Face docs. https://huggingface.co/docs/text-generation-inference/index (read 24 Dec 2026, stored copy from 8 Dec 2026)
S8. SGLang, project page on GitHub. https://github.com/sgl-project/sglang (read 24 Dec 2026, stored copy from 14 Oct 2026)
S9. NVIDIA H100 Tensor Core GPU, NVIDIA. https://www.nvidia.com/en-us/data-center/h100/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
S10. NVIDIA L4 Tensor Core GPU, NVIDIA. https://www.nvidia.com/en-us/data-center/l4/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
