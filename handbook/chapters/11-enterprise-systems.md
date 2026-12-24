# Enterprise systems and data

After this chapter you can name the systems of a big company and say what each one is for. You can choose a way to get data out, and defend it. You can build a sync that does not lose or double rows. You can also let an AI agent write into a business system in a safe way.

::: {.added title="Start here"}
**In plain words:** This chapter names the big systems inside a company, such as ERP (orders and money) and CRM (customers). It shows safe ways to read data from them and write back. This is a large part of the real job.

**Time:** about 30 minutes to read and 20 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch11
python3 entity_resolution.py
python3 -m pytest -q test_ch11_entity_resolution.py
```

**You should see:**

```text
pairs compared: 7 of 30

SAP        CRM    score  decision reason
0000104711 ACC-1  1.00   auto     same VAT ID
0000104800 ACC-2  0.74   review   name 0.90, same postal code
0000104900 ACC-3  0.80   review   name 1.00, same postal code
```

The full expected output is in `out_er.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "System design on four clouds" in this edition.
:::

This is a large part of the real job. We read 28 job posts for this book (see Chapter 3). Ten ask for work with enterprise systems, and three more name it in the duties.

## The systems you will meet

A big company does not have one database. It has many systems, bought or built over 30 years. Each one belongs to a different team.

The most useful question is: "Which system is the **system of record** for this value?"

The system of record is the one place where the value is officially correct. All other places hold copies. Copies can be old or wrong.

| System | What it is for | Typical data | What surprises engineers |
|---|---|---|---|
| ERP (SAP, Oracle, Microsoft Dynamics) | Money, orders, stock, purchasing | Sales orders, invoices, materials | Many custom fields; strict access; booked documents are reversed, not edited |
| CRM (Salesforce, HubSpot) | Sales and customer contact | Accounts, contacts, deals, cases | People type the data by hand, so it has duplicates |
| Ticketing (ServiceNow, Jira) | IT and service work | Tickets, changes, assets | The useful facts are in free text |
| Documents (SharePoint, file shares) | Contracts, manuals, policies | Files and their access rights | Old versions stay; rights differ per folder |
| Warehouse or lakehouse (Snowflake, BigQuery, Databricks) | Reports and analysis | Copies from all other systems | Often loaded once a night |
| Mainframe | Core booking in banks, insurers, public offices | Accounts, policies, claims | Night jobs, fixed-width files, few experts left |
| Message bus (Kafka, IBM MQ) | Moves events between systems | "Order created", "stock changed" | Duplicates are normal |
| Master data system | One agreed list of customers or products | Master keys and mappings | It exists on paper, but not everybody uses it |

ERP means enterprise resource planning. CRM means customer relationship management. A lakehouse is storage for raw files plus database features on top.

```mermaid {caption="A typical landscape. The arrows show the usual way of the data."}
flowchart LR
  CRM["CRM<br/>(Salesforce)"] --> ERP["ERP<br/>(SAP)"]
  APP["Own apps<br/>(Postgres)"] --> BUS["Message bus"]
  ERP --> BUS
  BUS --> WH["Warehouse"]
  ERP -->|nightly| WH
  WH --> BI["Reports"]
  WH --> AG["AI agent"]
```

### What to know about SAP

SAP is very common in large German companies. You do not need to be an SAP developer. You need these facts:

- **Two generations.** The older one is SAP ECC, part of SAP Business Suite 7. The newer one is SAP S/4HANA. Normal support for the old one ends at the end of 2027, and only for its latest update packages. Paid extra support is possible until the end of 2030 [S1]. A step until 2033 exists only for very large customers who are already moving [S2]. So many customers are in the middle of a move. Ask which one they use.
- **Table names are short and come from German.** VBAK holds sales order headers and VBAP holds the order lines. KNA1 holds customers. Names that start with Z or Y are the customer's own additions.
- **Keys have leading zeros.** A numeric key is filled with zeros on the left to a fixed length [S3]. The customer sees 104711. The database holds `0000104711`. If one side drops the zeros, your join finds nothing.
- **Access has rules.** SAP published an API policy on 27 April 2026 [S4]. Published APIs are fine when you use them as documented. ODP-RFC, an internal interface for bulk extraction, is not permitted for customers and partners. The temporary opt-out runs only until 31 December 2026 [S4]. SAP enforces the rule with a patch since June 2026 [S5]. ODP over OData stays allowed, says the SAP user group ASUG [S5].
- **The policy names AI agents.** Large extractions and autonomous agents must go through an architecture that SAP endorses [S4]. ASUG names three paths [S5]. The first is an MCP gateway in SAP's integration product (MCP: see Chapter 8). The second is a call from your agent to an agent in Joule, SAP's own assistant. The third is SAP Business Data Cloud, for bulk data.

::: warn
Do not plan "the agent just calls SAP". Ask the customer's SAP and licence teams early which interfaces are allowed. This policy is new, so check its current text.
:::

### What to know about Salesforce

- Data sits in **objects**: Account, Contact, Opportunity (a possible deal), Case (a service request). Custom objects and fields end with `__c`.
- A record ID has two forms. The one with 15 characters is case-sensitive. The API returns 18 characters, which is safe for systems that ignore case [S6]. Always store the 18-character form.
- Two fields look the same: `LastModifiedDate` and `SystemModstamp`. Prefer the second one. It also changes when an automatic process edits the record, it has an index, and Salesforce's own replication call uses it. An import can set `LastModifiedDate` to an old date [S7].

### Environments

Most customers have development, test and production systems. Test data is often old and too clean, so a demo on it proves little. Ask for a copy of real data with personal fields masked.

## Ways to get data out

| Way | Good when | How fresh | Watch out for |
|---|---|---|---|
| REST or GraphQL API | You need single records, or small to medium lists | Seconds | Rate limits, paging, slow full loads |
| OData API | The source is SAP or Microsoft | Seconds | Same as REST; filters can be slow |
| Webhook | You must react to an event | Seconds | Duplicates, wrong order, lost events |
| Read replica | You may read their database directly | Seconds to minutes | Tight link to their inner tables |
| CDC | Many changes, and you need deletes too | Seconds | Needs database rights and operations |
| File over SFTP | Mainframe, or strict security team | Hours to a day | Half files, wrong encoding, sent twice |
| Event stream | A bus like Kafka exists already | Seconds | Schema changes, replay, duplicates |
| iPaaS | The customer has one, and a team for it | Minutes | Cost, limits, logic hidden in a tool |

The terms in plain words:

- **REST** and **GraphQL** you know. **OData** is a standard for REST-like APIs. Filters and paging are part of the URL. SAP uses it a lot.
- A **webhook** is an HTTP call that the source sends to you when something happens.
- A **read replica** is a live, read-only copy of a database.
- **CDC** (change data capture) reads the database's own change log and gives you every insert, update and delete.
- **SFTP** is file transfer over SSH. "File drop" means: a job puts a file in a folder every night.
- **iPaaS** (integration platform as a service) is a bought tool for connections, for example MuleSoft, Boomi or SAP Integration Suite.

### How to choose

Ask five questions, in this order:

1. **What decision changes if the data is older?** If nobody acts faster than once a day, a nightly load is enough.
2. **How much data?** Count rows per day and rows in the full history.
3. **Do we need deletes and every single change?** Then a simple "changed since" API is not enough.
4. **What may we touch?** Some teams never give database access.
5. **Who runs it in two years?** Use what their team already knows.

Calculate a full load before you promise a date. Say the customer has 2,000,000 orders. The API returns 200 per page, so you need 10,000 requests. With 0.3 seconds each, one after the other, that is 50 minutes. With a limit of 100 requests per minute, it is 100 minutes. Both are fine once a night, but not every five minutes.

### Batch or stream

**Batch** means you process a group of rows at fixed times. **Stream** means you process each event when it comes. Batch is easier to test, to repeat and to repair.

Start with small batches, for example every ten minutes. Move to a stream when somebody can name the action that needs it. Blocking a stolen card needs a stream. A weekly sales report does not.

::: {.reported title="What is an ETL pipeline?"}
Our research recorded this from a candidate report on a Databricks recruiter call, dated August 2026 [S8]. When we opened the page again in December, the report was not visible.
:::

::: strong
"ETL means extract, transform, load. You clean and join the data before you write it to the target. In ELT you load the raw data first and transform it inside the warehouse. I prefer ELT, because I can run the transformation again after a bug. I use ETL when personal data must be removed before it enters the warehouse."
:::

## Duplicates, retries and order

You send a request and get no answer. Three things are possible. The request never arrived. It arrived and failed. Or it worked, and only the answer was lost. From your side these look the same.

So you must try again, and the other side may see the request twice. This is why duplicates are normal.

**Idempotent** means: doing it twice has the same effect as doing it once. In HTTP, GET, PUT and DELETE are idempotent by definition. POST is not [S9]. "Set status to shipped" is idempotent. "Add 10 to stock" is not.

There are three delivery promises [S10]:

- **At most once.** Never twice, but messages can get lost.
- **At least once.** Never lost, but messages can come twice. This is the usual default.
- **Exactly once.** Each message counts one time.

Between two different systems, nobody can promise exactly-once *delivery* over a network. The lost answer makes it impossible to know. But you can get an exactly-once *effect*. You accept duplicates and make the receiver idempotent.

Expect the follow-up "but Kafka has exactly-once". It does, inside Kafka: an idempotent producer plus transactions, from topic to topic. It ends at the border. For another system, Kafka's documentation says: store the message position together with the output, so both are saved or none [S10].

::: say
"I assume at-least-once delivery. I give every event a stable ID, and the receiver stores that ID in the same transaction as the change. So a duplicate has no effect. That gives me exactly-once results without a promise that the network cannot keep."
:::

### A webhook receiver with an inbox

Stripe's webhooks are a good model, because the documentation is honest. The same event can arrive more than once. The order is not guaranteed. A failed delivery is tried again for up to three days. You should answer quickly and do the work later [S11].

The pattern is called **inbox**. The receiver only checks the signature, stores the event and answers 200. A worker does the real work later.

The inbox table has the event ID as primary key. The database refuses the second copy, also when two copies arrive in the same millisecond.

```mermaid {caption="The inbox pattern. The answer goes out before the slow work starts."}
sequenceDiagram
  participant S as Source
  participant R as Receiver
  participant W as Worker
  S->>R: event e1 (signed)
  Note over R: store e1 in inbox
  R-->>S: 200
  R->>W: next pending event
  Note over W: change order,<br/>mark e1 done
  S->>R: event e1 again
  Note over R: key exists: ignore
  R-->>S: 200
```

```{.python include="code/ch11/webhook_inbox.py" region="schema"}
```

```{.python include="code/ch11/webhook_inbox.py" region="receive"}
```

Four details that interviewers like:

- We compute the signature over the **raw bytes**. If your framework parses and re-writes the JSON first, the check fails.
- `compare_digest` takes the same time for right and wrong values. A normal `==` can leak information through timing.
- The timestamp is part of the signature. So an attacker cannot send an old message again next week.
- The first body for an ID wins. If a later one is different, write a warning, so the source team can find their bug.

The worker has two steps, each with its own transaction. Step 1 claims the event and saves the number of tries. Step 2 changes the business table and marks the event as done. If the process dies in step 2, both changes disappear, and the event runs again later.

```{.python include="code/ch11/webhook_inbox.py" region="work"}
```

Why not one transaction for everything? A message can kill the worker, for example with too much memory. Then the count of the tries would be lost too. The message would come first again and again, and all others would wait.

After five failed tries the status becomes `dead`. The waits between the tries are 1, 2, 4 and 8 minutes, so 15 minutes in total. A person can look at it and start it again. This place for failed messages is a **dead-letter queue**.

Be ready for the next question: "What if the handler calls another system?" One transaction only protects changes in the same database. So give the event ID to the other system as an **idempotency key**: it does the work once per key. If it has no such feature, read before you write. The write-back section shows how.

::: mistake
A dead-letter queue that nobody watches. Add an alert on its size, and name the person who empties it.
:::

### Order

Events can arrive in the wrong order. "Delivered" can come before "shipped". Do not sort by arrival time. Compare a version number from the source, and ignore older versions:

```{.python include="code/ch11/webhook_inbox.py" region="apply"}
```

If the source has no version, use the event as a signal only. When it comes, call the API and read the current state. In Kafka, order is kept only inside one partition [S10]. So use the order number as the message key. Then all events of one order go to the same partition.

The tests attack this code with duplicates, broken JSON, old events and events that kill the worker. SQLite allows one writer at a time, so `BEGIN IMMEDIATE` is enough here. The connection uses `isolation_level=None`, so that only our own BEGIN and COMMIT count. In PostgreSQL, several workers would use `SELECT ... FOR UPDATE SKIP LOCKED`.

### The outbox: the same problem on the sending side

Your service saves an order and then sends an event. If it crashes in between, the order exists but nobody hears about it. The other way round, an event can exist without an order.

The **outbox pattern** solves this. You write the order and the message into the same database, in one transaction. A small separate process reads the outbox table and sends the messages. Tools such as Debezium can do this step for you [S12].

```{.python include="code/ch11/outbox.py" region="outbox"}
```

Read the two comments. The relay can still send a message twice. That is fine, because the receiver has an inbox. **Outbox plus inbox** is the full answer to "how do you keep two systems consistent?".

Two prep sites list a webhook system design question for OpenAI [S19]. The outbox is its centre. Add a signature, longer waits after each failure, a dead-letter queue per customer, and a button to send events again.

## An incremental sync that loses nothing

::: {.reported title="Sync two systems"}
Design a sync between two systems, for example two employee record systems. A prep guide lists this for Palantir, in the decomposition round [S13]. A Google candidate described a similar task in August 2026: sync customer data with an internal system [S14].
:::

A full copy every time is simple. Use it while the table is small. For large tables, load only what changed. You store the highest `updated_at` you have seen. This value is the **watermark**.

It sounds easy, but there are four traps.

**Trap 1: equal timestamps.** Five orders have the same second. Your page size is two. You read two rows and then ask for `updated_at > 1000`. The other three are lost. The fix is a cursor with two parts: the timestamp and the ID. Sort by both and continue after both.

**Trap 2: late rows.** A long transaction starts at 10:00 and sets `updated_at` to 10:00. It commits at 10:04. You synced at 10:02 and moved your watermark past it. You never see the row. The fix is an **overlap**: start each run a few minutes before the watermark. You read some rows twice. That is harmless, because you write with "insert or update".

**Trap 3: wrong clocks.** One row has a date in the year 2099. Your watermark jumps there, and the sync finds nothing for 73 years. The fix: never move the watermark past the current time. Later somebody corrects the row, and its time goes back. So your copy must accept an older time. The source is right, not your copy.

**Trap 4: deletes.** A deleted row is not "changed since". It is just gone. You need a delete flag, CDC, or a regular comparison of all keys.

```{.python include="code/ch11/incremental_sync.py" region="types"}
```

```{.python include="code/ch11/incremental_sync.py" region="sync"}
```

Each page and its watermark are saved in one transaction. After a crash, the next run continues from the last saved page. The program below compares the naive version with ours:

```{.text include="code/ch11/out_sync.txt"}
```

The naive version lost three of five rows, without any error message.

No overlap is long enough for every case. So once a night, compare each key together with its `updated_at`, or with a hash of the row. This finds missed inserts, missed updates and deletes. Keys alone would not show a missed update.

```{.python include="code/ch11/incremental_sync.py" region="reconcile"}
```

If the sync runs both ways, you also need a rule for conflicts. The best rule is one owner per field. For example, HR owns the name and IT owns the phone number. "Last write wins" is simple, but it silently destroys somebody's work.

### Paging, limits and changing schemas

- **Paging.** `OFFSET 5000` is slow, because the database still reads the 5,000 rows before it. It also skips or repeats rows when data changes between pages. Use a cursor.
- **Rate limits.** Status 429 means too many requests. The answer can contain a `Retry-After` header with the time to wait [S15]. Respect it. Otherwise wait longer after each failure and add some randomness. Chapter 20 has the code.
- **Event memory.** Salesforce keeps change events for 72 hours [S16]. If your sync is down for four days, you need a new full load. Plan for it on day one.
- **Schema drift.** This means that the source changes its fields without telling you. A column gets a new name, or a number becomes text. Stop the load on a missing required field. Only warn on a new unknown field.
- **Data contract.** This is a written agreement between the team that makes the data and the team that uses it. It names the fields, types, meaning, freshness, owner, and how changes are announced. One page is enough to start.

## Check the data before you trust it

::: {.reported title="Data quality plan"}
Plan data quality checks for a customer dataset. A prep guide lists this without a company name [S17].
:::

Give a short, ordered answer. Check six things:

1. **Complete.** Did all rows arrive? Compare counts and sums with the source.
2. **Unique.** Is the key really unique?
3. **Valid.** Are dates, codes and ranges possible?
4. **Consistent.** Does every shipment have an order?
5. **Fresh.** When did the last load succeed?
6. **Meaning.** Does "net value" mean the same in both systems? Only a person can tell you.

For each check, decide what happens when it fails: stop the load, or only warn. This small runner makes the choice visible:

```{.python include="code/ch11/quality_checks.py" region="checks"}
```

```{.text include="code/ch11/out_quality.txt"}
```

The last check is easy to forget. An empty table has no bad rows, so all other checks are happy.

## The same customer in two systems

SAP knows customer `0000104711`, "Müller Maschinenbau GmbH". Salesforce knows account ACC-1, "MUELLER MASCHINENBAU". Are they the same? Finding this out is called **entity resolution**. Without it, your agent cannot connect an order with a support case.

Work in four steps.

**1. Clean.** Write names, codes and keys in one form.

```{.python include="code/ch11/entity_resolution.py" region="normalise"}
```

**2. Block.** With 50,000 SAP customers and 40,000 accounts, you have 2 billion pairs. So compare only pairs that share something cheap: the tax ID, postal code, web domain, or the first letters of the name.

**3. Score.** A strong key wins. In the EU this is the VAT ID, the tax number of a company. Without it, add up weaker signals.

```{.python include="code/ch11/entity_resolution.py" region="score"}
```

**4. Decide with two limits.** A high score matches automatically. A middle score goes to a person. A low score is no match.

A worked example: "Nordwind Energie AG" and "Nordwind Energy AG", both in postal code 20095. After cleaning, the names have 16 and 15 characters. They share 14. The similarity is 2 × 14 / 31 = 0.90. The score is 0.6 × 0.90 for the name, plus 0.2 for the postal code. That is 0.74. Automatic matching starts at 0.85, so a person must look.

Our sample has five SAP customers and six accounts. All names are invented. The program prints:

```{.text include="code/ch11/out_er.txt"}
```

Look at two rows:

- **ACC-3** has the same words in another order: "Bäckerei Schulze" and "Schulze Bäckerei". That is why the code also compares sorted words.
- **ACC-4** is "Acme Holding", the parent company of "ACME Tools". It has the same domain, but it is another customer. An automatic match would be wrong.

**Precision** is the share of our automatic matches that are right. **Recall** is the share of real matches that we found automatically. Here they are 1.00 and 0.50. That is a good start. A wrong match can show one customer's prices to another. A missed match only costs a few minutes of manual work.

Store the result in a key table (called a crosswalk) with one row per system and key. Never overwrite the original keys. One company can have several SAP numbers, for example for different delivery addresses. So one customer can have many rows. Our code sends every double match to a person first.

To make the neutral customer key, put all records that match into one group (union-find, see Chapter 19b). Be careful with chains. "A matches B" and "B matches C" do not prove that A is C. Send large groups to a person.

Two more details. Free mail domains such as gmail.com give no points. And the letter table is for German names. In Turkish names, ö usually becomes o, not oe. Ask in which countries the customers are.

## Let an agent write, safely

Reading is the easy half. Customers pay for actions: move a date, open a case, block an order. But a wrong write in an ERP can send a truck to the wrong city.

Start read-only. Add writes later, one field at a time. Each write needs these nine protections:

1. **A rights check.** The same one as for reading. Without it, the write tool shows old values that the user may not see.
2. **An allowlist.** The agent may change the delivery date. It can never change a price.
3. **Limits.** The new value must make sense: a real date, not in the past, not in ten years. One user can propose only a few changes per hour.
4. **Read before write.** Show the current value next to the new one.
5. **A dry run.** The agent's tool only creates a proposal.
6. **Approval.** A second person sees old value, new value and reason, then agrees.
7. **A version check.** Write only if nobody changed the record since the proposal.
8. **An audit log.** Who, what, when, and why. In production, the service user gets no right to edit or delete these rows.
9. **An undo.** It is a new, approved change back to the old value.

```mermaid {caption="Safe write-back. The model can only reach the first box."}
flowchart LR
  P["Agent:<br/>propose"] --> A["Person:<br/>approve"]
  A --> V["Version<br/>the same?"]
  V -->|yes| W["Write<br/>and log"]
  V -->|no| C["Conflict:<br/>ask again"]
```

The rules live in normal code, not in the prompt. A prompt is a request. Code is a limit.

```{.python include="code/ch11/safe_writeback.py" region="propose"}
```

`CHECKS` holds the allowlist, with one test function per field. The date test refuses text that is not a date, days in the past, and days more than 180 days ahead. The hourly limit is not in this code. Chapter 19 builds a rate limiter.

The hard part is the timeout: the write was sent, and no answer came. The code must not just send it again. It reads the record first:

```{.python include="code/ch11/safe_writeback.py" region="execute"}
```

If the version did not move, our write has not arrived, and we send it again. If the first one is only late, the version check refuses one of the two. If the version moved and the value is ours, the write worked. If the value is different, somebody changed it after us or instead of us. We cannot know which. So the status is `unknown`, not "failed", and a person looks at the change history in the ERP. We tested each case with a fake ERP. In a real project, SAP or Salesforce sits behind the same interface.

Undo is a new proposal with the old value. In some SAP processes that is not enough. A posted invoice needs a cancellation document. Ask what a correction looks like before you promise an undo button.

## Full example: one order view from SAP, Salesforce and Postgres

::: {.reported title="Three systems, one agent"}
A customer's data is split across SAP, Salesforce and its own Postgres database. How do you unify it so that an AI agent can use it? A prep guide lists this. It names no company and gives no solution [S18]. The company and the numbers below are invented.
:::

### Step 1: ask first

"Who asks the questions, and which ones? What happens today? How old may the answer be? Is the agent read-only at the start? Which system is right when they disagree? May we copy the data, and where may it be stored? Is there a warehouse that already has these tables?"

The answers for our case: 200 service employees ask 1,500 order questions a day. Typical ones are "Where is order 4500123?" and "Why is it blocked?". Each question takes six minutes and three screens today. That is 150 hours of work every day. If the agent brings it to one minute, the company gets 125 hours a day back. Data may be 30 minutes old, but the shipment status only five minutes. The data must stay in the EU, and customer names must not appear in logs (see Chapter 13). Each employee may see the customers of one sales region. A warehouse exists, but it is loaded once a night.

### Step 2: choose between live and copy

| Option | Good | Bad |
|---|---|---|
| Ask all three systems live | Always fresh; no copy to protect | Slow; one system down breaks the answer; no search across systems |
| Copy all into one store | Fast; can search and join; protects the sources | Data has an age; you must copy the access rights too |
| Mix | Fast and fresh where it matters | Two paths to test |

Choose the mix. If the warehouse had fresh data, you would build on it. Here it is a day old, so add a small store in the EU for open and recent orders. Load Postgres from a replica every minute and Salesforce by changed records. A nightly comparison of keys and times removes cancelled and deleted orders. Before the agent proposes a write, it reads that one record live.

SAP is the hard part, because regular copies for an agent are what the new policy is about. The candidates are a published OData API with a filter on the change time, ODP over OData, or SAP Business Data Cloud [S5]. The customer's SAP team must confirm the path in week one. Until then, call it a risk in your plan.

```mermaid {caption="The design. The agent never talks to the three systems directly."}
flowchart LR
  SAP["SAP"] --> S["Sync and<br/>checks"]
  SF["Salesforce"] --> S
  PG["Postgres"] --> S
  S --> DB["Order<br/>store"]
  DB --> T["Tools with<br/>rights check"]
  T --> AG["Agent"]
```

### Step 3: decide who owns each field

| Field | Owner | Why |
|---|---|---|
| Net value, requested date, block | SAP | It is the legal order document |
| Shipment status, arrival date | Postgres | The warehouse app writes it first |
| Contact, open cases | Salesforce | The service team works there |
| Customer identity | Our key table | No system knows all keys |

Write this table with the customer, not for them. It often takes longer than the code.

### Step 4: build a small tool, not free SQL

The agent gets a tool `get_order`, not a connection to the database. The tool checks the rights, joins by our keys, and reports how old each part is.

```{.python include="code/ch11/order_view.py" region="tool"}
```

For order 4500123 it returns this. The data is invented:

```{.text include="code/ch11/out_order.txt"}
```

Now the agent can give an honest answer: "One of two boxes was delivered. The second is on its way and should arrive on 24 December. There is an open case about it. The case data is 95 minutes old."

Four choices to explain in the interview:

- **`allowed` comes from the login.** The regions of each employee are in the identity system, and we copy them with the data. The model cannot widen the set. A clever prompt does not help an attacker.
- **"Not found" and "not yours" give the same answer.** So nobody can test which order numbers exist.
- **Two shipments stay two rows.** If you join orders to shipments first, one order becomes two. A sum of the values is then double. Chapter 22 shows this trap.
- **The age is part of the answer.** A stale answer that looks fresh destroys trust faster than "I do not know".

When a user writes "the Müller order", the search tool must not guess. It cleans the names as in the matching step, so "Müller" also finds "Mueller". ("Muller" finds nothing, so the agent asks for the order number.) It shows only allowed customers:

```{.python include="code/ch11/order_view.py" region="search"}
```

### Step 5: prove that it works, then grow

Take 200 real questions from old tickets. The service team writes the correct answers. Set the target together, for example 98 percent right: at most 4 of 200 wrong. For leaks between customers the target is zero. Chapter 9 explains such tests.

Start with ten employees for two weeks. They still check in SAP and mark wrong answers. Then open it for all. After that, add one write: the requested date, with approval.

Name the weak points yourself. SAP can be in maintenance, so show the last known state with its age. Unmatched customers go to a work list. If the SAP team changes a field, the checks stop the load, and the old data stays visible with a warning.

::: say
"I would first agree who owns each field, because that is where these projects fail. Then I copy the data into one store with a key table and load times. The agent gets a few narrow tools that check the user's rights. I start read-only with ten users, measure on 200 real questions, and add one approved write after that."
:::

## Your first week: the data checklist

Take this list to the customer. Each answer needs a name next to it.

**Systems and owners**

- Which systems hold the data? Who owns each one?
- Which system is right when two disagree?
- Are large changes planned, such as a move to S/4HANA?

**Access**

- Which interfaces are allowed? Who approves, and how long does it take?
- Can we have a read-only technical user and a masked copy of production data?

**Shape and volume**

- How many rows exist, and how many change each day?
- What is the key? Is it really unique? Are keys ever used again?
- How do we see changes and deletes?
- Which time zone, currency and unit does each field use?

**Quality and meaning**

- Which fields do people not trust? What do the status codes mean?
- Can you show me one strange order from start to end?

**Rules and operations**

- Which fields are personal or secret? Where may they be stored?
- When are the maintenance windows and the month-end close?
- Who gets the alert at 2 a.m.?

::: script
"Before we talk about the model, can we follow one real order together? Please take one that went wrong. I want to see every screen you open, and every Excel file you use."
:::

## Check yourself

1. **What is a system of record?** The one system where a value is officially correct. Others hold copies.
2. **Why is exactly-once delivery between two systems not possible to promise?** When the answer is lost, the sender cannot know if the work was done. So it must send again. You make the receiver idempotent instead.
3. **What must be in the same transaction in the inbox pattern?** The business change and the "done" mark. The number of tries is saved before, in its own transaction.
4. **Your sync uses `updated_at > last value`. Name two ways it loses rows.** Several rows with the same timestamp across pages. Rows that commit late with an older timestamp.
5. **A company name matches at 0.78. What do you do?** Send it to a person. Do not match automatically, because a wrong match can leak data.
6. **An agent's write to the ERP times out. What now?** Read the record. If the version did not change, send again. If it changed to our value, it worked. If it has another value, the result is unknown: a person checks.
7. **The customer wants real-time data. What do you ask?** "What would you do differently with data that is five minutes old instead of one hour old?"

## Remember

- Ask for the system of record for every field, and write it down with the customer.
- Choose the slowest way that is fresh enough. Calculate a full load before you promise.
- Duplicates are normal. Use stable event IDs, an inbox for receiving and an outbox for sending.
- A safe sync needs a two-part cursor, an overlap, a limit against wrong clocks, and a nightly comparison of keys and times.
- Match customers with two limits: automatic, human check, no match.
- Give the agent narrow tools. Rights come from the login, never from the model.
- Writes need a rights check, limits, a proposal, an approval, a version check, an audit log and an undo.
- SAP's API policy of 2026 limits bulk extraction and agents. Check the allowed path first.

## Sources

S1. Maintenance strategy for SAP S/4HANA and SAP Business Suite 7, SAP. https://support.sap.com/en/release-upgrade-maintenance/maintenance-information/maintenance-strategy/s4hana-business-suite7.html (read 23 Dec 2026)
S2. Beyond 2030: SAP Business Suite 7 and SAP NetWeaver customers, SAP News Center, October 2026. https://news.sap.com/2026/10/beyond-2030-sap-business-suite-7-sap-netweaver-customers-third-party-databases-java/ (read 23 Dec 2026)
S3. ALPHA conversion routine, SAP Help. https://help.sap.com/saphelp_nw73/helpdata/en/4a/547e956a8a1cd4e10000000a421937/content.htm (read 23 Dec 2026)
S4. SAP API policy overview (slides for user groups), SAP, 30 May 2026. https://assets.dm.ux.sap.com/sap-user-groups/pdfs/260530_sap_api_policy_overview.pdf (read 23 Dec 2026)
S5. SAP API policy overview, ASUG (SAP user group). https://www.asug.com/insights/sap-api-policy-overview-api-availability-agentic-ai-architectures-and-impacts-on-existing-integrations (read 23 Dec 2026)
S6. Why do record IDs contain 15 characters in Salesforce and 18 in the destination, Fivetran. https://fivetran.com/docs/connectors/applications/salesforce/troubleshooting/record-id-characters (read 23 Dec 2026)
S7. SystemModstamp and LastModifiedDate, Salesforce Developers Blog, 2014. https://developer.salesforce.com/blogs/engineering/2014/11/force-com-soql-performance-tips-systemmodstamp-vs-lastmodifieddate-2.html (read 23 Dec 2026)
S8. Databricks forward deployed engineer interview questions, Glassdoor, candidate report of 12 August 2026. https://www.glassdoor.ca/Interview/Databricks-Forward-Deployed-Engineer-Interview-Questions-EI_IE954734.0,10_KO11,36.htm (read 23 Dec 2026)
S9. Idempotent, MDN Web Docs. https://developer.mozilla.org/en-US/docs/Glossary/Idempotent (read 23 Dec 2026)
S10. Kafka 4.1 design, message delivery semantics, Apache Kafka. https://kafka.apache.org/41/design/design/ (read 23 Dec 2026)
S11. Receive Stripe events in your webhook endpoint, Stripe. https://docs.stripe.com/webhooks (read 23 Dec 2026)
S12. Outbox event router, Debezium. https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html (read 23 Dec 2026)
S13. Palantir forward deployed engineer interview, Aced (prep site). https://www.aced.io/guides/palantir-forward-deployed-engineer-interview (read 23 Dec 2026)
S14. Google forward deployed engineer interview, candidate experiences, Aced. https://www.aced.io/guides/google-forward-deployed-engineer-interview/experiences (read 23 Dec 2026)
S15. 429 Too Many Requests, MDN Web Docs. https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429 (read 23 Dec 2026)
S16. Event message durability, Salesforce Pub/Sub API guide. https://developer.salesforce.com/docs/platform/pub-sub-api/guide/event-message-durability.html (read 23 Dec 2026)
S17. How to answer decomposition interview questions, Aced (prep site), 2026. https://www.aced.io/blog/how-to-answer-decomposition-interview-questions-the-definitive-guide-2026 (read 23 Dec 2026)
S18. Forward Deployed Engineer interview: the definitive 2026 guide, copy at Harvard FAS career services (text of a prep site). https://careerservices.fas.harvard.edu/blog/2026/08/01/forward-deployed-engineer-interview-the-definitive-2026-guide-fde/ (read 23 Dec 2026)
S19. OpenAI forward deployed engineer interview, IGotAnOffer, 21 September 2026 (also listed by theforwarddeployed.io). https://igotanoffer.com/en/advice/openai-forward-deployed-engineer-interview (read 23 Dec 2026)
