# Tracing and observability for AI apps

After this chapter you can instrument an AI pipeline with traces and spans, using the standard OpenTelemetry names. You can decide what to log and what never to log. You can choose a sampling rule, read p50, p95 and p99 correctly, and design a dashboard and alerts. You also build a small tracer, run it on a fake RAG pipeline and mask personal data before it reaches a log.

::: {.added title="Start here"}
**In plain words:** A trace is the story of one request, step by step, with times and facts. With traces you can say why a request was slow, expensive or wrong. This chapter goes beyond the basics in the chapter on running AI in production. It covers the standard field names, safe logging, sampling and percentiles. The lab runs without any cloud account.

**Time:** about 35 minutes reading, 30 minutes lab.

**You need:** Python 3.10+ and pytest. No cloud account.

**Lab:** `handbook/labs/14a-tracing/`
:::

## The idea

An AI request is rarely one call. A RAG answer has a search, maybe a rerank, a model call and a check. An agent has many model calls and tool calls. When the customer says "it was slow this morning", you need to know which step was slow. When they say "the answer was wrong", you need to see what the search returned.

**Observability** means you can answer such questions from the data the system already sends. You do not need to add new logs and wait for the problem to come back. Three kinds of data help:

| Kind | What it is | Example question |
|---|---|---|
| **Traces** | The steps of one request, with times | Why did this request take 9 seconds? |
| **Metrics** | Numbers over time, already added up | Is p95 latency higher than yesterday? |
| **Logs** | Text lines about events | Which error did the model API return? |

For an FDE, traces are the most useful of the three. They show the customer what the system did, in a picture they understand. They also protect you. When a model provider is slow, a trace proves that the time was spent waiting for their API, not in your code.

::: say
"I want every request to produce one trace: search, model calls, tool calls, with the model name, tokens and time on each step. Then a slow or wrong answer becomes a lookup, not a guessing game."
:::

## Traces, spans and attributes

A quick reminder of the words. A **trace** is one request. It is made of **spans**. A span is one step, with a start time, an end time and a name. Spans form a tree: each span except the first has a **parent**. All spans of one trace share a **trace ID**. Each span has its own **span ID**.

```text
rag.request                    648 ms    (root span, no parent)
  retrieve                      64 ms    (child)
  chat fake-8b                 584 ms    (child)
```

An **attribute** is a key and a value on a span, such as `gen_ai.request.model = fake-8b`. Attributes make spans searchable. "Show me all spans with model X that took more than 2 seconds" is a query on attributes.

A span also has a **status**: OK or error. When a step fails, mark the span as an error and add the error type. In the lab, the tracer does this when an exception leaves a span.

### The OpenTelemetry GenAI conventions

**OpenTelemetry** (OTel) is the open standard for traces, metrics and logs. Its **semantic conventions** are agreed names for attributes, so that every tool reads the same fields. For AI calls, the names start with `gen_ai.`.

These conventions moved out of the main OpenTelemetry site. The old page now says they live in their own repository, `semantic-conventions-genai` [S2]. The span page there marks the inference span and its attributes as **Development**. That means the names can still change [S1]. So keep all names in one place in your code.

The page names these attributes for a model call, with a level for each [S1]:

| Attribute | Level | Example |
|---|---|---|
| `gen_ai.operation.name` | Required | `chat` |
| `gen_ai.provider.name` | Required | `aws.bedrock`, or `fake` in our lab |
| `gen_ai.request.model` | Conditionally required (if available) | `fake-8b` |
| `gen_ai.response.model` | Recommended | `fake-8b-2026-12` |
| `gen_ai.usage.input_tokens` | Recommended | 916 |
| `gen_ai.usage.output_tokens` | Recommended | 68 |
| `gen_ai.response.finish_reasons` | Recommended | `["stop"]` |
| `gen_ai.request.temperature` | Recommended | 0.2 |
| `gen_ai.input.messages` | Opt-in | the prompt text |
| `gen_ai.output.messages` | Opt-in | the answer text |

The span name should be the operation and the model, for example `chat fake-8b` [S1]. Our lab follows that rule.

Look at the difference between `request.model` and `response.model`. You ask for an alias, such as "latest". The provider answers with a concrete version. Log both. When answers change overnight, the response model often shows why.

### Which spans to create

Create a span for every step that can be slow, can fail or costs money. For a RAG app:

| Span | Useful attributes |
|---|---|
| Root: the whole request | release name, prompt version, customer, user pseudonym |
| Rewrite the question | model, tokens |
| Retrieve | index name, top k, number of hits, filter used |
| Rerank | model, candidates in, candidates out |
| Model call | the `gen_ai.*` fields above |
| Check the answer | passed or failed, which check |

A **user pseudonym** is a stand-in for the real user ID, such as a keyed hash. Do not create a span for every tiny function. Too many spans make traces hard to read and expensive to store.

### One trace across several services

A real request often crosses services. The chat app calls your RAG service, which calls a model gateway. Each service makes its own spans. To join them into one trace, the trace ID must travel with the request.

The W3C Trace Context standard defines an HTTP header for this, `traceparent` [S9]. Its value has four parts, separated by dashes: a version, a 32-character trace ID, a 16-character parent span ID and flags [S9]. A second header, `tracestate`, carries vendor data. OpenTelemetry libraries read and write these headers for you. Your job is to check that every hop passes them on: load balancers, API gateways and message queues. One service that drops the header cuts the trace in two.

### From a trace to a test case

Traces are also the best source of new test cases. Put the trace ID into the answer that the user sees, for example in a hidden field next to the thumbs buttons. When a user clicks thumbs down, store the trace ID with the feedback. A reviewer can then open the trace, see the search results and the model call, and decide what went wrong. If the case is a real failure, it goes into the evaluation set (see the evaluation chapter). So each bad answer makes the next release better.

## What to log, and what never to log

The span page has a clear rule about content. Model instructions, user messages and model outputs should not be captured by default. Instrumentations should offer an option to opt in [S1]. Microsoft's Foundry guide shows such an option: you set `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true` to turn content capture on [S7]. Google's guide for AI agents describes another pattern. Prompts and responses are not attached to the trace. They are stored in a Cloud Storage bucket instead [S6]. It also advises against storing prompts in Cloud Logging [S6].

So the default is: **metadata in the trace, content somewhere else or nowhere**. Here is a practical list:

| Log always | Log with care | Never log |
|---|---|---|
| Model names, tokens, times | Prompt and answer text, only in a protected store with a delete date | Passwords, API keys, tokens, cookies |
| Status, error type, retries | Retrieved document IDs (not their text) | Card numbers, bank accounts |
| Prompt version, release name | User feedback comments | Government ID numbers, such as NRIC |
| Tool name and duration | Tool inputs, after masking | Authorization headers |
| Cost per request | A user pseudonym | Health data, unless the customer's rules allow it |

Even metadata can carry personal data by accident. A user types their email into the question, and your code puts the question into an attribute. So mask before you export. The lab does this with three patterns: emails, phone numbers in Singapore and Malaysia, and IDs that look like a Singapore NRIC or FIN. It also replaces the content fields with "[not logged]":

```{.python include="labs/14a-tracing/solution.py" region="redact"}
```

Two warnings. First, patterns miss things. A name or an address has no fixed shape. Masking is a safety net, not a licence to log everything. Second, mask in your own process, before the data leaves. Once a log line is in a vendor's system, deleting it is slow and sometimes impossible. The guardrails chapter has a stronger masking function, with card checks.

::: mistake
A team logs the full prompt "just for the pilot". The pilot becomes production, and nobody removes the line. Six months later, the logs hold thousands of customer emails and NRIC numbers. Turn content capture off by default, and put a delete date on every store that has content.
:::

## Sampling

A busy app makes millions of spans per day. Storing all of them costs money. **Sampling** means you keep only some traces.

| Kind | How it decides | Good | Bad |
|---|---|---|---|
| **Head sampling** | At the start of the request, for example 10% at random | Simple and cheap | You may drop the one slow trace you needed |
| **Tail sampling** | After the request ends, by looking at the whole trace | Can keep all errors and slow ones | Needs a collector that holds traces for a while |

For AI apps, tail sampling is worth the effort. The interesting traces are rare: errors, timeouts, very slow or very expensive requests. Keep all of those, plus a fixed share of normal ones.

The lab's rule keeps every error, every trace over 2 seconds, and 10% of the rest:

```{.python include="labs/14a-tracing/solution.py" region="sampling"}
```

The share uses a hash of the trace ID, not a random number. So the same trace always gets the same decision. This matters when two services decide separately: both keep the same traces.

One more rule: compute metrics **before** sampling. If you count requests from sampled traces only, your numbers are 10% of the truth. Most tools count metrics separately from traces for this reason.

## Percentiles, dashboards and alerts

### Why the mean lies

The **mean** (average) of latencies hides the slow tail. Say 95 requests take 100 ms and 5 take 5,000 ms. The mean is 345 ms. No single user had 345 ms. Most had 100 ms, and some had a terrible 5 seconds.

A **percentile** says: p% of requests were this fast or faster. **p50** is the median: half are faster. **p95** means 95% are faster, and 5% are slower. **p99** shows the worst 1%.

There are several ways to compute a percentile. The lab uses the **nearest-rank** method. Sort the values. The rank is p/100 times the count, rounded up. Take the value at that rank.

```{.python include="labs/14a-tracing/solution.py" region="percentile"}
```

A hand example with 10 values, 1 to 10: p50 has rank 0.5 x 10 = 5, so the value is 5. p95 has rank 9.5, rounded up to 10, so the value is 10.

Two traps. First, a p99 needs enough data. With 100 requests, p99 is decided by the two slowest requests. With 20 requests it is just the maximum. So do not alert on p99 over five minutes of low traffic. Second, never average percentiles. The p95 of today is not the mean of the hourly p95 values. Compute it from all values, or from a histogram (counts in buckets of time).

### What goes on the dashboard

A good AI dashboard has four rows. Each row answers one question.

| Row | Panels | Question |
|---|---|---|
| Traffic and errors | Requests per minute, error rate, refusals | Is it used, and does it work? |
| Speed | p50 and p95 of total time, time to first token, per step | Is it fast enough, and which step is slow? |
| Cost | Tokens in and out, cost per request, cost per day | Is the bill normal? |
| Quality | Share of answers with a source, thumbs down, "talk to a human" clicks | Do users trust it? |

Split every panel by model and by release. When a new prompt version goes live, you want to see its line next to the old one.

### Alerts

An **alert** wakes a person or opens a ticket. Alert on symptoms that users feel, and give each alert a time window. Examples:

| Alert | Rule (example) | Action |
|---|---|---|
| Errors | Error rate above 2% for 10 minutes | Page the on-call person |
| Speed | p95 above the agreed target for 15 minutes | Page in working hours |
| Cost | Cost today above twice the 7-day average | Ticket, and a message to the owner |
| Quality | Thumbs down above 15% over a day | Ticket for the next review |

The chapter on running AI in production explains error budgets and burn rates. Use those for the error and speed alerts, so that a short spike does not wake anybody at night.

## Tools

You can send OpenTelemetry data to many tools. Pick one the customer already runs, if it fits. A new tool is one more system to secure and pay for.

| Tool | Kind | What it offers |
|---|---|---|
| **Langfuse** | Open source, self-host or cloud | Tracing based on OpenTelemetry, plus prompt management and evaluation [S3] |
| **Arize Phoenix** | Open source, runs locally or in a container | A collector and UI that receive spans over OTLP; works with OpenInference instrumentors [S4] |
| **Amazon CloudWatch** | AWS | Generative AI observability: model invocation views, Bedrock AgentCore agent metrics and end-to-end prompt tracing, using the ADOT SDK [S5] |
| **Google Cloud Trace** | Google Cloud | Spans that follow the OTel GenAI conventions; prompts and responses kept apart in Cloud Storage [S6] |
| **Azure Monitor, Application Insights** | Azure | Foundry tracing with OpenTelemetry; traces stored in a linked Application Insights resource [S7] |
| **OCI Application Performance Monitoring** | Oracle Cloud | Accepts OpenTelemetry spans in OTLP format, sent to the APM domain's upload endpoint with a data key [S8] |

**OTLP** is the OpenTelemetry protocol, the wire format for sending spans. **ADOT** is the AWS Distro for OpenTelemetry. **OpenInference** is a set of instrumentation libraries for LLM frameworks, used with Phoenix [S4].

The key point for the customer: write your code against OpenTelemetry, not against one vendor. Then the same spans can go to Phoenix on a laptop, Langfuse in the pilot and the customer's cloud tool in production. Only the exporter settings change.

::: say
"I instrument with OpenTelemetry and the GenAI names, and keep content out of the trace by default. Where the spans go is a setting. In a bank on Azure they go to Application Insights. On AWS they go to CloudWatch. On a laptop they go to Phoenix."
:::

## Lab: Build a tracer and trace a fake RAG pipeline

All commands run from the repo root, `fde-pilot-kit/`.

**1. Look at the tracer.** It is about 30 lines. A stack remembers the open spans, so a new span knows its parent. A fake clock makes all times exact.

```{.python include="labs/14a-tracing/solution.py" region="tracer"}
```

The production chapter's logger uses a context variable instead of a stack, so it also works with asyncio. For a lab, a stack is easier to read.

**2. Look at the fake pipeline.** It has a root span, a retrieve span and a model span with the GenAI attributes. The time depends on the question length, plus a queue wait.

```{.python include="labs/14a-tracing/solution.py" region="rag"}
```

**3. Run the worked example.** It sends 100 questions and one request that times out.

```bash
python3 handbook/labs/14a-tracing/solution.py
```

```text
101 traces, 303 spans
p50: 635 ms
p95: 842 ms
p99: 2315 ms
mean: 670 ms

Trace of request 2:
rag.request  648 ms
  retrieve  64 ms
  chat fake-8b  584 ms

Redacted attributes of request 2:
  user_question = My email is [EMAIL], where is order 4471?
  rag.sources = 3
  gen_ai.operation.name = chat
  gen_ai.provider.name = fake
  gen_ai.request.model = fake-8b
  gen_ai.input.messages = [not logged]
  gen_ai.response.model = fake-8b-2026-12
  gen_ai.usage.input_tokens = 916
  gen_ai.usage.output_tokens = 68

Trace of the failed request:
rag.request  5046 ms  [ERROR]
  retrieve  46 ms
  chat fake-8b  5000 ms  [ERROR]

Kept 16 of 101 traces at a 10% sample rate
  always kept: 1 error, 2 slow
```

Read it line by line:

- The percentiles use the 100 successful requests. Two of them waited about 1.8 seconds in a full queue. They do not move p50 or p95 much. But p99 jumps to 2.3 seconds, because with 100 values the second slowest decides it.
- The mean (670 ms) is higher than the median (635 ms). The two slow requests pull it up. A dashboard with only the mean would hide them.
- The email in the question is masked, and the prompt field is not logged at all. The order number stays, because it is useful and not personal.
- The failed trace shows exactly where the 5 seconds went: the model call. The error status is on the model span and on the root span.
- Sampling kept the error, both slow traces, and 13 of the 98 normal ones.

**4. Run the tests on your starter.** Three functions are `TODO`: `percentile`, `trace_tree` and `redact`.

```bash
python3 -m pytest handbook/labs/14a-tracing | tail -1
```

```text
7 failed, 5 passed in 0.06s
```

Each failure is a `NotImplementedError` with a hint. The five passing tests check the tracer and the pipeline, which are already written.

**5. Write the three functions** in `handbook/labs/14a-tracing/starter.py`. For `trace_tree`, group the spans by `parent_id` first. Then walk from the root, whose parent is `None`. The worked answer:

```{.python include="labs/14a-tracing/solution.py" region="tree"}
```

**6. Check the worked answer.**

```bash
LAB=solution python3 -m pytest handbook/labs/14a-tracing | tail -1
```

```text
12 passed in 0.02s
```

**7. Try a change.** In `solution.py`, raise the share of slow requests from `0.04` to `0.10` and run step 3 again. Watch p95 and p99. Then change the sample rate from `0.10` to `0.01`. How many traces are kept now, and which ones?

**8. Optional: see real spans in Phoenix.** If you want a real UI, Phoenix can run on your laptop. Install it in a separate virtual environment, because it is not in the book's package list. Then start it with `phoenix serve` and send spans to it over OTLP [S4]. This step needs extra packages and network access, so the book does not show its output.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| Every span is its own trace | The parent was not passed on, for example in a thread pool | Use one tracer with a stack or context variable; copy the context into threads |
| p99 equals the maximum | Too few values; with 20 requests the rank rounds up to the last one | Look at p99 only over enough requests, or use p95 |
| Your percentile is one value too high or too low | You used `round` or `int` instead of rounding up | Rank = ceil(p / 100 x n), then index rank - 1 |
| An email still shows in the logs | It was in an attribute that you never pass to `redact` | Redact all attributes in one place, at export |
| Request counts on the dashboard are 10 times too low | Metrics were computed from sampled traces | Count metrics before sampling |
| Token totals are double the bill | Agent spans and model spans both carry tokens | Sum tokens from model spans only |
| The trace shows `request.model = latest` only | The response model was not recorded | Log `gen_ai.response.model` from the API answer |

## In the interview

::: say
"I never report the mean latency alone. I show p50 for the normal user and p95 for the unhappy ones. p99 I only trust with enough traffic, because with a hundred requests it is decided by two of them."
:::

::: say
"By default my traces hold names, tokens, times and status, but no prompt text. If the customer wants content for debugging, it goes to a separate store. That store has access control and a delete date, and holds only a sample."
:::

::: say
"I use tail sampling. Every error and every slow or expensive trace is kept. Normal traces are kept at a fixed rate, decided by a hash of the trace ID, so all services agree."
:::

::: {.practice title="The answer was slow, but only for some users"}
A Malaysian telco (invented) says the assistant is slow for some users in the afternoon. The dashboard shows p50 at 1.1 seconds all day. What do you look at, and in which order?
:::

::: answer
First p95 and p99 over the day, split by hour. The median can stay flat while the tail grows. Then I split the slow traces by attribute: model, release, region, customer group and prompt length. Next I open a few slow traces and see which span takes the time: the queue, the search, the model or a tool. If the model span is slow and the queue time is high, we may hit a limit in the afternoon peak. That can be the provider's rate limit or our own GPU capacity. If the search is slow, it may be one large tenant. I check whether the slow traces were kept, which tail sampling makes sure of. Then I fix that one step and watch p95 again.
:::

## Check yourself

1. What is the difference between `gen_ai.request.model` and `gen_ai.response.model`?

::: answer
The request model is what you asked for, possibly an alias. The response model is the version that the provider says it actually used.
:::

2. Compute p50 and p90 of these values with the nearest-rank method: 4, 8, 15, 16, 23, 42, 7, 9, 11, 30.

::: answer
Sorted: 4, 7, 8, 9, 11, 15, 16, 23, 30, 42. p50: rank 5, value 11. p90: rank 9, value 30.
:::

3. Why should prompt text not be in the trace by default?

::: answer
Prompts often hold personal and confidential data. Traces are read by many people and kept for a long time. The convention says content is opt-in for this reason.
:::

4. What is the advantage of tail sampling over head sampling?

::: answer
It decides after the request ends, so it can keep every error and every slow or expensive trace.
:::

5. Name two ways to make one codebase send traces to different cloud tools.

::: answer
Instrument with OpenTelemetry and the GenAI names. Then change only the exporter or collector settings, for example OTLP to Phoenix, CloudWatch through ADOT, or Application Insights.
:::

## Sources

S1. Semantic conventions for generative client AI spans, OpenTelemetry semantic-conventions-genai repository (file at commit 2e994c6). https://raw.githubusercontent.com/open-telemetry/semantic-conventions-genai/2e994c6d59a93bb4fc1752c5378eedb9b8e14d6b/docs/gen-ai/gen-ai-spans.md (read 24 Dec 2026, stored copy from 23 Oct 2026)
S2. Semantic conventions for generative client AI spans, OpenTelemetry docs (moved notice). https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
S3. Langfuse documentation, Langfuse. https://langfuse.com/docs (read 24 Dec 2026, stored copy from 23 Dec 2026)
S4. OpenTelemetry and OpenInference, Arize Phoenix docs. https://www.arize.com/docs/phoenix/tracing/concepts-tracing/otel-openinference (read 24 Dec 2026)
S5. Generative AI observability, Amazon CloudWatch user guide. https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/GenAI-observability.html (read 24 Dec 2026, stored copy from 22 Dec 2026)
S6. Observability for AI agent developers, Google Cloud Observability docs. https://docs.cloud.google.com/stackdriver/docs/instrumentation/ai-agent-overview (read 24 Dec 2026, stored copy from 1 Dec 2026)
S7. Trace your application, Microsoft Foundry docs. https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/develop/trace-application (read 24 Dec 2026, stored copy from 15 Dec 2026)
S8. Configure OpenTelemetry and other tracers, OCI Application Performance Monitoring docs. https://docs.oracle.com/iaas/application-performance-monitoring/doc/configure-open-source-tracing-systems.html (read 24 Dec 2026, stored copy from 7 Dec 2026)
S9. Trace Context, W3C Recommendation. https://www.w3.org/TR/trace-context/ (read 24 Dec 2026, stored copy from 24 Dec 2026)
