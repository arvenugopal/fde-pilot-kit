# Oracle track: OCI Generative AI

After this chapter you can design an AI system on Oracle Cloud Infrastructure (OCI) for a regulated customer. You can name the OCI service for each part of a RAG system and its match on AWS, Azure and Google Cloud. You can write OCI policy statements that give an app only what it needs. You can also explain a fact that surprises many teams: in Singapore, OCI runs on-demand models in another region. In the lab you check policies with Python and test a secure Terraform plan without an OCI account.

::: {.added title="Start here"}
**In plain words:** On OCI, every permission is a sentence like "allow this group to use that thing in this compartment". Get the sentences right, keep traffic on a service gateway, and know where the model really runs.

**Time:** about 50 minutes reading, 30 minutes lab.

**You need:** Python 3.10+ and pytest. Terraform 1.7 or newer for the Terraform part. No OCI account.

**Lab:** `handbook/labs/12d-oracle/`
:::

## The idea

Many banks, telcos and governments run Oracle databases. Some already moved them to OCI. For them, putting AI next to the data is attractive. The documents and the customer records are already there. The security team already knows OCI's rules.

**OCI Generative AI** is Oracle's managed model service. It offers chat models from several vendors, an embedding model, and two ways to run them [S1]:

- **On-demand:** you share Oracle's capacity and pay per use.
- **Dedicated AI cluster:** you rent GPUs for your own models and pay per hour.

The chat models come from Cohere, Google (Gemini), Meta (Llama), OpenAI (gpt-oss) and xAI (Grok). The embedding model listed is Cohere Embed 4 [S1]. Some models can also be fine-tuned on a dedicated cluster [S1] [S23].

For an FDE, OCI has two things you must understand on day one. First, its permission model is different from AWS and Azure. Access is written as plain-language **policy statements**, and resources live in **compartments**. Second, model availability is very regional. Not every region hosts models. Singapore is one of the regions that does not, and that changes the design for a Singapore bank.

::: say
"Before I draw anything on OCI, I check two things: which region hosts the model, and which compartment the app lives in. The first decides where the data is processed. The second decides who can touch it."
:::

This chapter goes deep on OCI only. The general ideas of private endpoints, proxies and tokens are in the Cloud, networks and login chapter.

## The services in one table

The last three columns give the closest match on the other clouds. They are pointers only: the services are similar, not equal. The AWS, Google Cloud and Azure tracks check their own details.

| OCI service | What it does | AWS | GCP | Azure |
|---|---|---|---|---|
| OCI Generative AI | Chat and embedding models, on-demand or dedicated | Amazon Bedrock | Vertex AI (Gemini Enterprise Agent Platform) | Microsoft Foundry |
| OCI Generative AI Agents | Agents with knowledge bases over your data | Bedrock Agents, Bedrock Knowledge Bases | Agent Runtime, Vertex AI RAG Engine | Foundry Agent Service, Azure AI Search |
| Oracle AI Database 26ai, OCI OpenSearch | Store and search vectors | OpenSearch Serverless, Aurora pgvector | Vector Search, AlloyDB | Azure AI Search, PostgreSQL |
| OCI Generative AI guardrails | Content moderation, prompt injection, PII | Bedrock Guardrails | Model Armor | Azure AI Content Safety |
| OCI IAM policies | Statements that allow actions | IAM policies | IAM | Azure RBAC |
| Compartment | A folder for resources and rights | Account, OU | Project, folder | Resource group, subscription |
| Dynamic group, resource principal | An identity for code, with no password | IAM role | Service account | Managed identity |
| Service gateway, private endpoint | Reach Oracle services without internet | VPC interface endpoint | Private Google Access, Private Service Connect | Private Endpoint |
| OCI Vault | Encryption keys and secrets | KMS, Secrets Manager | Cloud KMS, Secret Manager | Key Vault |
| Object Storage | Buckets for documents | S3 | Cloud Storage | Blob Storage |
| OKE, Functions, Container Instances | Kubernetes, functions or plain containers | EKS, Lambda, ECS on Fargate | GKE, Cloud Run | AKS, Functions, Container Apps |
| OCI Audit, Logging | Who did what | CloudTrail | Cloud Audit Logs | Activity log, Azure Monitor |
| Cloud Guard, Security Zones | Detect and block bad settings | AWS Config, Security Hub | Security Command Center | Azure Policy, Defender for Cloud |

## Identity: who may call the model

### Compartments

A **compartment** is a container for resources. It works like a folder with its own access rules. Compartments can be nested. The top one is the **tenancy**, which is your whole OCI account. A good design puts the AI pilot in its own compartment. Then one policy can cover exactly the pilot's resources and nothing else.

### The policy sentence

OCI writes permissions as sentences. The basic form is [S11]:

```text
Allow <subject> to <verb> <resource-type> in <location> where <conditions>
```

The **subject** is who gets the right. It can be a group, a dynamic group, any-group or any-user [S11]. The **verb** is how much. There are four verbs, and each includes the one before [S12]:

| Verb | Lets you |
|---|---|
| `inspect` | List resources, without confidential data |
| `read` | Get the resource and its metadata |
| `use` | Work with existing resources. Usually not create or delete |
| `manage` | Everything, including create and delete |

The **location** is `tenancy` or a compartment. You can name the compartment, give its OCID, or give a path like `Project-A:Project-A2` [S13]. An **OCID** is the unique ID of an OCI resource. By default, the compartment in a statement is a direct child of the compartment that holds the policy [S13]. So you attach the pilot's policy to the parent of the AI compartment.

### Resource types for Generative AI

OCI groups related resource types into a **family**. For Generative AI the family is `generative-ai-family`. It includes types such as `generative-ai-chat`, `generative-ai-text-embedding`, `generative-ai-model`, `generative-ai-endpoint` and `generative-ai-apikey` [S5]. To call Chat, the minimum is `use generative-ai-chat` [S6]. The `inspect` and `read` verbs give no chat operations [S6].

Oracle's own examples give `manage generative-ai-family` to a group. Oracle recommends such broad grants only for administrators or sandbox users [S5]. An app needs far less.

### Identities for code

A person signs in. Code needs another way. OCI has three:

| Way | What it is | Used by |
|---|---|---|
| Instance principal | A compute instance acts as itself | Virtual machines |
| Resource principal | A service resource acts as itself, with a short-lived token | Functions, agents, data jobs |
| Workload identity | A Kubernetes service account acts as itself | OKE pods |

Instances and resources join a **dynamic group** through a **matching rule**. A rule picks members by compartment, OCID, type or tag [S14]. For example, all functions in one compartment [S15]:

```text
ALL {resource.type = 'fnfunc',
     resource.compartment.id = '<ai-compartment-ocid>'}
```

A dynamic group has no rights until a policy names it [S14]. Two delays catch people out. After you change a matching rule, allow about an hour for it to take effect [S14]. A function's resource principal token is cached for 15 minutes, so policy changes can take that long too [S15].

### The app's policy

Here is the policy the lab's Terraform makes. The names come from the variable `name = "sgbank"`:

```text
allow dynamic-group sgbank-app-dg to use generative-ai-family
  in compartment sgbank-ai

allow dynamic-group sgbank-app-dg to read objects
  in compartment sgbank-ai where target.bucket.name = 'sgbank-rag-docs'
```

Each statement is one line in the real policy. We wrap them here to fit the page. The first statement uses the family with `use`, so the app can call chat and embeddings but cannot create or delete anything. You can go narrower with `use generative-ai-chat` [S6]. The second statement lets the app read one bucket only.

::: mistake
"Allow any-user to ..." looks handy. It grants access to all users, resource principals, instance principals and service principals in the tenancy. Oracle recommends against it [S11]. If a guide needs any-user, add a `where` clause that names the principal type. Oracle's own agent examples do this, with `request.principal.type='genaiagent'` [S7].
:::

## Private networking: keep traffic off the internet

The customer's app runs in a **VCN** (virtual cloud network). The app's subnet must be **private**. On OCI that means two settings on the subnet. Its network cards get no public IP addresses. And no traffic may come in from the internet [S33].

The app still needs Oracle services, such as Object Storage and Generative AI. A **service gateway** gives that path. Traffic "travels over the Oracle network fabric and never traverses the internet" [S18]. The resources can use only private IP addresses [S18].

A service gateway enables one **service CIDR label** [S18]:

| Label | Covers |
|---|---|
| All `<region>` Services in Oracle Services Network | All supported services in that region |
| OCI `<region>` Object Storage | Only Object Storage |

Use the first one for AI work. Oracle's list shows the Generative AI inference and management APIs as reachable through a service gateway [S19]. The Generative AI docs describe the same set-up [S17]. You make a service gateway for all services and a route rule to it. Then a private subnet uses that route table.

Two limits matter. A VCN can have only one service gateway [S17]. And a service gateway reaches only services *in the same region* as the VCN [S18].

This is the lab's network:

```{.hcl include="labs/12d-oracle/terraform/main.tf" region="network"}
```

The route rule uses `destination_type = "SERVICE_CIDR_BLOCK"`. Its destination is the label from the data source `oci_core_services`, not an IP range [S29]. And the subnet:

```{.hcl include="labs/12d-oracle/terraform/main.tf" region="subnet"}
```

### Private endpoints

OCI Generative AI also has **private endpoints**. A private endpoint is a private IP inside your VCN, in a private subnet [S20]. The model must run on a dedicated AI cluster. You attach that cluster's endpoint to the private endpoint [S20]. Before you create one, you need policies for `generative-ai-private-endpoint` and for the VCN [S21]. So for on-demand models, the service gateway is the private path. For dedicated clusters, a private endpoint gives a fixed private address.

### The Singapore question: where the model runs

This section is the most important one for a Singapore customer. Read it slowly.

OCI hosts Generative AI models in a list of regions. In Asia Pacific, that list has two: India South (Hyderabad, `ap-hyderabad-1`) and Japan Central (Osaka, `ap-osaka-1`) [S2]. The other hosting regions are in Brazil, Germany, Saudi Arabia, the UAE, the UK and the USA [S2].

Singapore (`ap-singapore-1`) is a **CPU-only region** for Generative AI [S3]. In such a region, on-demand inference "runs on models hosted in other regions" [S3]. A **routing profile** sends each request to one or more GPU regions that you choose. Oracle's own example is a Singapore profile that sends `openai.gpt-oss-120b` to Frankfurt [S3]. Since 20 October 2026, routing profiles work from 30 commercial regions [S4].

In a CPU-only region some features are missing [S3]:

| Available from Singapore | Not available from Singapore |
|---|---|
| Chat API through a routing profile | Dedicated AI clusters and model endpoints |
| Gemini, Grok, Llama, Cohere and gpt-oss chat models | The Embedding API |
| Private endpoints for Gemini and Grok | Model import |
| API keys | Guardrails (under governance features) |
| Some agent features with short-term memory | Vector stores, file search, long-term memory |

The Playground shows the **routed model** and the **serving region**, so you can see where a request ran [S3].

What does this mean for a bank in Singapore?

- **The prompt leaves Singapore.** It is processed in the GPU region of the routing profile. The risk and legal teams must approve that region first.
- **Embeddings need a plan.** The Embedding API is not available in a CPU-only region [S3]. You embed in a hosting region, or you use another embedding method.
- **The service gateway covers the first hop only.** It reaches the Singapore entry point, because it is regional [S18]. Ask Oracle how routed traffic travels and where it is logged. Write the answer into the design.

::: say
"On OCI, Singapore routes on-demand inference to another region. So I ask the bank first: may prompts be processed in Osaka, Hyderabad or Frankfurt? If not, we need a different model plan, not a different network diagram."
:::

## RAG on this cloud

The RAG chapter teaches the method. On OCI you can build it two ways.

### Option 1: Generative AI Agents with a knowledge base

**OCI Generative AI Agents** is a managed service for agents. An agent can use a **knowledge base** with one data source [S8]. The data store can be one of three [S8]:

| Data store | What you bring |
|---|---|
| Object Storage | Files in a bucket. The service ingests them |
| OCI OpenSearch | Your own index, chunked to files under 512 tokens each |
| Oracle AI Database 26ai (or MySQL HeatWave) vector search | Your own vector table |

The agent itself needs rights. Oracle's fine-grained example lets the agent principal use chat and read models in one compartment [S7]:

```text
allow any-user to use generative-ai-chat
  in compartment <agent-compartment>
  where any {request.principal.type='genaiagent'}
```

Ingestion jobs that run longer than 24 hours need their own dynamic group and the right to read the bucket [S7]. Oracle warns that you cannot restrict that right by object name or prefix. Ingestion may fail if you try [S7].

Check the region list before you choose this option. The release notes list Generative AI Agents in Chicago, Frankfurt, London, Osaka, Sao Paulo, Ashburn and Phoenix [S9]. Singapore is not on that list. For a Singapore bank, the agent would run in Osaka or another listed region.

### Option 2: build it yourself next to the data

Many Oracle customers keep their records in Oracle Database. If the bank runs Oracle AI Database 26ai in Singapore, you can store chunks and vectors there. Your app searches there, with the user's rights. Then it sends only the top passages to the chat model through the routing profile. The documents and the index stay in Singapore. Only the question and a few passages travel.

| | Option 1: Agents | Option 2: your own RAG |
|---|---|---|
| Effort | Low. Managed ingestion | Higher. You write chunking and search |
| Where the index lives | In the agent's region | Where you choose, for example Singapore |
| Rights per user | Check what the service supports | You filter inside your own query |
| Good for | A fast pilot where the region is approved | Strict residency, existing Oracle data |

::: say
"If the bank already runs Oracle Database in Singapore, I keep the index there. Only the question and five passages go to the model. That is a much smaller residency question than shipping all documents to another region."
:::

### Safety filters

OCI Generative AI **guardrails** check text before and after the model [S10]:

- **Content moderation:** hate, harassment, sexual content, violence, self-harm.
- **Prompt injection:** direct attacks, and indirect ones hidden in documents.
- **PII detection:** names, emails, phone numbers and more.
- **Topic management:** your own list of topics, from version 1.2.0.

There are two ways to apply them [S10]. On a dedicated cluster endpoint you set them on the endpoint, in **Inform** or **Block** mode. For on-demand models, Oracle recommends the standalone **ApplyGuardrails** API: your app sends the text and decides what to do with the result.

Three details matter in Asia. PII detection and topic management support English only [S10]. PII detection always runs in the entry region [S10]. And the CPU-only page lists guardrails as not available there [S3], while the guardrails page describes header-based routing in commercial regions [S10]. Test the call from Singapore before you promise it.

## Deploy the app

| Option | Identity | Good when | Watch out for |
|---|---|---|---|
| OCI Functions | Resource principal through a dynamic group [S15] | Short, event-driven work | Token cached for 15 minutes [S15] |
| OKE (Kubernetes) | Workload identity per service account [S16] | The bank already runs Kubernetes | Enhanced clusters only. Not with dynamic groups. SDK only [S16] |
| Container Instances | Check its docs for resource principal support | One container, no cluster to run | Check the resource type for the matching rule |

The lab's dynamic group matches functions in the AI compartment. For OKE you write the condition on the policy instead. Oracle's example names the namespace, service account and cluster [S16]:

```text
Allow any-user to manage objects in tenancy where all {
  request.principal.type = 'workload',
  request.principal.namespace = 'finance',
  request.principal.service_account = 'financeserviceaccount',
  request.principal.cluster_id = '<cluster-ocid>'}
```

That example uses `manage` and `in tenancy`, because it shows the syntax. For your app, use `use` or `read`, and name the compartment. The lab's checker would flag the tenancy scope.

In the function, the code gets its signer from the resource principal. Oracle's Python example is `oci.auth.signers.get_resource_principals_signer()` [S15]. No key file goes into the image.

## Cost: what you pay for

Prices change, so this section names the dimensions. Read the numbers on Oracle's price list before every estimate.

| Part | You pay for | Notes |
|---|---|---|
| On-demand chat | Prompt plus response length, in characters | 1 character = 1 transaction, priced per 10,000 [S22] |
| On-demand embeddings | Input length, in characters | Same unit [S22] |
| Dedicated hosting | AI unit-hours | Hours × replicas × AI units per replica [S23] |
| Fine-tuning | Fine-tuning hours on a dedicated cluster | Count the time the cluster stays up [S23] |
| Object Storage, Vault, logs | Storage, keys and log volume | Check each price list |

Two things surprise people. First, on-demand billing counts **characters, not tokens** [S22]. Your token-based estimate from another cloud does not transfer. Count characters. Second, a dedicated cluster is billed every hour it runs. Oracle's example shape, `Cohere_H100_X4`, counts 24.04 AI units per replica [S23]. One replica for 30 days is 720 × 24.04 = 17,308.8 AI unit-hours.

The lab's estimator handles both:

```{.python include="labs/12d-oracle/solution.py" region="cost"}
```

With invented example prices, 2,000 questions a day cost USD 1,632 a month on-demand. One dedicated replica at an example price of USD 1 per AI unit-hour costs USD 17,308.80 for 30 days. The numbers are not Oracle prices. The shape is the lesson: on-demand grows with use, dedicated is a fixed bill.

## Governance and audit

### Audit and logs

**OCI Audit** records API calls on your resources by itself. Retention is a tenancy-level setting for all regions and compartments [S25]. The page body says audit logs are kept for 365 days [S25]. Its summary line gives other numbers, so check your own tenancy. For longer retention, export the logs to a bucket.

### Detect and prevent

**Cloud Guard** watches your resources [S26]:

- A **target** sets the scope: a compartment and its children.
- A **detector recipe** holds the rules to check.
- A **problem** is a setting or action that could be a security risk.
- A **responder recipe** says what to do about a problem.

**Security Zones** go one step further. A zone links a compartment to a recipe of policies. If an operation breaks a policy, "the operation is denied" [S27]. The principles include: no public access, and encryption with customer-managed keys [S27]. You must enable Cloud Guard first [S27]. A security zone policy only denies. It never grants rights, and it applies whoever does the operation [S27].

For the pilot, ask whether the AI compartment can sit in a security zone. Then a public bucket is impossible, not just forbidden.

### Keys and storage

The lab encrypts the documents bucket with a key in **OCI Vault**. The key is AES with 32 bytes (AES-256) and protection mode `HSM`, which means it stays in a hardware security module [S30]. Vault types differ in isolation and price [S31], so ask the bank which type its policy requires.

```{.hcl include="labs/12d-oracle/terraform/main.tf" region="key"}
```

Object Storage itself must be allowed to use the key. Oracle's common policy is a service statement [S24]:

```text
Allow service objectstorage-<region> to use keys
  in compartment ABC where target.key.id = '<key_OCID>'
```

The bucket is private, versioned and encrypted:

```{.hcl include="labs/12d-oracle/terraform/main.tf" region="bucket"}
```

`access_type = "NoPublicAccess"` lets only signed-in callers reach the bucket [S28]. Versioning keeps old versions, so a bad upload or a delete can be undone [S28].

### The rules of the regulator

Singapore's Monetary Authority (MAS) publishes Technology Risk Management Guidelines for financial institutions. The current version is dated 18 January 2021 [S32]. Cross-region routing is exactly the kind of fact a bank's risk team must see in writing. Put the serving region in the design document, with the approval (see the Security, privacy and law chapter).

## A reference architecture for a Singapore bank

The scenario is invented. A bank in Singapore wants an assistant for branch staff. It answers from policy documents. The bank's data must stay in Singapore. The risk team has approved prompt processing in Osaka (invented decision).

```text
 Branch staff (identity domain sign-in)
        |
        v  HTTPS, private
 [Load balancer + WAF] --> [OKE or Functions: assistant]  (ap-singapore-1)
                             |  resource principal / workload identity
                             v
                    private subnet, no public IPs
                             |
                       [service gateway]
                    /        |          \
   [Object Storage]  [AI Database 26ai]  [Generative AI entry point]
    docs, CMK key     vectors + rights      routing profile
                                               |
                                               v  Oracle-routed
                                   [GPU region: ap-osaka-1]
                                    chat model, on-demand

 Audit + Logging --> SIEM     Cloud Guard + Security Zone on the compartment
```

| Component | OCI service | Key settings |
|---|---|---|
| Compartment | One per pilot, below a parent | Policies attached to the parent |
| App | OKE (workload identity) or Functions (dynamic group) | `use` verbs only, in the compartment |
| Network | VCN, private subnet, service gateway | No public IPs, no internet ingress, route to all services |
| Documents | Object Storage | No public access, versioning, Vault key |
| Index | Oracle AI Database 26ai vector search in Singapore | Rights filtered inside the query |
| Model | OCI Generative AI, on-demand, routing profile | Serving region approved and written down |
| Embeddings | In a hosting region, or another method | The Embedding API is not in CPU-only regions [S3] |
| Guardrails | ApplyGuardrails API | Test from Singapore first. PII checks English only |
| Keys | OCI Vault | HSM keys, service policy for Object Storage |
| Audit | OCI Audit, Logging, export to the SIEM | Retention checked at tenancy level |
| Posture | Cloud Guard, Security Zone | Deny public buckets, require customer-managed keys |

## Lab: a private OCI landing zone and a policy check

You will run a cost estimate and a policy checker in Python. Then you will test a Terraform plan for the landing zone. You need no OCI account. Run every command from the repo root, `fde-pilot-kit/`.

1. Run the worked answer and read the output:

```bash
python3 handbook/labs/12d-oracle/solution.py
```

```text
Example monthly cost, on-demand (example prices, USD):
  on_demand     1632.00
  embeddings       0.00
  dedicated        0.00
  total         1632.00
Example dedicated cluster, 1 replica of 24.04 units:
  dedicated    17308.80

Policy findings:
  [high] APP_MANAGES_GENAI
      #2 app identity can manage generative-ai-family, use 'use'
  [high] ANY_USER_NO_CONDITION
      #3 any-user with no where clause
  [high] MANAGE_ALL_IN_TENANCY
      #4 gives full control of the whole tenancy
  [medium] TENANCY_SCOPE
      #2 is for the whole tenancy, name a compartment
  [medium] PARSE_ERROR
      #6 does not match the syntax
5 findings
```

The example policy in `solution.py` has six invented statements. Statement 1 is the good one. Statement 5 is the Object Storage service statement, which is also fine. The others each break a rule. Statement 2 breaks two.

2. Run the tests on your starter file. They fail with hints:

```bash
python3 -m pytest handbook/labs/12d-oracle
```

```text
E       NotImplementedError: estimate_monthly_cost: see the TODO above
E       NotImplementedError: parse_statement: see the TODO above
E       NotImplementedError: check_policies: see the TODO above
...
18 failed in 0.08s
```

3. Open `handbook/labs/12d-oracle/starter.py`. Write `estimate_monthly_cost` first. Count characters, not tokens. Divide by 10,000 and multiply by the price.

4. Write `parse_statement`. The regular expression `STATEMENT` is already there. A **regular expression** is a pattern for text. Its named groups give you the subject, verb, resource, location and condition. This is the worked answer:

```{.python include="labs/12d-oracle/solution.py" region="parse"}
```

The function first joins all whitespace into single spaces. Real policies are often pasted with line breaks.

5. Write `check_policies`. Each rule is a few lines:

```{.python include="labs/12d-oracle/solution.py" region="policies"}
```

Notice that `service` subjects are not flagged for tenancy scope. Oracle suggests putting service policies such as the key policy in the tenancy [S24].

6. Run the tests again until all pass. Then check the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/12d-oracle
```

```text
.................. [100%]
18 passed in 0.03s
```

7. Now the Terraform part. Go to the folder, download the provider and check the files. You need internet for `init`, but no OCI account:

```bash
cd handbook/labs/12d-oracle/terraform
terraform init -backend=false
terraform validate
```

The Terraform outputs in this lab show the shape you should see. Your version numbers will differ.

```text
Initializing provider plugins...
- Finding oracle/oci versions matching "~> 7.0"...
- Installing oracle/oci v7.x.y...
...
Terraform has been successfully initialized!

Success! The configuration is valid.
```

8. Run the tests. They use `mock_provider "oci"`. It answers like OCI but calls nothing. The two `mock_data` blocks give the data sources believable answers: a service gateway label for Singapore and an Object Storage namespace. Without them the plan would have nothing to route to.

```bash
terraform test
```

```text
tests/plan.tftest.hcl... in progress
  run "secure_defaults"... pass
  run "rejects_bad_name"... pass
tests/plan.tftest.hcl... tearing down
tests/plan.tftest.hcl... pass

Success! 2 passed, 0 failed.
```

The first run checks 14 promises. Singapore is the default region. The subnet is private and routes to the service gateway, with no default route. The app policy has no `manage` and no `in tenancy`. The key is AES-256 in an HSM, and the bucket is private and versioned. The second run gives a bad name and expects the validation rule to stop it.

9. Break it on purpose. In `main.tf`, change `use generative-ai-family` to `manage generative-ai-family`. Run `terraform test` again. Two asserts fail: the exact statement is gone, and "the app policy must not use the manage verb". Change it back.

10. Optional, with your own OCI tenancy. Set up the OCI CLI config file first (`~/.oci/config` with an API key). A plan reads your account but creates nothing:

```bash
terraform plan \
  -var="tenancy_ocid=<your-tenancy-ocid>" \
  -var="parent_compartment_ocid=<a-compartment-ocid>" \
  -var="name=<short-unique-name>"
```

You should see a plan to add 12 resources. Read it, then stop. `terraform apply` is not part of this course. It would create a compartment, policies and a vault in your tenancy, and policies affect real access. Go back to the repo root with `cd ../../../..`.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `NotAuthorizedOrNotFound` from a function | The dynamic group does not match the function, or no policy names it | Check the matching rule and the compartment in the policy [S14] |
| A policy change works only after a while | Matching rule changes take up to an hour. Function tokens are cached 15 minutes [S14] [S15] | Wait, then test again. Do not change rules on go-live day |
| The policy cannot be saved, or does nothing | The compartment in the statement is not a direct child of the policy's compartment | Attach the policy to the parent, or use the `A:B` path [S13] |
| Calls to Object Storage drop from the private subnet | The service gateway uses the Object Storage label, but the route uses "All services", or the reverse [S18] | Use the same label on the gateway and the route rule |
| The Embedding API fails from Singapore | Singapore is a CPU-only region without the Embedding API [S3] | Embed in a hosting region, or use another method |
| Bucket creation fails with a key error | Object Storage may not use the Vault key | Add the `allow service objectstorage-<region> to use keys` policy [S24] |
| `terraform test` fails on `services[0]` | The mock data block for `oci_core_services` is missing | Keep the `mock_data` blocks in the test file |
| `NotImplementedError` in pytest | You run the starter file. This is the exercise | Write the function, or run with `LAB=solution` |

## In the interview

::: say
"OCI policies read like sentences, so I read them aloud with the security team. Subject, verb, resource type, compartment. If any statement says manage or in tenancy for an app, we stop and fix it."
:::

::: say
"Singapore is a CPU-only region for OCI Generative AI. Inference is routed to a GPU region that we choose. So the first design question is not the network. It is which serving region the bank will approve."
:::

::: say
"I keep the documents and the vector index in Singapore, in Oracle Database or Object Storage. Only the question and a few passages go to the model. That keeps the residency question small."
:::

::: {.practice title="Fix this policy"}
A vendor sends: `allow any-user to manage generative-ai-family in tenancy`. What is wrong, and what do you write instead?
:::

::: answer
Three things. `any-user` covers every user and every resource principal in the tenancy, and there is no `where` clause [S11]. `manage` lets the app create and delete clusters and keys, but it only needs to call the model [S6]. `in tenancy` covers every compartment. I write: `allow dynamic-group app-dg to use generative-ai-chat in compartment ai`. If the app needs embeddings too, I add `use generative-ai-text-embedding`, or use the family with `use`. Then I attach the policy to the parent of the `ai` compartment.
:::

::: {.practice title="The bank says: no data outside Singapore"}
The bank will not let any prompt be processed outside Singapore. Can you still use OCI Generative AI on-demand models?
:::

::: answer
Not from Singapore as the docs stand. On-demand inference in Singapore runs on models hosted in other regions through a routing profile [S3]. So I say it plainly and offer options. One: the bank approves a named serving region, such as Osaka, with the facts written down. Two: we run an open-weight model on GPUs that the bank controls in Singapore, if the capacity exists. That is a bigger project. Three: we use only retrieval and no generation for the most sensitive data. I would not hide the routing behind a private network diagram.
:::

## Check yourself

1. Write the four OCI policy verbs from weakest to strongest.
2. Where do you attach a policy that names `compartment ai`?
3. What is the minimum verb and resource type to call Chat?
4. Why does a function need a dynamic group, and what does its matching rule say?
5. What happens to an on-demand chat call made from `ap-singapore-1`?
6. How does OCI bill on-demand inference, and why does it break a token-based estimate?

::: answer
1. `inspect`, `read`, `use`, `manage`. Each includes the one before.
2. In the parent compartment of `ai`, because the statement's compartment is read as a direct child of the policy's compartment.
3. `use generative-ai-chat`.
4. A function is not a user, so it acts as a resource principal. The dynamic group makes it a subject for policies. A typical rule is `ALL {resource.type = 'fnfunc', resource.compartment.id = '<ocid>'}`.
5. A routing profile sends it to a GPU region that you chose, such as Osaka or Frankfurt, because Singapore hosts no models.
6. By characters of prompt plus response, priced per 10,000. Tokens and characters differ, so you must count characters.
:::

## Sources

S1. Offered Pretrained Foundation Models in Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/pretrained-models.htm (read 24 Dec 2026)
S2. Models by Region, OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/model-endpoint-regions.htm (read 24 Dec 2026)
S3. Generative AI in CPU-Only Regions, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/cpu-only-regions.htm (read 24 Dec 2026)
S4. Global Generative AI availability, OCI release notes, 20 October 2026. https://docs.oracle.com/en-us/iaas/releasenotes/generative-ai/expanded-on-demand-model-access.htm (read 24 Dec 2026)
S5. IAM Policies for OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/iam-policies.htm (read 24 Dec 2026)
S6. API-Level Permissions for Chat, OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/chat-permissions.htm (read 24 Dec 2026)
S7. Getting Access to Generative AI Agents, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai-agents/iam-policies.htm (read 24 Dec 2026)
S8. Creating a Knowledge Base in Generative AI Agents, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai-agents/create-knowledge-base.htm (read 24 Dec 2026)
S9. Generative AI Agents release notes, Oracle Cloud Infrastructure. https://docs.oracle.com/en-us/iaas/releasenotes/services/generative-ai-agents/ (read 24 Dec 2026)
S10. Guardrails for OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/guardrails.htm (read 24 Dec 2026)
S11. Policy Syntax, OCI IAM, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/Identity/Concepts/policysyntax.htm (read 24 Dec 2026)
S12. Verbs, OCI IAM policy reference, Oracle Cloud Infrastructure docs. https://docs.oracle.com/iaas/Content/Identity/policyreference/policyreference_topic-Verbs.htm (read 24 Dec 2026)
S13. Location, OCI IAM policy syntax, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/Identity/policysyntax/location.htm (read 24 Dec 2026)
S14. Managing Dynamic Groups, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/Identity/Tasks/managingdynamicgroups.htm (read 24 Dec 2026)
S15. Accessing Other Oracle Cloud Infrastructure Resources from Running Functions, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/Functions/Tasks/functionsaccessingociresources.htm (read 24 Dec 2026)
S16. Granting Workloads Access to OCI Resources, Kubernetes Engine, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/ContEng/Tasks/contenggrantingworkloadaccesstoresources.htm (read 24 Dec 2026)
S17. Accessing Generative AI with a Private Network, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/private-network-access.htm (read 24 Dec 2026)
S18. Access to Oracle Services: Service Gateway, Oracle Cloud Infrastructure docs. https://docs.oracle.com/iaas/Content/Network/Tasks/servicegateway.htm (read 24 Dec 2026)
S19. Private Service Access and Service Gateway: Supported Cloud Services, Oracle. https://www.oracle.com/cloud/networking/private-service-access/service-gateway-and-psa-supported-services/ (read 24 Dec 2026)
S20. Use Private Endpoints in OCI Generative AI, OCI release notes, 30 September 2025. https://docs.oracle.com/en-us/iaas/releasenotes/generative-ai/generative-ai-private-endpoint.htm (read 24 Dec 2026)
S21. Prerequisites for Private Endpoints, OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us//iaas/Content/generative-ai/prereq-private-endpoints.htm (read 24 Dec 2026)
S22. Paying for On-Demand Inferencing, OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/pay-on-demand.htm (read 24 Dec 2026)
S23. Paying for Dedicated AI Clusters, OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/generative-ai/pay-dedicated.htm (read 24 Dec 2026)
S24. Common Policies, OCI IAM, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/Identity/Concepts/commonpolicies.htm (read 24 Dec 2026)
S25. Audit Log Retention Period, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/Audit/Tasks/settingretentionperiod.htm (read 24 Dec 2026)
S26. Cloud Guard Concepts, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/cloud-guard/using/cg-concepts.htm (read 24 Dec 2026)
S27. Overview of Security Zones, Oracle Cloud Infrastructure docs. https://docs.oracle.com/en-us/iaas/Content/security-zone/using/security-zones.htm (read 24 Dec 2026)
S28. oci_objectstorage_bucket, Terraform OCI provider docs v7.32.0, Oracle (GitHub). https://raw.githubusercontent.com/oracle/terraform-provider-oci/v7.32.0/website/docs/r/objectstorage_bucket.html.markdown (read 24 Dec 2026)
S29. oci_core_services data source, Terraform OCI provider docs v7.32.0, Oracle (GitHub). https://raw.githubusercontent.com/oracle/terraform-provider-oci/v7.32.0/website/docs/d/core_services.html.markdown (read 24 Dec 2026)
S30. oci_kms_key, Terraform OCI provider docs v7.32.0, Oracle (GitHub). https://raw.githubusercontent.com/oracle/terraform-provider-oci/v7.32.0/website/docs/r/kms_key.html.markdown (read 24 Dec 2026)
S31. oci_kms_vault, Terraform OCI provider docs v7.32.0, Oracle (GitHub). https://raw.githubusercontent.com/oracle/terraform-provider-oci/v7.32.0/website/docs/r/kms_vault.html.markdown (read 24 Dec 2026)
S32. Guidelines on Risk Management Practices: Technology Risk, Monetary Authority of Singapore. https://www.mas.gov.sg/regulation/guidelines/technology-risk-management-guidelines (read 24 Dec 2026)
S33. oci_core_subnet, Terraform OCI provider docs v7.32.0, Oracle (GitHub). https://raw.githubusercontent.com/oracle/terraform-provider-oci/v7.32.0/website/docs/r/core_subnet.html.markdown (read 24 Dec 2026)
