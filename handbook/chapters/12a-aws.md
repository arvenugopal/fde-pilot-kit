# AWS track: Bedrock and SageMaker

After this chapter you can design a private AI assistant on AWS for a regulated customer. You can choose between Amazon Bedrock and SageMaker AI, and say where the model really runs. You can write an IAM policy that allows one model and nothing else. You can also review the network, the logs and the cost of such a system in a customer meeting.

::: {.added title="Start here"}
**In plain words:** Bedrock is the AWS service that rents you a model by the token. In this chapter you lock it down: one model, one private network path, one role, encrypted files and full logs. Then you prove it with tests.

**Time:** about 45 minutes reading, 45 minutes lab.

**You need:** Python 3.10+ and pytest. Terraform 1.11 or later for the second half of the lab. No AWS account.

**Lab:** `handbook/labs/12a-aws/`
:::

## The idea

The cloud chapter gave you the general picture: networks, private endpoints and login. This track makes it concrete for one cloud. Many companies in Singapore and Malaysia already run on AWS. So your first pilot there will often use **Amazon Bedrock**, the managed model service of AWS. Managed means AWS runs the servers and you call an API.

Bedrock gives you models from several vendors behind one AWS bill. You call them with your AWS identity, not with a vendor API key. Your traffic can stay on private addresses. Your logs go to your own account. This is why security teams often say yes to Bedrock faster than to a new vendor.

The second service is **SageMaker AI**. Here you host a model yourself on machines that you choose. You pay for the machines by the hour, whether they are busy or not. You use it when Bedrock does not offer the model, or when you need full control.

An FDE must answer four questions on AWS. They follow the headings of this track, and the other cloud tracks use the same ones:

1. **Who may call the model?** An IAM role with a short policy.
2. **Which way does the traffic go?** Through a private endpoint inside the VPC.
3. **Where is the data processed?** In the Region, in a geography, or anywhere.
4. **What is written down?** Invocation logs, CloudTrail and Config.

The third question is the new one, and it surprises people. A private network path does not decide where the model computes. A setting called the inference profile decides that. We look at it closely below.

::: say
"On AWS I start with Bedrock in the customer's own account. The app gets one IAM role that may invoke one model, and only through a VPC endpoint. Then I check where the model actually runs for this Region. In Singapore some models run in the Region and others only through a global profile. That is a data residency question for the customer's risk team, not a technical detail."
:::

## The services in one table

You do not need every AWS service. You need about a dozen, and you need to know their names on the other clouds. Customers often compare clouds in the same meeting. The last three columns are pointers only. The GCP, Azure and Oracle tracks check their own details.

| AWS service | What it does | GCP | Azure | Oracle (OCI) |
|---|---|---|---|---|
| Amazon Bedrock | Managed model API, pay per token | Vertex AI (now Gemini Enterprise Agent Platform) | Microsoft Foundry | OCI Generative AI |
| Bedrock Knowledge Bases | Managed RAG: chunk, embed, store, retrieve | Vertex AI RAG Engine | Foundry with Azure AI Search | OCI Generative AI Agents |
| Bedrock Guardrails | Filters for prompts and answers | Model Armor | Azure AI Content Safety | Content moderation in OCI Generative AI |
| Bedrock Agents | Model plus tools in a loop | Agent Runtime | Foundry Agent Service | OCI Generative AI Agents |
| SageMaker AI endpoints | Host your own model on chosen machines | Vertex AI endpoints | Azure Machine Learning online endpoints | OCI Data Science model deployment |
| IAM role | Identity of a program | Service account | Managed identity | Dynamic group and policy |
| VPC interface endpoint | Private path to a service | Private Service Connect | Private Endpoint | Private endpoint, service gateway |
| KMS | Encryption keys you control | Cloud KMS | Key Vault | OCI Vault |
| S3 | Files and documents | Cloud Storage | Blob Storage | Object Storage |
| OpenSearch Serverless, Aurora pgvector | Vector store | Vector Search, AlloyDB | Azure AI Search, PostgreSQL | Oracle AI Vector Search |
| ECS on Fargate | Containers without servers to manage | Cloud Run | Container Apps | Container Instances |
| CloudTrail | Who called which API | Cloud Audit Logs | Activity log | OCI Audit |
| AWS Config | Checks settings against rules | Cloud Asset Inventory | Azure Policy | Cloud Guard |

### Models, APIs and endpoints

Bedrock offers models from Anthropic, Amazon and others. Each model has a **model card** page. It lists the APIs, the features and the Regions for that model. Read the card before you promise anything. For example, the card for Claude Sonnet 5 shows a context window of 1M tokens and a knowledge cutoff of January 2026 [S2].

You call a model through the `bedrock-runtime` endpoint. Its main APIs are **InvokeModel** and **Converse**. InvokeModel takes the vendor's own request format. Converse takes one common format for chat models, so you can switch models with less code. Some models also accept the vendor's Messages API on the same endpoint [S2].

There is a second endpoint called `bedrock-mantle`. Do not start there. For Claude Sonnet 5, the card says that Guardrails, Knowledge Bases and Agents are not supported on `bedrock-mantle` [S2]. Model invocation logging also covers only `bedrock-runtime` [S8]. The card itself recommends `bedrock-runtime` for new applications [S2].

::: mistake
Many people think "model ID" and "inference profile ID" are the same thing. `anthropic.claude-sonnet-5` is a model ID. `global.anthropic.claude-sonnet-5` is an inference profile ID. The second one can send your request to another Region. The code looks almost the same, so read the prefix.
:::

### Where the model computes

Bedrock has three ways to run a request [S1]:

| Option | What happens | ID looks like |
|---|---|---|
| In-Region | Processed only in the Region you call | `anthropic.claude-sonnet-5` |
| Geo cross-Region | Routed inside one geography, such as APAC or EU | `apac.amazon.nova-pro-v1:0` |
| Global cross-Region | Routed to any supported commercial Region | `global.anthropic.claude-sonnet-5` |

Now the facts for our two markets, as the AWS pages showed them in December 2026. They change often, so check again before a meeting.

- **Singapore (ap-southeast-1).** Claude Sonnet 5 runs in-Region there. It is also available through the global profile, but not through a geo profile [S2]. AWS announced the in-Region option for Singapore on 29 September 2026 [S3]. Amazon Nova Pro, Lite and Micro are offered through the APAC geo profile [S1].
- **Malaysia (ap-southeast-5).** Claude Sonnet 5 is available only through the global profile [S2]. Nova Pro has the APAC geo profile [S1].

What does "global" mean for the data? AWS says that the computation may happen in another Region. Data at rest stays in your source Region. So do your logs, metrics and CloudTrail records [S4]. A Malaysian bank must decide if transient processing abroad is acceptable. That is a decision for its risk and legal teams. Your job is to show them the facts and the options.

::: warn
A global profile needs a different IAM policy. It must allow the profile ARN and the foundation model ARNs, including a form with no Region in it. If the customer has a service control policy that denies unknown Regions, it must also allow the value `unspecified`. Otherwise global routing fails [S4]. Test this before the demo, not during it.
:::

## Identity: who may call the model

An **IAM role** is an identity for a program. It has no password. A service such as ECS gives the role to your container, and AWS hands out short-lived keys for it. So there is no long-lived key to leak.

The role gets a **policy**. A policy is a JSON document with statements. Each statement says: this effect, these actions, on these resources, under these conditions. Least privilege means the smallest policy that still works.

For a chat assistant you need one action. The Converse API is authorised by `bedrock:InvokeModel`. The streaming form, ConverseStream, needs `bedrock:InvokeModelWithResponseStream` [S5]. Add the second one only if your app streams.

The resource is the ARN of one model. An **ARN** is the full name of an AWS resource. Foundation models belong to AWS, not to your account, so the account part of the ARN is empty [S4]:

```text
arn:aws:bedrock:ap-southeast-1::foundation-model/anthropic.claude-sonnet-5
```

Then add a **condition**. The key `aws:SourceVpce` holds the ID of the VPC endpoint that carried the request. AWS adds this key only when the request comes through a VPC endpoint [S6]. So a condition on it means: "only through our private path". A stolen key used from a laptop at home then fails.

Here is the policy that the lab builds in Terraform:

```{.hcl include="labs/12a-aws/terraform/main.tf" region="role"}
```

The lab also has a small Python checker for such policies. It flags four problems: `Action "*"`, `bedrock:*`, `Resource "*"` and a missing `aws:SourceVpce` condition.

```{.python include="labs/12a-aws/solution.py" region="policy"}
```

This is not a full policy analyser. It reads only the simple forms: strings and lists. Real policies can also use `NotAction`, wildcards like `bedrock:Invoke*` and many condition operators. For a real review, use the customer's own tools as well. The checker is useful in a pull request, where it stops the most common mistakes early.

::: mistake
The default for many tutorials is `"Action": "bedrock:*", "Resource": "*"`. It works on day one, so nobody changes it. It also lets the app create and delete guardrails, knowledge bases and logging settings. In a bank review this is the first thing they find.
:::

## Private networking: keep traffic off the internet

Without help, a call to `bedrock-runtime.ap-southeast-1.amazonaws.com` resolves to a public address. Your private subnet would need a NAT gateway to reach it. A **VPC interface endpoint** fixes this. It places network cards with private IP addresses in your subnets. AWS calls the technology PrivateLink.

Bedrock offers several endpoint services. The ones you will meet most are `bedrock` (control plane), `bedrock-runtime` (model calls), `bedrock-agent`, `bedrock-agent-runtime` and `bedrock-mantle` [S7]. For a RAG app that calls Knowledge Bases, you need `bedrock-agent-runtime` too.

Three settings matter:

1. **Private DNS.** With it on, the normal host name resolves to the private addresses. Your SDK code does not change. Without it, you must pass the endpoint URL to the SDK yourself [S7].
2. **Security group.** Allow port 443 only, and only from your VPC range or your app's security group.
3. **Endpoint policy.** The default policy allows full access through the endpoint [S7]. Replace it with one that names your role and your model.

```{.hcl include="labs/12a-aws/terraform/main.tf" region="endpoint"}
```

Now you have two locks. The role policy says "only through this endpoint". The endpoint policy says "only this role, only this model". If one of them is changed by mistake, the other still holds.

Private DNS needs two VPC settings: DNS support and DNS host names. Both are on in the lab's VPC. In a customer VPC they may be off. Customers with their own DNS servers also need a forwarding rule. Ask about DNS in the first meeting. It is a very common reason why "it works in the demo account" fails at the customer.

::: say
"The private endpoint protects the path. The inference profile decides the place of computing. I check both, and I write both on the architecture diagram."
:::

## RAG on this cloud

**Bedrock Knowledge Bases** is the managed RAG service. You point it at documents, for example in S3. It chunks them, makes embeddings, stores them in a vector store and retrieves them for a question. The RAG chapter explains each of these steps. Here we look at the AWS choices.

**The embedding model.** In Singapore, the knowledge base page listed Cohere Embed English and Cohere Embed Multilingual. Titan Text Embeddings V2 was not listed for ap-southeast-1 [S9]. Both Cohere models make vectors with 1,024 numbers [S10]. A bank that serves English, Chinese and Malay users should test the multilingual one.

**The vector store.** Knowledge Bases supports several stores [S10]:

| Store | Good for | Watch out |
|---|---|---|
| OpenSearch Serverless | Default choice, hybrid search | Make the collection private with VPC network access |
| Aurora PostgreSQL (pgvector) | Teams that know SQL, metadata filters | Same account as the knowledge base. Enable iterative scans for filters |
| Amazon S3 Vectors | Large, rarely queried collections | Float vectors only. About 1 KB of custom metadata per vector |
| OpenSearch managed cluster | Existing OpenSearch teams | The domain must have public access. VPC domains are not supported |
| Neptune Analytics | Graph RAG | A newer pattern, so test it well |
| Pinecone, Redis Enterprise Cloud, MongoDB Atlas | Customer already uses one | Data goes to a third party |

The Aurora row connects to the RAG chapter. There you saw that a filter after an approximate search can return too few results. The AWS page gives the same warning and recommends HNSW iterative scans with pgvector 0.8.0 or later [S10].

The managed cluster row is a trap for banks. A public OpenSearch domain will not pass most bank reviews. If the customer insists on OpenSearch, use the serverless kind with VPC access.

**Guardrails.** Bedrock Guardrails filter prompts and answers. The filters are content filters, denied topics, word filters, sensitive information filters, contextual grounding checks and Automated Reasoning checks [S11]. Two of them matter most for a bank:

- **Sensitive information filters** block or mask personal data, and accept your own regular expressions [S11]. Add patterns for the local ID formats, such as NRIC numbers in Singapore or MyKad numbers in Malaysia.
- **Contextual grounding checks** flag answers that are not supported by the retrieved sources [S11]. This is a second line behind your own evaluation.

You can attach a guardrail to a model call. You can also call the **ApplyGuardrail** API on any text without calling a model. Then it works with any model, even one hosted outside Bedrock [S12]. One more rule from that page: do not assume guardrail support from the model type. Check the table [S12].

::: example
A user gives the bank assistant an NRIC number, S1234567D, and asks for a higher card limit. The input guardrail masks the NRIC before the model sees it. The model answers from the card policy documents. The output guardrail checks that the answer is grounded in those documents. The invocation log then shows the masked text, not the real number. (All data in this example is invented.)
:::

## Deploy the app

The app itself is a small web service. It takes a question, calls the knowledge base and the model, and returns an answer with sources. On AWS you have three common places to run it.

**ECS on Fargate.** ECS is the container service of AWS. Fargate runs the containers without servers that you manage. You give the task an IAM role, here the `app` role from the lab. This is the default choice for a pilot that may grow.

**Lambda.** Good for short, spiky jobs, such as an ingestion step when a new file lands in S3. Long streaming answers and large dependencies fit less well.

**App Runner.** Be careful here. AWS moved App Runner to maintenance. It stopped accepting new customers on 30 April 2026 [S16]. Existing customers can keep using it, but AWS plans no new features. It recommends Amazon ECS Express Mode for moving away [S15]. So if a customer already runs App Runner, it keeps working. For a new account, start with ECS.

::: warn
The example Terraform in this repository's `deploy/terraform/aws` folder uses App Runner. It still shows the right ideas: immutable image tags, a health check and a separate runtime role. For a new customer account, put the same container on ECS Fargate instead.
:::

### When SageMaker AI is the right answer

Choose SageMaker AI when you must host the model yourself. Typical reasons are an open-weight model that Bedrock does not offer, a fine-tuned model, or a contract that forbids shared model endpoints.

A **real-time endpoint** has three parts: a model, an endpoint configuration and the endpoint. The configuration names the instance type and the number of instances. You can scale between a minimum and a maximum count. You can also place the endpoint in your VPC and encrypt its storage volume with your KMS key. A setting called network isolation stops the containers from making outbound calls [S13].

**JumpStart** is a catalogue of ready models for SageMaker AI. When you deploy one, SageMaker AI hosts it on an endpoint. All JumpStart models run in network isolation mode. If you pass a VPC, it does not need internet access, but it needs access to S3 [S14].

The trade-off is simple. Bedrock charges per token and runs the servers for you. SageMaker AI charges for machines while they run, busy or idle. At low traffic Bedrock is almost always cheaper. At steady high traffic, with a model that fits on a few GPUs, your own endpoint can win. The model choice chapter shows how to compare the two with numbers.

## Cost: what you pay for

Never quote a price from memory. Prices change, and they differ by Region and by model. Give the customer the pricing dimensions and a formula. Then fill in the numbers from the pricing page together.

The Bedrock pricing page lists these dimensions [S17]:

- **Input tokens and output tokens**, priced per token. Output tokens usually cost more than input tokens.
- **Batch inference**, which the page offers at a lower price for jobs that can wait.
- **Prompt caching**, with separate prices to write and to read the cache.
- **Service tiers**: Standard, Priority, Flex, and Reserved for committed throughput.
- **Provisioned Throughput**, a commitment for one or six months.
- **Model customisation**, such as fine-tuning, with training, storage and inference costs.
- Separate prices for Knowledge Bases, Guardrails, Agents and Data Automation.

Two details from the Claude Sonnet 5 card matter for the bill. First, it is a third-party model sold through AWS Marketplace. Its charges appear under the model provider in Cost Explorer, not under Amazon Bedrock [S2]. Finance teams that search for "Bedrock" will miss them. Second, on `bedrock-runtime` it supports only the Standard tier [S2].

The same card has a third detail that is about quotas, not price. One output token counts as 10 tokens against your quota [S2]. So a chatty assistant reaches its quota much sooner than the token count suggests.

**The formula.** The lab's function is the whole method:

```{.python include="labs/12a-aws/solution.py" region="cost"}
```

Prompt caching needs a minimum size to work. For Claude Sonnet 5 a cache checkpoint needs at least 1,024 tokens, and the cache lives for 5 minutes or 1 hour [S2]. A long, fixed system prompt is a good candidate. A short one is not.

The lab prints an example with invented prices, not AWS prices. A bank help desk bot (invented) gets 4,000 questions a day. Each RAG question sends 3,000 input tokens and gets 400 output tokens back:

```{.text include="labs/12a-aws/expected_output.txt"}
```

Look at the first two lines. Cutting the input from 3,000 to 600 tokens almost halves the cost. In RAG, the retrieved passages are most of the input. So the number of chunks you send is a cost decision as well as a quality decision.

::: say
"I will not guess a price. Here is the formula: requests times tokens times the price per token, for input and output separately. Let us open the pricing page for ap-southeast-1 and fill it in together. Then we see which lever matters most for you."
:::

## Governance and audit

A regulator does not ask "is it secure?". It asks "show me". On AWS you show three kinds of records.

**Model invocation logging.** This records the full request, the response and metadata for Converse and InvokeModel calls. It is **off by default** [S8]. You send it to CloudWatch Logs, to S3, or to both, in the same account and Region. In CloudWatch, bodies up to 100 KB are stored inline. Larger bodies and images go to S3 only if you give an S3 location [S8].

Think before you turn it on. These logs contain the prompts, and prompts contain customer data. So encrypt the log group with your KMS key, set a retention period, and limit who may read it. The lab does all three. Ask the customer how long they must keep such records. The bank decides that, not you.

Two more facts from the Terraform documentation. The setting exists once per account and Region, so define it in one place only [S21]. And in provider version 5.80 the three delivery switches for text, images and embeddings have no defaults, so set all three [S22].

**CloudTrail.** CloudTrail records who called which API. Bedrock runtime calls such as InvokeModel and Converse are **management events**, which CloudTrail logs by default [S18]. Knowledge base retrieval, ApplyGuardrail and agent calls are **data events**. You must turn those on, and they cost extra [S18]. The examples on that page show the model ID and token counts, not the prompt text [S18]. So CloudTrail tells you *who* called; invocation logs tell you *what* was said.

**AWS Config.** Config checks your settings against rules, all the time. The managed rules include `bedrock-data-source-encryption-enabled`, `s3-bucket-level-public-access-prohibited`, `cmk-backing-key-rotation-enabled` and `cw-loggroup-retention-period-check` [S19]. Each one matches a setting in the lab. So the same rules that your tests check before deployment are checked again after it.

In Singapore, banks follow the MAS Guidelines on Risk Management Practices for Technology Risk, published in January 2021 [S20]. The security and law chapter covers them. For this track, remember one link: every control above produces evidence that a technology risk team can read.

## A reference architecture for a Singapore bank

The customer is Straits Harbour Bank (invented). It wants an assistant for branch staff that answers from 2,000 internal policy documents. Staff log in with the bank's single sign-on. No data may leave Singapore without approval. The pilot runs in a new AWS account in ap-southeast-1.

```text
 Branch staff (bank network, SSO)
        |  HTTPS
        v
 [Internal load balancer]                VPC 10.20.0.0/16
        |                                private subnets only
        v
 [ECS Fargate: assistant] ---> [S3 policy documents, SSE-KMS]
        |  role: InvokeModel on one model ARN, aws:SourceVpce
        v
 [VPC endpoints: bedrock-runtime, bedrock-agent-runtime]
        |  PrivateLink, private DNS, endpoint policy
        v
 [Bedrock in ap-southeast-1]
   model: anthropic.claude-sonnet-5 (in-Region)
   Knowledge Base (Cohere Embed Multilingual, OpenSearch Serverless)
   Guardrail (PII masking, grounding check)
        |
        v
 [CloudWatch Logs + KMS]  [CloudTrail]  [AWS Config rules]
```

| Component | Choice | Why |
|---|---|---|
| Model | Claude Sonnet 5, in-Region model ID | Processed in Singapore only [S2] |
| Model access | IAM role, one model ARN, `aws:SourceVpce` | Least privilege, private path only |
| Network | Interface endpoints with private DNS | No NAT, no public addresses |
| Documents | S3 with SSE-KMS, versioning, public access block | Encrypted, recoverable, never public |
| RAG | Knowledge Bases, multilingual embeddings | Managed pipeline, English and Chinese |
| Vector store | OpenSearch Serverless with VPC access | Private, hybrid search |
| Safety | Guardrails with PII filters and grounding | Masks local ID numbers, flags weak answers |
| Compute | ECS on Fargate | No servers, IAM role per task |
| Audit | Invocation logs, CloudTrail, Config rules | Evidence for the technology risk team |
| Keys | Customer-managed KMS key with rotation | The bank controls and can revoke access |

Three open questions belong on the first slide, not the last. Does the bank allow the global profile for a fallback model? Who reads the invocation logs, and for how long are they kept? Which team owns the KMS key? Ask them early, because each one needs a person to say yes.

## Lab: Lock Bedrock inside a private VPC

You will write three small Python checks and then test a Terraform plan for the architecture above. Nothing is deployed, and you need no AWS account. Run every command from the repository root, the folder `fde-pilot-kit/`.

**1. Look at the lab folder.**

```bash
ls handbook/labs/12a-aws handbook/labs/12a-aws/terraform
```

```text
handbook/labs/12a-aws:
expected_output.txt
solution.py
starter.py
terraform
test_12a_aws.py

handbook/labs/12a-aws/terraform:
main.tf
outputs.tf
tests
variables.tf
versions.tf
```

`starter.py` is your exercise. `solution.py` is the worked answer. Try not to open it yet.

**2. Run the tests on your starter.** They fail, and that is expected.

```bash
python3 -m pytest handbook/labs/12a-aws --tb=no -rN
```

```text
FFFFFFFFFF                                                    [100%]
10 failed in 0.02s
```

Each `F` is one failed test. To see why, run the tests without the two flags. The output is long:

```bash
python3 -m pytest handbook/labs/12a-aws
```

Every failure ends with a hint like `NotImplementedError: TODO foundation_model_arn: arn:aws:bedrock:REGION::foundation-model/ID`.

**3. Fill in the three functions.** Open `handbook/labs/12a-aws/starter.py` in your editor. Replace each `raise NotImplementedError(...)` with real code:

- `foundation_model_arn`: return the ARN shown in the identity section. Raise `ValueError` for empty values and for IDs that start with `global.`, `apac.`, `us.` or `eu.`.
- `estimate_monthly_cost`: input tokens times input price, plus output tokens times output price, divided by 1,000,000. Multiply by requests per day and by days. Round to 2 places. Raise `ValueError` for negative numbers.
- `check_policy`: accept a JSON string or a dict. Skip statements whose `Effect` is not `Allow`. Add a `Finding` for each of the four problems.

Run step 2 again after each function. The number of `F` goes down.

**4. Compare with the worked answer.** If you are stuck, run the tests against the solution. This proves the tests themselves are fine.

```bash
LAB=solution python3 -m pytest handbook/labs/12a-aws
```

```text
..........                                                    [100%]
10 passed in 0.02s
```

**5. Run the example.**

```bash
python3 handbook/labs/12a-aws/solution.py
```

```text
Example monthly token cost: 1,200.00
Same bot with 600 input tokens: 624.00
Model ARN:
  arn:aws:bedrock:ap-southeast-1::foundation-model/anthropic.claude-sonnet-5
loose policy: 3 finding(s)
  [bedrock-star] statement 0: bedrock:* allows every Bedrock action
  [resource-star] statement 0: Resource '*' allows every model
  [no-source-vpce] statement 0: no aws:SourceVpce condition
tight policy: 0 finding(s)
```

The prices in this example are invented. The loose policy is the tutorial default from the mistake box. The tight one matches the Terraform role.

**6. Read the Terraform.** Open `handbook/labs/12a-aws/terraform/main.tf`. Find each item from the architecture table. Look for the VPC and two private subnets, and the security group rule for port 443. Then find the `bedrock-runtime` endpoint with private DNS, and the `app` role with its policy. Last, find the KMS key with rotation, the S3 bucket with its four protections, the log group and the invocation logging setting. Then open `tests/plan.tftest.hcl`. Each `assert` block checks one of these settings.

The test file uses a **mock provider**. It pretends to be AWS and invents IDs and ARNs, so no account is needed. The line `override_during = plan` tells Terraform to invent those values already during the plan [S23]. Without it, values like the endpoint ID would stay unknown until a real apply.

**7. Run the Terraform checks.** You need Terraform 1.11 or later. The first command shows your version.

```bash
terraform version
cd handbook/labs/12a-aws/terraform
terraform init -backend=false
terraform validate
terraform test
cd -
```

`init` downloads the AWS provider. `-backend=false` means "do not store any state anywhere". The output should look like this. Terraform was not run while this lab was written, so this is the expected shape, not a copy:

```text
Terraform has been successfully initialized!

Success! The configuration is valid.

tests/plan.tftest.hcl... in progress
  run "secure_defaults"... pass
  run "rejects_short_retention"... pass
  run "rejects_inference_profile_id"... pass
  run "rejects_zones_from_another_region"... pass
tests/plan.tftest.hcl... tearing down
tests/plan.tftest.hcl... pass

Success! 4 passed, 0 failed.
```

The last three runs pass because they *fail on purpose*. Each one gives a bad value: 30 days of log retention, a global profile ID, and Malaysia as the Region with Singapore zones. The variable checks reject them, and `expect_failures` turns that rejection into a pass.

**8. Break it on purpose.** In `main.tf`, change `private_dns_enabled = true` to `false`. Run the test again:

```bash
cd handbook/labs/12a-aws/terraform
terraform test
cd -
```

Expect a failure of this shape, not a copy:

```text
  run "secure_defaults"... fail
Error: Test assertion failed
  private DNS must be on, or the SDK calls the public name
...
Failure! 3 passed, 1 failed.
```

Change it back. This is how a test protects a setting that someone may change in a hurry.

**9. Optional: plan against your own account.** Only do this in a personal or sandbox account, never in a customer account without permission. Log in with the AWS CLI first. The first line below uses single sign-on. Use the login your account needs.

```bash
aws sso login
cd handbook/labs/12a-aws/terraform
terraform plan -var name=my-lab
cd -
```

A plan only reads and calculates. It shows what Terraform *would* create. Read it line by line: it is the same list as the architecture table. **Do not run `terraform apply`.** Apply is not part of this course. It would create real resources, and the invocation logging setting would change logging for your whole account in that Region.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `AccessDeniedException` when calling the model from your laptop | The role policy has the `aws:SourceVpce` condition, and your laptop is not in the VPC | Good: the lock works. Test from inside the VPC, for example from a task in the private subnet |
| The SDK times out from the private subnet | Private DNS is off, or the VPC has DNS host names off, so the name resolves to a public address | Turn on private DNS on the endpoint and both DNS settings on the VPC. Check with `nslookup` from inside |
| A validation error about the model ID | You used an in-Region model ID in a Region that only offers a profile, such as Malaysia | Check the model card table. Use the profile only if the customer approved it |
| Calls with a `global.` profile ID are denied, but in-Region calls work | The policy allows only the regional model ARN, or an SCP blocks the Region value `unspecified` | Follow the AWS policy for global profiles, and ask the cloud team about the SCP |
| `terraform init` says the Terraform version is not supported | Your Terraform is older than 1.11, which the tests need | Install a newer Terraform version, then run `init` again |
| `terraform init` cannot download the provider | The office network blocks the Terraform registry, or a proxy is needed | Try another network, or ask the platform team for their proxy or provider mirror |
| The invocation log group stays empty | Logging is off by default, or your calls use `bedrock-mantle` | Turn on invocation logging, and call through `bedrock-runtime` |
| Finance cannot find the model cost under Bedrock | Third-party models are billed through AWS Marketplace under the provider | Filter Cost Explorer by the model provider as well |

## In the interview

::: say
"I separate three things that people mix up: the network path, the place of computing, and the identity. A VPC endpoint fixes the path. The in-Region model ID fixes the place. The IAM role with one model ARN and an `aws:SourceVpce` condition fixes the identity."
:::

::: say
"Invocation logs are off by default, and they contain customer data when you turn them on. So I turn them on, encrypt them with the bank's key, set the retention the bank needs, and limit who can read them."
:::

::: say
"For a new account I would not start on App Runner, because AWS closed it to new customers. ECS on Fargate gives the same container and the same IAM role per task."
:::

::: {.practice title="A Malaysian bank wants Claude on Bedrock in ap-southeast-5"}
The bank's security team says: "No data may be processed outside Malaysia." The business wants Claude Sonnet 5 from AWS. What do you tell them?
:::

::: answer
In Malaysia, Claude Sonnet 5 was offered only through the global profile in December 2026 [S2]. Global means the computation may happen in another Region, even though stored data and logs stay in Malaysia [S4]. So it does not meet the rule as written. I would show three options. First, ask the risk team if transient processing abroad is acceptable, with AWS's written terms. Second, use a model that runs in-Region or in a geography they accept. Third, host an open-weight model in the Region on SageMaker AI. I would not choose for them. I would bring the facts and a cost for each option.
:::

::: {.practice title="Review this policy"}
A developer shows you: `{"Effect": "Allow", "Action": "bedrock:*", "Resource": "*"}`. "It is only a pilot," they say. What do you change and why?
:::

::: answer
Three things. Change the action to `bedrock:InvokeModel`, and add the streaming action only if the app streams. Change the resource to the ARN of the one model the pilot uses. Add a condition on `aws:SourceVpce` with the endpoint ID, so the role works only through the private path. A pilot with customer data is still production for the security team. And a broad policy from a pilot often stays for years.
:::

## Check yourself

**1.** What is the difference between `anthropic.claude-sonnet-5` and `global.anthropic.claude-sonnet-5`?

::: answer
The first is a model ID for in-Region calls. The second is a global inference profile. It can route the request to any supported commercial Region.
:::

**2.** Which IAM action authorises the Converse API?

::: answer
`bedrock:InvokeModel`. ConverseStream needs `bedrock:InvokeModelWithResponseStream`.
:::

**3.** Why is the account part of a foundation model ARN empty?

::: answer
Foundation models belong to AWS, not to your account.
:::

**4.** What does private DNS on an interface endpoint change for your code?

::: answer
Nothing. The normal host name resolves to the private addresses, so the SDK code stays the same.
:::

**5.** Which Bedrock records are on by default, and which must you turn on?

::: answer
CloudTrail management events for runtime calls are on by default. Model invocation logging and CloudTrail data events, such as knowledge base retrieval, must be turned on.
:::

**6.** Name one reason to choose SageMaker AI over Bedrock.

::: answer
The model is not offered on Bedrock, it is your own fine-tuned model, or the contract requires a dedicated endpoint.
:::

## Sources

S1. Regional availability by models, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.md (read 24 Dec 2026)
S2. Claude Sonnet 5 model card, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-anthropic-claude-sonnet-5.md (read 24 Dec 2026)
S3. Introducing Anthropic models on Amazon Bedrock for in-Region inference in Seoul and Singapore, AWS Machine Learning Blog, 29 Sep 2026. https://aws.amazon.com/blogs/machine-learning/introducing-anthropic-models-on-amazon-bedrock-for-in-region-inference-in-seoul-and-singapore/ (read 24 Dec 2026)
S4. Global cross-Region inference for the latest Anthropic Claude models on Amazon Bedrock in Thailand, Malaysia, Singapore, Indonesia and Taiwan, AWS Machine Learning Blog, 24 Feb 2026, updated Oct 2026. https://aws.amazon.com/blogs/machine-learning/global-cross-region-inference-for-latest-anthropic-claude-opus-sonnet-and-haiku-models-on-amazon-bedrock-in-thailand-malaysia-singapore-indonesia-and-taiwan (read 24 Dec 2026)
S5. Actions, resources, and condition keys for Amazon Bedrock, Service Authorization Reference. https://docs.aws.amazon.com/service-authorization/latest/reference/list_bedrock.md (read 24 Dec 2026)
S6. AWS global condition context keys, IAM User Guide. https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.md (read 24 Dec 2026)
S7. Interface VPC endpoints for Amazon Bedrock, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html (read 24 Dec 2026)
S8. Model invocation logging, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html (read 24 Dec 2026)
S9. Supported models and Regions for Amazon Bedrock knowledge bases, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-supported.html (read 24 Dec 2026)
S10. Prerequisites for using a vector store you created for a knowledge base, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-setup.md (read 24 Dec 2026)
S11. Detect and filter harmful content by using Amazon Bedrock Guardrails, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.md (read 24 Dec 2026)
S12. Supported Regions and models for Amazon Bedrock Guardrails, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-supported.html (read 24 Dec 2026)
S13. Deploy models for real-time inference, Amazon SageMaker AI Developer Guide. https://docs.aws.amazon.com/sagemaker/latest/dg/realtime-endpoints-deploy-models.html (read 24 Dec 2026)
S14. Deploy a Model (JumpStart), Amazon SageMaker AI Developer Guide. https://docs.aws.amazon.com/sagemaker/latest/dg/jumpstart-deploy.html (read 24 Dec 2026)
S15. AWS App Runner availability change, AWS App Runner Developer Guide (Japanese edition). https://docs.aws.amazon.com/ja_jp/apprunner/latest/dg/apprunner-availability-change.html (read 24 Dec 2026)
S16. AWS Service Availability Updates, What's New, March 2026. https://aws.amazon.com/about-aws/whats-new/2026/03/aws-service-availability (read 24 Dec 2026)
S17. Amazon Bedrock pricing, AWS. https://aws.amazon.com/bedrock/pricing/ (read 24 Dec 2026)
S18. Monitor Amazon Bedrock API calls using CloudTrail, Amazon Bedrock User Guide. https://docs.aws.amazon.com/bedrock/latest/userguide/logging-using-cloudtrail.html (read 24 Dec 2026)
S19. List of AWS Config managed rules, AWS Config Developer Guide. https://docs.aws.amazon.com/config/latest/developerguide/managed-rules-by-aws-config.html (read 24 Dec 2026)
S20. Guidelines on Risk Management Practices: Technology Risk, Monetary Authority of Singapore. https://www.mas.gov.sg/regulation/guidelines/technology-risk-management-guidelines (read 24 Dec 2026)
S21. Resource aws_bedrock_model_invocation_logging_configuration, HashiCorp AWS provider documentation. https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/bedrock_model_invocation_logging_configuration.html.markdown (read 24 Dec 2026)
S22. Source of the model invocation logging resource, terraform-provider-aws v5.80.0, HashiCorp. https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/v5.80.0/internal/service/bedrock/model_invocation_logging_configuration.go (read 24 Dec 2026)
S23. Tests: mocks, HashiCorp Terraform documentation. https://developer.hashicorp.com/terraform/language/tests/mocking (read 24 Dec 2026)
