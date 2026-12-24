# Cloud, networks and login

After this chapter you can plan how to put an AI system inside a customer's own cloud. You can draw the network, explain the login and name the people who must approve. You can also find the broken part when a call works on your laptop but not at the customer. You already know GCP and Terraform, so the basics here are short.

::: {.added title="Start here"}
**In plain words:** This chapter shows how to run an AI system inside a customer's own cloud. You learn to draw the network, explain the login, and find who must say yes. Many projects get stuck here.

**Time:** about 30 minutes to read and 20 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch12
python3 calc_numbers.py
python3 -m pytest -q test_doc_access.py
```

**You should see:**

```text
addresses in a /26: 64 usable on AWS (5 reserved): 59
HPA: 4 pods at 90% CPU, target 60%: 6
startup time allowed: 120 seconds
```

The script prints the network and Kubernetes numbers used in this chapter. There is no `out_*.txt` file for it. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. The other tests in this folder need extra libraries (cryptography, PyJWT). Skip them for now.

**Go further:** read "Kubernetes on EKS, GKE, AKS and OKE" and "Terraform from zero" in this edition.
:::

Three questions guide every deployment interview:

1. **Where does it run?** Your cloud, their cloud or their own servers.
2. **Which way does the traffic go?** Every arrow needs a reason and an owner.
3. **Who is asking?** The system must know the user and the user's rights.

There is also a fourth question that many engineers forget: **who must say yes?** In a large company the approvals often take longer than the code.

## Where the system runs

| Model | What it means | Good when | The price |
|---|---|---|---|
| Vendor SaaS | You run it. The customer uses it over the internet. | Data is not very sensitive. Speed matters. | The security team must trust your cloud. |
| Customer VPC | It runs in the customer's cloud account. | Data must stay in their account. | Slower start. Many approvals. |
| On premises | It runs on the customer's own servers. | Old systems, factories, strict rules. | Few GPUs, old versions, slow changes. |
| Air gapped | Like on premises, with no internet connection. | Defence and other very sensitive work. | No hosted model API. Updates come by file. |

SaaS means software as a service. **VPC** means virtual private cloud: a private network inside a public cloud. You know it from GCP.

**Hybrid** is a mix, and it is very common. One example: the app and the documents stay in the customer's VPC, but the model is a managed service of the same cloud.

Do not choose the most closed model because it sounds safe. Ask which data may leave which border, and who made that rule. Then choose the simplest model that keeps the rule.

::: say
"Before I choose, I want to know the real rule. Is it 'data must stay in our account', 'data must stay in the EU', or 'no internet at all'? These three rules lead to three different designs."
:::

In an air-gapped site you need a model that can run there. That is usually an open-weight model on local GPUs. Open weight means that you can download the model file and run it yourself. Some vendors also sell closed models for such sites. Google, for example, offers Gemini on its air-gapped Google Distributed Cloud [S1].

## The network in plain words

A customer network has only a few parts that you must know.

- **Subnet:** a part of the VPC with its own address range. A *private* subnet has no direct way in from the internet.
- **Address range (CIDR):** for example `10.20.4.0/26`. This one has 64 addresses. AWS keeps 5 of them, so 59 are usable [S2]. Ask early, because large companies have few free ranges.
- **NAT gateway:** lets machines in a private subnet call out. Nobody outside can start a connection to them.
- **Security group:** a firewall rule set on one machine or service. It says who may connect on which port.
- **Egress control:** rules for traffic that goes *out*. Many companies block all outgoing traffic and allow only a short list of names.
- **DNS:** the system that turns a name into an IP address. Companies often run their own DNS servers.

### Private endpoints

Your app must call a model service or a data platform. Without a private endpoint, that call leaves through NAT to a public address. A **private endpoint** gives the service a private IP address inside the customer's own network. The names are AWS PrivateLink [S3], GCP Private Service Connect [S4] and Azure Private Link [S5].

The normal direction is one way. The customer side starts the connection, and the provider cannot start one back [S5]. Security teams like this property, so say it aloud.

This Terraform code makes a private endpoint for Amazon Bedrock, the managed model service of AWS. I checked the argument names in the provider's documentation [S6]. I did not run it against an AWS account.

```{.hcl include="code/ch12/endpoint.tf" region="endpoint"}
```

Bedrock has two services for model calls: `bedrock-runtime` and `bedrock-mantle` [S7]. Make an endpoint for the one that your SDK calls, or for both. Also check who may enter. On EKS, the Kubernetes service of AWS, a pod normally uses the security group of its node [S8]. So this rule opens the endpoint for *all* pods on these nodes. A rule for one app needs the feature "security groups for Pods".

The line `private_dns_enabled` is important. With it, the normal host name leads to the private address, and your code does not change [S7]. Without it, your code still calls the public address, and the firewall blocks the call.

::: warn
A private endpoint protects the *path*. It does not decide the *place* of the computing. Some cloud model profiles can send a request to another region. OpenAI's Bedrock guide tells you to check the destination regions of the profile when you have location rules [S9]. So check two things: the network path and the processing region.
:::

### Proxies and TLS inspection

Many companies send all outgoing web traffic through a **proxy**. A proxy is a server in the middle that makes the call for you. Your code must know its address. Most tools read it from the variables `HTTPS_PROXY` and `NO_PROXY`. `NO_PROXY` lists the names that must *not* use the proxy, such as private endpoints.

Some proxies also open the encrypted traffic to look inside. This is **TLS inspection**. TLS is the encryption behind HTTPS. The proxy shows your program its own certificate, signed by the company's own certificate authority (CA). Your laptop from the company trusts that CA. Your new container does not. So the same address works in your browser and fails in the container with "certificate verify failed".

The right fix is to add the company CA to the container. Ask the network team for the CA file. The place depends on the library:

| Client | Where it looks for trusted CAs |
|---|---|
| Python `requests` | its own list (the `certifi` package), or the file in `REQUESTS_CA_BUNDLE` [S10] |
| OpenAI, Anthropic and Google Gen AI Python SDKs | the CA store of the operating system, or the file in `SSL_CERT_FILE` |
| Node.js | its own list, plus the file in `NODE_EXTRA_CA_CERTS` [S11] |

I tested this table with a local server and a private CA. The versions were requests 2.34, openai 3.76, anthropic 2.25, google-genai 3.12 and Node.js 22. Test your own versions too.

The error text can hide the reason. The OpenAI SDK only said "Connection error". The real reason was in `error.__cause__`.

::: mistake
Turning certificate checks off with `verify=False`. The error goes away, and so does the protection. Anyone on the path can then read the documents. A security reviewer who finds this line will stop your project.
:::

### It works on my laptop, but not in the customer network

This problem is so common that you should have a fixed method. Go up layer by layer, and stop at the first broken one. Run the test **from the same place** as the app, for example from inside the container.

This small tool does the first four layers. Each check returns a `Step` with a name, yes or no, and a short fact.

```{.python include="code/ch12/netcheck.py" region="run"}
```

Three checks are simple. `check_dns` calls `socket.getaddrinfo` and says if the address is private or public. `check_tcp` opens a connection with `socket.create_connection`. `check_http` sends one GET. Any status proves that the path works, also 401 or 404.

The TLS check is the most useful one. When the certificate is not trusted, it shows *who signed it*.

```{.python include="code/ch12/netcheck.py" region="tls"}
```

Here is real output from a test. A local server plays the inspected site. Its certificate comes from a CA that the machine does not know.

```{.text include="code/ch12/out_netcheck.txt"}
```

The signer is a company CA and not a public one. So the likely cause is TLS inspection. This table shows the other results.

| What you see | Likely cause | Who can fix it |
|---|---|---|
| Name not found | Company DNS does not know the name | DNS team |
| Public IP, but you expected a private one | Private DNS is not set | Cloud network team |
| Timeout on connect | A firewall drops the packets silently | Firewall team |
| Connection refused | Wrong port, or nothing listens there | You or the service owner |
| Certificate not trusted | TLS inspection, CA is missing | You, with their CA file |
| Status 407 | The proxy wants a login | Proxy team |
| Status 401 or 403 | The network works. Now it is a login or rights problem | Identity team or you |
| Works, then stops after some minutes | An idle timeout on a proxy or load balancer | Network team |

If the company forces a proxy, a direct TCP test fails by design. Then repeat the test through the proxy with `curl -v`.

::: say
"I would not guess. From inside the pod I test the name, the port, the certificate and then the HTTP status. The first layer that fails tells me which team to call. I send them the time, the source IP, the target and the exact error."
:::

## Containers and Kubernetes, only what you need

How much do you need? Of our 28 job posts, only 3 list Docker, Kubernetes or Terraform as a skill (see Chapter 3). But some companies test it. A candidate for an applied AI role at Mistral AI reported questions on Kubernetes basics. The report also names a live task with Docker and Helm [S12]. Helm is a tool that installs apps on Kubernetes from templates.

A **container** is your program with all its files in one package. **Kubernetes** runs many containers on many machines. You do not need to be an expert, but you must be able to read a manifest and explain it. A manifest is a YAML file that describes the wanted state.

| Object | Job in one sentence |
|---|---|
| Pod | One running copy of your app |
| Deployment | Keeps the right number of pods and replaces them on an update |
| Service | One stable name and address in front of all pods |
| Ingress or Gateway | Brings traffic from outside to a service |
| ConfigMap | Settings that are not secret |
| Secret | Passwords and keys |
| HPA | Horizontal Pod Autoscaler: changes the number of pods with the load |

The Ingress API is frozen, and the Kubernetes project now recommends Gateway [S13]. A Secret is *not* encrypted in the cluster's database by default [S14]. So ask how the customer protects it.

```{.yaml include="code/ch12/assistant.yaml" region="deployment"}
```

I checked this file against the official Kubernetes API description. It did not run on a real cluster. Read it with these points in mind:

- **Rolling update.** `maxUnavailable: 0` and `maxSurge: 1` mean: start one new pod, wait until it is ready, then stop one old pod. With 4 pods, at least 4 are ready during the whole update, and 5 at most.
- **Three probes.** The startup probe gives the app 24 x 5 = 120 seconds to start. The readiness probe decides if the pod gets traffic. The liveness probe restarts a stuck pod.
- **Grace period.** Kubernetes first sends the signal SIGTERM. Your app must catch it, finish the open answers and then exit. Without this, the 60 seconds do nothing.
- **Security context.** Many companies enforce the Kubernetes level "restricted". It refuses a pod without the last four lines [S15].
- **Requests and limits.** The request is what the scheduler reserves. A container over its memory limit is killed ("OOMKilled"). A container over a CPU limit is only slowed down [S16].

::: mistake
Calling the model or the database inside the *liveness* probe. When the model provider has a short problem, Kubernetes restarts all your pods. Now you have two problems. The liveness probe should only ask: "Is this process stuck?"
:::

The service and the autoscaler are short:

```{.yaml include="code/ch12/assistant.yaml" region="service"}
```

The autoscaler uses a simple rule: wanted pods = current pods x current value / target value, rounded up [S17]. With 4 pods at 90% CPU and a target of 60%, you get 6 pods. But an AI service mostly *waits* for the model, so its CPU stays low. For such a service, scale on open requests per pod instead. And remember that more pods do not give you more model quota (see Chapter 14).

When a pod does not work, use these commands in this order:

```bash
kubectl get pods                       # Pending? CrashLoopBackOff?
kubectl describe pod NAME              # events: image, probe, memory
kubectl logs NAME --previous           # the output before the crash
kubectl get endpointslices             # does the service have pods?
kubectl exec -it NAME -- sh            # test the network from inside
```

`ImagePullBackOff` at a customer often has a simple reason: the cluster cannot reach your public image registry. Copy the image into the customer's registry first.

## Terraform in a customer's cloud

You know Terraform. At a customer, four topics become more important.

- **State.** The state file maps your code to real resources. It can contain secrets in plain text [S18]. Keep it in the customer's own storage, with encryption, few readers and a lock. The S3 backend can now lock with a file in S3 (`use_lockfile`). The older lock with DynamoDB is deprecated [S19].
- **Modules.** Give the customer one module with few inputs. They must be able to run it without you.
- **Drift.** Somebody changes a resource by hand, and now the code and the cloud do not match. `terraform plan -refresh-only` shows this [S20]. Ask who changed it, and why, before you overwrite it. It may be an emergency fix.
- **Plan review.** The customer's platform team reads the plan before it is applied. Keep plans small, and explain each new permission in one sentence.

In many companies you will never run `apply`. Your pull request goes to their pipeline, and only the pipeline has the rights.

## Secrets and machine identity

A long-lived API key is a risk. It gets copied into chats, laptops and old scripts. The better way is a **short-lived credential**: a key that stops working after minutes or hours.

**Workload identity** makes this possible. The platform proves who the program is, and the cloud gives it a short-lived credential. No secret is stored. GitHub Actions does this: each job exchanges an OpenID Connect token for a short-lived cloud token [S21]. On AWS Kubernetes (EKS), there are two ways: IAM roles for service accounts and the newer EKS Pod Identity [S22].

Use this order for every connection:

1. Workload identity, if both sides support it.
2. A secret in the customer's secret manager, read when the app starts, with a date for the next change.
3. Never a secret in Git, in an image, in a prompt or in a log.

## Login: who is asking?

**Authentication** answers "who are you?". **Authorization** answers "what may you do?". Large companies have one central login system, the **identity provider** (IdP). Okta and Microsoft Entra ID are two examples. Single sign-on (SSO) means: one login for all company apps.

| Name | What it does | You use it when |
|---|---|---|
| OAuth 2 | Gives an app limited access to an API, with a token | Your app calls an API |
| OIDC (OpenID Connect) | Adds login to OAuth 2 | Users sign in to your new app |
| SAML | Older login standard with XML documents | The customer's rules or tools ask for it |
| SCIM | Creates, changes and closes accounts automatically | People join, move and leave |

Why SCIM? SSO alone checks people at login. When someone leaves the company, old accounts and API keys in your app can stay. SCIM tells your app about the change [S23].

There are two important tokens. An **ID token** tells *your app* who signed in. An **access token** opens *an API*. Do not use one in place of the other.

For user login, use the **authorization code flow with PKCE**. PKCE is a one-time proof that stops a thief from using a stolen code. Current security rules say that you must not use the old password grant, and should not use the implicit grant [S24]. People also say "OAuth 2.1". It collects these rules in one document, but in December 2026 it is still a draft [S25].

```mermaid {caption="Login, then the call to our API. The API checks the token itself."}
sequenceDiagram
    participant W as User and web app
    participant I as Identity provider
    participant A as Our API
    W->>I: login (code flow + PKCE)
    I->>W: one-time code
    W->>I: code + proof
    I->>W: ID token, access token
    W->>A: question, access token
    Note over A: check token
    A->>W: answer
```

### Check the token yourself

The access token is often a **JWT** (JSON Web Token): a header, the claims and a signature. A claim is one fact, such as the user ID. Anyone can *read* a JWT. The signature only proves who made it and that nobody changed it.

A correct check has seven parts:

1. **Signature:** made with a key of the right identity provider.
2. **Algorithm:** *we* choose it. The token does not. In an old attack, the token says "none" or picks another algorithm. The standard advice is a fixed list [S26].
3. **Issuer (`iss`):** the token comes from this customer's identity provider.
4. **Audience (`aud`):** the token is for *our* API. This stops a token for another app. It stops an ID token only if our API and the web app have different IDs. So do not trust it alone.
5. **Time:** the token is not expired (`exp`), and its start time has come (`nbf`).
6. **Clock skew:** two servers never have exactly the same time. Allow a small difference, for example 60 seconds.
7. **Scope:** the token carries the right that this endpoint needs. Okta and Entra put it in the claim `scp` [S27, S28]. An ID token normally has none.

```{.python include="code/ch12/token_check.py" region="verify"}
```

`User` holds the user ID and the groups. `keys` gives the public key for a key ID. The two `read_` functions come below. The three errors lead to three answers:

| Error | Meaning | HTTP answer |
|---|---|---|
| `TokenRejected` | The token is bad | 401: sign in again |
| `NotAllowed` | The token is good, but a right is missing | 403: signing in again does not help |
| `KeysUnavailable` | We cannot load the keys | 503: try later |

The tests attack this code. They try a wrong signature, changed claims, a wrong issuer, audience or scope, an old token and missing claims. They also try the "none" algorithm, a key of another kind, and the public key as a shared secret. All of them are refused, and nothing crashes.

In production the public keys come from the identity provider's web address for keys (JWKS). Providers change these keys regularly. PyJWT, the library used here (version 2.15), can download and cache them:

```{.python include="code/ch12/token_check.py" region="jwks"}
```

Look at the first `except`. Maybe the provider is down, or a proxy sent a web page in place of keys. This is *our* problem and not a bad token. The cool-down has a price: right after a download, a brand new key can be refused for up to 30 seconds.

::: warn
Ask which Okta authorization server you get. Your API must not check access tokens from the built-in "org" server. Okta says that only Okta should use them. You need a *custom* authorization server. In production this needs the add-on API Access Management [S29]. A free test account already has it, so "it worked in my test" proves nothing. Find this out in week 1.
:::

### From groups to documents

The token can carry the user's **groups**, for example `finance-emea`. You agree with the customer which group may read which documents. Keep this list in Git and review it like code.

```{.python include="code/ch12/doc_access.py" region="access"}
```

Two rules make this safe. An unknown group gives nothing. A document without a label is closed, not open.

The search must filter *before* it takes the best results:

```{.python include="code/ch12/doc_access.py" region="search"}
```

Why? Say you take the top 10 first and filter later, and a user may read only 2% of the documents. On average only 0.2 of the 10 results stay. The user sees "nothing found", although good documents exist. In a real vector database, use its filter option in the query (see Chapter 7).

Another real trap is the user with very many groups. Microsoft Entra ID puts at most 200 groups into a JWT, and 150 into a SAML token. For a user with more, it leaves the list out and sends only a hint [S27]. Simple code reads this as "no groups". Directors often have many groups, so their demo may be the one that fails. Our code knows both forms of the hint:

```{.python include="code/ch12/token_check.py" region="groups"}
```

What then? Ask the directory for the groups (in Entra: Microsoft Graph, `getMemberObjects`). Or let the identity team send only the groups that are assigned to your app [S30]. Also note that Entra sends group *IDs* by default, not names [S27]. Then your list has IDs on the left side.

### Why an agent must act as the user

An agent is a program in which the model chooses the next tool. Imagine that the agent has one **service account** that can read everything. A service account is a login for a program, not for a person. Now an intern asks: "What does my manager earn?" The agent *can* read it. Only a sentence in the prompt says that it should not. A prompt is not an access rule. A document with hidden instructions can also trick the agent (see Chapter 13).

The safe design is **on-behalf-of** access. Our API takes the user's token and exchanges it at the identity provider for a new token. The new token is for the next system, and it still names the user. There is a standard for this, OAuth 2.0 Token Exchange [S31]. Okta uses it [S28]. Microsoft Entra ID has its own on-behalf-of flow with the same idea, and only for user tokens [S32]. Then the *target system* checks the user's rights, as it always does.

| Work | Identity | Why |
|---|---|---|
| Answer a user's question | The user (on behalf of) | Rights are always current |
| Change something in a system | The user, plus a confirmation | The audit log shows a person |
| Nightly indexing of documents | Service account, read only | No user is present. Store the labels with each text |
| Health checks and metrics | Service account, minimal | No customer data needed |

Never pass the first token on to other systems. It was made for your API, and other systems should refuse it.

::: say
"The agent gets no rights of its own for user questions. It works with the user's identity, so the source system stays the judge. Where a service account is needed, it is read only, small and logged."
:::

## The same idea has three names

Learn to translate in both directions. Most rows follow Google's own comparison page [S33].

| Idea | GCP | AWS | Azure |
|---|---|---|---|
| Private network | VPC | VPC | Virtual Network |
| Private endpoint | Private Service Connect | PrivateLink | Private Link |
| Outgoing internet | Cloud NAT | NAT Gateway | NAT Gateway |
| DNS | Cloud DNS | Route 53 | Azure DNS |
| Managed Kubernetes | GKE | EKS | AKS |
| Containers without a cluster | Cloud Run | ECS with Fargate | Container Apps |
| Image registry | Artifact Registry | ECR | Container Registry |
| Secrets | Secret Manager | Secrets Manager | Key Vault |
| Encryption keys | Cloud KMS | KMS | Key Vault |
| Program identity | Service account | IAM role | Managed identity |
| Who did what | Cloud Audit Logs | CloudTrail | Activity log |
| Files | Cloud Storage | S3 | Blob Storage |

One trap: a VPC in GCP is global, and its subnets are regional. In AWS a VPC belongs to one region, and each subnet belongs to one availability zone.

## Which models run in which cloud

This changes often. The table shows what the official pages said on 23 December 2026. Always check the exact model and region.

| Family | AWS | Google Cloud | Azure |
|---|---|---|---|
| Claude | Amazon Bedrock, run by AWS. Also Claude Platform on AWS, run by Anthropic [S34] | Two offers: one run by Google, one run by Anthropic [S35] | Microsoft Foundry. Anthropic operates it. You choose where it runs: on Azure or at Anthropic [S36] |
| OpenAI GPT | Amazon Bedrock [S9] | Announced as a private preview in October 2026 [S37]. The model list now shows several, some marked preview [S38] | Microsoft Foundry [S39] |
| Gemini | Not found. The Google models listed for Bedrock are the open Gemma models [S40] | Gemini Enterprise Agent Platform, formerly Vertex AI [S41]. Also on Google Distributed Cloud [S1] | Not in the Microsoft pages I read [S39] |

The word "in" can hide a difference. "Claude on AWS" can mean a service that AWS runs, or a service that Anthropic runs with an AWS bill [S34]. In Foundry, Anthropic is the operator in both options, and only the place changes [S36]. For the customer's lawyer this decides who processes the data. So ask: *who* operates it, *where* does it run, and *whose* contract applies?

A model in a customer's cloud can also have fewer features than the vendor's own API. OpenAI's Bedrock guide, for example, lists features that are missing there [S9]. Check the features you need before you draw the design.

## Full case: AWS, Okta and Snowflake

::: {.reported title="Deploy into a customer's AWS network"}
Deploy your AI system into a large company's AWS network. The company uses Okta for login and keeps its data in Snowflake. (Listed by a prep site, without a company name [S42].)
:::

The company in this solution is invented: Nordhaus, a manufacturer with 9,000 employees.

### Step 1. Ask before you draw

Pick six or seven questions, not twenty:

- Who uses it, and which decision gets better? *(Answer here: 200 sales planners. They ask questions about orders and delivery times.)*
- Which data may leave the account? *(None. The region must be in the EU.)*
- May we use a managed model inside AWS? *(Yes, after a security review.)*
- Do planners have different rights today? *(Yes. Snowflake shows each planner only their own region.)*
- In which cloud and region is your Snowflake account? *(AWS, in the same EU region.)*
- Which platform do your teams run already? *(EKS, with Terraform and a pipeline.)*
- Who approves network changes, and on which days? *(A change board, every Wednesday.)*

The fourth answer decides the design. Snowflake already knows the rights. So we should *use* these rights and not build a copy.

### Step 2. Draw the system

```mermaid {caption="Target design. Blue boxes are inside the customer's VPC, yellow boxes are outside. Only the calls to Okta use the internet."}
flowchart TD
    U["Planner's browser, company network"] --> L["Internal load balancer"]
    L --> A["Assistant API on EKS"]
    A -->|"private endpoint"| M["Managed model (Bedrock)"]
    A -->|"private endpoint"| S["Snowflake"]
    A -->|"internet, one allowed name"| O["Okta"]
    classDef out fill:#fbf0dc,stroke:#c98a1b
    class M,S,O,U out
```

Follow one question through the picture:

1. The planner signs in with Okta (code flow with PKCE). The web app gets an access token for our API.
2. The API checks the token with all seven parts from above.
3. The API asks Okta for a token for Snowflake, on behalf of the planner. Snowflake can trust an outside login server like Okta. The token names the Snowflake role as a scope, for example `session:role:analyst` [S43]. Okta and Snowflake describe their halves in separate guides, so test the whole exchange early.
4. The model chooses one of a few tested query tools and fills in the parameters. It does not get free SQL in the first version.
5. Snowflake runs the query as this planner. Its own row rules cut the result to the planner's region.
6. The model writes the answer with the numbers and shows the query. We log the trace, without the business data.

### Step 3. Know the hidden requirements

These facts come from official documents. They can each cost you a week:

- **Snowflake private link.** It needs the Business Critical edition or higher. A Snowflake account admin must allow your AWS account. Somebody must create DNS records. The endpoint needs the ports 443 and 80. Snowflake clients also use S3, so without an S3 endpoint this part goes over the internet. And the public door stays open until a network policy closes it [S44].
- **Two Okta servers.** You need the add-on from above [S29]. One custom server gives tokens for our API. A second one gives tokens for Snowflake, and its audience is the Snowflake account address [S43]. It must trust the first server, and our API needs the right to exchange [S28].
- **User names.** Snowflake compares the claim `sub` with its own `login_name` [S43]. If the two names differ, nobody gets in. The guide tests with the password grant. Do not copy that part.
- **Private cluster.** Without internet, the cluster needs private endpoints for each AWS service it uses. Examples are the image registry, S3 and the login service for pods [S45].
- **Proxy.** If the pods use a proxy, the address of the EKS Pod Identity agent must be in `NO_PROXY` [S22].
- **Model, region and quota.** Request them on day 1. A `global` profile does not fit an EU rule. This can remove your first choice: on 23 December 2026, OpenAI's guide names only US and global options for its Bedrock models [S9]. So have a second model with an EU option.
- **Rights and logs.** The role of the pod may call only the chosen model. Ask if Bedrock's invocation logging is on, because it can store full prompts [S46].

### Step 4. Approvals

| Team | They approve | You bring |
|---|---|---|
| Security architecture | The design and the data flow | One diagram, a data list, main risks |
| Data protection, legal | The model service as a processor of data | What is sent, where, how long it is kept |
| Cloud platform | Terraform, roles, cluster space | A module and a small plan |
| Network | Endpoints, DNS, the Okta entry | Names, ports, directions |
| Identity (Okta) | App, custom server, group claim | Redirect addresses, scopes, test users |
| Snowflake admins | Private link, Okta trust, roles | Tables, roles, expected query load |
| Business owner | Pilot users and the success number | A demo and a baseline |

### Step 5. The four-week plan

| Week | Build | Ask for | Proof at the end |
|---|---|---|---|
| 1 | "Hello" service in their dev cluster, through their pipeline. Query tools on test data | *All* requests from step 4, on day 1. Name one owner for each | A page behind Okta login. An agreed list of 50 test questions |
| 2 | Model through the private endpoint. Token check. Traces | Network change, Okta server, Snowflake trust | One real question works from start to end in dev |
| 3 | Token exchange. Row rights. Test questions as an automatic check | Security review with a working system | Two planners from two regions get different rows. Test result is shown |
| 4 | Load test, alarms, runbook, training | Go or no-go by the business owner | 20 pilot users. The platform team has done one release and one rollback without you |

Four weeks is realistic only if the change board says yes in week 1 or 2. So prepare a plan B for each slow approval. If the Snowflake private link is late, work on a small approved export in S3. If the Okta server is late, show the flow with test users in your own test Okta. Do not use real data there.

::: {.strong title="60 second summary"}
"I would run the app in your AWS account, in private subnets. It calls the model and Snowflake through private endpoints, so the only open name is Okta. Users sign in with Okta. For each question we exchange the user's token, so Snowflake applies the rights that you have today. The first version has a few tested query tools and no free SQL. The code is not the slow part. So I send all approval requests on day 1, and I show something that works every week. My biggest open risks are the Snowflake edition, the Okta add-on, a model with an EU option and the date of your change board."
:::

**Follow-up questions you should expect**

- *"What if security does not allow a managed model?"* Then an open-weight model on GPUs in their account. Tell them the price: GPUs, more operations work and new quality tests.
- *"What if they do not give you production access?"* That is fine. Their pipeline deploys, and we get logs without business data. We also agree who shares the screen in a problem, and how fast.
- *"Why not copy the data into your own database?"* You then need to copy the rights too, and keep both current. I would do it only for speed or for documents, and with labels on each text.
- *"What changes for a government contractor?"* (A similar question is listed for Anthropic [S47].) First ask which certificate the law or the contract demands. In the US this can be FedRAMP. It decides which cloud region and which model service you may use. Then ask who may support the system, and from which country.

## Check yourself

::: check
1. A customer says: "Our data must not leave our cloud account." Must the system be air gapped?
2. What does a private endpoint *not* promise?
3. Your container gets "certificate verify failed", but the browser works. What is the likely cause, and what is the fix?
4. Name the seven parts of a correct token check.
5. Why is it dangerous to call the model inside the liveness probe?
6. Why must the permission filter run before the top 10 cut?
7. When may an AI system use a service account?
:::

::: answer
1. No. A deployment in their VPC with a managed model in the same cloud can be enough. Air gapped means no internet connection at all.
2. The region where the computing happens. It only makes the network path private.
3. TLS inspection. The proxy shows a certificate from the company CA. Add that CA to the container. Never turn the check off.
4. Signature, fixed algorithm, issuer, audience, time, a small clock skew, and scope.
5. A short provider problem would restart all healthy pods.
6. If you cut first, users with few rights often get an empty result, although good documents exist.
7. For work without a user, such as nightly indexing or health checks. Read only and with few rights.
:::

## Remember

- Ask for the real rule first: account, region or no internet. Then choose the simplest model that fits.
- Draw every arrow with its direction, its owner and its reason.
- Debug from inside the container, layer by layer: DNS, TCP, TLS, HTTP, login.
- TLS inspection needs the company CA in your container. `verify=False` is never the answer.
- Validate tokens with a fixed algorithm, issuer, audience, time and scope. An unknown group gives no rights.
- For user questions, the agent works with the user's rights. A prompt is not an access rule.
- "Model X in cloud Y" can have different operators. Ask who runs it, where, and under which contract.
- Approvals are the slow part. Send all requests on day 1.

## Sources

S1. Google Distributed Cloud air-gapped, Google Cloud. https://cloud.google.com/distributed-cloud-air-gapped (read 23 Dec 2026)
S2. Subnet CIDR blocks, Amazon VPC. https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html (read 23 Dec 2026)
S3. What is AWS PrivateLink?, AWS. https://docs.aws.amazon.com/vpc/latest/privatelink/what-is-privatelink.html (read 23 Dec 2026)
S4. Private Service Connect, Google Cloud. https://docs.cloud.google.com/vpc/docs/private-service-connect (read 23 Dec 2026)
S5. What is a private endpoint?, Microsoft Learn. https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-overview (read 23 Dec 2026)
S6. Resource aws_vpc_endpoint, HashiCorp AWS provider documentation. https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/vpc_endpoint.html.markdown (read 23 Dec 2026)
S7. Interface VPC endpoints for Amazon Bedrock, AWS. https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html (read 23 Dec 2026)
S8. Security Groups Per Pod, Amazon EKS Best Practices Guide. https://docs.aws.amazon.com/eks/latest/best-practices/sgpp.html (read 23 Dec 2026)
S9. OpenAI models in Amazon Bedrock, OpenAI. https://developers.openai.com/api/docs/guides/amazon-bedrock.md (read 23 Dec 2026)
S10. Advanced usage: SSL certificate verification, Requests documentation. https://requests.readthedocs.io/en/latest/user/advanced/ (read 23 Dec 2026)
S11. Command-line API, Node.js. https://nodejs.org/api/cli.html (read 23 Dec 2026)
S12. Mistral AI interview report, Applied AI Engineer, Paris, 27 Nov 2026, Glassdoor. https://www.glassdoor.co.nz/Interview/Mistral-AI-Interview-E9945031-RVW104413968.htm (read for the question research of this book, Dec 2026)
S13. Ingress, Kubernetes. https://kubernetes.io/docs/concepts/services-networking/ingress/ (read 23 Dec 2026)
S14. Secrets, Kubernetes. https://kubernetes.io/docs/concepts/configuration/secret/ (read 23 Dec 2026)
S15. Pod Security Standards, Kubernetes. https://kubernetes.io/docs/concepts/security/pod-security-standards/ (read 23 Dec 2026)
S16. Resource management for pods and containers, Kubernetes. https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/ (read 23 Dec 2026)
S17. Horizontal Pod Autoscaling, Kubernetes. https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/ (read 23 Dec 2026)
S18. Manage sensitive data in your configuration, HashiCorp. https://developer.hashicorp.com/terraform/language/manage-sensitive-data (read 23 Dec 2026)
S19. Backend type: s3, HashiCorp. https://developer.hashicorp.com/terraform/language/backend/s3 (read 23 Dec 2026)
S20. Manage resource drift, HashiCorp. https://developer.hashicorp.com/terraform/tutorials/state/resource-drift (read 23 Dec 2026)
S21. OpenID Connect, GitHub Docs. https://docs.github.com/en/actions/concepts/security/openid-connect (read 23 Dec 2026)
S22. EKS Pod Identity, AWS. https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html (read 23 Dec 2026)
S23. RFC 7644: SCIM Protocol, IETF. https://www.rfc-editor.org/rfc/rfc7644.txt (read 23 Dec 2026)
S24. RFC 9700: Best Current Practice for OAuth 2.0 Security, IETF. https://www.rfc-editor.org/rfc/rfc9700.txt (read 23 Dec 2026)
S25. The OAuth 2.1 Authorization Framework, draft 18, IETF. https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/ (read 23 Dec 2026)
S26. RFC 8725: JSON Web Token Best Current Practices, IETF. https://www.rfc-editor.org/rfc/rfc8725.txt (read 23 Dec 2026)
S27. Access token claims reference: groups overage claim, Microsoft Learn. https://learn.microsoft.com/en-us/entra/identity-platform/access-token-claims-reference (read 23 Dec 2026)
S28. Set up OAuth 2.0 On-Behalf-Of Token Exchange, Okta Developer. https://developer.okta.com/docs/guides/set-up-token-exchange/main/ (read 23 Dec 2026)
S29. Authorization servers, Okta Developer. https://developer.okta.com/docs/concepts/auth-servers/ (read 23 Dec 2026)
S30. Configure optional claims, Microsoft Learn. https://learn.microsoft.com/en-us/entra/identity-platform/optional-claims (read 23 Dec 2026)
S31. RFC 8693: OAuth 2.0 Token Exchange, IETF. https://www.rfc-editor.org/rfc/rfc8693.txt (read 23 Dec 2026)
S32. OAuth 2.0 On-Behalf-Of flow, Microsoft Learn. https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow (read 23 Dec 2026)
S33. Compare AWS and Azure services to Google Cloud, Google Cloud. https://docs.cloud.google.com/docs/get-started/aws-azure-gcp-service-comparison (read 23 Dec 2026)
S34. Claude Platform on AWS, Anthropic. https://platform.claude.com/docs/en/build-with-claude/claude-platform-on-aws (read 23 Dec 2026)
S35. Claude Models on Google Cloud, Anthropic. https://platform.claude.com/docs/en/build-with-claude/claude-models-on-google-cloud/overview (read 23 Dec 2026)
S36. Claude in Microsoft Foundry, Anthropic. https://platform.claude.com/docs/en/build-with-claude/claude-in-microsoft-foundry (read 23 Dec 2026)
S37. Google Cloud brings OpenAI models to customers, Google Cloud blog, 21 Oct 2026. https://cloud.google.com/blog/products/ai-machine-learning/google-cloud-brings-openai-models-to-customers (read 23 Dec 2026)
S38. Partner models, Google Cloud. https://docs.cloud.google.com/vertex-ai/generative-ai/docs/partner-models/use-partner-models (read 23 Dec 2026)
S39. Foundry models sold directly by Azure, Microsoft Learn. https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure (read 23 Dec 2026)
S40. Google models in Amazon Bedrock, AWS. https://docs.aws.amazon.com/bedrock/latest/userguide/model-cards-google.html (read 23 Dec 2026)
S41. Gemini Enterprise Agent Platform release notes, Google Cloud. https://docs.cloud.google.com/gemini-enterprise-agent-platform/release-notes (read 23 Dec 2026)
S42. Forward Deployed Engineer interview: the definitive 2026 guide, Aced. https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read for the question research of this book, Dec 2026)
S43. Configure Okta for External OAuth, Snowflake. https://docs.snowflake.com/en/user-guide/oauth-okta (read 23 Dec 2026)
S44. AWS PrivateLink and Snowflake, Snowflake. https://docs.snowflake.com/en/user-guide/admin-security-privatelink (read 23 Dec 2026)
S45. Deploy private clusters with limited internet access, Amazon EKS. https://docs.aws.amazon.com/eks/latest/userguide/private-clusters.html (read 23 Dec 2026)
S46. Model invocation logging, Amazon Bedrock. https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html (read 23 Dec 2026)
S47. Anthropic Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read for the question research of this book, Dec 2026)
