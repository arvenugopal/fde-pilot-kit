# Cost, latency and model routing

After this chapter you can compute the token cost of an AI feature per request, per 1,000 requests and per month. You can split a latency target into a budget for each step. You can choose between an exact cache, a semantic cache and the provider's prompt cache. And you can design a router, a cascade and a gateway, with fallbacks. In the lab you build the cost functions, a cache, a router and a cascade, and check them with tests.

::: {.added title="Start here"}
**In plain words:** Every model call costs money and time. You can lower both by sending easy questions to a cheap model, reusing answers, and caching the part of the prompt that never changes. This chapter turns that into formulas and code. The model choice chapter has the vendor prices and the theory of cascades. Here we build and test them.

**Time:** about 30 minutes reading, 30 minutes lab.

**You need:** Python 3.10+ and pytest. No API key.

**Lab:** `handbook/labs/14b-routing/`
:::

## The idea

A pilot with ten users costs almost nothing. Then the customer rolls it out to 5,000 staff, and the first monthly bill arrives. If nobody did the maths before, this is a bad meeting.

As an FDE, you are expected to know the bill **before** it arrives. You also need to explain the levers: which change saves how much, and what it costs in quality or speed. Customers trust a number with its assumptions more than a promise.

Three ideas carry this chapter:

1. **Cost is tokens times price.** Count input and output tokens separately. Output is usually several times more expensive per token.
2. **Latency is a sum of steps.** Write a budget for each step. Then you know where to save time.
3. **Not every request needs the best model.** Route easy work to a cheap model, and keep the expensive one for hard work.

All prices in this chapter and its lab are **invented examples**. They are round numbers, to make the maths easy. Real prices change often. Check the provider's pricing page before you quote a number to a customer.

::: say
"Before we roll out, let me show you the cost per request, per thousand and per month, with the assumptions on one slide. Then we can see which lever matters: shorter prompts, caching, or a cheaper model for the easy questions."
:::

## Token cost maths

The base formula has two parts:

```text
cost = input tokens  x input price  / 1,000,000
     + output tokens x output price / 1,000,000
```

Prices are usually given in dollars per million tokens. Here is the lab's version:

```{.python include="labs/14b-routing/solution.py" region="cost"}
```

A worked example with the "medium" model of the lab (invented: 1 dollar per million input tokens, 4 dollars per million output tokens). One request has 3,000 input tokens and 400 output tokens.

```text
input:   3,000 x 1 / 1,000,000 = 0.0030
output:    400 x 4 / 1,000,000 = 0.0016
one request                    = 0.0046 dollars
per 1,000 requests             = 4.60 dollars
per month, 20,000 a day x 30   = 2,760 dollars
```

Look at the split. The output has only 400 tokens, but it costs more than half as much as 3,000 input tokens. So "please answer briefly" is a real saving. Asking for a JSON object instead of a long text answer is another.

### Where the tokens come from

Customers usually underestimate the input. A RAG prompt is not just the question. Count everything:

| Part | Example tokens | Changes per request? |
|---|---|---|
| System prompt and rules | 800 | No |
| Tool definitions | 700 | No |
| Retrieved passages, 5 x 200 | 1,000 | Yes |
| Chat history | 400 | Grows |
| The question | 100 | Yes |
| **Total input** | **3,000** | |

Two rows do not change between requests: rules and tools. Together they are half the prompt. That is the part a prompt cache can make cheaper.

### Three cost levers, with numbers

The lab's `monthly_cost` adds two of them:

- **Prompt cache.** The provider stores the start of the prompt. Cached input tokens are billed at a fraction of the input price.
- **Answer cache.** Your own system stores whole answers. A hit costs nothing at the provider.

Take the invented prices from above. Assume that 2,500 of the 3,000 input tokens come from the prompt cache, at a tenth of the price:

```text
no cache                                 2,760 dollars a month
2,500 tokens from the prompt cache       1,410 dollars
plus 15% answered from our own cache     1,198 dollars
```

The prompt cache halves the bill here. The answer cache adds another 15%. These numbers depend on our assumptions. In a real project, measure the cache hit rate in the first weeks, then update the estimate.

## The latency budget

A **latency budget** splits the target time into parts, one per step. Say the target for a support chat is 3 seconds until the answer is complete, for 95% of requests. Write it down like this (invented numbers):

| Step | Budget (p95) | Notes |
|---|---|---|
| Network and auth | 100 ms | Client to your API |
| Gateway, limits, cache lookup | 30 ms | A cache hit ends here |
| Rewrite the question | 300 ms | Small model, optional |
| Search and rerank | 250 ms | See the RAG chapter |
| Model: time to first token | 600 ms | Grows with prompt length |
| Model: writing 150 tokens | 1,500 ms | 10 ms per token |
| Output check | 150 ms | Guardrails, JSON check |
| Spare | 70 ms | For bad days |
| **Total** | **3,000 ms** | |

Now the budget tells you where to look. Writing the answer takes half the time. So the biggest levers are fewer output tokens and a faster model, not a faster database. Streaming helps too, because the user starts reading after about one second.

Two rules make a budget useful:

1. **Measure each step.** The tracing chapter shows how. Without spans per step, the budget is only a wish.
2. **Percentiles do not add up.** The p95 of the total is usually less than the sum of the p95 of each step. Not every step is slow at once. Use the sum as a safe upper limit, and measure the real total.

::: mistake
Teams add a "question rewrite" call, a rerank and a second check, each with good intentions. Each adds 200 to 500 ms. Six months later the answer takes 6 seconds. Give every new step a budget line before it goes in.
:::

## Caching

There are three kinds of cache. They work at different places and have different risks.

| Cache | What is stored | Hit when | Main risk |
|---|---|---|---|
| **Exact answer cache** | Full answers, in your system | The same normalised question, same context | A stale or wrong answer is repeated |
| **Semantic answer cache** | Full answers, found by meaning | A similar question | A different question gets the wrong answer |
| **Provider prompt cache** | The provider's work on the prompt start | The prompt starts with the same tokens | Low hit rate if the start changes |

### The exact cache and its key

An exact cache is a dictionary with a size limit. When it is full, it drops the entry that was used least recently. This rule is called **LRU** (least recently used). The lab builds one:

```{.python include="labs/14b-routing/solution.py" region="cache"}
```

The hard part is the **key**. Everything that can change the answer must be in it:

- the model name
- the prompt version
- the **access scope**: which documents this user may read
- the question, normalised (lower case, single spaces)

The access scope is the one people forget. Two users ask "What is the bonus policy?" A manager may read the full HR document. A new employee may not. If the key has no scope, the employee gets the manager's answer from the cache. That is a data leak through a cache (see the chapter on security, privacy and law).

Also give every entry a **time to live** (TTL): a maximum age. And clear the cache when a source document changes, or when you release a new prompt version. The version in the key does this for prompts automatically.

### The semantic cache

A **semantic cache** compares the meaning of questions with embeddings. "When are you open?" can then hit the cached answer to "What are your opening hours?". Azure API Management offers this as a gateway policy. It reuses completions for prompts with a similar meaning, and keeps them in an external cache such as Azure Managed Redis [S4].

Use it with care. "Cancel order 17" and "cancel order 71" are very similar in meaning, but need different answers. Good uses are general questions with general answers, such as opening hours or a public FAQ. Never use it for questions about one user's data. Set a high similarity threshold, and test it with pairs of questions that look alike but are different.

### The provider's prompt cache

The provider stores its work for the start of a prompt. A later request with the same start is cheaper and starts faster. The model choice chapter compares the vendors. Here is how to use one well, with Anthropic's Claude API as the example.

You mark the cache point with `cache_control`. The default lifetime is 5 minutes, and a 1-hour option costs more [S1]. A 5-minute cache write costs 1.25 times the base input price, a 1-hour write 2 times. A cache read costs 0.1 times by default, and some models have lower read prices [S1].

The response tells you what happened. The `usage` part has three fields: `cache_creation_input_tokens` (written to the cache), `cache_read_input_tokens` (read from it) and `input_tokens` (not cached) [S1]. The total input is the sum of the three [S1]. If both cache fields are 0, nothing was cached. A prompt below the minimum length is processed without caching, and no error is returned [S1].

So **log these fields** for every call. Then compute the real hit rate:

```text
hit rate = cache_read_input_tokens / total input tokens
```

If it is much lower than you planned, look at the start of the prompt. A timestamp, a user name or tools in a random order at the top will break the cache on every request.

## Routing, cascades and gateways

### Three ways to route

A **router** picks a model for each request. There are three common kinds:

| Kind | How it decides | Good | Weak |
|---|---|---|---|
| **Rules** | Fixed rules: task type, customer tier, length | Simple, clear, testable | Does not see how hard the question is |
| **Classifier** | A small model predicts how hard the request is | Adapts to the question | Needs training data and checks |
| **Cascade** | Try the cheap model; escalate if it is not confident | No training needed | Hard requests pay for two calls |

The lab's `route` is a rules router with three limits. Each task declares the quality it needs and the time it may take. The router picks the cheapest model that meets both and fits the budget:

```{.python include="labs/14b-routing/solution.py" region="route"}
```

The "quality" of each model is the share of **your** evaluation set it passed, not a public benchmark score. Measure it per task type (see the evaluation chapter). A model can be fine for FAQ answers and weak at contract checks.

Note the case where nothing fits. A contract check in a live chat needs high quality **and** low latency. In the lab, no model has both. The router returns `None`. That is the right answer: it is a question for the customer, not for code. Options: let the user wait longer, answer in the background and send an email, or accept lower quality with a human review.

### The cascade

A **cascade** asks the cheap model first. If its confidence is below a threshold, the next model tries:

```{.python include="labs/14b-routing/solution.py" region="cascade"}
```

In the lab, eight of ten questions are easy. The small model is confident on those, so they cost 0.0005 dollars each. Two are hard. They go to the small model and then to the large one, so they cost 0.0235 each. Ten questions cost 0.051 dollars with the cascade and 0.23 with the large model alone.

The confidence signal is the weak point. A model's own "I am 90% sure" is often not reliable. Better signals are a check you can run in code: valid JSON, an answer that cites a source, a number that matches the database. The model choice chapter shows how wrong checks change the cost and the error rate.

### Fallback

A **fallback** is a second model for when the first one fails: timeout, rate limit or outage. It is about reliability, not cost. LiteLLM, an open-source gateway, configures this as a mapping from one model name to an ordered list of backups [S2]. It retries the same model first (`num_retries`), then moves to the backups. It can also take a failing deployment out of rotation for a while, with `allowed_fails` and `cooldown_time` [S2]. There are separate lists for errors about context length and content policy [S2].

Two warnings about fallbacks. First, the backup must be tested on your evaluation set. A fallback that gives bad answers is worse than a clear error message. Second, the backup must meet the same data rules. A Singapore bank may only use models in an allowed region. A fallback to another region breaks that rule silently.

### Gateways

A **gateway** is one service between your apps and all model providers. Every call goes through it. That gives you one place for:

- API keys, so the apps never hold them
- limits on tokens per minute, per team or per customer
- logs and token metrics
- caching, routing and fallbacks

Each cloud has its own option. Azure API Management has AI gateway policies. They include token limits per consumer and token metrics sent to Azure Monitor. They also offer a semantic cache, load balancing across backends, a circuit breaker and content safety checks [S4]. Amazon Bedrock has **intelligent prompt routing**. It predicts response quality per request and routes between two models of the same family [S3]. You set a **response quality difference**, so the router uses the stronger model only if it is predicted to be clearly better [S3]. AWS notes that it is optimised for English prompts only [S3].

| Option | Kind | Fits when |
|---|---|---|
| LiteLLM | Open source, self-hosted | Several providers, your own rules, any cloud |
| Azure API Management AI gateway | Managed, Azure | The customer runs on Azure and already uses API Management |
| Bedrock intelligent prompt routing | Managed, AWS | Two models of one family on Bedrock, English prompts |
| Your own small service | Code | One provider, simple rules, full control |

::: say
"I put a gateway between the apps and the models. It holds the keys, counts tokens per team, applies the cache and handles fallbacks. The apps then call one internal endpoint, and we can change the model behind it without touching them."
:::

## Lab: Cost, cache, router and cascade

All commands run from the repo root, `fde-pilot-kit/`.

**1. Run the worked example.**

```bash
python3 handbook/labs/14b-routing/solution.py
```

```text
One request, medium model: $0.0046
Per 1,000 requests: $4.60
Month, 20,000 requests a day: $2,760
  with 2,500 tokens from the prompt cache: $1,410
  plus 15% answered from our own cache: $1,198

Routing (budget $0.03 per request):
  FAQ, fast                  -> small
  Email draft                -> medium
  Contract check             -> large
  Contract check, live chat  -> none

Cascade (threshold 0.8):
  Opening hours?       -> small, tried ['small'], $0.0005
  Check this contract  -> large, tried ['small', 'large'], $0.0235
  10 questions: $0.0510 with the cascade, $0.2300 with large only

Cache: 1 hits, 4 misses
```

Check the cost lines against the hand calculation above. Then look at the cache line. The script asks five questions with a cache of size 2. "Opening hours?" and "opening  HOURS?" give the same key, so the second one is a hit. Then two new questions push "Opening hours?" out. When it comes again, it is a miss. A cache that is too small for the traffic gives few hits.

**2. Run the tests on your starter.** Four parts are `TODO`: `cost_per_request`, `LRUCache.get`, `route` and `cascade`.

```bash
python3 -m pytest handbook/labs/14b-routing | tail -1
```

```text
10 failed, 1 passed in 0.06s
```

Every failure is a `NotImplementedError` with a hint. Write `cost_per_request` first, because `monthly_cost` and `route` use it.

**3. Write the four parts** in `handbook/labs/14b-routing/starter.py`. Run the tests after each one.

**4. Check the worked answer.**

```bash
LAB=solution python3 -m pytest handbook/labs/14b-routing | tail -1
```

```text
11 passed in 0.01s
```

**5. Change the budget.** In `main`, set the routing budget back to `0.02`. Run step 1 again. Now the contract check also gets `none`, because the large model costs 0.023 dollars per request. Decide what the customer should do: pay more, wait longer, or accept the medium model with a human review.

**6. Plan a real month.** You can call `monthly_cost` from the command line. Here are the numbers of the practice question below. It has 50,000 requests a day, 4,000 tokens in and 600 out, at invented prices of 2 and 8 dollars. The second line uses the prompt cache for 2,500 tokens.

```bash
PYTHONPATH=handbook/labs/14b-routing python3 -c "
from solution import monthly_cost
print(round(monthly_cost(50_000, 4000, 600, 2.0, 8.0)))
print(round(monthly_cost(50_000, 4000, 600, 2.0, 8.0,
                         cached_in_tokens=2500)))"
```

```text
19200
12450
```

Now put in your own customer's numbers and the real prices from the provider's page. Write the assumptions next to the result.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| The monthly cost is 1,000 times too high | Prices per million used as prices per thousand | Divide by 1,000,000, and write the unit next to every price |
| The monthly cost is far too low | Output tokens left out, or the system prompt not counted | Count all parts of the prompt, and output separately |
| The cache never hits | The key includes a timestamp or a request ID | Keep only what changes the answer in the key |
| One user sees another team's answer | The cache key has no access scope | Add the user's access scope to the key |
| `cache_read_input_tokens` is always 0 | The prompt is below the minimum, or its start changes | Put fixed parts first; check the minimum length for your model |
| The router always picks the large model | Quality numbers come from a public benchmark, or the needs are set too high | Measure quality per task on your own set; review the needs with the customer |
| The cascade costs more than the large model alone | Most questions are hard, so they pay for two calls | Use a rules router for known hard tasks, and the cascade only for mixed traffic |

## In the interview

::: say
"I write the cost as tokens times price, input and output separately, with the assumptions next to it. Then per request, per thousand and per month. The first question is always: how many tokens are in the prompt, including system prompt, tools and retrieved text?"
:::

::: say
"An answer cache key must contain everything that changes the answer: model, prompt version, the user's access scope and the normalised question. Without the scope, the cache becomes a way to leak data between users."
:::

::: say
"A router fails in a useful way when nothing fits. If a task needs top quality in under a second, and no model does both, that is a product decision for the customer. I bring the options, not a silent compromise."
:::

::: {.practice title="Cut the bill by half"}
A logistics company in Malaysia (invented) runs an assistant with 50,000 requests a day. Each request has 4,000 input tokens and 600 output tokens. The model costs (invented) 2 dollars per million input tokens and 8 dollars per million output tokens. Compute the monthly cost for 30 days. Then suggest two changes that together cut it by about half, with numbers.
:::

::: answer
One request: 4,000 x 2 / 1,000,000 + 600 x 8 / 1,000,000 = 0.008 + 0.0048 = 0.0128 dollars. A month: 50,000 x 30 x 0.0128 = 19,200 dollars. Change one: put the 2,500 fixed tokens (rules and tools) first and use the prompt cache. At a tenth of the price, the input part drops from 0.008 to 0.0035. That is 1,500 x 2 / 1,000,000 + 2,500 x 0.2 / 1,000,000. Change two: ask for shorter answers, 300 tokens instead of 600, so output drops to 0.0024. One request then costs 0.0059 dollars, and the month 8,850 dollars. That is a cut of 54%. Both changes need a check on the evaluation set, because shorter answers can lose content.
:::

## Check yourself

1. One request has 2,000 input and 500 output tokens. Input costs 3 dollars and output 15 dollars per million (invented). What does it cost?

::: answer
2,000 x 3 / 1,000,000 + 500 x 15 / 1,000,000 = 0.006 + 0.0075 = 0.0135 dollars.
:::

2. Why must the access scope be part of an answer cache key?

::: answer
Otherwise a user can get a cached answer that was built from documents they may not read.
:::

3. Which response fields tell you whether Claude's prompt cache worked?

::: answer
`cache_creation_input_tokens` and `cache_read_input_tokens` in `usage`. If both are 0, nothing was cached.
:::

4. What is the difference between a cascade and a fallback?

::: answer
A cascade saves cost: it tries a cheap model first and escalates when it is not confident. A fallback adds reliability: it switches to another model when the first one fails.
:::

5. In the latency budget above, which step is the best place to save time, and why?

::: answer
Writing the answer, because it takes half of the budget. Fewer output tokens or a faster model save the most.
:::

6. Why is the sum of the p95 of each step not the p95 of the total?

::: answer
Not every step is slow in the same request. So the real p95 of the total is usually lower than the sum. The sum is a safe upper limit.
:::

## Sources

S1. Prompt caching, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/prompt-caching (read 24 Dec 2026)
S2. Fallbacks (provider failover), LiteLLM docs. https://docs.litellm.ai/docs/proxy/reliability (read 24 Dec 2026, stored copy from 23 Dec 2026)
S3. Understanding intelligent prompt routing in Amazon Bedrock, Amazon Bedrock user guide. https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-routing.html (read 24 Dec 2026, stored copy from 21 Dec 2026)
S4. Overview of generative AI gateway capabilities in Azure API Management, Microsoft Learn. https://learn.microsoft.com/azure/api-management/genai-gateway-capabilities (read 24 Dec 2026, stored copy from 20 Dec 2026)
