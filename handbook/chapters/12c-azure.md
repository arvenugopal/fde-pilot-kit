# Azure track: Microsoft Foundry

After this chapter you can design an AI system on Azure for a regulated customer. You can name the Azure service for each part of a RAG system and its match on AWS, Google Cloud and Oracle. You can make the model reachable only from a private network, sign in without API keys and give an app one narrow role. In the lab you check role assignments with Python and test a secure Terraform plan without an Azure account.

::: {.added title="Start here"}
**In plain words:** On Azure, the models live in a Foundry resource. You lock it down in three moves: no keys, no public endpoint, one small role for the app's own identity.

**Time:** about 50 minutes reading, 30 minutes lab.

**You need:** Python 3.10+ and pytest. Terraform 1.7 or newer for the Terraform part. No Azure account.

**Lab:** `handbook/labs/12c-azure/`
:::

## The idea

Many large companies already run on Microsoft. Their staff sign in with Microsoft Entra ID. Their mail and files are in Microsoft 365. Their security team knows Azure Policy. For them, Azure is often the shortest road to an AI pilot that the security team will approve.

Microsoft has renamed the AI platform several times. It was Azure AI Studio, then Azure AI Foundry. Today it is **Microsoft Foundry** [S1]. You will hear all three names at customers, so know that they are one product line. The older "Azure AI Services" are now called "Foundry Tools" [S1]. In Terraform and in the Azure API, the resource is still a Cognitive Services account. That is why the Terraform resource is called `azurerm_cognitive_account` [S19].

The new design has one **Foundry resource** with **projects** inside it [S1]. A project is a workspace for one team or one app. Models, agents and tools are managed as one Azure resource, so access, networking and policy apply in one place [S1]. Older designs used a "hub" plus separate Azure OpenAI and AI Services resources. You will still meet these at customers, and Microsoft offers an upgrade path from an Azure OpenAI resource [S1].

For an FDE, Azure has one big advantage and one big trap. The advantage: the customer's identity, network and audit tools already exist. You plug into them. The trap: the defaults are open. A new resource accepts API keys and calls from the internet unless you change that [S19]. A bank will not accept either. So the first hour of every Azure pilot is the same. Switch off keys. Switch off the public endpoint. Give the app its own identity.

::: say
"On Azure I start with three settings. Local auth off. Public network access off. One managed identity with an inference-only role on that one resource. Then I prove each one with a test before any data arrives."
:::

This chapter goes deep on Azure only. The general ideas of private endpoints, proxies and tokens are in the Cloud, networks and login chapter. Here you learn the Azure names, the exact settings and the traps.

## The services in one table

This table names the Azure service for each job. The last three columns give the closest match on the other clouds. They are pointers only: the services are similar, not equal. The AWS, Google Cloud and Oracle tracks check their own details.

| Azure service | What it does | AWS | GCP | Oracle (OCI) |
|---|---|---|---|---|
| Microsoft Foundry (Foundry Models) | Hosts OpenAI and partner models behind one endpoint | Amazon Bedrock | Vertex AI (Gemini Enterprise Agent Platform) | OCI Generative AI |
| Foundry with Azure AI Search | Managed RAG over your documents | Bedrock Knowledge Bases | Vertex AI RAG Engine | OCI Generative AI Agents |
| Azure AI Search (Foundry IQ) | Keyword, vector and hybrid search | OpenSearch Serverless, Amazon Kendra | Agent Search (was Vertex AI Search), Vector Search | OCI OpenSearch, Oracle AI Vector Search |
| Foundry guardrails, Azure AI Content Safety | Block harmful text and prompt attacks | Bedrock Guardrails | Model Armor | OCI Generative AI guardrails |
| Foundry Agent Service | Model plus tools in a loop | Bedrock Agents | Agent Runtime | OCI Generative AI Agents |
| Microsoft Entra ID | Who the person is | IAM Identity Center | Cloud Identity | OCI IAM identity domains |
| Managed identity | An identity for code, with no password | IAM role | Service account | Dynamic group and policy |
| Private endpoint (Private Link) | A private IP for a service | VPC interface endpoint | Private Service Connect | Service gateway, private endpoint |
| Key Vault | Stores secrets and encryption keys | Secrets Manager, KMS | Secret Manager, Cloud KMS | OCI Vault |
| Container Apps, App Service | Runs a container without a cluster | ECS on Fargate | Cloud Run | Container Instances |
| Azure Monitor, Log Analytics | Collects logs and metrics | CloudWatch | Cloud Logging | OCI Logging |
| Activity log | Who changed which resource | CloudTrail | Cloud Audit Logs | OCI Audit |
| Azure Policy | Audits or blocks bad settings | AWS Config, SCPs | Organization Policy | Cloud Guard, Security Zones |

Azure AI Search pages now carry the title "Foundry IQ (Azure AI Search)" [S13]. Customers still say "AI Search", and so do the Terraform resource names.

::: mistake
Do not promise "the same design on every cloud". The table hides real gaps. For example, a model family can exist on one cloud and not on another (see the Cloud, networks and login chapter). Check the model list per cloud and per region before you draw.
:::

## Identity: who may call the model

There are two ways to call a model on Azure. You send an **API key** in a header, or you send an **Entra ID token**. A token is a short-lived signed pass. Entra ID issues it after it checks who you are.

Keys are easy, and that is the problem. A key is a password that anyone can copy into a script. It does not say who used it. It does not expire by itself. For a bank, the rule is simple: no keys. Azure calls key sign-in **local authentication**. You switch it off with the property `disableLocalAuth`. In Terraform, the same switch is `local_auth_enabled = false` [S4] [S19].

Two facts about this switch save you time. First, it does not act at once. The gateway can accept old keys until its cache refreshes. That usually takes minutes, but it can take hours [S5]. Second, a key call then fails with HTTP 401 and the message "Access denied due to invalid subscription key or wrong API endpoint" [S5]. If you see that message after the change, the switch works.

### Managed identity

Your app still needs to prove who it is. On Azure, code gets a **managed identity**. Azure creates and rotates its credentials. Your code never sees a password. There are two kinds [S16]:

| Kind | Lives as | Good for |
|---|---|---|
| System-assigned | Part of one resource. Deleted with it | One app with its own identity |
| User-assigned | Its own Azure resource | Several resources share it, or roles must exist before the app |

We use a user-assigned identity in the lab. The role assignment can then exist before the app is deployed. In Python, the Azure Identity library fetches tokens for it. For a user-assigned identity you must pass its client ID [S16].

### The right role

A **role** is a named list of allowed actions. A **role assignment** gives a role to one identity at one **scope**. The scope is a subscription, a resource group or one resource. Smaller is safer.

Azure roles have two kinds of actions. **Control-plane** actions create and change resources. **Data-plane** actions use them, for example a chat call. This difference trips up many engineers. Owner and Contributor are powerful control-plane roles, but they cannot call the model [S2] [S4].

| Role | Can call models with Entra ID | Can change deployments | Notes |
|---|---|---|---|
| Cognitive Services OpenAI User | Yes, OpenAI models | No | Cannot see keys [S3] |
| Cognitive Services OpenAI Contributor | Yes | Yes, and fine-tune | More than an app needs [S3] |
| Cognitive Services User | Yes, all models on a Foundry resource | No | Needed for non-OpenAI models [S4] |
| Foundry User (was Azure AI User) | Yes | No | For building in projects [S2] |
| Owner, Contributor | No | Yes | No data actions [S2] |

The guide for keyless calls says it plainly. "Cognitive Services OpenAI User" grants access to OpenAI models only. For other models on a Foundry resource, assign "Cognitive Services User" at the scope of that resource [S4]. So the app's role depends on which models it calls. Our lab app calls OpenAI models only, so it gets the narrower role.

Here is the Terraform for the identity and its one role:

```{.hcl include="labs/12c-azure/terraform/main.tf" region="identity"}
```

Look at `principal_type = "ServicePrincipal"`. A managed identity is a kind of service principal. Setting the type is a good habit. It is required when the person who assigns roles is limited by rules on the principal type [S23].

::: {.example title="Two people, one pilot (invented)"}
At an invented bank, a developer gave their own user account the OpenAI User role on the whole resource group. The app then ran with the developer's sign-in during the test. It worked. In production it broke the day the developer went on leave. The lab's checker flags both mistakes: a person used for an app, and a role wider than one account.
:::

## Private networking: keep traffic off the internet

A Foundry resource has a public endpoint by default. Your first network change is `public_network_access_enabled = false` [S19]. Now nobody can reach it from the internet. Your second change gives it a private address inside the customer's virtual network (VNet). That is a **private endpoint**.

A private endpoint targets one **sub-resource** of a service. For a Foundry resource, that sub-resource is called `account` [S6] [S7]. A private endpoint stays **Pending** until an owner of the target resource approves it. Only an **Approved** endpoint carries traffic [S6]. When you create both in one Terraform plan with the same rights, `is_manual_connection = false` approves it at once.

### DNS: the part that breaks

The endpoint has a private IP. But your code calls a name, such as `ais-sgbank.openai.azure.com`. Something must answer that name with the private IP. That is a **private DNS zone** linked to the VNet.

A Foundry resource can answer on three host names. Each one needs its own zone [S7]:

| Public name ends in | Private DNS zone |
|---|---|
| `cognitiveservices.azure.com` | `privatelink.cognitiveservices.azure.com` |
| `openai.azure.com` | `privatelink.openai.azure.com` |
| `services.ai.azure.com` | `privatelink.services.ai.azure.com` |

Microsoft's own table says to configure DNS for each endpoint that your workload uses [S7]. Many guides show only the OpenAI zone. Then the OpenAI SDK works, but an agent or partner model call times out. In the lab we make all three:

```{.hcl include="labs/12c-azure/terraform/main.tf" region="private"}
```

Test it from inside the VNet. Microsoft suggests `nslookup` on the endpoint's host name. It must return a private IP [S6]. If it returns a public IP, your DNS link is wrong, and the firewall will drop the call.

::: warn
A private endpoint protects the way *in*. Agents can also call *out*, to tools and websites. Microsoft lists tools that still use the public internet, such as Bing grounding and web search [S6]. Some outbound settings cannot be changed later: you must redeploy to add outbound networking [S6]. Decide the agent's outbound path before you build.
:::

### The Foundry account in Terraform

This is the heart of the lab. Read each line:

```{.hcl include="labs/12c-azure/terraform/main.tf" region="account"}
```

| Line | Why |
|---|---|
| `kind = "AIServices"` | A Foundry resource. It offers a superset of the older kinds [S19] |
| `custom_subdomain_name` | Needed for Entra ID tokens and for `network_acls` [S19] |
| `local_auth_enabled = false` | No API keys |
| `public_network_access_enabled = false` | No internet path |
| `project_management_enabled = true` | Allows Foundry projects. Needs `AIServices` and an identity [S19] |
| `network_acls` with `Deny` | Belt and braces: no allowed IP ranges |

The kind matters. The provider allows a switch from `OpenAI` to `AIServices` without a new resource, as an upgrade [S19]. Other changes of kind create a new resource, with a new endpoint.

## RAG on this cloud

The RAG chapter teaches the method. On Azure the parts have these names.

1. **Store the files** in Blob Storage or SharePoint.
2. **Index them** in Azure AI Search. An **indexer** pulls content and turns it into JSON documents. You can also push documents yourself [S13].
3. **Search** with keywords, vectors or both. Microsoft calls the mix hybrid search, and it balances precision and recall [S13].
4. **Rerank** the results with the semantic ranker.
5. **Answer** with a model in Foundry, using only the found passages.

Azure AI Search also offers **agentic retrieval**. It plans the query, splits it into smaller queries, runs them in parallel, reranks and merges the results [S13]. A **knowledge base** bundles the sources, an optional model and the retrieval settings [S13]. It is useful for messy questions. It also adds model calls, so measure its cost and speed before you choose it.

### Rights inside the search

A bank's documents have owners. A branch manager must not see HR files. The search must filter by the user's rights *inside* the query, not after it. Azure AI Search supports document-level access control. Native permission ingestion is generally available for some Blob, ADLS Gen2 and SharePoint cases [S13]. For other sources, Microsoft recommends **security filters**: you store group IDs on each document and filter on them [S13].

::: say
"I keep the user's groups on every chunk and filter on them inside the search. The model never sees a passage the user may not read, so it cannot leak it."
:::

### Safety filters

Models in Foundry run behind **guardrails**. A guardrail has controls for risks such as hate, violence, sexual content and self-harm. It also covers prompt attacks, protected material, personal data (PII) and groundedness [S12]. The core content controls on input and output cannot be deleted. You can only tune them [S12]. A default guardrail applies until you assign your own [S12].

**Prompt Shields** find two kinds of attack [S11]:

- **User prompt attacks:** the user tries to break the system rules, for example by role-play.
- **Document attacks (indirect attacks):** hidden instructions inside a document, email or web page that the model reads.

For RAG, the second kind is the dangerous one. A retrieved document can carry an instruction. Two rules help. Send untrusted text as documents, not as the system prompt [S11]. And wrap document content in the documents delimiter, because indirect attack detection depends on it [S12]. Prompt Shields only detect attacks. They do not judge whether an answer is true or allowed [S11]. So you still need evaluation (see the Evaluation chapter).

## Deploy the app

The app is a small web service. It takes a question, searches, calls the model and returns an answer with sources. On Azure you have two simple homes for it.

| Option | Good when | Watch out for |
|---|---|---|
| Azure Container Apps | You have a container image. You want scale to zero or several revisions | Init containers in some environments cannot use managed identities [S16] |
| App Service | The team already runs web apps there | Plan for VNet integration to reach private endpoints |

Both can use a managed identity. The repo's own deploy example puts the pilot on Container Apps with a user-assigned identity. Inside the app, the code asks for a token and calls the model. No key is stored anywhere.

One trap costs hours. Container Apps' backend caches tokens per resource for around 24 hours [S16]. You cannot force a refresh [S16]. So if you fix a role assignment, an old token may still carry the old rights. Plan role changes before the go-live day, not during it.

::: {.mistake title="Secrets in environment variables"}
Some teams paste a key into an app setting "just for the pilot". It then lives in deployment history and screenshots. If a secret is truly needed, for example for a non-Azure API, store it in Key Vault. Give the app the "Key Vault Secrets User" role on that vault only, as the lab does.
:::

## Cost: what you pay for

Prices change often, so this section names the dimensions, not the numbers. Read the current numbers on the pricing pages before every estimate.

| Part | You pay for | Notes |
|---|---|---|
| Model, standard | Tokens per million: input, cached input, output | Long-context prices can differ [S15] |
| Deployment type | Global, Data Zone or Regional | The type changes where data is processed and the price [S9] [S15] |
| Batch | Tokens at a discount | Described as 50% off Global Standard, results within 24 hours [S15] |
| Provisioned throughput | Reserved capacity units (PTUs) | Monthly and annual reservations [S15] |
| Partner models | Billed through Azure Marketplace | Content Safety filters are billed separately [S8] |
| AI Search, dedicated | Search units per hour | Units = replicas × partitions [S14] |
| AI Search, serverless | Compute units per hour plus GB per month | Billing began 13 September 2026 [S14] |
| Logs | Data you send and keep | Some log categories are marked as costly to export [S17] |

The search line surprises people. A dedicated search service costs the same at 3 a.m. with no users. Cost grows linearly with the number of search units [S14]. Three replicas for high availability cost three times one replica.

The lab's `estimate_monthly_cost` adds these parts. Here is the code:

```{.python include="labs/12c-azure/solution.py" region="cost"}
```

With the example prices in the lab, 2,000 questions a day give about USD 860 a month. These are invented example prices, not Azure prices. The shape of the answer is the lesson: tokens grow with use, search does not.

## Governance and audit

A bank asks two questions. "How do you stop a bad setting?" and "How do you prove who did what?"

### Stop bad settings with Azure Policy

**Azure Policy** checks every resource against rules. A rule can only report (**Audit**), refuse the change (**Deny**) or fix it (**Modify**, **DeployIfNotExists**). Microsoft ships built-in rules for Foundry Tools [S18]:

| Built-in policy (display name) | Effects |
|---|---|
| Azure AI Services resources should have key access disabled (disable local authentication) | Audit, Deny, Disabled |
| Azure AI Services resources should use Azure Private Link | Audit, Disabled |
| Configure Cognitive Services accounts to disable public network access | Disabled, Modify |
| Azure AI Services resources should restrict network access | Audit, Deny, Disabled |
| Diagnostic logs in Azure AI services resources should be enabled | AuditIfNotExists, Disabled |
| Azure AI Services resources should encrypt data at rest with a customer-managed key (CMK) | Audit, Deny, Disabled |

Ask the platform team which ones they already assign. Then your Terraform must pass them, or the deployment fails with a policy error. That is good. It means the guard works.

### Prove who did what

Azure writes control-plane events to the Activity log. Data-plane events need a **diagnostic setting**. It sends resource logs to a Log Analytics workspace. For a Foundry account, the log categories include `Audit`, `RequestResponse`, `Trace` and `AzureOpenAIRequestUsage` [S17]. The lab sends all of them with the category group `allLogs`:

```{.hcl include="labs/12c-azure/terraform/main.tf" region="logs"}
```

Check before go-live what each category contains. Prompts may hold personal data. Then the log workspace needs the same protection as the documents (see the Security, privacy and law chapter).

### The rules of the regulator

Singapore's Monetary Authority (MAS) publishes Technology Risk Management Guidelines for financial institutions. The current version is dated 18 January 2021 [S21]. MAS also consulted on guidelines for AI risk management in November 2025. MAS published its response to feedback on 7 October 2026 [S22]. Your design should give the bank's risk team evidence: who can call the model, where data goes, and what is logged.

## A reference architecture for a Singapore bank

The scenario is invented. A bank in Singapore wants an assistant for branch staff. It answers questions from policy documents. All traffic must stay private. Data must stay in Singapore where possible.

```text
 Branch staff (Entra ID sign-in)
        |
        v  HTTPS, private
 [App Gateway + WAF] --> [Container Apps: assistant]  (managed identity)
                              |            |              |
                    private endpoint  private endpoint  private endpoint
                              v            v              v
                    [Foundry resource] [AI Search]   [Key Vault]
                     local auth off     security      purge protection
                     guardrails on      filters       RBAC
                              |            |
                              +-----+------+
                                    v
                    [Diagnostic settings] --> [Log Analytics]
                                                   |
 Azure Policy: deny keys, deny public access   [Sentinel or SIEM]
```

| Component | Azure service | Key settings |
|---|---|---|
| Front door | Application Gateway with WAF (or the bank's own) | Only entry point. Entra ID sign-in |
| App | Container Apps, internal environment | User-assigned identity, no keys in config |
| Models | Foundry resource, `kind = "AIServices"` | Keys off, public access off, three DNS zones |
| Deployment type | Regional or APAC Data Zone | Not Global, if data must stay near (see below) |
| Search | Azure AI Search, Basic or higher (Free has no private endpoints [S14]) | Private endpoint, security filters by group |
| Secrets | Key Vault | RBAC, purge protection, private endpoint |
| Logs | Log Analytics workspace | `allLogs` from Foundry, `audit` from Key Vault |
| Guardrails | Custom guardrail with Prompt Shields | Document attacks blocked, documents delimited |
| Rules | Azure Policy assignments | Deny local auth, deny public access |

### The region question

Southeast Asia (`southeastasia`) is the Azure region in Singapore. It is the lab's default. But "the region" is not one answer. The **deployment type** decides where a request is processed [S9]:

| Deployment type | Where inference is processed |
|---|---|
| Global Standard | "May be processed in any Azure region" |
| Data Zone Standard | Only within a Microsoft-defined data zone |
| Standard (Regional) | Within the customer-specified Azure geography |

The data zones include an Asia Pacific (APAC) zone [S9]. Data stored at rest stays in the designated geography for all types [S9]. So for a bank, ask whether "in Singapore" means processing or storage. Then pick Regional or APAC Data Zone, not Global.

Model availability differs by region and type. The region page has separate tabs for Asia Pacific [S10]. Check the exact model there. Microsoft also gives a command that lists the models in a region [S10]:

```bash
az cognitiveservices model list --location southeastasia --output table
```

This needs your own Azure sign-in, so it is not part of the lab.

## Lab: a private Foundry resource and an access check

You will run a cost estimate and a role check in Python. Then you will test a Terraform plan for the reference architecture. You need no Azure account. Run every command from the repo root, `fde-pilot-kit/`.

1. Run the worked answer and read the output:

```bash
python3 handbook/labs/12c-azure/solution.py
```

```text
Example monthly cost (example prices, USD):
  model       552.00
  search      248.20
  logs         60.00
  total       860.20

Findings:
  [high] APP_USES_PERSON
      dev.lim@example.com is a User, give the app a managed identity
  [high] BROAD_ROLE_AT_SUBSCRIPTION
      vendor-team has Contributor on the whole subscription
  [high] KEY_AUTH_ENABLED
      the AI account accepts keys, set local_auth_enabled = false
  [medium] AI_ROLE_TOO_WIDE
      dev.lim@example.com has it on a resource_group, use the AI account
4 findings
```

The cost has three parts. The model part grows with questions. The search part is 1 unit × 730 hours, even with no users. The findings come from three invented assignments in the file. Only the managed identity on the one account is clean.

2. Run the tests on your starter file. They fail with hints:

```bash
python3 -m pytest handbook/labs/12c-azure
```

```text
E       NotImplementedError: estimate_monthly_cost: see the TODO above
E       NotImplementedError: check_role_assignments: see the TODO above
...
12 failed, 1 passed in 0.08s
```

The one test that passes checks `scope_level`. It is already written for you.

3. Open `handbook/labs/12c-azure/starter.py`. Write `estimate_monthly_cost` first. Multiply the requests by the tokens, divide by one million, and multiply by the price. Do it for input and for output.

4. Write `check_role_assignments`. Use `scope_level` to know the scope. This is the worked answer:

```{.python include="labs/12c-azure/solution.py" region="roles"}
```

Notice the sort at the end. A reviewer reads the high findings first.

5. Run the tests again until all pass. Then check the worked answer:

```bash
LAB=solution python3 -m pytest handbook/labs/12c-azure
```

```text
............. [100%]
13 passed in 0.02s
```

6. Now the Terraform part. Go to the folder, download the provider and check the files. You need internet for `init`, but no Azure account:

```bash
cd handbook/labs/12c-azure/terraform
terraform init -backend=false
terraform validate
```

The Terraform outputs in this lab show the shape you should see. Your version numbers will differ.

```text
Initializing provider plugins...
- Finding hashicorp/azurerm versions matching "~> 4.0"...
- Installing hashicorp/azurerm v4.x.y...
...
Terraform has been successfully initialized!

Success! The configuration is valid.
```

`-backend=false` means "do not set up remote state". We never create anything, so we need no state.

7. Run the tests. They use `mock_provider "azurerm"`: a fake provider that answers like Azure but calls nothing. Each `run` block makes a plan and checks it:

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

The first run checks 15 promises. Among them: keys off, public access off, three DNS zones, the narrow role, Key Vault locked and logs on. The second run gives a bad name and expects the validation rule to stop it. Open `tests/plan.tftest.hcl` and read the error messages. They are the security review in plain words.

8. Break it on purpose. In `main.tf`, change `local_auth_enabled = false` to `true`. Run `terraform test` again. The first run now fails with "API keys must be off". Change it back.

9. Optional, with your own Azure subscription. A plan reads your account but creates nothing. Sign in first with `az login`:

```bash
terraform plan \
  -var="subscription_id=<your-subscription-id>" \
  -var="tenant_id=<your-tenant-id>" \
  -var="name=<short-unique-name>"
```

You should see a plan to add 21 resources. Read it, then stop. `terraform apply` is not part of this course. It would create billable resources, and Key Vault purge protection cannot be switched off after creation [S20]. Go back to the repo root with `cd ../../../..`.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| HTTP 401 "Access denied due to invalid subscription key or wrong API endpoint" | Keys are off now, and the code still sends a key [S5] | Use an Entra ID token from the managed identity |
| HTTP 401 or 403 for a user who is Owner | Owner and Contributor have no data actions [S2] | Assign an inference role on the account |
| OpenAI models work, another model returns 401 | "Cognitive Services OpenAI User" covers OpenAI models only [S4] | Use "Cognitive Services User" for that app, on that account |
| Calls time out from inside the VNet | The host name still resolves to a public IP | Link the right `privatelink` zone to the VNet. Check with `nslookup` [S6] |
| Private endpoint stays "Pending" | The owner of the target has not approved it [S6] | Approve it, or create it with rights on both sides |
| A role fix does nothing for hours | Tokens are cached per resource for around 24 hours [S16] | Plan role changes ahead. Do not change roles on go-live day |
| `Error: No value for required variable` on `terraform plan` | Plan needs your subscription, tenant and name | Pass them with `-var`, as in step 9 |
| `terraform init` cannot download the provider | No internet, or a company proxy | Set `HTTPS_PROXY`, or run it on a network that allows the registry |
| `NotImplementedError` in pytest | You run the starter file. This is the exercise | Write the function, or run with `LAB=solution` |

## In the interview

::: say
"I separate the control plane from the data plane. Owner lets you create the resource, but it cannot call the model. The app gets 'Cognitive Services OpenAI User' on one account, and nothing else."
:::

::: say
"Private endpoint is half the job. The other half is DNS. A Foundry resource answers on three host names, so I link three private zones and test with nslookup from inside the VNet."
:::

::: say
"When a bank says 'in Singapore', I ask: processing or storage? Global Standard may process anywhere. Regional or the APAC data zone keeps processing closer. That choice changes the price too."
:::

::: {.practice title="The security review asks for proof"}
The bank's security team says: "Show us that nobody can use a stolen API key on your model." What do you show?
:::

::: answer
Three things. The setting: `local_auth_enabled = false` in Terraform, and the plan test that asserts it. The control: an Azure Policy assignment "key access disabled" with the Deny effect, so nobody can switch keys back on [S18]. The evidence: a call with an old key from inside the network returns HTTP 401 [S5]. I also mention the delay: old keys can work for minutes to hours after the change, so I run the test after that window.
:::

::: {.practice title="The agent cannot reach its tool"}
After you lock down the network, the chat works but the agent's web search tool fails. What do you check?
:::

::: answer
The private endpoint covers inbound calls only. Some agent tools, such as Bing grounding and web search, go over the public internet [S6]. So the tool may need an outbound path through the bank's proxy. Or the bank may forbid it, and we remove the tool. I also check that the outbound settings were planned at deploy time, because some cannot be changed later [S6].
:::

## Check yourself

1. What are the three settings you change first on a new Foundry resource?
2. Why can an Owner not call the model with an Entra ID token?
3. An app calls an OpenAI model and a partner model on one Foundry resource. Which role does it need?
4. Name the three private DNS zones of a Foundry resource.
5. Why does a dedicated AI Search service cost money with zero users?
6. What does Global Standard mean for data processing?

::: answer
1. Local authentication off, public network access off, and a managed identity with a narrow data-plane role on that resource.
2. Owner is a control-plane role. It has no data actions, and a chat call is a data action.
3. "Cognitive Services User" on that account. "Cognitive Services OpenAI User" covers OpenAI models only.
4. `privatelink.cognitiveservices.azure.com`, `privatelink.openai.azure.com` and `privatelink.services.ai.azure.com`.
5. It is billed per search unit per hour, for reserved capacity, whether queries arrive or not.
6. A request may be processed in any Azure region. Data at rest stays in the designated geography.
:::

## Sources

S1. What is Microsoft Foundry?, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry (read 24 Dec 2026)
S2. Role-based access control for Microsoft Foundry, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry (read 24 Dec 2026)
S3. Role-based access control for Azure OpenAI (classic), Microsoft Learn. https://learn.microsoft.com/azure/ai-foundry/openai/how-to/role-based-access-control (read 24 Dec 2026)
S4. Configure keyless authentication with Microsoft Entra ID, Microsoft Foundry Models, Microsoft Learn. https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-models/how-to/configure-entra-id (read 24 Dec 2026)
S5. Disable local authentication in Foundry Tools, Microsoft Learn. https://learn.microsoft.com/en-us/azure/ai-services/disable-local-auth (read 24 Dec 2026)
S6. Configure a private link for Microsoft Foundry, Microsoft Learn. https://learn.microsoft.com/azure/foundry/how-to/configure-private-link (read 24 Dec 2026)
S7. Azure Private Endpoint private DNS zone values, Microsoft Learn. https://learn.microsoft.com/azure/private-link/private-endpoint-dns (read 24 Dec 2026)
S8. Microsoft Foundry Models overview, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/concepts/foundry-models-overview (read 24 Dec 2026)
S9. Understanding deployment types in Microsoft Foundry Models, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types (read 24 Dec 2026)
S10. Region availability for Foundry Models sold by Azure, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability (read 24 Dec 2026)
S11. Prompt Shields in Azure AI Content Safety, Microsoft Learn. https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection (read 24 Dec 2026)
S12. How to configure guardrails and controls in Microsoft Foundry, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/guardrails/how-to-create-guardrails (read 24 Dec 2026)
S13. Introduction to Foundry IQ (Azure AI Search), Microsoft Learn. https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search (read 24 Dec 2026)
S14. Choose a pricing model and service tier, Foundry IQ (Azure AI Search), Microsoft Learn. https://learn.microsoft.com/en-us/azure/search/search-sku-tier (read 24 Dec 2026)
S15. Azure OpenAI Service pricing, Microsoft Azure. https://azure.microsoft.com/en-us/pricing/details/azure-openai/ (read 24 Dec 2026)
S16. Managed identities in Azure Container Apps, Microsoft Learn. https://learn.microsoft.com/en-us/azure/container-apps/managed-identity (read 24 Dec 2026)
S17. Monitoring data reference for Azure OpenAI, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/openai/monitor-openai-reference (read 24 Dec 2026)
S18. Built-in policy definitions for Foundry Tools, Microsoft Learn. https://learn.microsoft.com/en-us/azure/ai-services/policy-reference (read 24 Dec 2026)
S19. azurerm_cognitive_account, Terraform AzureRM provider docs v4.81.0, HashiCorp (GitHub). https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/cognitive_account.html.markdown (read 24 Dec 2026)
S20. azurerm_key_vault, Terraform AzureRM provider docs v4.81.0, HashiCorp (GitHub). https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/key_vault.html.markdown (read 24 Dec 2026)
S21. Guidelines on Risk Management Practices: Technology Risk, Monetary Authority of Singapore. https://www.mas.gov.sg/regulation/guidelines/technology-risk-management-guidelines (read 24 Dec 2026)
S22. Consultation Paper on Guidelines on Artificial Intelligence Risk Management, Monetary Authority of Singapore. https://www.mas.gov.sg/publications/consultations/2025/consultation-paper-on-guidelines-on-artificial-intelligence-risk-management (read 24 Dec 2026)
S23. azurerm_role_assignment, Terraform AzureRM provider docs v4.81.0, HashiCorp (GitHub). https://raw.githubusercontent.com/hashicorp/terraform-provider-azurerm/v4.81.0/website/docs/r/role_assignment.html.markdown (read 24 Dec 2026)
