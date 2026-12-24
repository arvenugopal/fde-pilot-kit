# System design on four clouds

After this chapter you can answer one AI design question four times: on AWS, Google Cloud, Azure and Oracle Cloud. You can size the load with simple numbers, draw each design as a small diagram, and compare the clouds on eight points. You can also spot the data residency trap that catches many designs in Singapore. The System design cases chapter teaches the method. This chapter applies it to real cloud services.

::: {.added title="Start here"}
**In plain words:** The parts of a good AI system are the same on every cloud: login, private network, model, search index, guardrails, logs. Only the names change, and some regions lack some services. Your job is to pick the parts, prove the numbers, and check where each part really runs.

**Time:** about 45 minutes reading, 25 minutes lab.

**You need:** Python 3.10+, pyyaml, pytest. No cloud account.

**Lab:** `handbook/labs/24a-cloud-design/`
:::

## The idea

Customers often say "we are an AWS shop" or "we are on Azure". An FDE then designs with that cloud's parts. In an interview you may get a twist: "Now do it on Google Cloud." If you only know one cloud's names, you freeze. If you know the job of each part, you just swap names.

There is a second reason. In South East Asia, many customers have a rule like "data must stay in Singapore". Every cloud has a Singapore region. But not every AI service runs there, and some send requests to other countries by design. A design that looks fine on the whiteboard can break the rule in production. The Singapore and Malaysia rules chapter explains why banks care. This chapter shows how to check.

The bank in the question, and all customers and numbers below, are made up (invented). Service names and region facts come from the cloud providers' own pages, read on 24 December 2026. They change often, so check them again before a real design review.

## The question and its numbers

Here is the question we answer four times:

> Design a RAG assistant for 20,000 bank staff. Documents have access rights. Answers must come in under 3 seconds. Data must stay in Singapore.

**RAG** means retrieval-augmented generation: search first, then let a model answer from what was found (see the RAG chapter).

### Clarify first

Ask four questions before you draw anything.

1. **What does "data must stay in Singapore" cover?** Stored documents only? Or also prompts while the model processes them, logs, backups and vendor support access? Write the answer down. It decides the design.
2. **What are "access rights"?** Usually groups from the bank's directory, such as "Branch managers" or "Compliance". Who maintains them? How fast must a change apply?
3. **Under 3 seconds for what?** The first words on screen, or the full answer? Streaming makes the first words come fast.
4. **How many documents, and how often do they change?** Say 200,000 policy pages, updated daily.

### Estimate the load

Not all 20,000 staff ask at once. Assume 20% are active in the busiest hour, and each asks 4 questions. Each question sends about 3,000 tokens to the model (question plus passages) and gets 300 back. A **token** is a piece of a word; English text has about 0.75 words per token.

The lab function does the sum:

```{.python include="labs/24a-cloud-design/solution.py" region="capacity"}
```

The result: 4,000 active users, 16,000 questions per hour, 4.44 requests per second, and 880,000 tokens per minute. This matters for two reasons. Model services set quotas in **tokens per minute (TPM)**. And cost grows with tokens. Now the bank says "assume 30% active, 6 questions each and longer passages". The same function gives 10 requests per second and 3.84 million tokens per minute. Ask for the quota early: a quota increase can take days.

### The time budget

Three seconds is not much. Split it before you pick services.

| Step | Budget | Note |
|---|---|---|
| Login check and access groups | 50 ms | Cache the user's groups for a few minutes |
| Mask personal data in the question | 20 ms | Code, not a model |
| Search: keyword and vector, with a filter on groups | 250 ms | Filter inside the search, not after it |
| Rerank the top 50 | 200 ms | Optional; drop it if the budget is tight |
| Guardrail on the input | 150 ms | Prompt injection and topic check |
| Model: time to first token | 1,000 ms | Depends on model size and region |
| Stream the rest of the answer | 1,000 ms | 300 tokens at a typical rate |
| Guardrail on the output and log | 150 ms | Can run on chunks while streaming |
| **Total** | **2,820 ms** | About 180 ms spare |

The budget tells you two things. A model far away, in another country, adds network time to every step that calls it. And a large model may not fit the first-token budget. A smaller model with good retrieval often wins.

### The parts every answer has

```text
[Staff browser] -> [Entry: login, limits] -> [App: steps, state]
     [App] -> [Mask PII] -> [Search with group filter] -> [Rerank]
     [App] -> [Input guardrail] -> [Model in region] -> [Output check]
     [App] -> [Audit log, metrics, cost]
[Ingest job] -> [Parse] -> [Chunk + groups] -> [Embed] -> [Index]
```

**PII** is personally identifiable information. A **guardrail** is a check before or after the model, such as blocking prompt injection. The ingest job copies each document's access groups into every chunk. That is how the search can filter by group.

Now we fill these boxes on each cloud.

## Answer 1: AWS

```text
[Staff] -> [IAM Identity Center + bank IdP] -> [ALB, private]
[ECS app in ap-southeast-1]
  -> [OpenSearch Serverless: vectors + keywords + group filter]
  -> [Model: in-region option, see below]
  -> [Guardrails: app checks or Bedrock Guardrails, see below]
  -> [CloudWatch Logs + CloudTrail, KMS keys]
[S3 documents] -> [Ingest: Bedrock Knowledge Bases or own job]
All traffic to AWS services over VPC interface endpoints (PrivateLink)
```

**Identity.** Staff sign in with the bank's identity provider, connected through IAM Identity Center. The app reads the user's groups from the login token.

**Search.** Amazon OpenSearch Serverless holds vectors and keywords, with the groups as a filter field. Managed Amazon Bedrock Knowledge Bases are available in Asia Pacific (Singapore), `ap-southeast-1` [S2]. They can run the ingest for you. Check that your group filter works in the managed flow before you choose it.

**The model, and the trap.** Amazon Bedrock offers models in three ways. The region table has three columns [S1]:

| Column | Where the request is processed |
|---|---|
| In-Region | Only in the region you call |
| Geo | Any region in a geography, such as APAC |
| Global | Any supported commercial region in the world |

We read the table for `ap-southeast-1`. The models we could see were offered only through Geo or Global routing, not In-Region [S1]. So a call made in Singapore can be processed in another APAC country. That may break the bank's rule.

Bedrock Guardrails have the same pattern. The APAC guardrail profile for source `ap-southeast-1` can route to Mumbai, Osaka, Seoul, Singapore, Sydney and Tokyo [S3].

You have three honest options:

1. **Check the table again at build time.** If a suitable model shows "In-Region" for `ap-southeast-1`, use it.
2. **Host an open model yourself** in `ap-southeast-1`, for example on a SageMaker endpoint or on EC2 GPU instances. You run more, but you control the region. Run your own input and output checks in the app.
3. **Ask the bank to accept APAC processing** for prompts, with data at rest in Singapore. That is a risk decision for the bank, written down, not a decision for you.

::: say
"On AWS I'd keep storage, search and logs in ap-southeast-1. For the model I'd check the Bedrock region table. If the model I need is only offered with APAC or global routing, I raise it as a residency decision for the bank. The fallback is a self-hosted model in Singapore."
:::

## Answer 2: Google Cloud

```text
[Staff] -> [Workforce Identity Federation + bank IdP] -> [Internal LB]
[Cloud Run app in asia-southeast1]
  -> [Vertex AI Vector Search: vectors + group restricts]
  -> [Gemini, regional endpoint asia-southeast1]
  -> [Model Armor in asia-southeast1: input and output checks]
  -> [Cloud Logging + Cloud Audit Logs, Cloud KMS keys]
[Cloud Storage documents] -> [Ingest job or RAG Engine]
Private Service Connect + VPC Service Controls around the project
```

Google's documentation now titles the AI platform "Gemini Enterprise Agent Platform", while its addresses and APIs still say Vertex AI [S4]. Use the name the customer uses.

**Search.** Vector Search is listed for `asia-southeast1` (Singapore) [S4]. Store the access groups as filter tags on each vector, and filter on them in every query.

**The model.** For Gemini, Google says it stores and processes your data only in the region you specify [S4]. Features in experimental or preview status are the exception. The same page says Gemini does not support a "global" location there [S4]. The newer endpoints page adds a warning. A global endpoint is for availability, and you "can't control or know which region your ML processing requests are sent to" [S5]. So: use a regional endpoint in `asia-southeast1`, check that the model you want is listed for Singapore, and avoid preview features for regulated data. When we read the model table, the Singapore column did not render clearly in the text we could see [S5]. Confirm in the console.

**Guardrails.** Model Armor screens prompts and responses. It lists Singapore (`asia-southeast1`) as a location [S7]. Feature availability can differ by region, so check the feature page too [S7].

**A boundary for the whole project.** Assured Workloads has a **Singapore Data Boundary**. It limits a folder of projects to Singapore regions. Generative AI on Vertex AI and Vector Search are on its list of supported products [S6]. Products not on the list are unsupported inside the boundary [S6]. This gives the bank's auditors one control to check instead of many.

## Answer 3: Azure

```text
[Staff] -> [Microsoft Entra ID, Conditional Access] -> [App Gateway]
[Container Apps in Southeast Asia]
  -> [Azure AI Search: vectors + keywords + semantic ranker,
      security filter on group ids]
  -> [Azure OpenAI in Foundry, Standard (regional) deployment]
  -> [Content Safety / Prompt Shields, or own checks, see below]
  -> [Azure Monitor + Entra audit logs, Key Vault keys]
[Blob Storage documents] -> [Indexer]
Private Endpoints for every service, public access off
```

Azure's Singapore region is called **Southeast Asia** (`southeastasia`).

**Identity.** Microsoft Entra ID, with the bank's Conditional Access rules. The group ids in the token go into the search filter.

**Search.** Azure AI Search lists Southeast Asia with AI enrichment, semantic ranker and availability zones [S10]. A **semantic ranker** reranks results with a language model. **Availability zones** are separate data centres in one region, so one failure does not stop the service.

**The model, and the trap.** Azure OpenAI models in Microsoft Foundry have deployment types [S8]:

| Deployment type | Where prompts are processed |
|---|---|
| Global Standard | "May be processed in any Azure region" [S8] |
| Data Zone Standard | Only within a Microsoft data zone: US, EU or Asia Pacific [S8] |
| Standard (regional) | Within the customer's chosen Azure geography [S8] |

For "data stays in Singapore", you want a **Standard** deployment in Southeast Asia. But Standard is not offered for every model in every region. The region availability table we read did not list Southeast Asia in the rows we could see [S9]. So check in the Foundry portal which models you can deploy as Standard in Southeast Asia. The model you want may be only Global or Data Zone. Then it is the same decision as on AWS. Pick another model, host one yourself, or get the bank's sign-off.

**Guardrails.** Azure AI Content Safety has Prompt Shields for injection attacks. The region table we read showed only American regions in its visible part [S11]. Check the Asia Pacific tab. If it is not in Southeast Asia, run your own checks in the app.

## Answer 4: Oracle Cloud (OCI)

```text
[Staff] -> [OCI IAM identity domain + bank IdP] -> [Private LB]
[OKE app in ap-singapore-1]
  -> [Autonomous AI Database: VECTOR column + SQL filter on groups]
  -> [Open model on OCI GPU compute in ap-singapore-1 (check shapes)]
  -> [Own guardrail checks in the app]
  -> [OCI Logging + OCI Audit, OCI Vault keys]
[Object Storage documents] -> [Ingest job, in-database embeddings]
Backup and DR to ap-singapore-2 (Singapore West)
```

OCI has two regions in Singapore: Singapore, `ap-singapore-1`, and Singapore West, `ap-singapore-2` [S12]. The first opened on 31 October 2021 [S13].

**The model, and the biggest trap.** OCI Generative AI lists both Singapore regions as **CPU-only regions** [S12]. On-demand calls there are routed to models hosted in GPU regions elsewhere, through a routing profile [S12]. For those regions, the page also lists the Embedding API, dedicated AI clusters, model import and guardrails as not available [S12]. So OCI's managed AI in Singapore sends prompts out of Singapore by design.

For strict residency on OCI:

- **Host an open model yourself** on OCI GPU compute in `ap-singapore-1`. Check that the GPU shapes exist in that region. Oracle's own pages warn that a listed shape does not confirm availability in your region [S15].
- **Keep vectors in the database.** Oracle AI Vector Search stores embeddings in a `VECTOR` column next to business data. It can create embeddings inside the database with imported ONNX models [S14]. An **ONNX** model is a model in a standard file format that many tools can run. The access filter is then a normal SQL `WHERE` clause on the groups.
- **Write your own guardrails** in the app, because the managed ones are not offered in Singapore [S12].

Oracle is a strong choice when the bank's core data already sits in Oracle databases. The search runs next to the data, with the database's own access controls.

## The four answers side by side

| Point | AWS | Google Cloud | Azure | Oracle (OCI) |
|---|---|---|---|---|
| Identity | IAM Identity Center + bank IdP | Workforce Identity Federation | Microsoft Entra ID | OCI IAM identity domains |
| Private network | VPC + PrivateLink endpoints | VPC + Private Service Connect, VPC Service Controls | VNet + Private Endpoints | VCN + private endpoints, service gateway |
| Model hosting | Bedrock (check In-Region) or self-hosted | Gemini regional endpoint | Azure OpenAI Standard deployment | Self-hosted on GPU compute |
| Vector store | OpenSearch Serverless; Knowledge Bases | Vertex AI Vector Search | Azure AI Search | AI Vector Search in the database |
| Guardrails | Bedrock Guardrails (APAC routing) or own | Model Armor in Singapore | Content Safety (check region) or own | Own checks in the app |
| Logging | CloudTrail, CloudWatch | Cloud Audit Logs, Cloud Logging | Azure Monitor, Entra logs | OCI Audit, OCI Logging |
| Region and residency | Storage in Singapore; model routing may be Geo or Global | Singapore Data Boundary available; avoid global endpoint | Standard keeps processing in geography; Global does not | Managed GenAI routes out; self-host for residency |
| Typical failure | Quota (TPM) too low; cross-region routing by default | Model not offered in Singapore; preview feature used | Model only as Global; quota per region | GPU shape not in region; more to run yourself |

Read the last two rows twice. The cloud that looks easiest on paper may need the most work to meet a residency rule.

::: mistake
"The app runs in the Singapore region, so the data stays in Singapore." The app does. The model call, the guardrail call, the backup and the vendor's support team may not. Draw an arrow for every call, and write a region on every arrow.
:::

## Four more design prompts

Use the same steps for each: clarify, estimate, draw the simple path, then go deep on the hard part. The outlines below give the key points.

### 1. High-volume document extraction

*"Extract 40 fields from 2 million scanned loan files a month."*

- **Clarify:** which fields, what accuracy per field, and any deadline per file. What happens to fields with low confidence?
- **Estimate:** 2 million a month is about 46 files a minute on a 24-hour day. It is a batch job, not a chat. Use the provider's batch mode where it exists; it is usually cheaper.
- **Design:** a queue, OCR (text recognition) and a model that returns JSON in a fixed schema. Then validation in code (dates, sums, IDs) and a review queue for people.
- **Hard part:** measure accuracy per field on a labelled sample of 500 files. Route only the doubtful fields to people.
- **Cloud parts:** a queue (SQS, Pub/Sub, Service Bus, OCI Queue), object storage, and a document AI service if it runs in the region.

### 2. A voice agent for a clinic contact centre

*"Answer calls for 30 clinics: book, move and cancel appointments."*

- **Clarify:** languages (English, Mandarin, Malay, Tamil in Singapore) and opening hours. What may the agent never do (medical advice)? How does a call go to a person?
- **Estimate:** peak calls at the same time, not calls per day. 30 clinics with 3 lines each means 90 calls at once at most.
- **Design:** telephony, streaming speech to text, a small fast model and tools for the booking system. Then text to speech, and handover to a person with the transcript.
- **Hard part:** silence feels long on a phone. Keep each turn under about one second. Confirm the patient's identity in code, not by the model.
- **Rules:** health data is sensitive. Masked transcripts, short retention, and a clear "you are talking to an automated assistant" line.

### 3. An internal coding assistant

*"Give 800 developers a coding assistant that knows our code."*

- **Clarify:** which repositories and languages. Can code leave the company network? Who sees which repository?
- **Estimate:** completions are many and small. Chat questions are fewer but larger. Plan the token quota for the completions.
- **Design:** IDE plugin, a gateway that checks the user and the repository rights, code search index, model, logs of prompts without secrets.
- **Hard part:** secrets in code. Scan the index and the prompts for keys and passwords. Block them before the model sees them.
- **Measure:** acceptance rate of suggestions and time to merge, not "lines of code written".

### 4. An agent that files IT tickets

*"Staff describe a problem in chat; the agent files the ticket."*

- **Clarify:** which ticket system and which fields. May the agent also close or change tickets?
- **Design:** chat, a model that fills a ticket form, and a tool gateway that checks every field in code. Add a confirmation step ("File this ticket? Yes / No") before the write.
- **Hard part:** the agent writes into another system. Give it one tool with one action and a service account with only that right. Add an idempotency key, so a retry does not file two tickets. An **idempotency key** is a unique id per request, so the second copy is ignored.
- **Rules:** Singapore's agentic AI framework asks you to bound the risk upfront. Limit tools, data and autonomy (see the Singapore and Malaysia rules chapter).

## How to draw it on a whiteboard in 45 minutes

| Minutes | What you do | What is on the board |
|---|---|---|
| 0 to 6 | Clarify: users, data, rights, latency, residency, worst mistake | Five lines of requirements in a corner |
| 6 to 10 | Estimate load and tokens aloud | Three numbers: requests per second, TPM, documents |
| 10 to 18 | Draw the simple path for one question | Five boxes, left to right |
| 18 to 24 | Add the ingest path and the access groups | Second row of boxes |
| 24 to 30 | Write the cloud service in each box, and the region on each arrow | Names under boxes, regions on arrows |
| 30 to 36 | Go deep where the interviewer points: often rights or residency | A small zoom box |
| 36 to 41 | Failures: model down, quota hit, index stale, wrong answer | A list with "what the user sees" |
| 41 to 45 | Summary: goal, design, main risk, first two weeks | Three lines, circled |

Two tips. Leave the right third of the board empty for the deep dive. And say the numbers before you draw: "4 requests per second" changes how the interviewer listens to the rest.

## How you are scored

This rubric is ours, built from what design rounds usually reward. Use it to grade a mock answer.

| Area | Weak (1) | Good (2) | Strong (3) |
|---|---|---|---|
| Clarifying | Starts drawing at once | Asks about users and volume | Also asks what residency and rights mean, and the worst mistake |
| Numbers | None | Requests per second | Requests, tokens per minute, cost driver, time budget |
| Simple path | Fifteen boxes | One clear path | One path, then adds parts on request |
| Access rights | "The model will know" | Filter after search | Filter inside search, groups copied at ingest, change delay stated |
| Cloud services | Vague names | Correct names | Correct names and the region limits of each |
| Residency | Not mentioned | "Use the Singapore region" | Checks model routing, guardrails, backups, support access |
| Failures | Not mentioned | Lists failures | Says what the user sees and how you detect each |
| Trade-offs | One option | Two options | Two options with a clear reason and when to switch |

A score of 18 or more out of 24 is a strong answer.

## Lab: Numbers and checks for a four-cloud design

You will write three functions. `capacity` does the load sums. `pick_services` reads the service table in `services.yaml`. `residency_check` reads designs from `designs.yaml` and lists every part that could break a Singapore-only rule.

```{.python include="labs/24a-cloud-design/solution.py" region="residency"}
```

1. Look at the lab. Run from the repo root `fde-pilot-kit/`.

```bash
ls handbook/labs/24a-cloud-design
```

```text
designs.yaml
expected_output.txt
services.yaml
solution.py
starter.py
test_24a_cloud_design.py
```

2. Run the tests on the starter. They fail until you write the code.

```bash
python3 -m pytest handbook/labs/24a-cloud-design 2>&1 | tail -1
```

```text
9 failed, 1 passed in 0.10s
```

The one test that passes checks that every cloud in `services.yaml` has the same list of needs. Each failure shows a hint like `NotImplementedError: TODO: rps = active * q / 3600`.

3. Write `capacity`, then `pick_services`, then `residency_check`. The test file shows the exact strings the findings must have.

4. Check the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/24a-cloud-design 2>&1 | tail -1
```

```text
10 passed in 0.04s
```

5. Run the report:

```bash
python3 handbook/labs/24a-cloud-design/solution.py
```

```text
1. Capacity for 20,000 staff (invented numbers)
   active_users           4,000
   requests_per_hour      16,000
   requests_per_second    4.44
   tokens_per_minute_in   800,000
   tokens_per_minute_out  80,000
   tokens_per_minute      880,000
2. Services per cloud
   aws
     model         Amazon Bedrock (check In-Region column for the model)
     vector_store  Amazon OpenSearch Serverless or Aurora PostgreSQL pgvector
     guardrails    Amazon Bedrock Guardrails
   gcp
     model         Gemini on Vertex AI, regional endpoint (not global)
     vector_store  Vertex AI Vector Search or AlloyDB with pgvector
     guardrails    Model Armor
   azure
     model         Azure OpenAI in Foundry, Standard (regional) deployment
     vector_store  Azure AI Search
     guardrails    Azure AI Content Safety and Prompt Shields
   oracle
     model         Self-hosted open model on OCI GPU compute in-region
     vector_store  Oracle AI Vector Search in Autonomous AI Database
     guardrails    Own checks in the app (OCI guardrails not offered there)
3. Residency check (allowed: Singapore regions only)
   aws_draft: 3 finding(s)
     - Bedrock Guardrails: geo routing may leave the allowed regions
     - Bedrock model: geo routing may leave the allowed regions
     - S3 documents: backup in ap-southeast-2 not allowed
   aws: 0 finding(s)
   gcp: 0 finding(s)
   azure_draft: 2 finding(s)
     - Content Safety: no region given
     - OpenAI GlobalStandard: global routing may leave the allowed regions
   azure: 0 finding(s)
   oracle: 0 finding(s)
```

Read the findings. The AWS draft used Geo routing for the model and the guardrail, and backed up documents to Sydney (`ap-southeast-2`). The Azure draft used a Global deployment and forgot to give Content Safety a region. Both "fixed" designs move these parts back to Singapore. The Oracle design backs up to `ap-singapore-2`, which is also in Singapore, so it passes.

6. Try a busier bank. Change the numbers and see the token rate grow:

```bash
python3 - <<'EOF'
import sys
sys.path.insert(0, "handbook/labs/24a-cloud-design")
import solution as s
for k, v in s.capacity(20000, 0.3, 6, 6000, 400).items():
    print(k, v)
EOF
```

```text
active_users 6000
requests_per_hour 36000
requests_per_second 10.0
tokens_per_minute_in 3600000
tokens_per_minute_out 240000
tokens_per_minute 3840000
```

3.84 million tokens per minute is more than four times the first case. Ask the cloud provider for that quota before the pilot, not after.

7. Extend it. Add a design `gcp_draft` to `designs.yaml` with a component `{name: Gemini global endpoint, region: global, routing: global}`. Run the report. You should see two findings for it: the region is not allowed, and the routing is global.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `requests_per_second` is 266.67 | You divided by 60, not by 3,600 | Questions are per hour; an hour has 3,600 seconds |
| Token numbers are 60 times too small | You used requests per second times tokens | Tokens per minute = requests per second × 60 × tokens |
| `KeyError: 'ibm'` instead of `ValueError` | You indexed the table directly | Check `if cloud not in table` first and raise `ValueError` |
| A need disappears from the output | You skipped unknown needs | Map them to "not in table", so the gap is visible |
| Test expects a sorted list but fails on order | You returned findings in file order | `return sorted(findings)` |
| `yaml.parser.ParserError` in `designs.yaml` | A `{...}` line broke over two lines without indentation | Indent the second line, or write the component as a block |
| A design passes but uses another country | The region was missing and you skipped the component | A missing region is a finding, not a pass |

## In the interview

::: say
"Before I draw, I want to pin down 'data must stay in Singapore'. Stored data only, or also model processing, logs, backups and support access? That one answer changes which model service I can use."
:::

::: say
"The parts are the same on every cloud. Identity, private network, search with a group filter, model, guardrails, logs. I'll draw it once, then write the service names for your cloud under each box."
:::

::: say
"At 4.4 requests per second and about 880,000 tokens per minute, the first limit we hit is the model quota, not compute. I'd request the quota in week one."
:::

::: {.practice title="The interviewer says: 'The model you want is not offered in-region in Singapore. What now?'"}
Give your options and how you would choose.

::: answer
Three options. One: pick another model that is offered in-region, and measure it on our eval set; a smaller model with good retrieval may be enough. Two: host an open model in the Singapore region myself, on GPU instances; more operations work, but full control of the region. Three: ask the bank's risk team whether regional processing, for example in APAC, is acceptable for prompts while stored data stays in Singapore. I don't decide the third option; I bring the facts: which countries, what is logged there, and what the contract says. I would choose by the eval score and the bank's written risk decision.
:::
:::

::: {.practice title="Make the same design work on Oracle Cloud"}
What changes on OCI compared with AWS?

::: answer
OCI's two Singapore regions are CPU-only for its managed Generative AI, so managed model calls are routed to other regions. For strict residency, I host an open model on OCI GPU compute in ap-singapore-1, after checking that the GPU shape exists there. I keep vectors in Oracle AI Vector Search inside the database. The access filter is then a SQL condition, and embeddings can be made in the database. Guardrails are my own code, because the managed ones are not offered in those regions. Backups go to ap-singapore-2, which is also in Singapore.
:::
:::

## Check yourself

1. 10,000 staff, 25% active at peak, 2 questions each per hour. How many requests per second?

::: answer
10,000 × 0.25 × 2 = 5,000 per hour. 5,000 / 3,600 = about 1.39 requests per second.
:::

2. What is the difference between Bedrock's In-Region and Geo columns?

::: answer
In-Region processes the request only in the region you call. Geo can route it to any region in a geography, such as APAC.
:::

3. Which Azure OpenAI deployment type keeps prompt processing within your chosen geography?

::: answer
Standard (regional). Data Zone keeps it within a wider data zone; Global Standard may process in any Azure region.
:::

4. Why should the access filter run inside the search, not after it?

::: answer
If you filter after search, the top results may all be documents the user may not read. You then return too few answers, or you leak hints. Filtering inside the search keeps the full top list for that user.
:::

5. Name three parts of a design, other than the app, that can break a "data stays in Singapore" rule.

::: answer
The model call, the guardrail call and the backups. Also logs shipped to another region and vendor support access.
:::

## Sources

S1. Regional availability by models, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html (read 24 Dec 2026)

S2. Supported AWS Regions for managed knowledge bases, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-regions.html (read 24 Dec 2026)

S3. Supported Regions for cross-Region guardrail inference, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-cross-region-support.html (read 24 Dec 2026)

S4. Locations for machine learning services, Google Cloud documentation. https://docs.cloud.google.com/vertex-ai/docs/general/locations (read 24 Dec 2026)

S5. Deployments and endpoints, Gemini Enterprise Agent Platform, Google Cloud documentation. https://docs.cloud.google.com/gemini-enterprise-agent-platform/resources/locations (read 24 Dec 2026)

S6. Singapore Data Boundary, Assured Workloads, Google Cloud documentation. https://docs.cloud.google.com/assured-workloads/docs/data-boundaries/singapore-data-boundary (read 24 Dec 2026)

S7. Model Armor locations, Google Cloud documentation. https://docs.cloud.google.com/model-armor/locations (read 24 Dec 2026)

S8. Understanding deployment types in Microsoft Foundry Models, Microsoft Learn. https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/deployment-types (read 24 Dec 2026)

S9. Region availability for Foundry Models sold by Azure, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability (read 24 Dec 2026)

S10. Supported regions, Azure AI Search, Microsoft Learn. https://learn.microsoft.com/et-ee/azure/search/search-region-support (read 24 Dec 2026)

S11. Region availability and service limits, Azure AI Content Safety, Microsoft Learn. https://learn.microsoft.com/en-us/azure/ai-services/content-safety/region-availability (read 24 Dec 2026)

S12. Generative AI in CPU-Only Regions, Oracle Cloud Infrastructure documentation. https://docs.oracle.com/en-us/iaas/Content/generative-ai/cpu-only-regions.htm (read 24 Dec 2026)

S13. New Region in Singapore, Singapore, OCI release notes. https://docs.oracle.com/en-us/iaas/releasenotes/changes/03919d8e-49fa-4550-92b6-6e617dee5f19/ (read 24 Dec 2026)

S14. Overview of Oracle AI Vector Search, Oracle AI Database 26ai documentation. https://docs.oracle.com/en/database/oracle/oracle-database/26/vecse/overview-ai-vector-search.html (read 24 Dec 2026)

S15. Compatible AI Singapore SEA-LION Models (hardware and region notes), OCI Generative AI documentation. https://docs.oracle.com/en-us/iaas/Content/generative-ai/imported-ai-singapore-models.htm (read 24 Dec 2026)
