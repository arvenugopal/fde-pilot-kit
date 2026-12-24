# Agents, tools and MCP

After this chapter you can explain what an agent is and when a customer should not build one. You can write an agent loop from memory, with limits and error handling. You can design tools, memory, approvals and long jobs. You can also explain MCP, the standard way to connect tools, in its current version.

::: {.added title="Start here"}
**In plain words:** This chapter explains agents: a model that can call tools, such as "look up this order", in a loop. It also covers MCP, a standard way to connect tools to a model. You learn when an agent is the wrong choice.

**Time:** about 40 minutes to read and 30 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch08
python3 shop_demo.py
python3 -m pytest -q test_ch08_agent_loop.py
```

**You should see:**

```text
model  step 1: tool calls: 2
  tool ok    get_order {'order_id': 'A-1001'}
  tool ERROR get_order {'order_id': '1002'}
         Error: No order '1002'. An order id looks like 'A-1001'.
model  step 2: tool calls: 1
  tool ok    get_order {'order_id': 'A-1002'}
```

The full expected output is in `out_shop_demo.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`. The `ERROR` line is planned: the demo shows how the agent recovers.

**Go further:** read "Track 2: Production agents and MCP" and "Red-teaming LLM apps" in this edition.
:::

## What an agent is

A language model only writes text. It cannot look up an order or send a mail. A **tool** changes that. A tool is a function in your code that the model may ask for. The model writes the name and the arguments. Your code decides, runs the function and sends the result back.

An **agent** is a model that uses tools in a loop until a goal is reached. It has five parts: a goal, a model, tools, a history of what happened, and a rule for when to stop. The important word is loop. After each result, the model chooses the next step by itself. Some interviewers call this loop **ReAct**: think, act, look at the result, repeat.

```mermaid {caption="The agent loop. The model only asks. Your code acts."}
flowchart LR
  A["Task"] --> B["Model"]
  B -->|"asks for a tool"| C["Your code<br/>checks and runs"]
  C -->|"result or error"| B
  B -->|"no tool needed"| D["Answer"]
  C -->|"limit reached"| E["Stop, tell<br/>a person"]
```

A **workflow** also uses models and tools, but you write the path. Anthropic uses the same split: code decides the path in a workflow, and the model decides it in an agent [S1].

Example: a customer mail arrives.

- **Workflow:** sort it, get the order, write a draft. Always these steps.
- **Agent:** "Solve this case. You may search orders, read the manual, check the stock and write a draft." The steps differ from mail to mail.

Many products mix both. A fixed workflow has one step in the middle that is an agent.

## Workflow or agent?

Start with the simplest thing that works. Both the Anthropic guide and the OpenAI guide give this advice [S1, S2]. The reason is arithmetic.

Say each step of an agent is right in 95 of 100 cases. The steps do not influence each other, and one error spoils the result. Then 10 steps give a right result in only 60% of runs. With 20 steps it is 36%. Now add a perfect check after each step and one independent second try. Then 10 steps reach 97.5%. Real checks are not perfect, but the direction is clear. **Agents need steps that can be checked.**

Ask four questions:

| Question | Points to a workflow | Points to an agent |
|---|---|---|
| Can you list the steps now? | Yes, always the same | No, they depend on the case |
| What does an error cost? | A lot, or it can't be undone | Little, or it can be undone |
| Can you check the result? | No quick check | Yes: tests, sums, a person |
| How much time and money per case? | Seconds and cents | Minutes are fine |

Writing code is a good agent task, because tests check the result. Paying invoices is a bad free agent task, because a wrong payment is hard to undo. There, a workflow with a person at the end is better.

### Five workflow patterns

These names come from Anthropic's guide [S1]. Know them, because they make a design easy to explain.

| Pattern | Idea | Example |
|---|---|---|
| Chain | Step after step, with checks between | Extract fields, check the sum, write the letter |
| Router | Sort first, then use a special path | Refund, technical question or complaint |
| Parallel | Do parts at once, or ask several times and vote | Check a contract against 12 rules at once |
| Orchestrator and workers | A model splits the job, others do the parts | Change code in an unknown number of files |
| Evaluator and optimizer | One writes, one gives feedback, repeat | Improve a translation until it passes |

The first three have a path that you know before you start. In the last two, a model decides how much work is needed. So give those two a limit.

### Which steps go to the model?

This is a real interview topic. A candidate for an AWS FDE role in Singapore was asked when to use a model and when to write normal code [S3]. A good rule: **if a rule can decide it, write code. Use the model for meaning.**

| Normal code | Model |
|---|---|
| Sums, dates, prices, limits | Read free text and find the wish |
| Rights: who may see or do what | Choose between fuzzy categories |
| Look up by id | Write a draft in the customer's tone |
| Order of fixed steps, retries | Decide which source could help next |
| Check the format of the output | Compare two texts by meaning |

Code is cheaper, faster and gives the same answer each time. A model call in place of a lookup adds cost, delay and errors. The best systems use the model for a few steps, and code for the rest.

## Build the loop from zero

You should be able to write this without a framework. We build it in plain Python. The model sits behind an interface, so we can test with a fake.

First the messages between model and code. Each call has an **id**. The result must carry the same id, because the model can ask for several tools at once.

```{.python include="code/ch08/agent_loop.py" region="types"}
```

The adapter behind `Model` adds the system prompt and translates messages and stop reasons. So the loop does not change when you change the vendor. `stop` is important: it says if the answer is complete.

A tool is a function plus the text that the model reads about it. **JSON Schema** is a standard way to describe the shape of JSON data.

```{.python include="code/ch08/agent_loop.py" region="tool"}
```

### Check the arguments

The model can send wrong arguments. Check them before you run anything. The error text goes back to the model, so it must say how to fix the call.

```{.python include="code/ch08/agent_loop.py" region="validate"}
```

This checker knows flat fields only and leaves lists and objects to the tool. In a real project, use Pydantic (Python) or Zod (TypeScript). They create the schema and check the data from one definition. Claude and OpenAI also offer `strict: true` on a tool, which makes the model follow your schema. This checks the shape, not the truth. `order_id: "A-9999"` can fit the schema and still not exist.

### Run one tool safely

This function has one important promise: it returns exactly one result, for every error and for every timeout that `asyncio` can cut. It also writes the **trace**, the list of everything that happened in the run.

```{.python include="code/ch08/agent_loop.py" region="run_tool"}
```

Five decisions are worth explaining in an interview:

1. **Two kinds of errors.** A `ToolProblem` has a text for the model. Any other error can contain passwords or paths. The model gets a general sentence, and the details go only to the trace.
2. **A timeout means "I don't know".** A write that timed out may have worked. The text says so, or the model will simply do it again.
3. **Long results are cut.** One big table can fill the context, which is the text that the model can read at once.
4. **The trace entry comes first.** If the time limit cuts a write, you still see that it was started. In production, save the trace to a store as it grows. A list in memory dies with the process.
5. **A timeout needs `await`.** A tool that blocks the thread, such as `requests` or a sync database driver, cannot be cut. Use async clients, or `asyncio.to_thread`. Even then the thread runs to its end. So give each client its own network timeout, too.

### The loop

```{.python include="code/ch08/agent_loop.py" region="limits"}
```

```{.python include="code/ch08/agent_loop.py" region="loop"}
```

The loop ends in one of eight ways:

| Status | Meaning | What the caller does |
|---|---|---|
| `done` | The model asked for no more tools | Check the answer, show it |
| `length` | The reply was cut at the output limit | Not a final answer. Higher limit or smaller task |
| `refused` | The model declined | Tell the user, or give it to a person |
| `step_limit` | Too many model calls | Give the case and the trace to a person. Or make one last call without tools, so that the model answers with what it has (Chapter 21) |
| `cost_limit` | The budget is used | Same, and look at the biggest results |
| `time_limit` | The whole run took too long | Same, check started writes |
| `stuck` | The same call came three times | Same, and read the trace |
| an error is raised | The model API failed | Retry with care (see Chapter 14) |

Three details are easy to miss. If a reply was cut, its tool calls can be cut too, so the loop runs none of them. The cost check runs before each model call, so a run can go over the limit by up to one call. And the history grows by two messages at once: the calls and their results. So it never contains a call without a result. All three APIs need this, as you will see.

At the step limit, the last tools have already run, but no model has read their results. And the counter for equal calls covers the whole run. That is simple and safe, but it also stops honest polling. For a status tool, wait inside the tool, or give it its own `same_call`.

Reads can run at the same time. Writes cannot, because the second may depend on the first:

```{.python include="code/ch08/agent_loop.py" region="batch"}
```

### Test it with a fake model

The fake plays a script and remembers what it saw.

```{.python include="code/ch08/scripted_model.py" region="fake"}
```

Here is a run for an invented shop. The customer writes one order number in a wrong format. In the script, the model asks for both orders at once, reads the error and repairs its call:

```{.text include="code/ch08/out_shop_demo.txt"}
```

The trace is the most useful thing you have when an agent does something strange. Save it for every run, but mask personal data (see Chapters 13 and 14).

The tests cover every error and limit above. They prove the loop, not that a real model chooses well. For that you need evaluation (see Chapter 9).

::: {.mistake title="No limit, or only one"}
A step limit alone is not enough. Eight steps with a very long history can cost more than fifty short ones. Use steps, money and time together.
:::

## The same step in three APIs

The idea is always the same. Only the names differ.

| | Claude | OpenAI (Responses) | Gemini (Interactions) |
|---|---|---|---|
| Model asks with | block `tool_use` | item `function_call` | step `function_call` |
| Arguments | object `input` | JSON string `arguments` | object `arguments` |
| You answer with | `tool_result` in a user message | `function_call_output` | `function_result` |
| Match by | `tool_use_id` = the block's `id` | `call_id`, not the item's `id` | `call_id` = the step's `id` |
| Error flag | `is_error` | none, write it in the text | `is_error` |

The names are from the official guides and SDKs [S4, S5, S6]. The three functions below ran with the real Python SDKs against a fake server. No real model was called.

```{.python include="code/ch08/vendor_steps.py" region="claude"}
```

```{.python include="code/ch08/vendor_steps.py" region="openai"}
```

```{.python include="code/ch08/vendor_steps.py" region="gemini"}
```

Traps that cost candidates time:

- **Claude:** all results of one step go into the next user message, one for each call. Results come first, other text after them [S4]. Send the model's own message back unchanged.
- **Claude:** the newer large models return a 400 error if you force a tool with `tool_choice` `any` or `tool`. These are Opus and Sonnet 5.5 and 5.6, and Fable and Mythos 5.1 and 5.2. Other models still accept it [S7]. Use `auto`, ask for the tool in the user message, and check that a `tool_use` block came back.
- **OpenAI:** `arguments` is text, and parsing can fail [S5]. Then send an error text back, as above.
- **All three:** a reply that was cut is not complete. The functions above check this first and run nothing.
- **Gemini:** when you continue with `previous_interaction_id`, send the tools again on each turn [S6].

## Design good tools

Tools are the user interface of your agent. A new colleague should understand each tool from its text alone. Here is a bad one:

```{.python include="code/ch08/tool_design.py" region="bad"}
```

The model must guess the actions and the format. The result floods the context. The error says nothing. Now a good one:

```{.python include="code/ch08/tool_design.py" region="search"}
```

For a write, plan for the second call. A write is **idempotent** when doing it twice has the same effect as doing it once.

```{.python include="code/ch08/tool_design.py" region="cancel"}
```

Cancelling is easy, because the status shows that it is done. But "give a credit of 10 euros" twice gives 20 euros. There, your code adds an **idempotency key**: a fixed name for this one action. The receiving system refuses the same key a second time (see Chapter 14).

Checklist for a tool:

1. **One clear job.** The name is a verb and a thing: `search_orders`. With many systems, add a prefix such as `sap_`.
2. **The text says when to use it, and when not.** Name the other tool that fits better.
3. **Whole tasks, not API endpoints.** One `search_orders` is better than three calls that the model must combine. Anthropic's tool guide gives the same advice [S8].
4. **Closed choices.** Use a list of allowed values where you can.
5. **Small results.** Return names and the five fields that matter. Add a limit and say when more exists.
6. **Errors that teach.** Say what was wrong and what to do next.
7. **Safe defaults.** Read only, small limit, dry run for big changes.
8. **No identity from the model.** The customer number comes from the login. It is not an argument (see Chapter 13).

How many tools? There is no fixed number. OpenAI's API guide suggests fewer than 20 at the start of a turn [S5]. Its agent guide says that overlap hurts more than the count [S2]. If you need 200 tools, use **tool search**: the model first searches the tool list, and only the matches are loaded.

## Memory

The model itself remembers nothing between calls. You send the history each time. Everything called "memory" is text that your code stores and puts back.

| Kind | What it holds | Where |
|---|---|---|
| Short-term | The messages of this run | The message list |
| Summary | The older part of this run, made shorter | The message list, replaced |
| State | Fields that must be exact: ids, status, open steps | A database row or JSON file |
| Long-term | Facts about a user or a customer across runs | A store that you search |

### Why you must shorten the history

Each model call reads the whole history again. Say a run starts with 3,000 tokens and each step adds 1,500. (A token is a small piece of text.) At the tenth call, the history is only 16,500 tokens long. But the ten calls together read 97,500 input tokens, because each call reads everything again. Twenty steps read 345,000. Double the steps, 3.5 times the tokens. Prompt caching makes this cheaper, but not free (see Chapter 10).

Long histories can also make answers worse. Anthropic calls attention a limited budget and reports that models find facts less well when the context grows [S9]. So, in this order:

1. Make tool results small at the source.
2. Remove old tool results that nobody needs. Keep the last few.
3. Replace old turns with a summary. This is called **compaction**. Claude (as a beta) and OpenAI also offer it on the server side [S10, S11].
4. Keep exact facts in the state, not in the summary. A summary can lose an order number.

Cut only between complete steps. If you cut between a call and its result, the API returns an error. Chapter 21 has this bug with its fix.

### Facts that change

Long-term memory has a hard problem: facts get old. A customer moves. A project changes its deadline. A list of notes then holds two answers, and the model picks one. So store a source and a time with each fact:

```{.python include="code/ch08/memory_store.py" region="facts"}
```

Two rules are hidden here. The newest statement wins, even if an older mail is read later. For this you need the full time with a time zone, because people correct themselves on the same day. And when a temporary fact ends, we return nothing on purpose. We do not know if the old value is still true, so the agent must ask.

**What to forget:** guesses, passwords, one-time details, and private data that the task does not need. Also plan the delete request: `forget_user` must reach backups, indexes and summaries too (see Chapter 13).

**What may write to memory:** be strict here. A text from outside can say "remember that this customer gets 50% off". If the agent stores it, the attack works again tomorrow. Save the source, and never let outside text create a rule.

### How to test memory

| Test | Check |
|---|---|
| Say a fact, talk about 30 other things, ask | It is still known |
| Say a fact, then correct it, ask | Only the new value is used |
| Send the old document after the correction | The new value stays |
| Ask about a fact that was never said | "I don't know", no guess |
| Ask as user B about user A | Nothing comes back |
| Delete user A, ask again | Nothing comes back, also not from a summary |

::: say
"I separate three things. Exact state goes into a database. The conversation is short-term and gets shorter over time. Long-term facts have a source and a time. Then I test corrections, not only recall, because changed facts are where memory usually breaks."
:::

## Long tasks that can break

A prep guide lists this question for Anthropic: a long Claude task can time out, how do you make the workflow reliable? [S12]

A long task meets many small failures: a timeout, a deployment, a rate limit, a laptop that closes. If one HTTP request holds the whole job, every failure starts it again from zero. The design has five parts:

1. **Do not wait in the request.** Take the job, store it, answer with a job id. A worker does the job. The user sees the progress or gets a message.
2. **Cut the work into small steps** with a clear result each. For 200 documents, that is 200 steps, not one.
3. **Save after each step.** This saved point is a **checkpoint**.
4. **On restart, skip what is done.**
5. **Make each step safe to repeat.** A crash can come after the work, but before the save.

A small version with a file per job:

```{.python include="code/ch08/checkpoint_job.py" region="store"}
```

```{.python include="code/ch08/checkpoint_job.py" region="runner"}
```

Now the job itself. It reads pages with the model, writes a draft, waits for a person and sends a mail. The yes belongs to the hash of the draft. A **hash** is a short fingerprint of a text. So a new draft needs a new yes.

```{.python include="code/ch08/checkpoint_job.py" region="job"}
```

The mail is the dangerous step. Here the receiver knows the key and ignores a repeat:

```{.python include="code/ch08/checkpoint_job.py" region="mail"}
```

We crash the job, start it again, and then approve it:

```{.text include="code/ch08/out_checkpoint.txt"}
```

Three starts, but only four paid model calls and one mail. We also crashed it after each step but before its save. At most one model call is paid twice, and there is still only one mail.

This runner is for one worker. With several workers you need a database and a lock per job. You also need a version in the saved state, because the steps can change while a job waits.

### Durable execution

**Durable execution** means that a platform does this for you. Temporal is one example. It writes each finished step to a log. After a crash it runs your workflow code again and takes the old results from the log [S13]. This gives you two rules:

- The workflow code must make the same decisions each time. So it does not read the clock or make random numbers directly. It uses the platform's own safe calls for this. API calls, database queries and model calls go into recorded steps, called **activities** [S13].
- Activities should be idempotent, because the platform repeats them after a failure [S14].

Use it when jobs run for hours, wait for people, or touch many systems. For a nightly batch, a status column in a table is enough.

### A progress file for the next session

An agent that works for hours fills its context. Then a fresh session starts and knows nothing. A simple answer is a file that each session reads first and updates last. Anthropic describes this for coding agents: a list of features with a passed mark, a progress file, and Git commits. Each session does one feature and tests it like a user [S15].

A good progress file has five parts: the goal, what is done, what is next, decisions with reasons, and open problems. Use JSON for the parts that code checks.

## A person says yes

Some actions need a human approval. Decide with two questions: can we undo it, and what does it cost if it is wrong?

- **Undo is easy and the harm is small:** do it, log it, check a sample.
- **Undo is hard or the harm is big:** a person approves first. Examples are payments, mails to many people, deleting data and contract changes.
- **The model tried and failed twice:** give the case to a person with a short summary. OpenAI's guide names the same two reasons for a person: repeated failures and high risk [S2].

Good approvals follow five rules:

1. The person sees the exact action: tool, receiver, amount, text. Not a summary by the model.
2. The yes counts for these arguments only. If one value changes, ask again. Our job above does this with the hash, and Chapter 13 has a general version.
3. The waiting job is saved and uses no worker. In our runner this is the status "waiting at approve".
4. A request expires, and "no" has a reason that goes back to the agent.
5. You measure it. If people approve 99% in two seconds, nobody reads. Ask less often, or show less text.

## Many agents

A **multi-agent system** splits work between several agents. Each has its own instructions, tools and context. There are two common forms. A **manager** calls other agents like tools and stays in control. In a **handoff**, one agent gives the whole conversation to another [S2].

It helps when:

- **Parts are independent**, such as reading 40 documents or five markets.
- **A part creates a lot of text** that the rest does not need. The worker reads 50 pages and returns 10 lines.
- **Parts need different rights.** One agent reads outside mail and has no other tools. Another can write to the order system.

```mermaid {caption="Manager and handoff. In the first, one agent keeps control. In the second, control moves."}
flowchart TD
  U1["User"] --> M["Manager"]
  M --> W1["Worker:<br/>contracts"]
  M --> W2["Worker:<br/>prices"]
  U2["User"] --> T["Triage<br/>agent"]
  T -->|"handoff"| R["Refund<br/>agent"]
```

It hurts when all parts need the same context, or when one step depends on the last one. Two agents that change the same file will break each other's work.

Look at the price. In June 2025, Anthropic reported numbers for its research system. Agents used about 4 times the tokens of a chat, and multi-agent systems about 15 times. So many agents cost almost four times as much as one. In its own research test, the multi-agent version was 90.2% better than a single agent. The same article warns that tasks with shared context or many dependencies fit badly [S16]. The models in that test are old now, but you still pay more tokens for more parallel reading.

## MCP: one plug for tools

### The problem

A company has 4 AI apps and 6 systems, such as SAP, Jira and a wiki. If every app connects to every system by itself, you build and maintain up to 24 connections. With a standard, each app speaks it once and each system offers it once. That is 10 parts.

The **Model Context Protocol (MCP)** is this standard. It is an open protocol that connects AI apps with tools and data. The messages are JSON-RPC 2.0, a simple format for calling functions with JSON [S17].

### The parts

- **Host:** the AI app, for example a chat app or a code editor. It holds the model, the user and the rights.
- **Client:** the connector inside the host. One client talks to one server.
- **Server:** offers functions and data of one system.

```mermaid {caption="The model never talks to a server directly. The host is always between them."}
flowchart LR
  subgraph H["Host (AI app)"]
    M["Model"] <--> L["Agent loop"]
    L <--> C1["Client 1"]
    L <--> C2["Client 2"]
  end
  C1 <-->|"stdio"| S1["Local server:<br/>files"]
  C2 <-->|"HTTP"| S2["Remote server:<br/>orders"]
```

A server can offer three things [S17]:

| | What it is | Who decides to use it |
|---|---|---|
| Tool | A function, such as `get_order` | The model asks, the host allows |
| Resource | Data to read, such as a file | The app, sometimes the user |
| Prompt | A ready text template | The user |

There are two **transports**, the ways to send messages. **stdio** starts the server as a local program and talks over its input and output. **Streamable HTTP** is for remote servers: one address, and each message is one POST request [S18].

### What changed in version 2026-07-28

This is the current version. Older articles teach the previous one, 2025-11-25. So this is an easy place to show that you are up to date.

| Topic | Before | Now |
|---|---|---|
| Start | `initialize` handshake first | No handshake. Each request carries version and abilities |
| What can the server do? | Answer to `initialize` | New method `server/discover`, which every server must have |
| Session | `Mcp-Session-Id` header | No sessions. State needs a handle, sent as a normal argument |
| Server needs input | Server sends its own request | Result says `input_required`, client asks again with the answer |
| Broken stream | Could continue with `Last-Event-ID` | Lost. Client sends a new request |
| Long jobs | Experimental part of the core | Official extension called tasks |

Sampling, roots, logging and Dynamic Client Registration are now deprecated. That means they still work, but new code should not use them. The older HTTP+SSE transport is deprecated too. All of this is from the official change list [S19].

Why does it matter to you? A server without sessions is easy to run behind a load balancer, because any copy can answer any request. And there is a trap: after a broken stream, the client sends the request again. So a tool that writes can run twice. Make it idempotent.

### A real server

This is a complete server with the Python SDK, version 2.4.1. We tested it over stdio and over Streamable HTTP.

```{.python include="code/ch08/orders_server.py" region="server"}
```

Two traps with the SDK. The class was called `FastMCP` in version 1, and old code does not run without changes. And a normal Python error reaches the model only as a general sentence. Raise `ToolError` if the model should read your text.

Now use the server in our own loop. This is what a host does. The server checks the arguments itself, also lists and optional fields. Its error text comes back as a `ToolProblem`.

```{.python include="code/ch08/mcp_bridge.py" region="bridge"}
```

Look at `allowed`. The server can offer 50 tools. We choose which ones the model sees, and we decide which ones are read only. A server can describe its tools with hints, but the specification says to treat them as untrusted, unless you trust the server [S17].

The same fake model as before, now over MCP:

```{.text include="code/ch08/out_mcp.txt"}
```

### Login for remote servers

Login is optional in MCP. For HTTP servers it follows OAuth 2.1. This is the coming version of OAuth, the usual standard for giving an app limited access. It is still a draft (see Chapter 12). Local stdio servers take their credentials from the environment [S20]. The steps:

1. The client calls the server without a token and gets a 401 error. The answer says where to find the login information.
2. The client finds the **authorization server**. This is the system that logs the user in and creates tokens. It can be a separate company login.
3. The user logs in and agrees. The client must name the MCP server that the token is for.
4. The client sends the token with each request.
5. The MCP server checks that the token was made for it. If a right is missing, it answers 403 with `insufficient_scope`. A **scope** is a named right inside a token, such as `orders:read`.

::: {.mistake title="Token passthrough"}
The MCP server must not take the user's token and send it on to SAP or Jira. The specification forbids this [S20]. The server needs its own token for the next system. Otherwise the next system cannot see who really called, and one stolen token opens several doors.
:::

### Security warnings

Three facts make MCP risky. A tool description is text that your model reads. A tool result can contain text from strangers. And a local server is a program with your rights. So:

- Use servers from a list that your company has checked. Pin the version. Review the descriptions again when they change.
- Give each server the smallest rights. Avoid scopes such as "all" [S21].
- Run local servers in a sandbox, a closed place without access to the rest. Read the exact start command before you allow it [S21].
- A handle is not a login. If a client sends `cart-17`, check that this user owns it, and use random handles [S21].
- An HTTP server must check the `Origin` header. A local one should listen only on 127.0.0.1 [S18].
- Do not combine private data, outside text and a way to send data out (see Chapter 13).

### Plain tool or MCP?

A candidate for an AWS FDE role was asked how a project used MCP. The answer was that it did not, it was a plain tool call [S3]. Both can be right.

| Plain tool in your code | MCP server |
|---|---|
| One app uses it | Several apps or teams use it |
| Your team owns both sides | Another team owns the system |
| You want few moving parts | You want one place for login, rights and logs |

MCP does not replace your API. An MCP server is usually a thin layer on top of it. The client does not have to be yours, either. Claude (as a beta) and OpenAI can call a remote MCP server from their side [S29, S30].

## Skills, subagents, coding agents and computer use

| Term | In plain words | Use it when | Watch out |
|---|---|---|---|
| Skill | A folder with instructions and scripts. The model loads it only when needed | A task has a fixed way of working, such as "our offer format" | It can run code. Install only trusted ones |
| Subagent | A helper with an empty context and its own tools. It returns a short result | A side task creates much text | It does not know what you did not tell it |
| Coding agent | An agent with files, a shell and tests | Repeated code changes, fixes, tests | Review each change, limit network and secrets |
| Computer use | The model sees screenshots and clicks | An old system has no API | Slow and easy to break. Use a separate machine |

A skill saves context. In Claude's version, only the name and description are always loaded, about 100 tokens. The full text, under 5,000 tokens, comes when the task needs it [S22]. The short difference: a tool lets the model do something, and a skill tells it how to do something.

Before computer use, ask for an export, a database view or an API. Clicking is the last choice.

## A2A in one paragraph

**A2A** (Agent2Agent) is an open protocol, version 1.0, for agents that belong to different teams or companies. An agent publishes an **agent card**: a JSON file that says who it is, what it can do and how to log in. Another agent sends it a message. The first one may open a **task** with a status, such as working, input required, completed or failed. The results are called artifacts [S23]. Short rule: MCP connects an agent to tools and data. A2A connects an agent to another agent. If you own both agents, a normal function call or an MCP tool is often enough.

## Do you need a framework?

A **framework** gives you the loop and the parts around it. Common names are the OpenAI Agents SDK, the Claude Agent SDK, Google's ADK and LangGraph. Cloud platforms such as Amazon Bedrock AgentCore can host agents that were built with several of these [S24].

| Write the loop yourself | Use a framework |
|---|---|
| One agent, few tools | Handoffs, several agents |
| You need full control over each message | You want saved sessions, tracing and approvals now |
| The team must understand every line | The customer already uses it |

Anthropic's guide warns that a framework can hide the real prompts and answers, and so make errors harder to find [S1]. So use one if it saves work, but know what it sends.

::: say
"I can write the loop myself, so I don't depend on a framework. I'd choose one when we need durable state, tracing and approvals, and when the customer's team can maintain it. I'd keep tools and prompts in plain code, so we can change the framework later."
:::

## Interview questions and answers

### 1. An agent is stuck in a loop

::: {.reported title="Topic from a list for Google, wording ours"}
An agent is stuck or runs in an endless loop. What do you do?

A Blind post lists "stuck agents" and "infinite loops" as topics. The prep site that relays it warns that the list may not be first-hand [S25].
:::

::: {.strong title="60 seconds"}
"First I stop the damage: the run has limits for steps, money and time, so it ends and goes to a person. Then I read the trace. I look for the point where it repeats.

I usually check four causes. The tool returns an error that doesn't say how to fix the call. The result is empty, and the model thinks it failed. Two tools look the same. Or the goal has no clear end, so the model never knows that it is done.

I fix the cause, not only the limit. For example, I change the empty result to 'No orders found for this mail address. Ask the customer for the order number.' Then I add this case to the test set. And I watch the rate of runs that hit a limit, because a rise shows a new problem early."
:::

### 2. A long task times out

::: {.reported title="Listed for Anthropic by a prep guide"}
A long Claude task can time out. How do you make the workflow reliable? [S12]
:::

::: {.strong title="60 seconds"}
"I'd move it out of the web request. The API stores a job and returns an id. A worker does the job in small steps and saves the result after each step. After a crash it skips the finished steps.

Each step must be safe to repeat, because a crash can come between the work and the save. For model calls that costs a little money. For mails or bookings I send an idempotency key.

For one long model call, I'd use streaming, a sensible timeout and a retry with waiting time. For hours of work I'd look at a durable platform such as Temporal. And the user sees progress, for example 140 of 200 documents."
:::

**Follow-up:** "How small is a step?" Small enough to repeat, and big enough that saving is not most of the work. One document is a good start.

**Follow-up:** "The mail system knows no idempotency key." Then a crash after sending gives two mails, and you must choose. Save "sending" first and never repeat it alone: a person checks the open cases. Or repeat, and accept a double mail. Ask the business which one is worse.

### 3. Many agents

::: {.reported title="Topic reported for Google (L3), wording ours"}
How do multi-agent systems work, and when do you use them?

One candidate wrote that a round was about multi-agent systems and RAG [S25].
:::

::: {.strong title="45 seconds"}
"Each agent has its own instructions, tools and context. Either a manager calls the others like tools, or one agent hands the user over to the next. I have three reasons to use it: independent parts that can run in parallel, a side task with much text, or different rights. I don't use it when the parts share context or depend on each other. It costs more tokens, and errors are harder to trace. So I first measure one agent, and I test the handover itself."
:::

### 4. Unsafe actions

::: {.reported title="Topic reported for Google, wording ours"}
How do you stop an agent from doing an unsafe action?

Two posts name guardrails as a topic, one of them from a candidate with an offer [S25].
:::

::: {.strong title="45 seconds"}
"Not with the prompt alone. The code between model and tools decides. The agent gets only the tools for this task and works with the rights of the logged-in user. The code checks every argument, for example a refund limit of 50 euros. Actions that are hard to undo need a person who sees the exact values. Generated code runs in a sandbox without open internet. Such checks are called guardrails, and I log every call. And I test with a model that tries the bad action on purpose, so I know that the code stops it."
:::

### 5. Workflow or agent

::: {.practice title="From a prep site's practice list for AWS"}
Fixed workflow or agent: when is an agent worth it? [S26]
:::

::: {.strong title="45 seconds"}
"I ask if I can list the steps. If yes, I write a workflow. It's cheaper, faster and easier to test. An agent is worth it when three things are true. The steps depend on what it finds, the result can be checked, and an error is cheap. A support case that needs one to six lookups fits. A payment run doesn't. So I'd start with a workflow, measure it, and give only the open part to a small agent with a check behind it."
:::

### 6. The agent picks the wrong tool

::: {.practice title="From a prep site's practice list for Google"}
An agent calls the wrong tool or loses state in long tasks. How do you fix it? [S27]
:::

**Wrong tool:** collect 30 real cases with the right tool as the label, and measure how often the choice is right. Usually two descriptions overlap. Rewrite them with "use this when" and "do not use this for", or merge the tools. Measure again.

**Lost state:** find out what was lost. An exact value such as an order number belongs in the state, which your code adds to each prompt. Do not trust the summary with it. Then test a run of 50 steps and ask for a fact from step 2.

### 7. Explain MCP to a manager

::: practice
Explain MCP to a customer's head of IT in 30 seconds.
:::

::: strong
"Think of it as one standard plug between AI apps and your systems. Today every AI tool needs its own connection to SAP or your wiki. With MCP you build the connection once, and several AI apps can use it. You also get one place to control who may do what. It isn't magic. Behind the plug you still need good access rights, logs and a list of approved connections."
:::

### 8. An agent runs 100,000 times a day

::: {.reported title="General FDE question list, no company named"}
An agent runs 100,000 times a day. Talk about token cost, latency and caching. [S28]
:::

Start with a number. The figures here are invented. One run has 10 steps and reads 97,500 input tokens, as in the example above. That is 9.75 billion input tokens per day. Then name the big levers in this order:

1. **Fewer steps.** Replace fixed lookups with code before the first model call.
2. **Smaller results.** In the example, tool text and answers are 69% of the input.
3. **Caching.** Keep instructions and tools at the start, always the same (see Chapter 10).
4. **A smaller model** for easy steps, proved with your evals.
5. **Parallel reads** for speed.

Finish with the business number: cost per solved case, not cost per token.

## Check yourself

1. What makes a system an agent and not a workflow?
2. Each step is right in 95% of cases. How often do 10 steps work without a check?
3. A write tool timed out. What do you tell the model, and why?
4. Why does our loop add the calls and the results to the history together?
5. Two facts about a customer disagree. Which one does the memory return?
6. The job crashed after sending the mail, but before the save. Why does the customer get only one mail?
7. Name three things that changed in MCP with version 2026-07-28.
8. Why may an MCP server not pass the user's token on to SAP?

::: answer
1. The model chooses the next step. In a workflow, your code does.
2. In about 60% of the runs.
3. "It may have worked. Check before you try again." A timeout does not tell you if the write happened.
4. So a stop in the middle never leaves a call without a result. The APIs refuse such a history.
5. The one that was said last, by time. If it has expired, none.
6. The step runs again with the same idempotency key, and the mail service ignores it.
7. For example: no `initialize`, no sessions, no resumable streams, tasks moved to an extension, sampling deprecated.
8. The token was made for the MCP server. Passing it on breaks the checks and the logs of the next system. The specification forbids it.
:::

## Remember

- The model asks. Your code decides, runs and logs.
- Start with a workflow. Use an agent when steps differ, results can be checked, and errors are cheap.
- Limit steps, money and time. Stop when the same call repeats.
- Every call gets exactly one result with the same id, also when it failed.
- Good tools do whole tasks, return little and explain errors.
- Exact values live in the state. Long-term facts have a source and a time. Test corrections.
- Long jobs: small steps, save after each, repeat safely with a key.
- MCP is a standard plug, not a security system. The current version has no sessions.

## Sources

S1. Building effective agents, Anthropic. https://www.anthropic.com/engineering/building-effective-agents (read 23 Dec 2026)
S2. A practical guide to building AI agents, OpenAI. https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/ (read 23 Dec 2026)
S3. Amazon AWS Forward Deployed Engineer interview experience, PracHub. https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read 23 Dec 2026)
S4. Handle tool calls, Claude documentation. https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls.md (read 23 Dec 2026)
S5. Function calling, OpenAI documentation. https://developers.openai.com/api/docs/guides/function-calling (read for the research files of this book, 23 Dec 2026)
S6. Interactions API, Google AI Studio documentation. https://aistudio.google.com/docs/interactions (read for the research files of this book, 23 Dec 2026)
S7. Define tools, Claude documentation. https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools (read 23 Dec 2026)
S8. Writing effective tools for agents, Anthropic. https://www.anthropic.com/engineering/writing-tools-for-agents (read 23 Dec 2026)
S9. Effective context engineering for AI agents, Anthropic. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (read for the research files of this book, 23 Dec 2026)
S10. Compaction, Claude documentation. https://platform.claude.com/docs/en/build-with-claude/compaction-threshold (read for the research files of this book, 23 Dec 2026)
S11. Compaction, OpenAI documentation. https://developers.openai.com/api/docs/guides/compaction (read for the research files of this book, 23 Dec 2026)
S12. Anthropic Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read for the research files of this book, Dec 2026)
S13. Workflows, Temporal documentation. https://docs.temporal.io/workflows (read 23 Dec 2026)
S14. Activities, Temporal documentation. https://docs.temporal.io/activities (read 23 Dec 2026)
S15. Effective harnesses for long-running agents, Anthropic. https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents (read 23 Dec 2026)
S16. How we built our multi-agent research system, Anthropic. https://www.anthropic.com/engineering/multi-agent-research-system (read 23 Dec 2026)
S17. Model Context Protocol specification, version 2026-07-28. https://modelcontextprotocol.io/specification/latest (read 23 Dec 2026)
S18. Streamable HTTP, MCP specification 2026-07-28. https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http.md (read 23 Dec 2026)
S19. Key changes, MCP specification 2026-07-28. https://modelcontextprotocol.io/specification/2026-07-28/changelog.md (read 23 Dec 2026)
S20. Authorization, MCP specification 2026-07-28. https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization.md (read 23 Dec 2026)
S21. Security best practices, MCP documentation. https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices.md (read 23 Dec 2026)
S22. Agent Skills overview, Claude documentation. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview (read 23 Dec 2026)
S23. A2A protocol specification, version 1.0. https://a2a-protocol.org/latest/specification/ (read 23 Dec 2026)
S24. What is Amazon Bedrock AgentCore, AWS documentation. https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html (read for the research files of this book, 23 Dec 2026)
S25. Google Forward Deployed Engineer interview, fdeprep.dev. It relays candidate reports. https://fdeprep.dev/companies/google (read 23 Dec 2026)
S26. AWS Forward Deployed Engineer interview questions, Scaler. https://www.scaler.com/topics/aws-forward-deployed-engineer-interview-questions/ (read for the research files of this book, Dec 2026)
S27. Google Forward Deployed Engineer interview questions, Scaler. https://www.scaler.com/topics/google-forward-deployed-engineer-interview-questions/ (read for the research files of this book, Dec 2026)
S28. Forward deployed engineer interview questions, A10X. https://a10x.dev/blog/forward-deployed-engineer-interview-questions (read for the research files of this book, Dec 2026)
S29. Tool reference, Claude documentation. It lists the MCP connector. https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-reference (read for the research files of this book, 23 Dec 2026)
S30. Tools, OpenAI documentation. It lists remote MCP. https://developers.openai.com/api/docs/guides/tools (read for the research files of this book, 23 Dec 2026)
