# Running AI in production

After this chapter you can explain how to keep an AI system healthy after the launch. You can say what you log, which targets you set and what happens when a model or a tool fails. You can lead the first 15 minutes of an incident at a customer. The last part solves seven reported interview questions in full.

::: {.added title="Start here"}
**In plain words:** This chapter is about keeping an AI system healthy after the launch. You learn what to log, how to retry safely, and what to do when a model provider fails.

**Time:** about 40 minutes to read and 20 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch14
python3 agent_demo.py
python3 -m pytest -q test_retry.py
```

**You should see:**

```text
invoke_agent triage                     11830 ms
  retrieval                               310 ms
  chat model-a                           2400 ms  in 6200, out 180, $0.0052
  execute_tool find_customer             5000 ms  TimeoutError
  execute_tool find_customer              620 ms
  chat model-a                           3100 ms  in 7100, out 420, $0.0094
```

The full expected output is in `out_trace.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. The times are made up by the demo, so they are the same on every machine.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. `test_tracelog.py` needs OpenTelemetry, an extra library. Skip it for now.

**Go further:** read "Tracing and observability for AI apps" and "GitOps and native CI/CD on four clouds" in this edition.
:::

## What is different from a normal service

You already know web services. Four things change when a language model is inside.

| Difference | What it means for you |
|---|---|
| Same question, different answer | You cannot test with one exact expected text. You need a set of graded examples |
| Quality can fall in silence | Every call returns status 200, but the answers are worse. Normal monitoring sees nothing |
| The model belongs to someone else | It can change, slow down or be switched off by the provider |
| Every request costs real money | A small bug in a loop can cost more than your servers |

The second and third points are not theory. In August and September 2025, three infrastructure bugs made some Claude answers worse. Anthropic wrote openly about it. At first, one bug touched only about 0.8% of the requests to one model. Users reported the problem, but the company's own evaluations did not show it [S1]. In April 2025, OpenAI rolled back a GPT-4o update in ChatGPT, because the model had become too flattering [S2].

A provider can also change what is behind a name. Google writes that, since 15 December 2026, API calls to `gemini-4-argon` go automatically to `gemini-4-carbon` [S3]. And models are switched off. Several GPT-4o and GPT-4.1 models leave the OpenAI API on 14 January 2027 [S4]. Anthropic promises at least 60 days' notice for its public models [S5].

::: key
"The service is up" and "the answers are good" are two different facts. Measure both.
:::

## What to log for each request

A **trace** is the full story of one request. It is made of **spans**. A span is one step with a start, an end and some facts, for example one model call or one search. All spans of one request share the same trace ID.

Log these facts:

| Group | Fields |
|---|---|
| Who and when | Trace ID, time, customer, pseudonym of the user |
| Version | Release name, prompt version, requested model, *returned* model |
| Work | Each step: search, model call, tool call, attempt number |
| Result | Status, error type, stop reason, answer checked or not |
| Speed | Time to the first text, total time, waiting time in the queue |
| Money | Input tokens, cached tokens, output tokens, cost |
| Feedback | Thumbs up or down, a human correction, case closed or opened again |

The field "returned model" is the one people forget. In the `gemini-4-argon` example above, the name that you *send* does not tell you which model answers.

Here is the core of a small trace logger. First, the data and the list of fields that we do not keep:

```{.python include="code/ch14/tracelog.py" region="span"}
```

Then the logger. A context variable remembers the current span, so the next span knows its parent. Each request keeps its own value, also with asyncio. The tests check this with 60 parallel requests.

```{.python include="code/ch14/tracelog.py" region="tracer"}
```

One trap: a thread pool starts with an empty context. If you run tools in a pool, the tool spans lose their parent and become separate traces. So hand the context over: `pool.submit(contextvars.copy_context().run, tool, argument)`.

This is a trace from a test with a fake model, fake times and invented prices:

```{.text include="code/ch14/out_trace.txt"}
```

The customer search timed out after 5 seconds, and the second attempt worked. So 5.4 of the 11.8 seconds were lost on one tool, not on the model.

### Use the standard names

Do not build your own logger at a customer. **OpenTelemetry** (OTel) is the open standard for traces, metrics and logs, and many tools can read it. Its names for AI start with `gen_ai.`:

```{.python include="code/ch14/otel_demo.py" region="otel"}
```

These names are not final. In December 2026 they still have the status "Development". They moved to their own repository, and its first release came in November 2026. That release already renamed some fields [S6]. So put the names in one place in your code, and note the version you use.

One rule there prevents a common mistake: do not add up the tokens of all spans. An agent span and its model spans can report the same tokens [S6]. Count the model spans only. Providers also count in different ways. Claude's `input_tokens` leaves out the cached tokens [S7], and OpenAI's field includes them. Turn both into one meaning before you calculate cost.

### Logs contain private data

Prompts and answers are often the most sensitive data of all. The OpenTelemetry guide says that tools should not record them by default. For production with sensitive data, it recommends storing the text in a separate place and keeping only a reference in the trace [S6]. That separate place has its own access rules.

Good defaults for a customer:

- No prompt text in the normal logs. Our logger replaces the standard content fields with "[not logged]". It knows only these names. So never put user text, headers or keys into a field of your own. A list of *allowed* fields is even safer.
- A pseudonym in place of the user name. Use a keyed hash (HMAC). A plain hash of an email address is easy to guess.
- Full text only for a small sample, in a protected store, with a delete date.
- The customer decides about the retention time. Ask their data protection officer (see Chapter 13).

## Targets: SLO and error budget

An **SLI** (service level indicator) is a number you measure. An **SLO** (service level objective) is your target for it. The **error budget** is the part that may fail. If the target is 99.5%, the budget is 0.5%.

For an AI system, set targets for more than "is it up":

| Target | How you measure it | Example |
|---|---|---|
| Answered | Useful response within 30 seconds, no error | 99.5% in 28 days |
| Fast start | First text in under 3 seconds | 95% in 28 days |
| Quality | Share of graded answers that pass | 95% in 28 days |
| Money | Average cost for one solved case | Below an agreed amount |

::: {.example title="An error budget with numbers"}
A system gets 1,200,000 requests in 28 days. The target "answered" is 99.5%. So 6,000 requests may fail.

Now everything is down for 45 minutes. On average there are 29.8 requests per minute, so 1,339 fail. That is 22% of the budget. It hurts, but you can still release.

Later, 2% of the requests fail all the time. The budget allows 0.5%. You burn it 4 times too fast, so a full budget is empty after 7 days. This factor is the **burn rate**.
:::

When do you wake a person? Google's example setup calls someone when the burn rate is 14.4 for one hour, or 6 for six hours. A slow burn over three days only opens a ticket [S8]. So our burn rate of 4 is work for today, and not a call at night.

What do you do when the budget is empty? Agree on this *before* it happens: no risky releases until the service is back inside the target. Google calls this an error budget policy [S9].

Quality needs special care, because you see only a sample. With 400 graded answers in a week and 95% good ones, the uncertainty is about 2.1 points in each direction. So one week cannot prove a fall from 95% to 94%. For fast alarms, use signals that you can count on every request. Examples are invalid JSON, empty answers, answers without a source, refusals and "talk to a human" clicks.

## When the model or a tool does not answer

### Timeouts

A **timeout** is the longest time you wait. Without one, slow calls fill all your workers. The Python SDKs of OpenAI (3.76) and Anthropic (2.25) wait up to 10 minutes for data by default, and they retry twice. Google's Gen AI SDK (3.12) does not retry `generate_content` by default. (I read this in the code of the SDKs in December 2026.) So set your own values.

How do you choose the value? Amazon's advice is to look at the measured times of the service. If you accept that 0.1% of good calls are cut off, take the 99.9th percentile [S10]. A percentile tells you the value that a given share of calls stays below. For a streamed answer, use two timeouts: one for the first text, and one for the pause between two pieces.

### Retries

A **retry** is a second attempt. It helps with short problems. It hurts when the other side is overloaded, because you send even more work. "How do you handle rate limits and retries?" is a reported topic for OpenAI interviews [S11].

| Retry | Do not retry |
|---|---|
| Connection error, timeout, 408 | 400: your request is wrong |
| 429 rate limit, after the time in `Retry-After` | 401, 403: key or rights |
| 500, 502, 503, 504 | 404, 413: wrong name, too large |
| 529 "overloaded" (Claude API) | 429 because the monthly spending cap is reached |

Repeat a call that changes something only if a second run does no harm. The part about idempotent calls below shows how.

The last line is a real trap. When you reach the monthly spending cap of your usage tier, the Claude API also answers 429. This answer has its own error code and no `Retry-After` header. It keeps failing until your access comes back [S12].

The `Retry-After` header holds seconds *or* a date [S13]. Turn it into seconds, and treat a date in the past as zero.

Wait longer after each failure: 0.5, 1, 2, 4 seconds. This is **exponential backoff**. And do not wait exactly this long. Pick a random time between zero and this value. This is **full jitter**. Without it, a thousand clients that failed together come back together. Amazon compared several methods, and full jitter was one of the two best [S14].

The most forgotten part is the **deadline**: one time limit for *all* attempts together.

```{.python include="code/ch14/retry.py" region="retry"}
```

`RetryableError` is our own error for the left side of the table. `RetryPolicy` holds five numbers. Here: 4 attempts, a first wait of 0.5 seconds, a highest wait of 8, 10 seconds for one attempt and 25 for all.

Read three details aloud when you write this in an interview:

- The function gives the call *its* timeout, and this never goes past the deadline.
- `clock`, `sleep` and `rng` are parameters. So the tests are fast and always give the same result.
- Only a `RetryableError` is tried again. A wrong request fails at once.

::: mistake
Retries in three layers: the SDK, your code and the queue. With 3 attempts in each layer, one request can become 27 calls. Choose one layer. If you use your own loop, set the retries of the SDK to 0.
:::

### Circuit breaker

When a service is really down, even good retries waste time. Each user waits for the full deadline. A **circuit breaker** remembers the failures. After some failures in a row it "opens", and new calls fail at once. After a pause it lets exactly one trial call through. If this works, the circuit closes.

```mermaid {caption="Closed: calls go through. Open: calls fail at once. Half open: one trial call."}
flowchart LR
    C["Closed"] -->|"5 failures"| O["Open"]
    O -->|"after 30 s"| H["Half open"]
    H -->|"trial fails"| O
    H -->|"trial works"| C
```

First the part that you use:

```{.python include="code/ch14/breaker.py" region="breaker"}
```

Then the two functions that change the state. A lock protects them, because many threads use one breaker.

```{.python include="code/ch14/breaker.py" region="states"}
```

Say three edge cases aloud. A wrong request (400) must not open the circuit. Two calls must not both become the trial. And an old call that ends late must not close an open circuit.

This breaker counts failures *in a row*. That fits a service that is fully down. It never opens when four of five calls fail and one works. Production libraries often count the failure *rate*, for example more than 50% of at least 20 calls in 30 seconds. Name this limit before the interviewer finds it.

A breaker also has a price. The Amazon article warns that it adds a second mode that is hard to test, and that recovery can take longer [S10]. It prefers a local limit on the retry rate (a token bucket).

### Second model, or an honest answer

A **fallback** is what you do when the first choice fails. The code tries the routes in order. If nothing works, it tells the truth. The deadline belongs to the user's request, so all routes share it.

```{.python include="code/ch14/fallback.py" region="fallback"}
```

Give the first model less than the whole time, for example 13 of 25 seconds. If not, the second model never gets a real chance.

In a test with fake models, the main model is down for ten questions. All ten users get an answer from the second model. The breaker cuts the useless calls from 20 to 4.

A second model is not free. It needs its own prompt test and its own evaluation. It also needs capacity. Anthropic, for example, has *ramp limits*. A sharp rise in traffic can give a 429 even below your normal limit. So it advises you to move heavy traffic between models slowly [S7].

Send 1 or 2% of the normal traffic to the second model all the time. Then you know that it works. But this does not prove that it can take *all* the traffic.

### Tool calls that must not happen twice

An agent creates a ticket. The call times out. Did the ticket system do the work? You do not know. A timeout does not mean that nothing happened [S10]. If you simply retry, the customer may get two tickets.

An operation is **idempotent** when doing it twice has the same effect as doing it once. The usual tool is an **idempotency key**: a unique name for this one step. Version 1 of Stripe's payment API, for example, returns the saved first result when the same key comes again [S15].

This code keeps one database row for each step. A worker takes the step for a limited time, the **lease**. If the worker crashes, another one may take over after the lease.

```{.python include="code/ch14/idempotent.py" region="runner"}
```

Make the key from the run and the step, for example `run-81/step-3`. Do not let the model invent it. If the other system does not know keys, write yours into a reference field and *search* for it. That is the job of `lookup`.

::: warn
This code does not promise "exactly once". Say its limits aloud:

- **The lease must be longer than the timeout of the action.** If not, a second worker starts while the first still works. Both act. Our code can only report it (`LeaseLost`).
- **`lookup` can come too early.** The first call may still run in the other system, and the ticket is not visible yet.
- **All workers need the same clock.** With many machines, use the clock of the database.

Only a system that checks the key *itself* is really safe. If it accepts a key, always send it. Then your table is only the fast path.
:::

The tests cover a lost answer, a crash, 16 workers at once and the first two limits.

### Too much work

When more requests come in than you can serve, waiting lines grow without end. You have three tools:

- **Queue** for work that can wait, such as nightly reports. Give each item a "too late" time and drop old ones. The user has already left.
- **Limit** on open requests per customer, so that one customer cannot block the others.
- **Load shedding:** refuse some work on purpose to save the rest. Decide the order before the bad day. First stop batch jobs. Then skip optional steps. Then use a smaller model. At the end say "busy, try again". Never skip the access check or a safety check.

Google does this with a level of importance on each request [S16].

## Change prompts and models safely

A prompt change is a release, like a code change. The behaviour depends on five things together: prompt, model, tools, search index and settings. So give this *set* one release name, and write the name into every trace.

| Stage | Who sees it | What it finds |
|---|---|---|
| Offline evaluation | Nobody | Known mistakes, on your test set (Chapter 9) |
| Shadow traffic | Nobody. A copy of real requests goes to the new release | Surprises in real input, speed, cost |
| Canary | A few real users, for example 5% | Big problems with real use |
| A/B test | Two groups, often half and half | Which version is better, with numbers |
| Full release | Everybody. The old release stays ready | Slow effects |

In shadow traffic, the tools must not have real effects. Give the shadow agent fake tools. Otherwise it sends real emails.

For a canary, the same user must always get the same release. If not, the user gets confused and your numbers get mixed. A hash of the user ID solves this without a database:

```{.python include="code/ch14/canary.py" region="canary"}
```

The canary is first in the list. So when its share grows from 5% to 20%, the old canary users stay in it. The `salt` is the name of the experiment. A new name gives a new random split. For a rollback, set the share to 0. This is a change in the configuration, not a new build.

::: warn
A canary finds big breaks, not small differences. Take two groups of the same size. To see a fall from 90% to 85% good answers, you need about 683 graded answers in each. For a fall to 88%, you need about 3,839. A 5% canary on 20,000 requests a day, with 2% of them graded, gives 20 graded answers a day. So you wait for weeks, even for the *big* difference.
:::

These sizes use the usual settings: 5% false alarm risk and 80% chance to see a real difference (see Chapter 9).

**Drift** means that the world moves away from what you tested. There are three kinds:

1. **The questions change.** A new product comes out, and users ask about it. *Signal:* more "I do not know", new topics in the logs.
2. **The data changes.** Documents are old, or a table has a new column. *Signal:* age of the index, share of answers with a source.
3. **The model changes.** *Signal:* a fixed set of questions that runs every day, with the same grading.

## Keep the cost under control

Watch the cost for *one solved case*, not only for one million tokens. In our example trace, one agent run costs 0.0146 dollars. With 8,000 runs a day, this is about 3,500 dollars in 30 days.

Set hard limits for each run: steps, tokens, time and money. An agent in a loop will otherwise work all night. Also set an alarm for the daily cost of each customer. Chapter 10 shows how to save.

## An incident at a customer

An **incident** is an unplanned problem that hurts users. The first goal is to *stop the damage*. Finding the deep cause comes later. Google works in this order too [S17].

| Minutes | Do this | Say this |
|---|---|---|
| 0 to 3 | Confirm it is real. Look at the graph and one failed trace | "I have it. I am checking." |
| 3 to 5 | Declare an incident. Open one channel and one document | "I lead. Omar works on the fix. Ina writes the updates." |
| 5 to 10 | Ask: what changed in the last hours? Release, config, provider, data, traffic | "Last change: release 41 at 01:20." |
| 10 to 15 | Reduce the damage: roll back, second model, or switch the feature off | "We roll back now. We expect to know more in 10 minutes." |

Three **roles** are enough. The *incident lead* decides and keeps the overview. In a larger team, the lead should not type commands. The *operations person* is the only one who changes the system. The *communications person* talks to the customer. The roles follow Google's model [S17, S18]. In a small team one person can have two roles, but say who has which.

::: {.script title="Update to the customer"}
**Status:** Since 02:05 the assistant does not answer. **Who is affected:** all users in Germany, about 40 at this hour. **What still works:** the ticket system. Your team can work by hand. **What we do:** we are going back to yesterday's version. **What we do not know yet:** the cause. **Next message:** 02:45, also if nothing is new.
:::

The best sentence there is the time of the next message. Give facts and no guesses.

After the incident you write a **post-mortem**: a report about what happened and what you will change. "Blameless" means that it looks at the system and not for a guilty person. Then people tell the truth [S19].

::: {.example title="Post-mortem template"}
- **Summary:** two sentences that a manager understands.
- **Effect:** from when to when, how many users, which business work, share of the error budget.
- **Timeline:** time, fact, who noticed it. No opinions.
- **Causes:** why it broke, why we did not see it earlier, why the repair took so long.
- **What went well.**
- **Actions:** each with one owner, one date and a way to check it.
:::

"Be more careful" is not an action. "The release stops if fewer than 95% of the test answers are valid JSON" is one.

## Runbook and handover

One day you leave. The customer's team must run the system without you. A **runbook** is a short guide for one alarm. A tired person must be able to follow it at night:

1. **Name of the alarm** and what users see.
2. **First look:** the link to the graph and the query.
3. **Decide:** if A, do this. If B, do that.
4. **Safe action:** exact command, how to undo it, how to check that it worked.
5. **Who to call,** with a name, a phone number and a time.

The handover is finished when *they* did the work while you watched. A good list: a release, a rollback, a key change, a restore and a practice incident.

## Seven reported questions, solved

### 1. The app is slow

::: {.reported title="Diagnose latency"}
A customer says that the LLM app is slow. How do you find the reason? (Listed for OpenAI by several prep sites and named in one anonymous first-person report [S11, S20].)
:::

**First, make "slow" exact.** Is it the first text or the complete answer? Is it all users or one group? Since when? What is the target?

**Second, open the traces of slow requests.** Do not add up the 95th percentiles of the parts. The slow moments of the parts do not happen in the same request. In a simulation with four parts, the sum of the four p95 values was 24.7 seconds. The real p95 of the whole was 19.4 seconds.

**Third, split the time and attack the largest part.** The numbers in this table are invented:

| Step | Before | After | What we changed |
|---|---|---|---|
| Login and gateway | 0.1 s | 0.1 s | nothing |
| Waiting in our queue | 2.4 s | 0.2 s | the limit of open calls was too low |
| Query rewrite by a model | 1.3 s | 0 s | only for follow-up questions |
| Search and rerank | 0.9 s | 0.9 s | nothing |
| Model: first text | 2.6 s | 1.1 s | shorter prompt, cached fixed part |
| Model: writing | 15.0 s | 5.8 s | 350 tokens, not 900 |
| Safety check at the end | 1.9 s | 0 s | runs during the writing |
| **Total** | **24.2 s** | **8.1 s** | |

The largest part is the writing: 62% of the time. The model writes about 60 tokens per second, so shorter answers help most.

The user feels something else. Before, the safety check ran at the end, so nothing could be shown for 24.2 seconds. After the change, the check runs on each sentence. The first token comes after 2.3 seconds. Then the model writes one sentence, and we check it. So the user sees the first text after about 3 seconds. This is a trade-off. For high-risk answers, keep the full check before you show anything.

**Fourth, prove it.** Run the quality evaluation again, because a shorter prompt can hurt.

::: strong
"I would not start with a faster model. I take twenty slow traces and split the time: queue, search, first token, writing, tools. Then I fix the largest part and check that the quality stayed the same. Often the user mostly needs to *see* something early, so streaming is worth a lot."
:::

### 2. A third-party API that times out sometimes

::: {.reported title="A dependency that fails sometimes"}
The customer's third-party API times out sometimes. How do you debug it? (Listed by a prep site, no company [S21].)
:::

"Sometimes" is a pattern that nobody has found yet. So collect facts before you change code.

1. **Measure.** How many calls fail, and *when*? Which endpoint, which size, which server?
2. **Which timeout?** A connect timeout means the network, DNS or a firewall. A read timeout means that the other side is slow.
3. **Look at the exact duration.** If all failures take exactly 10.0 seconds, your own limit cuts them off.
4. **Look at the clock.** Failures at the full hour often mean a scheduled job.
5. **Check your side.** Is the pool of open connections full? Do idle connections die behind a firewall?

An invented example: 412 of 52,000 calls fail, which is 0.79%. Of these, 380 come in the first minutes of an hour, which is 92%. The customer finds an export job that starts every hour, and moves it to the night. Nobody needed a new timeout.

**Protect the users at the same time.** Set a sensible timeout. Retry *reads* with jitter and a deadline. For *writes*, use an idempotency key or look first. Add a breaker, and show an honest message: "Live stock is not available. This number is from 09:00."

**Then talk to the vendor with proof:** times in UTC, 20 request IDs and the share of failures.

::: strong
"I separate two jobs. First I protect the user with a timeout, a careful retry and a fallback. Then I search for the pattern: which endpoint, what time, which duration. For writes, I never retry blindly, because the first call may have worked."
:::

### 3. Two in the morning

::: {.reported title="The 2 a.m. outage"}
The customer's deployment is down at 2 a.m. What do you do? (Listed by a prep site, no company [S21].)
:::

Use the 15-minute table from above and tell it as a story. The people and numbers here are invented.

- **02:07** The alarm says that 98% of the requests fail. I open three failed traces. All of them stop at the model call with 404.
- **02:10** I declare an incident and message the customer's night contact. I say that I lead, and that the next update comes at 02:30.
- **02:12** What changed? We released nothing for five days. The error says that the model does not exist. The provider's page shows that this model was switched off.
- **02:16** The quick way out is the second model. It passed our evaluation last month. I check that the customer's contract allows it. Then I change the configuration.
- **02:21** The error rate goes down. I test five real questions by hand.
- **02:30** Update: "The service works again, with our backup model. Answers can be a little shorter. The full report comes tomorrow at 14:00."

Then the post-mortem asks better questions than "who missed the email?". Why did no check read the switch-off dates? Why is the fallback manual? The actions: a weekly job compares our model names with the provider's list, and the fallback becomes automatic.

::: strong
"I stop the damage first, and I look for the cause second. One person leads, and one person changes the system. The customer hears from me early, with facts and with the time of the next update. The next day I write a blameless report with actions, owners and dates."
:::

If you have no access to production at 2 a.m., say how you prepared. The customer's on-call person has the runbook, and you guide them on the phone.

### 4. "The model is getting worse"

::: {.reported title="The model is getting worse"}
The customer says that the model is "getting worse". How do you investigate? (Listed by a prep site, no company [S21].)
:::

Do not say "our dashboard is green". Your dashboard can be wrong. In the Claude case at the start of this chapter, the problem was real, and it began with 0.8% of the requests. In a system with 40,000 answers a day, 0.8% is 320 bad answers. Nobody may notice them on a graph, but the people who got them do.

1. **Get examples.** Ask for ten bad cases with time and user. Look at the traces. What does "worse" mean: wrong, slower, shorter, another tone?
2. **Draw one time line.** Put on it: our releases, returned model names, index updates, new user groups and the first complaint.
3. **Run the fixed test set again,** on today's system, and compare it with the saved result from the launch.
4. **Cut the data into groups:** language, topic, customer site, release, model. An average hides a problem in a small group.
5. **Decide which cause fits** and test it.

| Possible cause | How to test it |
|---|---|
| We changed something | Run the old release on the bad examples |
| The provider changed something | Same prompt, same settings, fixed test set, compare by date |
| The documents are old | Check the source and the age of the index |
| Users ask new things | Compare the topics of this month with the launch month |
| Expectations grew | Same quality score as before, but new wishes |

::: strong
"I take the complaint seriously, and I make it measurable. I ask for ten examples and I run our fixed test set today. Then I compare: our changes, the provider's model, the documents and the questions. In two days you get a number, a cause and a plan. If the number did not move, I will show you that too, and we add your ten cases to the test set."
:::

### 5. Version, test and roll back prompts

::: {.reported title="Prompts in production"}
How do you version, A/B test and roll back prompts in production? (Listed by a prep site, no company [S21].)
:::

**Version.** Prompts live in Git and get a review. The release package from above gets one name and never changes after that.

**Test.** An automatic check runs the test set for each change. The change is blocked if an important group gets worse, also when the average is better. Then come shadow traffic and a 5% canary. For a real A/B test, choose *one* main number and the group size before you start. Do not stop early because the graph looks nice.

**Roll back.** The share of each release is a configuration value. Set the new one to 0. Practise this once. Three things can break a rollback:

- The old model was switched off. Check the dates.
- The new release wrote data that the old one cannot read, such as a new tool format in saved chats.
- The prompt cache is empty for the old release, so the first minutes are slower and cost more.

**Write the stop rule before the start.** Example: "Go back automatically if valid JSON falls below 98%, or if the error rate doubles for 10 minutes."

::: strong
"I treat a prompt as code and the release as a package: prompt, model, tools and index. The path is offline tests, shadow, canary, then everybody. The user ID decides the group, so each user stays in one version. A rollback is one configuration change, and we have practised it."
:::

### 6. See what an agent does

::: {.reported title="Observability for an agent"}
How do you monitor an agent, and where do you put a human in the loop? (In a topic list and a candidate report for Google Cloud [S22, S23]. A prep site also lists observability for agents [S21].)
:::

**Observability** means that you can answer new questions about the system from the data it already sends. Start with the questions, not with a tool:

| Question | Signal | Alarm example |
|---|---|---|
| Did it reach the goal? | Task success, case opened again | Success falls by 5 points in a day |
| What did it do? | Trace with each step and tool | Not an alarm. You read it |
| Is it stuck? | Steps for each run, same call repeated | More than 15 steps |
| Do the tools work? | Error rate and time for each tool | One tool fails for over 5% |
| Is it safe? | Blocked actions, denied access | Any try to reach another customer's data |
| What does it cost? | Cost for each solved case | Twice the normal daily value |

Wake people for a symptom that users feel, not for "CPU is high". Keep all error traces and all expensive traces. For the normal ones, a sample is enough.

**Human in the loop.** Put a person *before* actions that are expensive, cannot be undone, or go to the outside, such as a refund or an email. Put a person *after* the work for quality: each day, a customer expert reads a sample of traces and marks them. These marks become new test cases. When the agent is unsure, it hands the case over with a short summary.

::: strong
"I log each run as one trace: model calls, tool calls, versions and cost. My main numbers are task success, steps, tool errors and cost for each solved case. People approve risky actions before they happen. Experts read a small sample every day, and their notes go into the test set."
:::

### 7. Ten times more traffic, overnight

::: {.reported title="Traffic grows 10x"}
Traffic grows 10x in one night. Keep latency and cost under control. (Listed for OpenAI by prep sites [S20].)
:::

**Do the numbers first.** All numbers are invented. Before: 5 requests per second, and each takes 12 seconds. Requests at the same time = rate x duration, so 60. Now it is 50 per second, so 600 at the same time.

Each request sends 3,000 input tokens. You need 50 x 60 x 3,000 = 9 million input tokens per minute. Your limit at the provider is 2 million. So you can serve only 11 requests per second. More servers do not help. **The model limit is the bottleneck.** Check the limits for output tokens and for requests in the same way. The smallest of the three decides. Also check that your own servers can hold 600 open calls.

Without protection, the line grows by 39 requests every second. After one minute, 2,340 requests wait, and the last one waits about 3.5 minutes.

**First hour: protect.**

1. Find out who it is: real users, one customer, or a bug that loops? If it is a bug or an attack, stop it at the gateway.
2. Limit the open requests, and drop requests that wait too long.
3. Stop batch jobs. In our example they are 10% of the traffic. 45 requests per second stay.

**Same day: need less.**

1. Send easy questions to a smaller model with its own limit. If 60% are easy, 18 per second stay for the large model.
2. Cut the prompt from 3,000 to 1,800 tokens. Now you need 18 x 60 x 1,800 = 1.94 million tokens per minute. This just fits below 2 million.
3. Put the fixed part of the prompt first, so that the provider can cache it. In the Claude API, most cached input tokens do not count against the token limit [S7]. Check this for your provider.

**At the same time: get more.** Ask the provider for a higher limit. But a high limit does not allow a jump. OpenAI's guide says: above 1 million input tokens per minute, grow by no more than 50% every 15 minutes [S24]. With that speed, ten times more takes 6 steps, so 90 minutes. Reserved capacity or a second cloud can help if the traffic stays.

**And tell the business owner the price.** Ten times more traffic is about ten times more cost, before savings. They decide who gets full service.

::: strong
"I first check if the traffic is real. Then I find the bottleneck, and with LLM apps it is usually the model's token limit, not my servers. I protect the interactive users, stop batch work, send easy questions to a small model and shorten the prompt. In parallel I ask for more capacity. I also show the cost to the customer on the same day."
:::

## Check yourself

::: check
1. Every request returns 200 and is fast. How can the system still be broken?
2. Your target is 99.5% and 2% of the requests fail. How fast do you burn the budget?
3. Why does a retry need jitter *and* a deadline?
4. A "create ticket" call timed out. May you retry?
5. Why must the same user stay in the same release?
6. Your canary looks good after one day. What does this prove?
7. Which sentence must be in every incident update?
:::

::: answer
1. The answers can be wrong. You see this only with graded samples, user feedback and a fixed test set.
2. Four times too fast. A full 28-day budget is empty after 7 days.
3. Jitter stops all clients from coming back at the same moment. The deadline stops one user from waiting for all attempts.
4. Not blindly. Use an idempotency key, or look for the ticket first.
5. The experience stays stable, and the numbers of the two groups do not mix.
6. That nothing big is broken. It does not prove that the new version is better.
7. The time of the next update. Also say who is affected, what still works and what you do now.
:::

## Remember

- Log a trace for each request: release, prompt version, returned model, tokens, cost, tools and feedback.
- Do not log prompt text by default. It is the customer's private data.
- Set targets for quality and cost too, not only for "up".
- One retry layer, with jitter and one deadline for the whole request, also over a second model. Writes need an idempotency key.
- A release is prompt + model + tools + index + settings. A rollback is a configuration change that you have practised.
- In an incident: stop the damage, one leader, facts to the customer, time of the next update.
- With sudden traffic, check the model's token limit before you add servers.
- The handover is done when their team did it without you.

## Sources

S1. A postmortem of three recent issues, Anthropic, 17 Sep 2025. https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues (read 23 Dec 2026)
S2. Sycophancy in GPT-4o: what happened and what we're doing about it, OpenAI, 29 Apr 2025. https://openai.com/index/sycophancy-in-gpt-4o/ (read 23 Dec 2026)
S3. Gemini deprecations, Google. https://aistudio.google.com/docs/deprecations (read 23 Dec 2026)
S4. Deprecations, OpenAI. https://developers.openai.com/api/docs/deprecations.md (read 23 Dec 2026)
S5. Model deprecations, Anthropic. https://platform.claude.com/docs/en/about-claude/model-deprecations (read 23 Dec 2026)
S6. OpenTelemetry GenAI semantic conventions: README, changelog of v0.1.0 and span pages. https://github.com/open-telemetry/semantic-conventions-genai (read 23 Dec 2026)
S7. Rate limits, Anthropic. https://platform.claude.com/docs/en/api/rate-limits (read 23 Dec 2026)
S8. Alerting on SLOs, The Site Reliability Workbook, Google. https://sre.google/workbook/alerting-on-slos/ (read 23 Dec 2026)
S9. Implementing SLOs, The Site Reliability Workbook, Google. https://sre.google/workbook/implementing-slos/ (read 23 Dec 2026)
S10. Timeouts, retries, and backoff with jitter, AWS Builder Center. https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter (read 23 Dec 2026)
S11. OpenAI Forward Deployed Engineer interview process, Gaijineer, 26 Mar 2026. https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read for the question research of this book, Dec 2026)
S12. Errors, Claude API. https://platform.claude.com/docs/en/api/errors (read 23 Dec 2026)
S13. RFC 9110: HTTP Semantics, IETF. https://www.rfc-editor.org/rfc/rfc9110.txt (read 23 Dec 2026)
S14. Exponential Backoff And Jitter, AWS Architecture Blog. https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/ (read 23 Dec 2026)
S15. Idempotent requests, Stripe API reference. https://docs.stripe.com/api/idempotent_requests (read 23 Dec 2026)
S16. Handling Overload, Site Reliability Engineering, Google. https://sre.google/sre-book/handling-overload/ (read 23 Dec 2026)
S17. Incident Response, The Site Reliability Workbook, Google. https://sre.google/workbook/incident-response/ (read 23 Dec 2026)
S18. Managing Incidents, Site Reliability Engineering, Google. https://sre.google/sre-book/managing-incidents/ (read 23 Dec 2026)
S19. Postmortem Culture: Learning from Failure, Site Reliability Engineering, Google. https://sre.google/sre-book/postmortem-culture/ (read 23 Dec 2026)
S20. OpenAI Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/openai-forward-deployed-engineer-interview (read for the question research of this book, Dec 2026)
S21. Forward Deployed Engineer interview: the definitive 2026 guide, Aced. https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read for the question research of this book, Dec 2026)
S22. Google Forward Deployed Engineer page, FDE Prep. https://fdeprep.dev/companies/google (read for the question research of this book, Dec 2026)
S23. Google interview report, Forward Deployed Engineer, Paris, 24 Nov 2026, Glassdoor. https://www.glassdoor.ca/Interview/Google-Interview-E9079-RVW104361318.htm (read for the question research of this book, Dec 2026)
S24. Rate limits, OpenAI. https://developers.openai.com/api/docs/guides/rate-limits.md (read 23 Dec 2026)
