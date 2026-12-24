# Model choice, fine-tuning, cost and speed

After this chapter you can choose a model and defend the choice. You can say when fine-tuning helps and when it is a trap. You can calculate the price of an AI system on a whiteboard, and you can explain which speed goals are possible.

::: {.added title="Start here"}
**In plain words:** This chapter helps you choose a model and defend the choice with numbers. You learn to work out cost and speed, and when fine-tuning helps or hurts.

**Time:** about 30 minutes to read and 20 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch10
python3 agent_cost.py
python3 -m pytest -q test_ch10.py
```

**You should see:**

```text
input per run:    57,000 tokens
  new:             5,800
  repeated:       51,200
output per run:    2,000 tokens
```

The full expected output is in `out_agent_cost.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. The model names and prices are examples from the book.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Cost, latency and model routing" and "Serving models with vLLM" in this edition.
:::

All prices are list prices in US dollars, read on 23 December 2026. They change often. Learn the method, and look up the numbers again before your interview. Token counts, traffic and quality numbers in the examples are invented.

## How to choose a model

Do not start with a ranking on the internet. Start with the customer's task. Go through five steps.

1. **Hard rules first.** Which data goes in? In which region may it be processed? Which vendors does the company allow?
2. **Baseline.** Test one of the strongest allowed models on 50 to 100 real examples (see Chapter 9). If it fails, a smaller one will normally fail too. Then the problem is the task, the data or the prompt.
3. **Go down.** Try smaller models and lower effort. Stop at the cheapest option that still reaches the quality goal.
4. **Measure speed and cost on the same test.** Look at the slow 5% too, not only at the average.
5. **Plan the exit.** Keep the model behind a small interface in your code. Keep the test set. Then you can change the model in days, not months.

| Question | What to check |
|---|---|
| Quality | Your own test set, per language and per case type |
| Input | Text, images, audio, length of the documents |
| Speed | Time to first token, total time, both as p50 and p95 |
| Cost | Cost per solved task, not per token |
| Data | Storage time, training use, region, contract |
| Vendor risk | End dates of models, price changes, second supplier |

**p50** is the value that half of the requests stay below. **p95** is the value that 95% stay below. It shows what the unlucky users feel.

### Current prices

| Model | Input | Cached input | Output |
|---|---|---|---|
| Claude Fable 5.2 | 8.00 | 0.20 | 40.00 |
| GPT-6.3 Astra | 8.00 | 0.40 | 40.00 |
| Claude Opus 5.6 | 4.00 | 0.20 | 20.00 |
| Gemini 4 Carbon | 4.00 | 0.20 | 20.00 |
| Claude Sonnet 5.6 | 2.00 | 0.10 | 10.00 |
| GPT-6.2 Sol | 2.00 | 0.10 | 10.00 |
| Gemini Helium | 1.50 | 0.075 | 7.50 |
| Gemini 3.5 Flash-Lite | 0.30 | 0.03 | 2.50 |
| Claude Haiku 5.5 | 0.10 | 0.01 | 0.50 |
| GPT-6 Luna | 0.10 | 0.01 | 0.50 |

Dollars per million tokens [S1, S2, S3, S4]. Two traps: Haiku 5.5 costs five times more when the prompt has over 100,000 tokens [S1]. The GPT-6 models cost more above 272,000 input tokens [S3].

Output costs about five times as much as input, sometimes more. Between the top and the bottom there is a factor of 80.

A price per token is not a price per task. Vendors cut text into tokens in different ways. Anthropic says its current tokenizer needs more tokens than its older one for the same text [S2]. Reasoning models also add thinking tokens. So run your examples and read the real usage from the API answer.

::: example
One request has 3,000 input and 400 output tokens. A small model at 0.10 and 0.50 costs 0.0005 dollars. A mid-size model at 2 and 10 costs 0.01 dollars, 20 times more. Now add the mistakes. The small one is right in 88% of cases, the other in 96%. Each mistake costs one dollar of staff time. The small model then costs 0.1205 dollars per request, and the mid-size model 0.05. The cheap model is 2.4 times more expensive.
:::

### Data rules and region

These facts change, so check the contract.

- Anthropic's own API processes data `global` or in the `us` only [S5]. Customers who need the EU look at Claude on Amazon Bedrock or Google Cloud. Check that the exact model is offered in the EU region.
- OpenAI offers EU processing, but you must contact its sales team [S6]. For newer models it costs 10% more [S3].
- Google's Agent Platform has an `eu` option that keeps processing in the EU. The `global` option gives no such promise [S7].
- "Zero data retention" is a contract topic, and not every model has it. Claude Opus 5.6 and Fable 5.2 need 30 days of storage, unless Anthropic has approved an exception [S8].

### Vendor risk

Every hosted model has an end date. Claude Sonnet 4.5 was switched off on 30 November 2026 [S9]. Whole features can end too. OpenAI closed its self-service fine-tuning on 15 December 2026 [S10]. So tell the customer early: "We will change the model about once a year. The test set makes this safe."

## Prompt, retrieval, tools or fine-tuning

Candidates report this question for OpenAI and Mistral [S11, S12].

::: {.reported title="When do you use prompting, when RAG, and when fine-tuning?"}
**RAG** (retrieval-augmented generation) means: search the right text first, then give it to the model (see Chapter 7). **Fine-tuning** means: train an existing model further with your own examples. Ask one question first: what is missing? Knowledge, a skill, or behaviour?
:::

| What is missing? | Use | Example |
|---|---|---|
| The model does not know what you want | Prompt with clear rules and examples | "Sort tickets into these 8 groups" |
| It lacks private or fresh facts | RAG, or put the text in the prompt | Answers from 5,000 manuals |
| It must read live data or act | Tools (see Chapter 8) | Order status, create a return |
| The format is not stable (JSON, fields) | Structured output with a schema (see Chapter 6) | An order as a fixed JSON object |
| Style is not stable, and examples in the prompt do not fix it | Fine-tuning | A strict house style in 50,000 reports |
| A large model works, but costs too much | Fine-tune a small one | One narrow task, very high volume |
| Fixed labels and thousands of labelled cases | A classic classifier | Spam or not spam, in milliseconds |

For simple sorting, a small classic model can be cheaper, faster and easier to explain.

```mermaid {caption="Start on the left. Go further only when a measurement says so"}
flowchart LR
  A["Better prompt<br/>and examples"]
  B{"Good<br/>enough?"}
  Z["Stop"]
  C["Retrieval<br/>or tools"]
  F["Structured<br/>output"]
  D["Fine-tune"]
  E["Test<br/>again"]
  A --> B
  B -->|"yes"| Z
  B -->|"facts missing"| C
  B -->|"format unstable"| F
  B -->|"style unstable<br/>or too costly"| D
  C --> E
  F --> E
  D --> E
```

::: mistake
"Let us fine-tune the model on our documents, so that it knows them." This is a common trap. One study compared RAG with training on the raw documents. RAG was consistently better in its tests [S13]. Another found that models learn new facts slowly in fine-tuning, and that these facts then increase hallucinations [S14]. A tuned model also gives no source, ignores user rights, and is outdated after the next change.
:::

But do not say "never". A candidate at Mistral reports the case of a 2,000-page PDF. In that talk, the interviewer preferred fine-tuning for one use case [S12]. A safe answer: "For facts that change or need a source, I use retrieval. For a narrow and stable topic I would test fine-tuning too, and compare both." You can also combine them: tuned style, facts from RAG.

### Kinds of fine-tuning

| Kind | You need | Good for |
|---|---|---|
| SFT, supervised | Requests with ideal answers | Format, style, narrow tasks |
| Preference tuning, for example DPO | Pairs: better and worse answer [S15] | Tone and taste |
| RL fine-tuning | Tasks and a grader, which is code or a model that gives points | Tasks with a clear check |
| Distillation | Outputs of a strong model | A cheaper model for the same task |

**LoRA** (low-rank adaptation) is a cheap way to do SFT. It freezes the model and trains two small tables beside the large ones that you choose [S16]. Take a table with 8,192 × 8,192 = 67 million weights. With rank 16, LoRA trains 2 × 8,192 × 16 = 262,144 weights, or 0.39%. The result is a small file, an adapter. A server such as vLLM can hold one base model and many adapters, for example one per customer [S17].

### What vendors offer today

| Vendor | State on 23 December 2026 |
|---|---|
| OpenAI API | Closed for self-service since 15 December. Old tuned models run until their base model ends [S10] |
| Google Agent Platform | SFT for seven Gemini models, for example 3.8 Flash. RL tuning and preference tuning for two models each. No Gemini 4 model is on the list [S18] |
| Amazon Bedrock | SFT for Amazon Nova and Llama models and the old Claude 3 Haiku [S19]. RL tuning for Nova 2 Lite, gpt-oss-20b and Qwen3 32B [S20] |
| Anthropic API | We found no offer for a current model. Ask the vendor |
| Open models | Train them yourself or with a platform. You own the weights, under the licence |

Before you agree to fine-tune, check five things:

1. A good prompt with examples was tested and is not enough.
2. You have clean examples. Google names about 100 as a start [S18]. Hard tasks need more.
3. You have a separate test set that was never used in training.
4. Somebody owns the training data and repeats the training when the base model ends.
5. The tuned small model is cheaper than a new prompt on a newer model.

## Hosted API or your own GPUs

A **hosted API** means that the vendor runs the model. **Self-hosting** means that you run a model with open weights on your own or rented GPUs. "Open weights" does not always mean free use. Read the licence.

| | Hosted API | Self-hosted open model |
|---|---|---|
| Best quality | Access to the strongest models | Often a step behind. Test it |
| Start | Hours | Weeks, with a skilled team |
| Cost | Per token. Zero traffic costs zero | Per GPU hour, busy or idle |
| Data | Leaves your network, under contract | Can stay in your network, even offline |
| Control | Vendor changes and ends models | You decide when to update |
| Work | Limits, retries, contract | GPUs, updates, security, night shifts |

A middle way: many clouds host models inside the customer's cloud account and region. This solves many data questions without your own GPUs.

### How much GPU memory?

Memory = weights + KV cache + a reserve. The **KV cache** is the working memory for each active request (see Chapter 5).

```{.python include="code/ch10/gpu_memory.py" region="gpu"}
```

For a model with 70 billion parameters and 32 requests with 8,000 tokens each:

```{.text include="code/ch10/out_gpu_memory.txt"}
```

In practice you often use 1, 2, 4 or 8 GPUs, because the model must be cut into equal parts. So three becomes four. And a mixture-of-experts model needs memory for all its parameters. OpenAI's gpt-oss-120b has 117 billion parameters. With about 4 bits for most of them, it fits on one 80 GB GPU [S21].

### When do own GPUs pay off?

Compare a fixed monthly cost with a price per request.

```{.python include="code/ch10/break_even.py" region="breakeven"}
```

Our assumptions: the model and its KV cache fit on one 80 GB GPU. We rent two, so that one can fail. The 70B model above does not fit on one, so it needs more GPUs. A rented H100 costs 3.77 dollars per hour, the middle of on-demand prices on 21 December 2026. At the three big clouds, the middle is 7.89 dollars [S22]. A quarter of one engineer costs 2,500 dollars per month, which is a low estimate. One request has 3,000 input and 400 output tokens.

```{.text include="code/ch10/out_break_even.txt"}
```

How to read this:

- Which API model is the fair partner? The cheapest one with the **same quality** on your test set. This choice changes the result by a factor of 20.
- Against a small API model, you need 16 million requests per month, or 6 per second, day and night. The GPUs must then read 18,300 and write 2,400 tokens per second. At peak it can be three times more, and one GPU must do it alone if the other fails. Only a load test shows if that works.
- With a cache or a batch discount, the API looks even better.

So today, price alone is rarely the reason for self-hosting. Good reasons are strict data rules, places without internet, your own tuned weights, or very high and steady traffic.

::: say
"I would start with a hosted model in an allowed region, because we learn faster. I would keep the model behind an interface. Two reasons could change this: your data must not leave the building, or the traffic is high and steady. Then I would test an open model on your evaluation set. Then I compare the full cost, with people and idle GPUs."
:::

## What does it cost? An agent with 100,000 runs per day

::: {.reported title="An agent runs 100,000 times a day"}
Talk about token cost, latency and caching. A prep site lists this question and names no company [S23].
:::

First write the shape of one run. Say your assumptions aloud. An agent calls the model several times, and each call sends the whole history again.

```{.python include="code/ch10/agent_cost.py" region="shape"}
```

By hand: the first call sends 9,000 tokens. Each later call sends 1,200 more, because of the last answer and the tool result. So 9,000 + 10,200 + 11,400 + 12,600 + 13,800 = 57,000 input tokens. Only 5,800 of them are new. The other 51,200 were sent before. The output is 2,000 tokens.

The price function is simple:

```{.python include="code/ch10/prices.py" region="prices"}
```

The result for one mid-size model of each vendor:

```{.text include="code/ch10/out_agent_cost.txt"}
```

What to say about this table:

1. **Without a cache it is expensive.** 13,400 dollars per day is 402,000 in 30 days.
2. **The cache saves about 70%.** At 2 dollars per million, the month falls to 118,860 dollars. After that, output is half of the cost. So the next step is shorter answers and lower effort.
3. **The hit rate matters.** With 80% hits instead of 100%, the cost per day rises from 3,962 to 6,420 dollars.
4. **Batch is half the price, but it does not fit this agent.** A batch job can take up to 24 hours [S24, S25]. The agent has five steps, and each step waits for the one before. Use batch for single calls that can wait, for example a nightly summary. Inside a batch, cache hits are less sure. Anthropic names typical rates from 30% to 98% [S24].

::: warn
Do not read this table as "vendor A is cheaper". We assumed the same number of tokens for all three. Real counts differ. If one vendor needs 30% more tokens, 13,400 becomes 17,420 dollars. The 100% row also ignores the first write and lost entries.
:::

**Limits.** 100,000 runs per day are 1.16 per second. We plan for a peak of three times the average, 3.47 per second. At the peak, the agent sends 11.9 million input tokens and 417,000 output tokens per minute.

Compare this with a real limit table. At Anthropic, the "Scale" tier for Sonnet 5.6 allows 10 million input and 2 million output tokens per minute. It also has a spending cap of 200,000 dollars per month. Tokens read from the cache do not count against the input limit [S26]. Without a cache, our agent breaks two of them: the input limit at peak, and the spending cap with 402,000 dollars. With a cache, only 1.21 million input tokens per minute count. So here the cache saves money **and** makes the project possible. OpenAI also limits requests and tokens per minute, and has a separate limit for waiting batch jobs [S37].

**Latency.** Write a budget for one run too. The times are invented. Five calls run one after the other. Each waits 0.8 seconds for the first token and writes 400 tokens at 80 per second, which takes 5 seconds. Four tool calls take 0.5 seconds each.

One run takes 5 × (0.8 + 5) + 4 × 0.5 = 31 seconds, and 25 of them are writing. A cache can only shorten the 0.8 seconds. The big levers are fewer steps, shorter outputs and lower effort.

## Prompt caching in detail

The vendor stores the work for the start of your prompt. The next request with the same start is cheaper and gets its first token faster. The start must be identical, token by token.

| | Claude | OpenAI | Gemini 4, Helium |
|---|---|---|---|
| Switch on | You mark it with `cache_control` | On by default | On by default |
| Minimum | 512 tokens | 1,024 | 4,096 |
| Lifetime | 5 minutes or 1 hour | At least 30 minutes or 12 hours | Best effort, up to 24 hours |
| Write price | 1.25x or 2x input | 1.25x or 2.5x input | Free now. 1.25x from 12 January 2027 |
| Read price | 2.5% to 10% of input | 5% or 10% of input | 5% of input |

The table is for the current models of each vendor [S27, S28, S29]. Google's price page names Gemini 4 for the new write price [S4]. Check if it also applies to Helium. In our example it would add about 218 dollars per day.

**When does a write pay off?** Take Claude Sonnet 5.6 and one million tokens. A 5-minute write costs 2.50, a read 0.10. Two uses cost 2.60 with the cache and 4.00 without. So it pays off with the second use. The 1-hour write costs 4.00, so you need a third use.

**Order the prompt from stable to changing:**

```text
1. tool definitions             same for all users
2. rules and examples           same for all users
3. documents of the customer    same for one customer
4. chat history                 only grows at the end
5. date, user name, question    new in every request
```

These destroy the cache:

- a time stamp at the top
- tools in a random order
- a new model in the middle of a chat
- edited old messages

For parallel requests at Claude, wait until the first answer begins, and then send the rest. Before that, the entry does not exist [S27].

**Two other caches.** A normal cache stores the full answer for exactly the same question. A **semantic cache** also accepts a similar question. This is risky. "Cancel my order 17" and "cancel my order 71" look almost the same. Never share cached answers between users with different rights.

## Small model first: router and cascade

A **router** decides before the call: easy requests go to a small model, hard ones to a large model. A **cascade** always tries the small model first. A check looks at the answer. If the check fails, the large model does the work again. The FrugalGPT paper (2023) reported savings of up to 98% on its tests [S30]. Do not expect that number. Calculate your own.

```mermaid {caption="A cascade. The check decides who pays"}
flowchart LR
  A["Request"] --> B["Small<br/>model"]
  B --> C{"Check<br/>passed?"}
  C -->|"yes"| D["Answer"]
  C -->|"no"| E["Large<br/>model"]
  E --> D
```

It saves money when: small + check < (1 − share sent up) × large.

```{.python include="code/ch10/cascade.py" region="cascade"}
```

An example with 3,000 input and 500 output tokens. The small model costs 0.10 and 0.50, the large one 2 and 10. The small model is right in 88% of cases. The check finds 75% of its mistakes and wrongly stops 10% of the good answers. The large model alone is wrong in 4% of all cases. On the hard cases, where the small one fails, it is wrong in 10%. It follows that it is wrong in 3.2% of the easy cases.

```{.text include="code/ch10/out_cascade.txt"}
```

The cascade costs 74% less, but it makes 180 more mistakes per 100,000 requests. The last row shows how much this depends on one assumption. If the large model is also wrong in 10% of the false alarms, there are 780 more mistakes. So we save between 1 and 4.50 dollars for each extra mistake. The real question for the customer is: what does one mistake cost? For product tags, maybe less. For insurance claims, surely more. Measure the rates on your own data before you decide.

Two side effects: requests that go up wait for both models, so p95 gets worse. And you now maintain two prompts.

## Speed

### Find the slow part first

A customer says "it is slow". An anonymous candidate report names this question for OpenAI [S11]. Do not guess. Record the time of each step for each request: network, search, queue, first token, output, tool calls. Then use the right tool:

| Slow part | What helps |
|---|---|
| Many model calls in a row | Fewer steps, parallel calls, normal code |
| Long wait for the first token | Prompt caching, shorter input, lower effort, a smaller model |
| Long output | Shorter answers, only needed fields, a faster model |
| Search and tools | Index, same region, run them in parallel |
| Waiting in line, errors 429 | Higher limits, a queue, reserved capacity |

OpenAI's own guide ends its list with a good rule: do not use a model when normal code already knows the answer [S31].

**Streaming** shows the text while it is written. The total time stays the same, but the user sees something after the first token. Show also what happens: "searching 3 sources". Be careful with safety checks. Text that is already on the screen cannot be taken back. For risky content, check first and show later, or check sentence by sentence.

### From 1.5 seconds to 100 milliseconds

::: {.reported title="Make a 1.5-second RAG search answer in under 100 ms"}
A prep site lists this question and names no company [S32].
:::

A strong answer first asks three things:

- 100 ms for what: a list of results, or a new text?
- Measured where: at our server, or in the user's browser? From far away, the network alone can use most of the 100 ms.
- For the average or for p95?

Then it writes down a **latency budget**, the allowed time for each step. Here we measure at the server, for users of one region. The new numbers are p95 goals for each step. All times are invented.

| Step today | ms | Step in the new design | ms |
|---|---|---|---|
| Network, login | 40 | Same region | 20 |
| Query embedding, external API | 90 | Small model on own server | 15 |
| Vector search | 50 | Keyword and vector search | 25 |
| Reranking, external API | 120 | Small local reranker | 20 |
| LLM, first token | 700 | No LLM on this path | 0 |
| LLM, 25 more tokens | 500 | Cache lookup, rights, page data | 15 |
| **Sum** | **1,500** | **Sum** | **95** |

**What is not realistic.** A new text from an LLM in 100 ms. Do the math: even at 200 tokens per second and with no wait at all, 100 ms gives 20 tokens. Special hardware can write much faster. But the search and the wait for the first token have used the 100 ms before the text begins. A tiny model on your own server can return one label in this time, but not a written answer.

**What is possible:**

1. **Results in 100 ms.** A search index returns the best passages, with title and link. No LLM is on this path.
2. **The written answer comes later.** It streams in above the results, and only if the question needs it.
3. **Prepared answers.** Take the most frequent questions from the log. Write their answers at night with a batch job, check them, and serve them like normal data. Use them only when the question text is the same after a simple clean-up. A match by meaning takes longer and can give the wrong answer.

```mermaid {caption="Fast path and slow path"}
flowchart LR
  Q["Question"]
  C{"Prepared<br/>answer?"}
  R["Show it<br/>(20 ms)"]
  S["Search<br/>index"]
  L["Show results<br/>(95 ms)"]
  M["LLM streams an<br/>answer, if needed"]
  Q --> C
  C -->|"yes"| R
  C -->|"no"| S
  S --> L
  S --> M
```

A cache does not fix everything. Say a hit takes 20 ms and a miss 1,500 ms:

- 60% hits: the average falls to 612 ms, but p95 is still 1,500 ms.
- 90% hits: the average is 168 ms, and p95 is still 1,500 ms.
- 95% hits: now p95 is 20 ms.

A cache improves p95 only when at least 95% of the requests hit it. Few systems reach this all day. So the slow path must be good as well.

A detail for experts: the sum of the p95 values is normally higher than the real p95, because all steps are rarely slow together. In our small simulation with five independent steps, the real value was about a third lower. So our 95 ms are a careful estimate.

## Capacity, queues and batching

### How many requests at the same time?

**Little's law** answers this: requests in progress = arrivals per second × seconds per request. Our agent has 3.47 runs per second at peak. If one run takes 31 seconds, 108 runs are active at the same time. Your worker pool, database connections and memory must handle this number.

```{.python include="code/ch10/capacity.py" region="capacity"}
```

The last function shows why you must not plan for 100% load. It is a simple model: one worker, random arrivals, random job lengths. At 50% load, a job waits on average as long as one job takes. At 80% it waits 4 times as long, at 90% 9 times, and at 95% 19 times.

### Limits and reserved capacity

Vendors limit requests per minute (RPM) and tokens per minute (TPM). Some count input and output separately. If you go over, you get error 429. Chapter 14 shows retries. Anthropic also limits how fast your traffic may grow, so a sudden jump can fail below the normal limit [S26].

**Provisioned throughput** means that you rent fixed capacity. Microsoft and Google sell it for a fixed price, used or not [S33, S34]. The speed is more stable. It pays off when the load is high and steady. The peak can go to the normal pay-per-token service. Microsoft calls this spillover [S33].

### Design a batching system for LLM queries

Prep sites list this for OpenAI and Anthropic, with the topics GPU use, latency and cost [S35, S36]. Chapter 24 has the full design.

"Batching" has two meanings, so ask which one they mean.

- **Inside the model server.** Many requests share one step of the GPU. The server decides after each token who joins and who leaves (see Chapter 5). With a hosted API, the vendor does this.
- **Around the model.** You collect jobs that nobody waits for, and send them as one big job. Claude, OpenAI and Google give 50% off for this [S2, S3, S4].

```mermaid {caption="Batching system: the main parts"}
flowchart LR
  A["Intake:<br/>check, remove<br/>duplicates"]
  B["Queues:<br/>urgent and<br/>normal"]
  C["Scheduler:<br/>token budget<br/>per minute"]
  D["Workers<br/>call the<br/>model"]
  E["Results,<br/>retries,<br/>failed list"]
  A --> B --> C --> D --> E
```

**Worked numbers.** We must process 2 million documents, each with 1,500 input and 200 output tokens.

*Direct calls* with the "Scale" limits from above and 13,000 requests per minute:

- By requests: 154 minutes. By output tokens: 200 minutes. By input tokens: 300 minutes. The slowest limit decides, so the job needs at least 5 hours. More workers do not help.
- Now use the cache rule. If 1,000 of the 1,500 input tokens are shared instructions from the cache, the output limit decides: 200 minutes.
- For the 5-hour plan, 111 requests per second must run. If one takes 4 seconds, 444 are in progress. So the workers need about 450 parallel connections.

*The batch API* has its own limits. At the Scale tier, one batch holds 100,000 requests, and 500,000 may wait at the same time [S26]. So you send 20 batches, five at a time. Most batches finish within an hour, but a batch may take up to 24 hours [S24].

*Cost* at 2 and 10 dollars: 10,000 dollars with direct calls, 5,000 with the batch API. With a small model at 0.10 and 0.50: 500 or 250 dollars.

Servers for embedding, reranking or classifier models often work differently. They wait a few milliseconds to fill a batch. Say 50 requests arrive per second. In 40 ms you collect only 2, so the wait gains almost nothing. At 1,000 per second you collect 40, and the wait is worth it. An LLM server with continuous batching does not need this wait.

::: say
"First I ask who waits for the answer, and until when. Urgent work goes directly to the model. Everything else goes into a queue. A scheduler sends it at the speed of our token limit. Each job has an ID, so a retry cannot create a second result. I watch the age of the oldest job, the failed jobs and the cost per job."
:::

## Ten interview questions

A mark shows a reported question. The others are practice questions for this book.

**1. When do you use prompting, RAG or fine-tuning?** (Reported for OpenAI and Mistral [S11, S12])

I ask what is missing. For missing instructions, I improve the prompt. For missing facts, I use retrieval or tools. For an unstable format, I use structured output. For unstable style or a high price, I think about fine-tuning. The test set decides.

**2. The customer wants to fine-tune a model on all company documents. What do you say?**

I ask for the goal. If the goal is answers from documents, retrieval is better. It gives sources, can respect user rights, and is current as soon as the index is updated. Fine-tuning changes behaviour well, but it adds facts badly.

**3. Hosted API or self-hosted open model?** (Listed by a prep site [S32])

Data rules first, then quality on our test set, then full cost. Hosted is the normal start. Self-hosting needs a strong reason, and a team for nights and weekends.

**4. An agent runs 100,000 times per day. How do you control the cost?** (Listed by a prep site [S23])

I estimate tokens per run, times price, times runs. Then I put the stable part first and use the cache. Next I shorten outputs and remove steps. This also saves most of the time, because writing is the slow part. Last, I test a smaller model for the easy steps. I set a budget alarm per customer.

**5. When do batching and caching help?** (Topic reported for OpenAI [S11])

Batching helps when nobody waits. It lowers the price, but adds time. Caching helps when many requests share the same beginning. It lowers price and time. Neither one makes a long output faster.

**6. The app is slow. How do you find the reason?** (Reported for OpenAI [S11])

I measure each step on real requests and look at p50 and p95. I separate the time to first token from the output time. Then I fix the largest part first. Finally I check that quality did not fall.

**7. Traffic grows ten times in one night. What do you do?** (Listed for OpenAI by a prep site [S35])

First I protect the system: limits per customer, a queue, and only important features. Then I use a smaller model or a second supplier that I tested before. I ask the vendor for higher limits. Later I add caching and reserved capacity.

**8. How much GPU memory does a 70B model need?**

The weights are 70 GB with 8 bits, or 140 GB with 16 bits. Then I add the KV cache, which depends on users and context length. For 32 users with 8,000 tokens it can be 84 GB. I keep about 10% free.

**9. How do you compare two models fairly?**

The same test set, the best prompt for each, and the same rules for grading. I compare quality per case type, p95 time and cost per solved task. I also run each case several times, because answers vary.

**10. A new model is out, and it is better and cheaper. Do you switch today?**

Not blindly. I run the test set and read the cases that got worse. I check parameters, limits, region and data terms. Then I give it a small share of the traffic, watch it, and keep a way back.

## Check yourself

1. One request has 10,000 input and 1,000 output tokens. The price is 2 and 10 dollars per million. What do 50,000 requests cost?
   *0.02 + 0.01 = 0.03 dollars each, so 1,500 dollars.*
2. Of the input above, 9,000 tokens now come from the cache at 0.10. What is the new price per request, without the write?
   *0.0009 + 0.002 + 0.01 = 0.0129 dollars, 57% less.*
3. You have 5 requests per second, and each takes 6 seconds. How many are in progress?
   *30, by Little's law.*
4. A cache has 80% hits. Does p95 get better?
   *No. 20% of the requests still take the slow path, and p95 changes only from 95% hits.*
5. How many weights does LoRA with rank 8 train for a table of 4,096 × 4,096?
   *2 × 4,096 × 8 = 65,536 of 16.8 million, which is 0.39%.*

## Remember

- Rules first, then quality on your own test set, then speed and cost.
- Compare the cost per solved task, with the cost of mistakes.
- Facts come from retrieval and tools. A fixed format comes from structured output. Fine-tuning is for style and for cheaper models.
- Check that the vendor still offers fine-tuning before you promise it.
- In agents, most input is repeated. A stable prompt start and a cache can save most of the cost.
- A new written answer from an LLM in 100 ms is not realistic. Search results in 100 ms are.
- A cache moves the average first and p95 last.
- Requests in progress = arrivals per second × seconds per request.

## Sources

S1. Models overview, Claude docs, Anthropic. https://platform.claude.com/docs/en/about-claude/models.md (read 23 Dec 2026)

S2. Claude Sonnet 5.6 overview with model comparison, Anthropic. https://platform.claude.com/docs/en/models/sonnet-5-6/overview.md (read 23 Dec 2026)

S3. API pricing, OpenAI. https://developers.openai.com/api/docs/pricing (read 23 Dec 2026)

S4. Gemini API pricing, Google AI Studio. https://aistudio.google.com/docs/pricing (read 23 Dec 2026)

S5. Data residency, Claude docs, Anthropic. https://platform.claude.com/docs/en/manage-claude/data-residency (read 23 Dec 2026)

S6. Data residency, OpenAI. https://developers.openai.com/api/docs/guides/data-residency (read 23 Dec 2026)

S7. Data residency, Gemini Enterprise Agent Platform, Google Cloud. https://docs.cloud.google.com/gemini-enterprise-agent-platform/resources/data-residency (read 23 Dec 2026)

S8. API and data retention, Claude docs, Anthropic. https://platform.claude.com/docs/en/manage-claude/api-and-data-retention (read 23 Dec 2026)

S9. Release notes, Claude docs, Anthropic. https://platform.claude.com/docs/en/release-notes/overview (read 23 Dec 2026)

S10. Deprecations, OpenAI. https://developers.openai.com/api/docs/deprecations (read 23 Dec 2026)

S11. OpenAI forward deployed engineer interview process, Gaijineer (anonymous first-person report). https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read 23 Dec 2026)

S12. Mistral AI, Applied AI Engineer interview experiences, Taro (candidate reports). https://www.jointaro.com/interviews/companies/mistral-ai/experiences/role/applied-ai-engineer/ (read 23 Dec 2026)

S13. Fine-Tuning or Retrieval? Comparing Knowledge Injection in LLMs, Ovadia and others, 2023. https://arxiv.org/abs/2312.05934 (read 23 Dec 2026)

S14. Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations?, Gekhman and others, 2024. https://arxiv.org/abs/2405.05904 (read 23 Dec 2026)

S15. Direct Preference Optimization, Rafailov and others, 2023. https://arxiv.org/abs/2305.18290 (read 23 Dec 2026)

S16. LoRA: Low-Rank Adaptation of Large Language Models, Hu and others, 2021. https://arxiv.org/abs/2106.09685 (read 23 Dec 2026)

S17. vLLM documentation. https://docs.vllm.ai/en/latest/ (read 23 Dec 2026)

S18. Tuning overview, Gemini Enterprise Agent Platform, Google Cloud, updated 21 December 2026. https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/tuning (read 23 Dec 2026)

S19. Supported models for fine-tuning, Amazon Bedrock. https://docs.aws.amazon.com/bedrock/latest/userguide/custom-model-supported.html (read 23 Dec 2026)

S20. Reinforcement fine-tuning, Amazon Bedrock. https://docs.aws.amazon.com/bedrock/latest/userguide/reinforcement-fine-tuning.md (read 23 Dec 2026)

S21. gpt-oss-120b model card, OpenAI on Hugging Face. https://huggingface.co/openai/gpt-oss-120b (read 23 Dec 2026)

S22. GPU price index, GetDeploying, week of 21 December 2026. https://getdeploying.com/gpu-price-index (read 23 Dec 2026)

S23. Forward Deployed Engineer Interview Questions, A10X (prep site that sells training). https://a10x.dev/blog/forward-deployed-engineer-interview-questions (read 23 Dec 2026)

S24. Batch processing, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/batch-processing (read 23 Dec 2026)

S25. Batch API guide, OpenAI. https://developers.openai.com/api/docs/guides/batch (read 23 Dec 2026)

S26. Rate limits, Claude docs, Anthropic. https://platform.claude.com/docs/en/api/rate-limits.md (read 23 Dec 2026)

S27. Prompt caching, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/prompt-caching.md (read 23 Dec 2026)

S28. Prompt caching guide, OpenAI. https://developers.openai.com/api/docs/guides/prompt-caching (read 23 Dec 2026)

S29. Context caching, Google AI Studio. https://aistudio.google.com/docs/caching (read 23 Dec 2026)

S30. FrugalGPT, Chen, Zaharia and Zou, 2023. https://arxiv.org/abs/2305.05176 (read 23 Dec 2026)

S31. Latency optimization guide, OpenAI. https://developers.openai.com/api/docs/guides/latency-optimization (read 23 Dec 2026)

S32. Forward Deployed Engineer Interview: The Definitive 2026 Guide, Aced (prep site). https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read 23 Dec 2026)

S33. Provisioned throughput, Azure OpenAI in Microsoft Foundry, Microsoft. https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput (read 23 Dec 2026)

S34. Provisioned Throughput overview, Gemini Enterprise Agent Platform, Google Cloud. https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/provisioned-throughput/overview (read 23 Dec 2026)

S35. OpenAI Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/openai-forward-deployed-engineer-interview (read 23 Dec 2026)

S36. Anthropic Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read 23 Dec 2026)

S37. Rate limits guide, OpenAI. https://developers.openai.com/api/docs/guides/rate-limits (read 23 Dec 2026)
