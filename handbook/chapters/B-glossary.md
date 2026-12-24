# Glossary

Each term has one sentence. The number shows the chapter that explains it best. "DPO", "fan-out", "guardrail" and "scope" have two meanings, so each has two lines. The words of single industries, such as KYC or FHIR, are in the tables of Chapter 17.

::: {.added title="Start here"}
**In plain words:** This is a list of the terms in the book, each in one sentence. Use it when a word stops you. It is a lookup, not a chapter to read from start to end.

**Time:** about 20 minutes to read and 15 minutes to practise.

**Do this now:** Pick ten terms you are not sure about. Explain each one out loud in one sentence. Then check your sentence against the glossary.

**If it goes wrong:** If you cannot explain a term, open the chapter that the glossary names for it.

**Go further:** read "How to use this enhanced edition" in this edition.
:::

<style>
.gloss{font-size:10.2pt; line-height:1.38}

.gloss p{margin:0 0 3.6pt; padding-left:9pt; text-indent:-9pt; orphans:2; widows:2}

.gloss h3{font-size:13pt; margin:9pt 0 2pt}
</style>

<div class="gloss">

### A

**A2A (Agent2Agent)**: an open protocol that connects an agent to another agent, often of another team or company (Chapter 8).

**A/B test**: two groups of users get two versions at the same time, so that you can compare real results (Chapter 14).

**Acceptance criteria**: checks that everyone can answer with yes or no, to decide if the work is done (Chapter 15).

**Access token**: a token that opens an API for an app (Chapter 12).

**Agent**: a model that uses tools in a loop until a goal is reached (Chapter 8).

**AI literacy**: enough knowledge among staff to use AI well, which the EU AI Act asks for (Chapter 13).

**Air gapped**: running on the customer's own servers with no internet connection (Chapter 12).

**ANN (approximate nearest neighbour)**: a fast vector search that sometimes misses one of the true best results (Chapter 7).

**Anonymous**: data that nobody can reasonably link back to a person, so the GDPR does not apply (Chapter 13).

**At least once**: a delivery promise where no message is lost, but a message can come twice (Chapter 11).

**Attention**: the step in which each token collects information from other tokens (Chapter 5).

**Audit log**: a record of who did what, when, and who approved it (Chapter 13).

**Authentication**: finding out who somebody is (Chapter 12).

**Authorization**: deciding what somebody may do (Chapter 12).

### B

**BAA (business associate agreement)**: the contract that US health law demands before a supplier gets patient data (Chapter 13).

**Backpressure**: the slow part of a system slows down the fast part, usually with a queue that has a maximum size (Chapter 20).

**Baseline**: the number before you change anything, which you need for a fair comparison (Chapter 15).

**Batch API**: an API for requests that can wait, at half the price, with results within 24 hours (Chapter 10).

**Batching**: a model server handles many requests in one step (Chapter 5).

**Bi-encoder**: a model that turns question and chunk into vectors separately, which is fast but rough (Chapter 7).

**BM25**: the standard formula for keyword search, in which rare words count more (Chapter 7).

**Burn rate**: how many times too fast a system uses up its error budget (Chapter 14).

### C

**C5 (Cloud Computing Compliance Criteria Catalogue)**: cloud security rules from the BSI, Germany's cyber security office (Chapter 13).

**Calibrated**: when a score says 0.8, about 80 of 100 such cases are really right (Chapter 9).

**Canary**: a new release that only a few real users get at first, for example 5% (Chapter 14).

**Cascade**: a design that tries a small model first and gives the case to a large model when a check fails (Chapter 10).

**Causal mask**: the rule that each token may look only at itself and at earlier tokens (Chapter 5).

**CDC (change data capture)**: reading a database's own change log to get every insert, update and delete (Chapter 11).

**Checkpoint**: a saved point in a long job, from which the job can continue after a crash (Chapter 8).

**Chunk**: one passage of a document in the search index (Chapter 7).

**Circuit breaker**: a part that stops all calls to a broken service for some time and then allows one trial call (Chapter 14).

**Co-determination (Mitbestimmung)**: the right of a German works council to agree or refuse, not only to be informed (Chapter 13).

**Cohen's kappa**: a number that shows how much better than luck two graders agree (Chapter 9).

**Compaction**: replacing old parts of a conversation with a summary, so that the context stays small (Chapter 8).

**Confidence interval**: the range in which the true rate probably lies; more cases make it smaller (Chapter 9).

**Confusion matrix**: a table that counts right and wrong decisions for each kind of mistake (Chapter 9).

**Containment**: the share of calls that never reach a person, which does not prove that they were solved (Chapter 24).

**Contamination**: a model has seen the questions of a public benchmark in its training, so its result looks too good (Chapter 9).

**Context engineering**: deciding which tokens the model should see at each step (Chapter 6).

**Context rot**: answers become less reliable as the input grows, also when it still fits (Chapter 5).

**Contextual retrieval**: a small model writes a short explanation for each chunk before it goes into the index (Chapter 7).

**Context window**: the maximum number of tokens that a model can handle in one request (Chapter 5).

**Continuous batching**: the server decides after every token which requests leave the batch and which ones join (Chapter 5).

**Controller**: the party that decides why and how personal data is used, usually the customer (Chapter 13).

**Cosine similarity**: a measure for the angle between two vectors, where 1 means the same direction (Chapter 7).

**CRM (customer relationship management)**: the system for sales and customer contact, such as Salesforce (Chapter 11).

**Cross-encoder**: a model that reads question and chunk together, which is how most rerankers work (Chapter 7).

**CTE (common table expression)**: a named part of a SQL query that starts with `WITH` (Chapter 22).

### D

**Data contract**: a written agreement about fields, types, meaning, freshness and owner of a data set (Chapter 11).

**Dead-letter queue (DLQ)**: the place for messages that failed too often, where a person can look at them (Chapter 11).

**Deadline**: one time limit for all attempts of a request together (Chapter 14).

**Decode**: the phase in which a model writes the answer, one token after the other (Chapter 5).

**Decomposition**: breaking a big, unclear problem into parts that a team can build (Chapter 23).

**Deployer**: in the EU AI Act, the party that uses an AI system in its work (Chapter 13).

**Discovery**: finding out what the customer really needs before you build (Chapter 15).

**Distillation**: a small model learns from the outputs of a larger model (Chapter 5).

**DORA (Digital Operational Resilience Act)**: the EU law on IT risk for banks, insurers and other financial firms (Chapter 17).

**DPA (data processing agreement)**: the contract between a controller and a processor of personal data (Chapter 13).

**DPIA (data protection impact assessment)**: a risk check that must happen before a use with a likely high risk for people (Chapter 13).

**DPO (data protection officer)**: the person who advises a company on data protection; in customer talks, "DPO" usually means this (Chapter 13).

**DPO (direct preference optimization)**: training that learns directly from pairs of a better and a worse answer (Chapter 5).

**Drift**: the real world moves away from what you tested (Chapter 14).

**Durable execution**: a platform records every finished step, so that a long workflow can continue after a crash (Chapter 8).

### E

**Effort**: a setting that tells a reasoning model how much it should think (Chapter 5).

**Egress**: traffic that leaves your network (Chapter 13).

**Embedding**: a vector, which is a list of numbers, that stands for the meaning of a text (Chapter 7).

**Entity resolution**: finding out if two records in two systems are the same real customer or thing (Chapter 11).

**ERP (enterprise resource planning)**: the system for money, orders, stock and purchasing, often SAP (Chapter 11).

**Error analysis**: reading real outputs, naming what went wrong and counting it (Chapter 9).

**Error budget**: the part of the requests that may fail under the agreed target (Chapter 14).

**ETL (extract, transform, load)**: cleaning and joining data before you write it to the target (Chapter 11).

**EU AI Act**: the EU law that sets duties for AI systems by their use and their risk (Chapter 13).

**Evaluation (eval)**: measuring the quality of an AI system on known cases, again and again, in the same way (Chapter 9).

**Exactly-once effect**: messages may come twice, but the result is as if each one counted one time (Chapter 11).

**Exponential backoff**: waiting longer after each failed try, for example 0.5, 1, 2 and 4 seconds (Chapter 14).

### F

**F1**: the harmonic mean of precision and recall, which is low when one of the two is low (Chapter 9).

**Faithfulness**: the share of claims in an answer that the sources in the prompt support (Chapter 7).

**Fallback**: what the system does when its first choice fails, for example use a second model (Chapter 14).

**Fan-out (SQL)**: a join that copies rows, so that sums and counts become too high (Chapter 22).

**Fan-out (system design)**: one request that must wait for the answers of many parts (Chapter 24).

**FDE (forward deployed engineer)**: a software engineer who works directly with customers until people really use the solution (Chapter 2).

**FedRAMP (Federal Risk and Authorization Management Program)**: the US programme that checks cloud services for federal agencies (Chapter 13).

**Fencing token**: a number that grows with each claim, so that an old worker cannot write its late result (Chapter 24).

**Few-shot prompting**: showing the model a few examples in the prompt (Chapter 6).

**Fine-tuning**: training an existing model further with your own examples (Chapter 10).

### G

**GDPR (General Data Protection Regulation)**: the EU law on personal data (Chapter 13).

**Golden set**: a list of cases with the right result, checked by someone who knows the work (Chapter 9).

**Grader**: code, a person or a model that says pass or fail for one output (Chapter 9).

**Grain**: what one row of a table means, for example one order or one click (Chapter 22).

**GraphRAG**: retrieval with a graph of people, products and relations that a model built from the documents (Chapter 7).

**Guardrail (metric)**: a number that must not get worse while you improve the main number (Chapter 23).

**Guardrail (system)**: a check around the model that stops or changes bad input or output (Chapter 13).

### H

**Hallucination**: a statement of a model that sounds right but is false or has no support (Chapter 5).

**Handoff**: one agent gives the whole conversation to another agent (Chapter 8).

**Handover**: the customer's team takes over and can run, change and repair the system without you (Chapter 15).

**HIPAA (Health Insurance Portability and Accountability Act)**: the US law that protects health data (Chapter 13).

**HNSW (hierarchical navigable small world)**: a vector index that finds near vectors by walking through a graph of neighbours (Chapter 7).

**Human in the loop**: a person approves risky actions before they happen or checks a sample after them (Chapter 14).

**Hybrid search**: search by words and by meaning, with both result lists joined (Chapter 7).

**HyDE (hypothetical document embeddings)**: a model writes a guessed answer, and you search with the embedding of this guess (Chapter 7).

### I

**Idempotency key**: a unique name for one action, so that a repeated request does the work only once (Chapter 14).

**Idempotent**: doing it twice has the same effect as doing it once (Chapter 11).

**Identity provider (IdP)**: the central login system of a company, such as Okta or Microsoft Entra ID (Chapter 12).

**ID token**: a token that tells your app who signed in (Chapter 12).

**Inbox**: a table in which the receiver stores each event ID once, so that a second copy has no effect (Chapter 11).

**Inference**: using a trained model (Chapter 5).

**iPaaS (integration platform as a service)**: a bought tool that connects systems (Chapter 11).

**ISO 27001**: a certificate for managing information security (Chapter 13).

**IVF (inverted file index)**: a vector index that groups the vectors first and searches only the nearest groups (Chapter 7).

### J

**Jitter**: a random part in the waiting time, so that many clients do not come back at the same moment (Chapter 14).

**JSON Schema**: a standard way to describe the shape of JSON data (Chapter 8).

**JWT (JSON Web Token)**: a token with header, claims and signature, which anyone can read, so put no secret in it (Chapter 12).

### K

**Knowledge cutoff**: the last date of the data that a model was trained on (Chapter 5).

**Kubernetes**: a system that runs many containers on many machines (Chapter 12).

**KV cache (key-value cache)**: stored keys and values of earlier tokens, so that the model does not calculate them again (Chapter 5).

### L

**Latency budget**: the allowed time for each step of a request (Chapter 10).

**Leakage**: the system sees something in the test that it could not know in real life (Chapter 9).

**Lease**: the right to work on a job for a limited time (Chapter 20).

**Least privilege**: giving only the rights and data that a task really needs (Chapter 13).

**Lethal trifecta**: private data, untrusted content and a way to send data out, which together make data theft possible (Chapter 13).

**Little's law**: requests in progress equal arrivals per second times seconds per request (Chapter 10).

**LLM judge**: a model call that grades the output of another model call (Chapter 9).

**LLM (large language model)**: a model that reads and writes text by predicting the next token (Chapter 5).

**Load shedding**: refusing some work on purpose to save the rest (Chapter 14).

**LoRA (low-rank adaptation)**: cheap fine-tuning that freezes the model and trains small extra tables (Chapter 10).

**LRU (least recently used)**: a cache rule that drops the item that nobody used for the longest time (Chapter 19).

### M

**Map-reduce**: asking the same question for each part of a text and then joining the notes (Chapter 6).

**Masking**: replacing personal data with labels before text goes to a log or to a vendor (Chapter 13).

**McNemar test**: a test that compares two versions by looking only at the cases that changed (Chapter 9).

**MCP (Model Context Protocol)**: an open standard that connects AI apps with tools and data (Chapter 8).

**Mixture of experts (MoE)**: a model in which a small router uses only a few of many expert networks for each token (Chapter 5).

**MRR (mean reciprocal rank)**: the mean of 1 divided by the rank of the first good result (Chapter 7).

**Multi-agent system**: a system that splits work between several agents, each with its own instructions, tools and context (Chapter 8).

**MVP (minimum viable product)**: the smallest version that gives real value to real users (Chapter 15).

### N

**NAT gateway (network address translation)**: it lets private machines call out, but nobody outside can start a connection to them (Chapter 12).

**nDCG (normalised discounted cumulative gain)**: a score for a ranking, which is high when the best results are on top (Chapter 7).

**NIS2 (Network and Information Security Directive)**: the EU law on cyber security in important sectors (Chapter 13).

### O

**OAuth 2**: a standard that gives an app limited access to an API, with a token (Chapter 12).

**OCR (optical character recognition)**: turning a picture of text into text (Chapter 25).

**OData (Open Data Protocol)**: a standard for REST-like APIs with filters and paging in the URL, often used by SAP (Chapter 11).

**Offline evaluation**: a test on stored cases before a release, which no customer sees (Chapter 9).

**OIDC (OpenID Connect)**: a standard that adds login to OAuth 2 (Chapter 12).

**On-behalf-of**: a program calls the next system with a new token that still names the user (Chapter 12).

**Online evaluation**: measuring the quality of real traffic after the release (Chapter 9).

**On premises**: running on the customer's own servers (Chapter 12).

**Ontology**: Palantir's map of a business, with things, links between them and actions that people may do (Chapter 27).

**OpenTelemetry (OTel)**: the open standard for traces, metrics and logs (Chapter 14).

**Open weight**: you can download the model file and run it yourself, under the rules of its licence (Chapter 12).

**Outbox pattern**: writing a change and its message in one transaction, so that no event is forgotten (Chapter 11).

**Overlap**: the last words of one chunk stand again at the start of the next one (Chapter 7).

**OWASP Top 10 for LLM applications**: the main security risks of LLM apps, from the Open Worldwide Application Security Project (edition 2026) (Chapter 13).

### P

**p50**: the value that half of the requests stay below (Chapter 10).

**p95**: the value that 95% of the requests stay below, which shows what unlucky users feel (Chapter 10).

**pass@k**: the share of tasks where at least one of k tries works (Chapter 9).

**pass^k**: the share of tasks where all k tries work (Chapter 9).

**PII (personally identifiable information)**: a US term for data that points to a person (Chapter 13).

**Pilot**: a limited test with real users and real data (Chapter 15).

**PKCE (proof key for code exchange)**: a one-time proof that stops a thief from using a stolen login code (Chapter 12).

**Poison message**: a message that fails every time (Chapter 20).

**Post-filter**: search first and filter afterwards, which can leave too few results (Chapter 7).

**Post-mortem**: a report after an incident that looks at the system and not for a guilty person (Chapter 14).

**Precision**: the share of alarms or hits that are really right (Chapter 9).

**Prefill**: the phase in which a model reads the whole input before it writes (Chapter 5).

**Pre-filter**: filter first, for example by rights, and search only in what is left (Chapter 7).

**Private endpoint**: a private address for a cloud service inside the customer's own network (Chapter 12).

**Processor**: a company that works with personal data for the controller (Chapter 13).

**Prompt caching**: the vendor stores the work for an identical prompt start, so the next request is cheaper and faster (Chapter 10).

**Prompt injection**: text in the input that makes the model follow an attacker's instructions (Chapter 13).

**Provider (EU AI Act)**: the party that develops an AI system and sells or uses it under its own name (Chapter 13).

**Provisioned throughput**: fixed model capacity that you rent and pay for, used or not (Chapter 10).

**Pseudonymised**: personal data is hidden behind tokens, but a table can turn them back, so for you the GDPR still applies (Chapter 13).

**p-value**: the chance to see such a difference, or a bigger one, if both versions were equally good (Chapter 9).

### Q

**Quantisation**: storing the numbers of a model with fewer bits, to save memory (Chapter 5).

### R

**RAG (retrieval-augmented generation)**: first search for text that helps, then let the model answer from it (Chapter 7).

**Rate limiter**: a part that decides if a request may pass, for example at most 100 per user per minute (Chapter 19).

**ReAct**: a name for the agent loop: think, act, look at the result, repeat (Chapter 8).

**Reasoning model**: a model that writes thinking tokens before it answers (Chapter 5).

**Recall**: the share of the real cases that were found (Chapter 9).

**Recall@k**: the share of the good chunks that are in the first k results (Chapter 7).

**Red teaming**: people try to break the system on purpose, before attackers do (Chapter 9).

**Regression**: something that worked before and is broken now (Chapter 9).

**Release gate**: an automatic check that says go or no before a release (Chapter 9).

**Reranker**: a model that reads the question and one chunk together and gives a score for a better order (Chapter 7).

**RLHF (reinforcement learning from human feedback)**: training in which people's choices between two answers teach the model what is better (Chapter 5).

**ROI (return on investment)**: what you get back minus what you paid, divided by what you paid (Chapter 15).

**Router**: a step before the call that sends easy requests to a small model and hard ones to a large model (Chapter 10).

**RRF (reciprocal rank fusion)**: joining result lists by rank, with 1 / (60 + rank) points from each list (Chapter 7).

**Rule of three**: after no failure in n cases, the failure rate can still be about 3 divided by n (one-sided, 95%) (Chapter 9).

**Runbook**: a short guide for one alarm that a tired person can follow at night (Chapter 14).

### S

**Saga**: a fixed order of steps over several systems, with an answer for each failure (Chapter 24).

**SAML (Security Assertion Markup Language)**: an older login standard with XML documents (Chapter 12).

**Sandbox**: a closed place where code can run without reaching other systems (Chapter 13).

**Schema drift**: a data source changes its fields without telling you (Chapter 11).

**SCIM (System for Cross-domain Identity Management)**: a standard that creates, changes and closes accounts automatically (Chapter 12).

**Scope creep**: a project grows with many small extra wishes, without more time or money (Chapter 16).

**Scope (project)**: the agreement about what is inside and outside the project (Chapter 2).

**Scope (token)**: a right that an access token carries, for example "read orders" (Chapter 12).

**Self-hosting**: you run a model with open weights on your own or rented GPUs (Chapter 10).

**Semantic cache**: a cache that also accepts a similar question, which can give a wrong answer (Chapter 10).

**Sensitivity**: another name for recall (Chapter 9).

**Server-sent events (SSE)**: a simple text format for a stream from server to browser (Chapter 21).

**Service account**: a login for a program, not for a person (Chapter 12).

**SFT (supervised fine-tuning)**: training on examples of a request with a good answer (Chapter 5).

**Shadow mode**: the system runs on real inputs, but nobody acts on its output (Chapter 9).

**Skill**: a folder with instructions and scripts that the model loads only when a task needs it (Chapter 8).

**SLA (service level agreement)**: a promise in a contract with customers about uptime or answer time (Chapter 17).

**SLI (service level indicator)**: a number that you measure about a service (Chapter 14).

**SLO (service level objective)**: your target for a number that you measure about a service (Chapter 14).

**Slowly changing dimension, type 2**: a table that keeps history with a new row, a start date and an end date (Chapter 22).

**SOC 2 (System and Organization Controls)**: an auditor's report about the controls of a service company (Chapter 13).

**Span**: one step of a trace, with a start, an end and some facts (Chapter 14).

**Specificity**: the share of good answers that a judge leaves alone (Chapter 9).

**Speculative decoding**: a small model guesses several tokens ahead, and the large model checks them in one step (Chapter 5).

**Sponsor**: the senior person at the customer who wants the project (Chapter 15).

**SSO (single sign-on)**: one login for all company apps (Chapter 12).

**Standard contractual clauses (SCCs)**: fixed EU contract texts for sending personal data to other countries (Chapter 13).

**Star schema**: a data model with fact tables for events and dimension tables that describe them (Chapter 22).

**STAR (situation, task, action, result)**: the common form for telling a story from your work (Chapter 26).

**Streaming**: showing the text while the model still writes it (Chapter 10).

**STRIDE**: a well-known list of six kinds of threats for a threat model (Chapter 13).

**Structured output**: you send a schema, and the API makes the answer follow its shape (Chapter 6).

**Subagent**: a helper with an empty context and its own tools that returns a short result (Chapter 8).

**Sub-processor**: a company that works with personal data for the processor, often the model vendor (Chapter 13).

**Supply chain**: everything that you use but did not build, such as models, packages and tool servers (Chapter 13).

**System of record**: the one place where a value is officially correct (Chapter 11).

### T

**Temperature**: a setting for the next token: a low value makes the choice more fixed, a high value more varied (Chapter 5).

**Tenant**: one customer's separate space in a shared system (Chapter 17).

**Threat model**: a short list of what can go wrong, how bad it is and what you do about it (Chapter 13).

**TLS inspection (Transport Layer Security)**: a company proxy opens the encrypted traffic to look inside (Chapter 12).

**Token**: a small piece of text, often a word or a part of a word (Chapter 5).

**Token bucket**: a rate limit where each request takes a token and new tokens come at a steady rate (Chapter 19).

**Tokenizer**: the program that cuts text into tokens and gives each token a number (Chapter 5).

**Token passthrough**: a server sends the user's token on to the next system, which MCP forbids (Chapter 8).

**Tool**: a function in your code that the model may ask for (Chapter 8).

**Tool gateway**: normal code between the model and all tools that checks every call (Chapter 13).

**Top-p**: a setting that keeps only the most likely next tokens until their probabilities reach p (Chapter 5).

**Trace**: the full story of one request, with all its steps (Chapter 14).

**Transformer**: the network design behind almost all current language models (Chapter 5).

**Triage**: sorting cases by urgency and kind (Chapter 21).

**TTFT (time to first token)**: the wait before the first text of an answer appears (Chapter 5).

**TTL (time to live)**: the time after which a stored value is no longer valid (Chapter 19).

### V

**VPC (virtual private cloud)**: a private network inside a public cloud (Chapter 12).

### W

**Walking skeleton**: a very thin first version that goes through every system from start to end (Chapter 15).

**Watermark**: the highest change time that a sync has seen, from which the next run continues (Chapter 11).

**Webhook**: an HTTP call that a source sends to you when something happens (Chapter 11).

**Wilson interval**: a formula for the range of a rate that also works for small test sets (Chapter 9).

**Window function**: a SQL function that calculates over a set of rows and still keeps each row (Chapter 22).

**Workflow**: models and tools on a path that your code decides (Chapter 8).

**Workload identity**: the platform proves who a program is, so that no secret must be stored (Chapter 12).

**Works council (Betriebsrat)**: employees elected by the staff, who must agree to tools that can monitor people (Chapter 13).

### Z

**Zero data retention**: a contract term under which the vendor does not store your data, usually with exceptions (Chapter 13).

</div>
