# Track 4: An LLMOps platform

After this chapter you can design, build and run a small internal LLM gateway. It is the one door that every team's app uses to reach a model. It checks keys, limits and budgets, masks personal data, falls back when a provider fails, and tells you who spent what. It also releases prompts like code, with an eval gate, a canary and an automatic rollback. You build it in six labs on a laptop, with fake providers and no cost.

::: {.added title="Start here"}
**In plain words:** many teams want to call language models. Instead of each team doing it alone, you build one shared service in front of all models. It keeps the rules, the money and the logs in one place.

**Time:** about 60 minutes reading, 90 minutes lab.

**You need:** Python 3.10+, fastapi, uvicorn, httpx, pyyaml and pytest (all in `handbook/requirements.txt`). Ollama, Docker and kubectl are optional.

**Lab:** `handbook/labs/31d-llmops-platform/`
:::

## The idea

Picture a bank (invented, like every team, key and price in this chapter) six months into its AI work. The payments team calls one provider with a key in an environment file. The HR bot calls another. The search team has a third key that a former contractor made. Nobody knows the total bill until the invoice comes. One app logs full prompts, with customer card numbers in them. When a provider has an outage, three apps fail in three different ways.

An **LLM gateway** fixes this. It is one service that all apps call instead of the providers. It speaks the same API as the providers, so an app changes one address and one key, and nothing else. Behind that door, the platform team controls:

| Concern | Without a gateway | With a gateway |
|---|---|---|
| Keys | Provider keys in every app | Apps get team keys; provider keys stay in one place |
| Money | One invoice, no split | Cost per team per day, budgets that stop spend |
| Abuse | One loop can burn the monthly budget | Rate limits and quotas per team |
| Privacy | Each app masks data, or not | Masking before any provider sees the text |
| Outages | Each app fails alone | Fallback, retries, breakers in one place |
| Releases | A prompt change is a code deploy | Prompt versions with an eval gate and a canary |
| Evidence | Logs in ten formats | One log line per request, one trace, one dashboard |

For a forward deployed engineer (FDE), the gateway is often the first piece of platform a customer needs after the first pilot. The pilot worked. Now five more teams want it, and security wants to know where the data goes. "LLMOps" is the name for this work: running language-model systems as a product, every day.

The "Running AI in production" chapter explains timeouts, retries, breakers, SLOs and canaries in general. The "Cost, latency and model routing" chapter goes deeper on choosing models per request. This track does not repeat that theory. It builds them, in one service, and measures them.

### The request path

Every request goes through the same steps, in the same order. The order is part of the design.

```text
[Auth] -> [Release?] -> [Allowed?] -> [Rate limit] -> [Mask PII]
  -> [Quota + budget] -> [Cache] -> [Route: try, retry, fall back]
  -> [Pay] -> [Log, trace, metrics] -> answer
```

| Step | Code | Answer on failure |
|---|---|---|
| Auth: key to team | `team_for` | 401 |
| Release: pick prompt version | `_prompt` | 400 if a variable is missing |
| Allowed: team may use model | `team.models` | 403 `model_not_allowed` |
| Rate limit | `RateLimiter` | 429 `rate_limited` with `Retry-After` |
| Mask personal data | `mask_pii` | never fails |
| Quota and budget | `Ledger.check` | 429 `quota_exceeded` or `budget_exceeded` |
| Cache, same team only | `TTLCache` | a miss is not a failure |
| Route | `Router.call` | 502 if all failed, 504 if all timed out |

Why this order? Cheap checks come first. A request with a bad key costs nothing. Masking comes before the cache and the provider, so the cache never stores raw personal data. The budget check comes before the provider call, because afterwards the money is spent. Logging comes last, in a `finally` block, so even a failed request leaves its line.

All this logic sits in one class, `Gateway`, with no web framework in it. FastAPI only reads the HTTP request and writes the answer. That makes every step easy to test, and you could put the same class behind another framework.

## Policy: who, how often, how much

### Keys

Each team gets a long random key. The gateway stores only its **SHA-256 hash**, a one-way fingerprint. A leaked config file then gives an attacker nothing to call with. This is safe only because the keys are long and random. A short password needs a slow hash instead, because an attacker can try every short password quickly.

### Allow-lists

A team asks for a *logical* model name, such as `chat-small`. It never names a provider. The config maps each name to a **route**: a chain of providers, a timeout and a retry count. Each team has a list of names it may use. The HR bot may only use `chat-small`. Payments may use four routes.

Logical names give the platform team freedom. You can move `chat-small` to a cheaper provider on Monday, and no app changes.

### Rate limits with a token bucket

A **token bucket** holds up to `burst` tokens and refills at `rate` tokens per second. Each request takes one token. With no token left, the answer is 429, and the `Retry-After` header says when the next one arrives.

```{.python include="labs/31d-llmops-platform/service/policy.py" region="bucket"}
```

The HR bot has `rate_per_s: 1` and `burst: 3`. So it can send three requests at once, then one per second. In Lab 2, six requests at the same moment give `[200, 200, 200, 429, 429, 429]`. One second later, one more passes.

::: warn
Our buckets live in each pod's memory. With three pods, a team gets three times its limit. That is fine for a lab, and wrong for a bank. In production, keep the counters in a shared store such as Redis. The runbook lists this under "Known limits".
:::

### Quotas and budgets

A **quota** limits tokens per team per day. A **budget** limits money. Both reset at midnight. The ledger checks them *before* the call, with an estimate:

```{.python include="labs/31d-llmops-platform/service/policy.py" region="ledger"}
```

The estimate is the worst case: the prompt tokens plus `max_tokens`, at the price of the most expensive provider in the chain. In Lab 2, payments sends requests with `max_tokens=8000` to `chat-large`. The worst case is 8,006 tokens at USD 18 per million (invented prices), about USD 0.144. Request 41 is refused with USD 0.36 spent of a 0.50 budget. The real cost of each request was far lower, but the gateway could not know that in advance.

This is a real trade-off. A worst-case check never overspends, but it refuses some requests that would have fitted. Tell the teams: "set `max_tokens` to what you need, not to the maximum". It makes their budget go further.

### Masking personal data

The gateway masks e-mail addresses, card numbers, Singapore NRIC numbers and phone numbers before any provider sees the text. Card numbers have a check digit, so we test it with the **Luhn** formula. A 16-digit order number that fails the check stays as it is.

```{.python include="labs/31d-llmops-platform/service/policy.py" region="pii"}
```

In Lab 2 the provider sees `My card [CARD] was charged twice. NRIC [NRIC], call [PHONE]. Order 1234 5678 9012 3456.` The order number survives. The phone pattern also refuses to match inside a longer number. Without that rule, the last eight digits of the order number would become `[PHONE]`. We found exactly that bug while building the lab.

## When providers fail

Our providers are fake, with a set latency, price and failure rate. `flaky-cheap` fails 30% of calls. `slow-backup` takes 2.5 seconds. Their failures come from a hash of the provider, the request ID and the attempt. So the same request fails the same way every time, and every number in the labs repeats.

### The fallback chain, with retries

`chat-small` is the chain `[flaky-cheap, fast-small]` with one retry. The router tries `flaky-cheap`, waits a short random time (**backoff**), tries again, then moves to `fast-small`. The whole request has a **deadline** of twice the route timeout, so a long chain cannot keep a caller waiting for ever.

```{.python include="labs/31d-llmops-platform/service/resilience.py" region="router"}
```

### The circuit breaker

A **circuit breaker** stops calling a provider that keeps failing. After five failures in a row it opens for 30 seconds, and calls skip that provider at once. Then one trial call may pass (**half-open**). Success closes the breaker; failure opens it again.

```{.python include="labs/31d-llmops-platform/service/resilience.py" region="breaker"}
```

Lab 3 shows a surprise. One hundred calls to `chat-small` should mostly stay on `flaky-cheap`: with one retry, both tries fail only 9% of the time. But only 49 stay. The other 51 go to `fast-small`, and 48 of them because the breaker was open. Five failures in a row happened once, by chance, and the breaker sent 30 seconds of traffic to the more expensive provider.

Is that a bug? No, it is a setting. "Five in a row" is too sensitive for a provider that fails 30% of the time. You have three choices: a higher threshold, a failure *rate* over a window instead of a count, or accepting the cost. Write down which one you chose and why. In a real outage (Lab 3, part two), the breaker opens after the third call. Latency then drops from about 350 ms to about 115 ms, because no time is lost on the dead provider.

### Timeouts and the cache

`chat-slow` has a 1-second timeout and a provider that takes 2.5 seconds. The router gives up at 1 second and falls back to `fast-small`. The caller waits 1.1 seconds instead of 2.5. Without the timeout, every caller would wait for the slowest provider.

The cache stores answers for 300 seconds, keyed by team, model, masked messages and settings. It only works when `temperature` is 0. With a higher temperature, the caller asked for variety, and a cached answer would break that promise. In Lab 3 the second identical payments request is a hit, at zero cost. The same question from the search team is a miss, on purpose:

```{.python include="labs/31d-llmops-platform/service/cache.py" region="cachekey"}
```

::: mistake
"The same question gets the same answer, so share the cache across teams." No. The answer may hold data from one team's prompt or tools. A shared cache would show it to another team. Put the team in the key.
:::

## See everything, store little

### Logs

The gateway writes one JSON log line per request. It holds the request ID, trace ID, team, model, provider, status and latency. It also holds tokens, cost, retries and whether it fell back. It does **not** write the prompt or the answer by default. Prompts hold customer data, and logs are copied to many places. You can switch on `GATEWAY_LOG_PROMPTS=true` for debugging. Even then, the gateway writes the masked text, cut to 500 characters.

### Traces

A **trace** follows one request through every service it touches. The W3C Trace Context standard passes it in a `traceparent` header. The header holds a version, a 32-character trace ID, a 16-character parent span ID and flags [S7]. If the caller sends a valid header, the gateway continues that trace. Otherwise it starts a new one. Either way it returns a `traceparent` header, so the caller can find the gateway's part.

Inside, the gateway makes a root span for the request and one span per provider attempt. In Lab 4, the trace continues the caller's span `00f067aa0ba902b7`. Span attributes use names in the style of the OpenTelemetry GenAI conventions, such as `gen_ai.request.model`. OpenTelemetry now keeps those conventions in a separate repository, so check the current names there before you build dashboards on them [S15]. Our spans stay in memory. In production you export them with OpenTelemetry to Jaeger, Tempo or the cloud's trace service.

### Metrics

`/metrics` returns the Prometheus text format: `# HELP` and `# TYPE` lines, then one sample per line. A histogram becomes `_bucket` lines with an `le` label, plus `_sum` and `_count` [S8]. The content type is `text/plain` with `version=0.0.4` [S8].

| Metric | Labels | Use |
|---|---|---|
| `gateway_requests_total` | team, model, status | error rate per team |
| `gateway_request_seconds` | model | p50, p95 per model |
| `gateway_cost_usd_total` | team | spend per team |
| `gateway_provider_attempts_total` | provider, outcome | which provider fails |
| `gateway_circuit_open` | provider | breaker alert |
| `gateway_budget_used_ratio` | team | budget alert at 80% |
| `gateway_prompt_requests_total` | prompt, version, outcome | canary health |

Notice what is *not* a label: user ID, request ID, prompt text. Each new label value makes a new time series. A label per user can take down your metrics system. Those details belong in logs and traces.

### Percentiles, cost and SLOs

The p95 latency is the time that 95% of requests stay under. We use the **nearest-rank** method: sort the values, take the one at position `ceil(0.95 × n)`.

```{.python include="labs/31d-llmops-platform/service/observability.py" region="percentile"}
```

An **SLO** (service level objective) is a target, such as "99.5% of requests succeed over 30 days". The **error budget** is the 0.5% you may fail. Over 30 days, 99.5% allows about 216 bad minutes. Here a 429 is not a failure: refusing a request over budget is the gateway doing its job.

```{.python include="labs/31d-llmops-platform/service/observability.py" region="slo"}
```

In Lab 6, a short outage of both small providers gives three 502s in 300 requests. Availability is 99.00%, and the error budget left is -100%. Three errors used the budget for 300 requests twice over. On a real day with millions of requests, three errors would be nothing. The lesson: an error budget only makes sense over enough traffic and time.

## Releases: prompt and model together

A prompt change is a release, like a code change. Our registry goes one step further: a release is the prompt text *and* the model, with one version number. Version 3 of `refund-reply` uses the same text as version 1, but on the cheaper `chat-cheap` route. Changing only the model is still a new version.

### The eval gate

Before a version gets any real traffic, it must pass an offline **eval**. Our eval cases are questions with phrases the answer must contain, for example "5 working days" for a refund question. The fake provider only repeats what it was given. So our eval checks one real failure: the prompt lost the facts. Version 2 "Be very short" drops the policy text. It scores 0.20 and the gateway refuses the canary with 409.

Why 0.20 and not zero? One eval case asks "Is replacing a card free?". The required phrase "free" is in the *question*. Any model that repeats the question passes. That is a weak eval case. Write cases whose required words appear only in a correct answer. With a real model, you would grade the answers properly; see the evaluation chapter.

### The canary and the automatic rollback

Version 3 passes the eval with 1.00, so it starts as a 30% canary. Picking is sticky: a hash of the prompt ID and the user decides. Then live traffic finds what the eval missed. `chat-cheap` has no fallback, and its provider fails 30% of the time. After 20 canary requests, the error rate is 40%, over the 5% limit. The gateway rolls back by itself and logs the reason.

```{.python include="labs/31d-llmops-platform/service/registry.py" region="rollback"}
```

Two rules make automatic rollback safe. First, a minimum number of requests: do not judge a canary on three requests. Second, compare with production as well as with a fixed limit. If production also has 4% errors today, a 4% canary is not the problem.

::: key
The offline eval measures **quality**. The canary measures **reliability, speed and cost on real traffic**. Version 3 passed one and failed the other. You need both.
:::

## Run it, or buy it

The lab has a multi-stage Dockerfile. A build stage installs packages, and the final stage copies only what runs. It also has Kubernetes manifests: Deployment, Service, ServiceAccount, PodDisruptionBudget, NetworkPolicy, ConfigMap, a Secret example and a HorizontalPodAutoscaler (HPA). The pod runs as user 10001, with a read-only root file system, all Linux capabilities dropped, and probes:

| Probe | Path | Rule |
|---|---|---|
| startup | `/healthz` | gives the process 30 seconds to start |
| liveness | `/healthz` | restart if the process hangs |
| readiness | `/readyz` | traffic only when the config is loaded |

::: warn
Readiness checks only the gateway's *own* state. Never fail readiness because a provider is down. If you do, an outage at one provider takes every gateway pod out of service. Then the fallback providers cannot help, because no pod is left to call them. Our `/readyz` *shows* the breaker states but stays ready.
:::

The HPA scales from 2 to 10 pods at 60% CPU. It needs CPU *requests* on the container to compute that percentage, so the manifest sets them. The gateway mostly waits on the network, so CPU rises late. If you see queues before CPU rises, scale on requests in flight instead, with a custom metric.

A `preStop` sleep of 10 seconds lets the load balancer stop sending traffic before the pod exits. Without it, a rolling update drops a few requests each time.

### On the four managed Kubernetes services

The manifests are plain Kubernetes. They run on EKS, GKE, AKS and OKE without change. What differs is around them. Above all: how the pod gets permission to call the cloud's model service without a stored key.

| | Pod identity, no stored keys | Image registry |
|---|---|---|
| EKS (AWS) | EKS Pod Identity, a simpler method than IAM roles for service accounts [S11] | ECR |
| GKE (GCP) | Workload Identity Federation for GKE [S12] | Artifact Registry |
| AKS (Azure) | Microsoft Entra Workload ID [S13] | ACR |
| OKE (Oracle) | OKE workload identity, on enhanced clusters only [S14] | OCIR |

The steps are the same on each: build and push the image, create the ConfigMap and the Secret, apply `k8s/`, and scrape `/metrics`. To add the cloud's own model service as a provider, write one more adapter like `OllamaProvider`. The cloud tracks of this course cover each service. See "AWS track: Bedrock and SageMaker" and "GCP track: Vertex AI". Then see "Azure track: Microsoft Foundry" and "Oracle track: OCI Generative AI".

### Build or buy

You will rarely ship our gateway as it is. You build it once to understand what the products do, and to ask them the right questions. These are four common choices. We read their docs today; check them again before you decide.

| Product | Kind | What its docs show |
|---|---|---|
| LiteLLM proxy | open source, self-hosted | One OpenAI-compatible endpoint for over 100 providers; virtual keys for users, teams or projects with model access, budgets and rate limits; spend tracking; fallbacks and load balancing [S1]. Budgets need a database and the strictest one applies [S2] |
| Portkey (now Prisma AIRS AI Gateway) | open-source gateway, plus a hosted product | Fallbacks, automatic retries, load balancing, simple and semantic cache, circuit breaker, budget limits by cost or tokens, conditional routing [S3] |
| Azure API Management AI gateway | managed, part of APIM | `llm-token-limit` for tokens per minute or a token quota per period; `llm-emit-token-metric`; semantic cache policies with an external Redis-compatible cache; load balancing and circuit breaker on backends [S4] |
| Kong AI Gateway | plugins for the Kong API gateway | Many providers behind one API; AI Semantic Cache; AI Sanitizer to redact PII; AI Prompt Guard; load balancing and failover [S5]. AI Rate Limiting Advanced limits by tokens or by cost, per provider [S6] |

How to choose, in practice:

- **Already on Azure, with APIM?** Its AI gateway policies may be enough, and security already trusts APIM.
- **Need it self-hosted next week, with team budgets?** LiteLLM is the common first try.
- **Already run Kong for APIs?** Add its AI plugins, and keep one gateway.
- **Need something none of them do** (your own eval-gated prompt releases, a bank-specific masking rule)? Put a small service like ours *behind* the product, or add a plugin.

Ask each vendor the questions this track taught you. Are rate limits shared across replicas? Is the cache keyed by team? Does readiness depend on providers? What is logged by default? Can a canary roll back by itself?

::: say
"I would not start by building a gateway. I would start with one of the products, and write down our rules: keys, budgets, masking, logging. Then I check the product against each rule. Where it falls short, I add a small service behind it, with tests."
:::

## Lab 1: The gateway

Run every command from the repo root, `fde-pilot-kit/`. The demo uses a fake clock. Time moves forward instead of waiting. So the whole run takes about a second and always prints the same numbers.

1. Run the first lab: two teams list their models, payments makes one call, a wrong key is refused.

```bash
python3 handbook/labs/31d-llmops-platform/demo.py --lab 1
```

```text
== Lab 1: one endpoint, many providers ==
payments may use: ['chat-cheap', 'chat-large', 'chat-slow', 'chat-small']
hr-bot may use: ['chat-small']
status 200 | provider fast-small | cost USD 0.00000825
answer: [fast-small] Based on: What is a standing order?
usage: {'prompt_tokens': 7, 'completion_tokens': 12, 'total_tokens': 19}
wrong key -> 401 unauthorised
log line: {"request_id": "r-001", "team": "payments", "model": "chat-small",
    "provider": "fast-small", "status": 200, "latency_ms": 379.3,
    "tokens_in": 7, "tokens_out": 12, "cost_usd": 8.25e-06}
prompt text in the log: False
```

The first call went to `fast-small`, not `flaky-cheap`: both tries on `flaky-cheap` failed for this request ID. That is why it took 379 ms. The log line has no prompt text.

2. Start the real server in one terminal. The admin key is invented and only for the lab; the gateway gets its hash.

```bash
export GATEWAY_ADMIN_KEY_SHA256=$(printf %s gw-admin-demo \
  | sha256sum | cut -d" " -f1)
uvicorn --app-dir handbook/labs/31d-llmops-platform \
  --factory service.app:create_app_from_env --port 8080
```

3. In a second terminal, call it like any OpenAI-style API. `-i` shows the headers.

```bash
curl -s -i localhost:8080/v1/chat/completions \
  -H "Authorization: Bearer gw-search-demo" \
  -H "Content-Type: application/json" \
  -d '{"model": "chat-small", "messages":
       [{"role": "user", "content": "What is a standing order?"}]}'
```

```text
HTTP/1.1 200 OK
x-request-id: 88c3a141d59b49db8d77950e9e7f75d1
x-gateway-cache: off
x-gateway-provider: flaky-cheap
x-gateway-cost-usd: 0.00000295
traceparent: 00-b0463fcf3d6ab05d21e19a6cb12534e7-ca5b0b0db26b9fd6-01
```

Some lines are left out. Your IDs and maybe your provider will differ, because the real server makes a new request ID each time. The real server also really waits for the fake latency.

4. Optional: a real local model. Ollama has a native `POST /api/chat` endpoint with `model`, `messages` and `stream` [S10]. Our `OllamaProvider` calls it with `stream: false`. Ollama also offers an OpenAI-compatible endpoint at `http://localhost:11434/v1/` [S9], so an app could call it directly. The point of the gateway is that it does not. Switch the adapter on and use the `chat-local` route as the search team:

```bash
ollama pull llama3.2
export GATEWAY_ENABLE_OLLAMA=true
```

Restart uvicorn, then send the curl above with `"model": "chat-local"`.

5. Run the config tests. They check that every config problem is listed at once, and that no plain key is in the YAML.

```bash
python3 -m pytest handbook/labs/31d-llmops-platform/tests/test_31d_config.py
```

```text
..........                                                          [100%]
10 passed in 0.14s
```

**Your turn.** Add a fourth team, `marketing`, to `service/gateway.yaml`. Make a long random key with `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`, store only its hash, and allow only `chat-small`. Then call the gateway with the new key.

## Lab 2: Policy

1. Run the policy lab.

```bash
python3 handbook/labs/31d-llmops-platform/demo.py --lab 2
```

```text
== Lab 2: policy ==
hr-bot asks for chat-large -> 403 model_not_allowed
hr-bot sends 6 at once -> [200, 200, 200, 429, 429, 429] Retry-After 1
one second later -> 200
the provider saw: My card [CARD] was charged twice. NRIC [NRIC], call
    [PHONE]. Order 1234 5678 9012 3456.
hr-bot, big prompts -> [200, 200, 200, 'quota_exceeded', 'quota_exceeded',
    'quota_exceeded', 'quota_exceeded', 'quota_exceeded']
hr-bot used 3658 of 5000 tokens; the check adds the next prompt and
    max_tokens
payments with max_tokens=8000 on chat-large -> request 41: budget_exceeded
payments spent USD 0.3607 of 0.50 (72.1%); the next call could cost 0.1441
```

The HR bot used 3,658 tokens. The next request would need about 1,125 prompt tokens plus 256 for `max_tokens`. That passes 5,000, so the gateway refuses it.

2. Run the policy tests.

```bash
python3 -m pytest handbook/labs/31d-llmops-platform/tests/test_31d_policy.py
```

```text
............                                                        [100%]
12 passed in 0.58s
```

**Your turn.** Open `handbook/labs/31d-llmops-platform/exercises/starter.py`. Fill in `bucket_take` and `luhn_ok`, then run:

```bash
python3 -m pytest handbook/labs/31d-llmops-platform/exercises \
  -k "bucket or luhn"
```

Before you start, the tests fail with `NotImplementedError` and a hint.

## Lab 3: Routing and resilience

1. Run the resilience lab.

```bash
python3 handbook/labs/31d-llmops-platform/demo.py --lab 3
```

```text
== Lab 3: routing and resilience ==
100 calls to chat-small, served by: {'flaky-cheap': 49, 'fast-small': 51}
calls with a retry or fallback: 61 | fell back to fast-small: 51
  fast-small: ok 51
  flaky-cheap: breaker_open 48, error 17, ok 49
outage, breaker after each call: ['closed', 'closed', 'open', 'open',
    'open', 'open']
latency (ms): [558.6, 349.4, 220.4] then [115.3, 112.2, 138.7] <- open: no
    time lost
31 s later: half_open
after one good trial call: closed
chat-slow (2.5 s provider, 1 s timeout) -> 200 via fast-small in 1106 ms
cache: payments miss then hit | search (other team) miss
cost of the hit: 0.0
```

Read the outage lines. The first call fails twice on `flaky-cheap` (2 failures), the second twice more (4), the third once more (5): the breaker opens. From then on, calls go straight to `fast-small`.

2. Run the resilience tests.

```bash
python3 -m pytest \
  handbook/labs/31d-llmops-platform/tests/test_31d_resilience.py
```

```text
...........                                                         [100%]
11 passed in 0.42s
```

**Your turn.** Fill in `next_breaker_state` and `cache_key` in the starter (`-k "breaker or cache"`). Then change `breaker_failures` in `gateway.yaml` from 5 to 10 and rerun `--lab 3`. How many of the 100 calls stay on `flaky-cheap` now?

## Lab 4: Observability

1. Send 300 mixed requests from three teams and read the reports.

```bash
python3 handbook/labs/31d-llmops-platform/demo.py --lab 4
```

```text
== Lab 4: observability ==
team       reqs  err  429 hits  tokens       USD  p50 ms  p95 ms
hr-bot      100    0    0   12    1583   0.00027      89     481
payments    100    0    0   12   12318   0.16990     408    1049
search      100    0    0   12   12317   0.16990     424    1004
SLO: availability 1.0000 (target 0.995), error budget left 100%, p95 1011 ms
trace 4bf92f3577b3 ... continued from the caller's span 00f067aa0ba902b7
  gateway.request    102.4 ms  chat-small
  provider.call      102.4 ms  ok
metrics:
   gateway_cost_usd_total{team="search"} 0.169901
   gateway_provider_attempts_total{outcome="error",provider="flaky-cheap"}
    71
   gateway_request_seconds_bucket{model="chat-small",le="0.25"} 155
   gateway_requests_total{model="chat-large",status="200",team="payments"}
    50
```

Payments and search each spent about 630 times more than the HR bot. Why? Half their calls went to `chat-large`, whose fake provider writes 600-token answers at a high price. This is the conversation to have with a team owner: the cost is in the model choice, not in the number of requests.

2. With the server from Lab 1 still running, read the live report as admin.

```bash
curl -s localhost:8080/admin/report \
  -H "Authorization: Bearer gw-admin-demo" | python3 -m json.tool | head
```

3. Run the observability tests.

```bash
python3 -m pytest \
  handbook/labs/31d-llmops-platform/tests/test_31d_observability.py
```

```text
..........                                                          [100%]
10 passed in 0.49s
```

**Your turn.** Fill in `percentile` in the starter (`-k percentile`). Then add a per-team `p99_ms` column to `cost_report` in `service/observability.py`. Why is p99 on 100 requests a weak number?

## Lab 5: Prompt registry, gate and canary

1. Try two releases: one that drops the facts, one that changes the model.

```bash
python3 handbook/labs/31d-llmops-platform/demo.py --lab 5
```

```text
== Lab 5: prompt registry, eval gate, canary ==
refund-reply: canary_percent=0
  v1 production  chat-small ok=0 errors=0
  v2 draft       chat-small ok=0 errors=0
  v3 draft       chat-cheap ok=0 errors=0
canary v2 -> 409 eval score 0.20 too low
canary v3 -> 200 {'canary': 3, 'percent': 30, 'eval': 1.0}
requests by version: {'refund-reply@v1': 130, 'refund-reply@v3': 20}
canary rolled back after request 94
refund-reply: canary_percent=0
  v1 production  chat-small ok=130 errors=0
  v2 draft       chat-small ok=0 errors=0
  v3 rolled_back chat-cheap ok=12 errors=8
  v3: canary 30%, eval 1.00
  v3: automatic rollback: error rate 40% over 5% after 20 requests
```

The canary got 20 of the first 94 requests (21%, close to 30% on a small sample). After the rollback, every request went to v1. No person had to wake up.

2. Start a canary on the running server yourself, as admin:

```bash
curl -s -X POST -H "Authorization: Bearer gw-admin-demo" \
  "localhost:8080/admin/prompts/refund-reply/canary?version=2&percent=20"
```

```text
{"error":{"message":"eval score 0.20 too low","type":"invalid_request_e
rror","code":"eval_failed"}}
```

The answer is one line; we broke it to fit the page.

3. Run the registry tests.

```bash
python3 -m pytest \
  handbook/labs/31d-llmops-platform/tests/test_31d_registry.py
```

```text
.........                                                           [100%]
9 passed in 0.93s
```

**Your turn.** Fill in `should_rollback` in the starter (`-k rollback`). Then fix the weak eval case: in `service/prompts.yaml`, change the question "Is replacing a card free?" so that "free" is not in it. Rerun `--lab 5`. What is v2's score now?

## Lab 6: Operate

1. Check the deploy files and an SLO with a short outage.

```bash
python3 handbook/labs/31d-llmops-platform/demo.py --lab 6
```

```text
== Lab 6: operate ==
kinds: ConfigMap, Deployment, HorizontalPodAutoscaler, NetworkPolicy,
    PodDisruptionBudget, Secret, Service, ServiceAccount
  [ok] multi-stage build
  [ok] runs as non-root
  [ok] read-only root fs
  [ok] probes set
  [ok] cpu and memory limits
  [ok] keys from a Secret
  [ok] HPA 2..10 on CPU
short outage of both small providers -> [502, 502, 502]
SLO check on 300 requests: 3 gateway errors, availability 99.00%, error
    budget left -100%
99.5% over 30 days allows 216 bad minutes
```

2. Run every test of the track.

```bash
LAB=solution python3 -m pytest handbook/labs/31d-llmops-platform
```

```text
69 passed in 1.66s
```

3. Optional, with Docker and a cluster. We could not run these steps here, so check each result yourself (`kubectl get pods,hpa`).

```bash
cd handbook/labs/31d-llmops-platform
docker build -t llm-gateway:1.0.0 .
kubectl create configmap llm-gateway-routes \
  --from-file=gateway.yaml=service/gateway.yaml
kubectl create secret generic llm-gateway-admin \
  --from-literal=GATEWAY_ADMIN_KEY_SHA256=<sha256 of your admin key>
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml \
  -f k8s/configmap.yaml -f k8s/hpa.yaml
```

We skip `secret.example.yaml` on purpose: it is a placeholder. Push the image to your registry first and change the `image:` line.

4. Read `RUNBOOK.md`. It has the SLOs, the alerts, the procedures and the known limits. The known limits table is the most honest page of the project. Show it to the customer before they find the limits themselves.

**Your turn.** The HR bot's owner asks for a higher limit "for a demo tomorrow". Change only `gateway.yaml`, then write the three-line change note you would send: what changed, until when, and how to undo it.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| Every request is 401 | The YAML has the key, not its hash; or a space at the end of the key | Store `sha256(key)`; trim the header value |
| A team gets 3 times its rate limit | Buckets live in each pod; 3 pods are running | Shared counters in Redis or a database |
| Budget refusals while real spend is low | The check uses the worst case with a huge `max_tokens` | Ask teams to set a realistic `max_tokens` |
| One team sees another team's answer | The cache key has no team | Put the team in the key; a test checks it |
| All pods go "not ready" in a provider outage | Readiness calls the provider | Readiness checks only the gateway's own state |
| Breaker opens often on a healthy-looking provider | "N in a row" is too sensitive for a high failure rate | Higher N, or a failure rate over a window |
| Prometheus becomes slow and huge | A label per user or request | Keep IDs in logs and traces, not labels |
| A prompt release passed the eval, then failed live | The eval measures quality, not the new route's reliability | Canary with automatic rollback |
| Eval score higher than it should be | The required word is in the question | Write cases whose words only a correct answer has |
| `ModuleNotFoundError: service` | uvicorn started from the wrong folder | `--app-dir handbook/labs/31d-llmops-platform` |

## In the interview

::: say
"The gateway owns the provider keys. Teams get their own keys, which we store as hashes. That gives us one place for budgets, masking and logs, and one place to rotate a provider key."
:::

::: say
"I check the budget before the call with a worst-case estimate, and I record the real cost after it. The worst case never overspends. Its price is a few refusals, so I ask teams to set a realistic `max_tokens`."
:::

::: say
"Offline evals and canaries catch different failures. In my lab, a cheaper model passed the eval with a perfect score, then failed 40% of live calls. The canary rolled it back after 20 requests."
:::

::: {.practice title="Design the gateway for 40 teams"}
A bank has 40 teams that want to use models from two providers and one self-hosted model. Security wants no customer data in logs and a full record of who used what. Finance wants a monthly bill per team. Sketch the design and name the three risks you would test first.
:::

::: answer
One gateway with an OpenAI-style API, run as at least two pods in two zones. Teams get their own keys, stored as hashes; the gateway holds the provider keys, or better, uses workload identity. Per team: allowed models, a token bucket, a daily token quota and a money budget. The counters live in a shared store, so limits hold across pods. Masking before the cache and before any provider. One log line per request without prompts, with team, model, provider, tokens and cost. That is the usage record, and finance reads a monthly report from it. Traces with W3C `traceparent`, metrics without user labels. Prompt releases with an eval gate and a canary. I test three risks first. Limits across replicas: send load to three pods and check the 429s. Masking: a test set of real-looking card, ID and phone patterns, and a check that logs and cache hold none. Readiness in a provider outage: pods must stay ready and fall back.
:::

::: {.practice title="Build or buy?"}
The customer is on Azure and already uses API Management. A developer wants to build a custom gateway "because it is only a few hundred lines". What do you say?
:::

::: answer
I would start with the APIM AI gateway policies. Token limits per consumer, token metrics, semantic caching and backend load balancing with a breaker are already there. And the security team already trusts APIM. I would list our rules and check each one. A gap, such as eval-gated prompt releases or a bank-specific masking rule, can be a small service behind APIM. A few hundred lines is the start. The real cost is running it: on-call, upgrades, shared counters and audits.
:::

## Check yourself

1. Why does the gateway store a hash of each team key, and why is a fast hash fine here?

::: answer
A leaked config then gives no usable key. A fast hash is fine because the keys are long and random, so nobody can guess them by trying.
:::

2. A team has `rate_per_s: 2` and `burst: 4`. It sends 6 requests at once. How many pass, and when can it send the next one?

::: answer
Four pass. The bucket is empty, so the next token arrives after 0.5 seconds.
:::

3. Why is the cache only used when `temperature` is 0?

::: answer
With a higher temperature the caller asked for varied answers. Returning a stored answer would break that.
:::

4. Should `/readyz` fail when the main provider is down? Why?

::: answer
No. Then every pod leaves the service, and nobody can use the fallback providers. Readiness checks only the gateway's own state.
:::

5. A canary has 2 errors in its first 4 requests. Roll back?

::: answer
Not yet, with our rules: 4 requests are too few to judge. Wait for the minimum, here 20. Look at the errors by hand meanwhile.
:::

6. Name two things that must never be a metric label.

::: answer
The user ID and the request ID (also the prompt text). Each value makes a new time series; put them in logs and traces.
:::

## Sources

S1. LiteLLM AI Gateway, LiteLLM docs. https://docs.litellm.ai/docs/simple_proxy (read 24 Dec 2026, stored copy from 23 Dec 2026)
S2. Budgets and spend limits, LiteLLM docs. https://docs.litellm.ai/docs/proxy/budgets (read 24 Dec 2026, stored copy from 23 Dec 2026)
S3. AI Gateway, Portkey (Prisma AIRS AI Gateway) docs. https://portkey.ai/docs/product/ai-gateway (read 24 Dec 2026)
S4. AI gateway capabilities in Azure API Management, Microsoft Learn. https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities (read 24 Dec 2026, stored copy from 20 Dec 2026)
S5. Kong AI Gateway, Kong developer docs. https://developer.konghq.com/ai-gateway/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
S6. AI Rate Limiting Advanced plugin, Kong developer docs. https://developer.konghq.com/plugins/ai-rate-limiting-advanced/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
S7. Trace Context, W3C Recommendation. https://www.w3.org/TR/trace-context/ (read 24 Dec 2026)
S8. Exposition formats, Prometheus docs. https://prometheus.io/docs/instrumenting/exposition_formats/ (read 24 Dec 2026)
S9. OpenAI compatibility, Ollama docs. https://docs.ollama.com/api/openai-compatibility (read 24 Dec 2026, stored copy from 27 Oct 2026)
S10. Generate a chat message (POST /api/chat), Ollama docs. https://docs.ollama.com/api/chat (read 24 Dec 2026, stored copy from 27 Oct 2026)
S11. Learn how EKS Pod Identity grants pods access to AWS services, Amazon EKS User Guide. https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html (read 24 Dec 2026, stored copy from 20 Dec 2026)
S12. About Workload Identity Federation for GKE, Google Cloud documentation. https://docs.cloud.google.com/kubernetes-engine/docs/concepts/workload-identity (read 24 Dec 2026, stored copy from 23 Dec 2026)
S13. Use a Microsoft Entra Workload ID on Azure Kubernetes Service (AKS), Microsoft Learn. https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview (read 24 Dec 2026, stored copy from 22 Nov 2026)
S14. Granting Workloads Access to OCI Resources, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/ContEng/Tasks/contenggrantingworkloadaccesstoresources.htm (read 24 Dec 2026, stored copy from 20 Dec 2026)
S15. Semantic conventions for generative AI systems (moved notice), OpenTelemetry. https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
