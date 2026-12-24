# Cheat sheets for the last days

Use these sheets on the evening before an interview. Take only the ones for your next round. Coding: 2 to 4. SQL: 18. AI design: 5 to 10. Case or role-play: 11, 12 and 15. Every talk: 1, 16 and 17. A sheet does not teach. If a line is not clear, open the chapter named under the title. Examples are invented, as in the chapters.

::: {.added title="Start here"}
**In plain words:** These are one-page summaries for the evening before an interview. Take only the sheets for your next round. A sheet reminds you. It does not teach.

**Time:** about 40 minutes to read and 20 minutes to practise.

**Do this now:** Pick the sheet for your next round. Read it once. Then close it and write the main points from memory. Check what you missed.

**If it goes wrong:** If a line is not clear, open the chapter named under the sheet's title.

**Go further:** read "How to use this enhanced edition" in this edition.
:::

<style>
.cheat{font-size:10pt; line-height:1.4}

.cheat p{margin:0 0 5pt}

.cheat h2{break-before:page; margin:0 0 3pt; font-size:16pt}

.cheat h2.stay{break-before:auto; margin-top:12pt}

.cheat h3.fresh{break-before:page; margin-top:0}

.cheat table{font-size:9.1pt; line-height:1.3; margin:3pt 0 7pt}

.cheat th{padding:2pt 6pt 2pt 0} .cheat td{padding:2.4pt 6pt 2.4pt 0}

.cheat .tight td{padding:1.6pt 6pt 1.6pt 0}

.cheat ul,.cheat ol{margin:0 0 6pt} .cheat li{margin:0 0 1.5pt}

.cheat .box{margin:5pt 0 7pt; padding:5pt 8pt 1pt; break-inside:avoid}

.cheat pre{margin:2pt 0 7pt}
</style>

<div class="cheat">

## Sheet 1: Recruiter call {.stay}

*Chapter 4. For your answers see Chapter 26, for the company see Chapter 27.*

| They ask | Your answer |
|---|---|
| Tell me about yourself | 60 seconds: who you are, one result with a number, why this job. Leave one open door for the next question |
| Why FDE? | The good side, its price, and proof that you tried it |
| Why this company? | Your own use of the product, one real case, one honest doubt. If another name fits, it is too general |
| Why do you leave? | What you go to. No bad word about your employer |
| Which salary? | Ask for level and range first. Then talk about base, bonus and equity |
| Travel, language, start | True facts. Decide before the call |

**Ask in the call:**

1. Which rounds are there, in which order, and how long is each one?
2. Which round is most important for this team?
3. Which level is this job, and can it change after the interviews?
4. In a normal week, how many hours does this person write code?
5. How much travel is expected, and to which places?

**Ask by email before each round:** Which tools may I use: AI, my own editor, documentation, web search? Does the editor run code? How many hours for a take-home, and is there a talk about it? If nobody told you that AI is allowed, it is not allowed.

::: say
"I would like to understand the job and the level first. Can you tell me the salary range for this level, and how it is split into base, bonus and equity?"
:::

## Sheet 2: Coding in stages

*Chapter 19. For messy data, APIs and bugs see Chapter 20.*

| Minutes | What you do (round of 60 minutes) |
|---|---|
| 0 to 8 | Say the task back. Ask three to five questions. Write the rules as comments. Name the data structure |
| 8 to 27 | Stage 1: write it, test it, say time and memory cost |
| 27 to 40 | Stage 2 with its tests |
| 40 to 53 | Stage 3 with its tests |
| 53 to 60 | Run all tests, clean names, sum up |

If stage 1 does not run at minute 20, make it smaller. Never start a new stage while a test is red.

**Ask about seven things:** limits, bad input, borders, ties, time, failure, threads.

**Keep stage 1 easy to change:**

- Hide the data behind methods.
- Pass the clock in.
- Do each kind of change in one place only.
- Write positive conditions: `== HEALTHY`, not `!= EMPTY`.
- Store raw events and calculate the answer from them.
- Check everything first, then change everything.
- Use whole cents and whole time units.

**Test:** empty, one item, equal items, time at the border, a late event, a double event. Then compare with a slow and simple version on random input with a fixed seed.

| Moment | Sentence |
|---|---|
| Choice | "I see two ways. The simple one is enough for this size." |
| Border | "I treat the end time as not included. Is that right for you?" |
| Bug | "I expected 5 and got 4. I will check the remove function first." |
| New rule | "This changes two places: the entry and the remove function." |
| Stuck | "I am not sure about this part. Let me try a small example by hand." |

**If the task is a bug or messy data (Chapter 20):**

- Run the tests. See the bug, make the input small, say one guess, test it, fix the cause, add the small case as a test.
- Never guess a value and never drop a row in silence. Report line and reason.
- A retry needs five words: status, safe repeat, jitter, `Retry-After`, deadline.

### Python tools {.fresh}

| You need | Tool | Remember |
|---|---|---|
| A value or a default | `d.get(k, 0)`, `d.pop(k, None)` | No `KeyError` |
| Order of use (LRU) | `OrderedDict` | `move_to_end`, `popitem(last=False)` |
| Lists per key, counts | `defaultdict(list)`, `Counter` | `most_common(3)` |
| A queue, the last n | `deque`, `deque(maxlen=n)` | `popleft` is O(1), `list.pop(0)` is O(n) |
| The smallest item | `heapq` | Push and pop O(log n), look with `heap[0]` |
| A place in a sorted list | `bisect` | `insort` finds fast but inserts in O(n) |
| Small records | `@dataclass` | `replace` makes a changed copy |
| Check and change together | `threading.Lock` | One lock around the whole step |
| Time that never goes back | `time.monotonic` | Use wall time only for saved data |

Neighbours, runs and slices:

```{.python include="code/ch19/test_ch19_tools.py" region="itertools" caption=""}
```

Your own `with` block:

```{.python include="code/ch19/test_ch19_tools.py" region="context" caption=""}
```

Many waiting calls, with a limit:

```{.python include="code/ch19/test_ch19_tools.py" region="asyncio" caption=""}
```

## Sheet 3: Algorithm patterns

*Chapter 19b.*

<div class="tight">

| Words in the story | Pattern | Usual cost |
|---|---|---|
| "how often", "in common", "same letters" | Count with a dict or set | O(n) |
| "longest or shortest run with ..." | Sliding window | O(n) |
| "bookings", "overlap", "free time" | Sort, then sweep | O(n log n) |
| "accept as many as possible" | Greedy: sort by end | O(n log n) |
| "lowest limit that still works" | Binary search on the answer | O(n log m) |
| "bits", "AND", "OR" | Bit by bit, highest bit first | O(bits × n log n) |
| "next higher", "nested", "matching" | Stack | O(n) |
| "fewest steps", "reachable", "area" | BFS (queue) or DFS (stack) | O(nodes + edges) |
| "cheapest way" | Dijkstra (heap) | O(edges × log edges) |
| "cheapest, at most k changes" | Round by round | O(rounds × edges) |
| "must run before", "depends on" | Topological order | O(nodes + edges) |
| "top ten", "k-th largest" | Heap with k items | O(n log k) |
| "median of a stream" | Two heaps | O(log n) for each value |
| "belongs together", "same person" | Union-find | Almost O(n) |
| "yes-no tree", "last common" | Recursion on a tree | O(n) |
| "all ways", "every combination" | Backtracking | O(2ⁿ) in the worst case |
| "fewest pieces", "how similar" | Dynamic programming | Size of the table |
| "in a row, sums to x" | Prefix sums with a dict | O(n) |
| "starts with", "while typing" | Trie, or a sorted list | Length of the prefix |

| Input size n | Cost that is fine | Typical tool |
|---|---|---|
| up to 20 | O(2ⁿ) | Try all subsets |
| up to 3,000 | O(n²) | Two loops, a table |
| up to 1 million | O(n log n) | Sort, heap |
| up to 100 million | O(n) | One pass, as a stream (10 seconds or more) |
| sorted, or a range of answers | O(log n) | Binary search |

</div>

**Order in the round:** retell and ask, slow solution in words, pattern, code, dry run by hand, cost, follow-up.

**When you are stuck:** What is calculated twice? Does sorting help? What must I look up fast? Which facts must be in the state?

**Classic traps:**

- Mark a node when it enters the queue, not when it leaves.
- A window for a sum fails with negative numbers. Use prefix sums.
- Binary search needs this sentence: "If x works, everything above x works too."
- Many machines: first add up each key on one machine. Only then merge the local top tens.

## Sheet 4: AI coding round

*Chapter 21. For the vendor formats see Chapter 8.*

There are two different rounds. In one you code an AI feature, often without help. In the other you code with an AI tool. Ask in writing which one you get, which tool, and if you need your own key.

**With an AI tool:** plan without it, choose the tests yourself, ask for one small part, read every line, run it, save it. After two failed tries, read the code and fix it yourself.

**Look for this in generated code:**

- It stops too early or never. Try the empty page and the last page.
- It hides errors, for example with `except: pass`.
- It is slow on big input, or uses an old or invented API name.
- It has no timeout and no limit.
- It adds things that you did not ask for, or changes a test to pass.

**Rules for a tool loop:**

1. Put the model behind a small interface. Test with a strict fake.
2. The message with the calls comes first, then all results.
3. Every call gets one result with the same id, also when it failed.
4. Give the model an error text that it can act on. Keep all other errors in the log.
5. Reads may run in parallel. Writes run in order.
6. Limit steps, money and time.
7. Look at the stop reason first. If a reply was cut, run none of its calls.

| Symptom | Cause |
|---|---|
| Two calls, the same number twice | Results stored by tool name, not by call id |
| Error 400 as soon as a tool is used | Result stands before the call |
| Error 400 only sometimes | History was cut between a call and its result |
| Valid JSON, but items are missing | Answer hit the output limit, then code "repaired" it |
| One user blocks all | A blocking call inside `async def` |

::: say
"I put the model behind a small interface, so I can test the logic with a fake. How well the real model answers is another question. For that I would build an eval."
:::

## Sheet 5: LLM numbers and words

*Chapter 5. Cost and speed: Chapter 10.*

| Word | Short meaning |
|---|---|
| Token | A small piece of text. You pay per token |
| Context window | Everything that fits into one request. Today about 1 million tokens for large models |
| Prefill | The model reads the input, all tokens in parallel |
| Decode | The model writes, one token after the other. This is the slow part |
| TTFT | Time to first token: network, queue, prefill and thinking |
| KV cache | Stored keys and values of earlier tokens. Saves work, costs memory |
| Prompt cache | The vendor reuses an identical prompt start at a lower price |
| Batching | Many requests share one step of the GPU |
| Quantisation | Fewer bits per weight. Less memory, a small quality risk |
| Knowledge cutoff | Last date of the training data |

**Formulas to say aloud:**

- **Total time** = TTFT + (output tokens − 1) × time per token. Example: 0.6 + 399 × 0.02 = 8.58 seconds.
- **Cost** = new input × input price + cached input × cache price + output × output price (all in tokens). Thinking counts as output. A cache write can cost extra.
- **KV cache per token** = 2 × layers × key-value heads × head size × bytes per number. Example with 16-bit numbers (2 bytes): 2 × 80 × 8 × 128 × 2 = 0.33 MB. For 32 users with 8,000 tokens each: 84 GB.
- **Weights** = parameters × bytes. 70 billion with 8 bits are 70 GB.
- **Requests in progress** = arrivals per second × seconds per request. Example: 3.47 × 31 = 108.

**Good to know:**

- One page of text is about 500 words, or 700 to 900 tokens. German and Arabic often need more tokens than English.
- An agent sends its history again in every step. In the example of Chapter 10, 57,000 input tokens go out, but only 5,800 are new. So a stable prompt start and a cache save most of the input cost.
- Output costs about five times as much as input. For speed, first cut the output.
- An answer cache gives a stored answer for the same question. It moves the average first. It helps p95 only when about 95% or more of the requests hit it.
- Temperature 0 does not promise equal answers. Some current models do not accept the setting.

**Prices:** see the table in Chapter 10, read on 23 December 2026. Look them up again on the day before.

## Sheet 6: RAG

*Chapter 7. For access rights see Chapters 12 and 13.*

**The pipeline:** read files with their rights, parse, cut into chunks, add title and date, embed and index. Then for each question: filter by rights, search by words and by meaning, join, rerank, answer with sources, check.

| Choice | Start with | Change it when |
|---|---|---|
| Tool | RAG for passages with sources | A count needs SQL. A live status needs an API. "List all" needs every page |
| Chunks | Cut at headings, title path on top | No headings: fixed size with overlap |
| Search | Words and vectors, joined with RRF | A test shows that one of them adds nothing |
| Index | Exact scan | Too slow: HNSW, or IVF with compressed vectors |
| Rerank | Without | Right chunk is in the first 100, but not on top |

**Numbers:**

- **Vector memory** = rows × dimensions × 4 bytes. 10 million × 768 × 4 = 30.7 GB. 50 million: 153.6 GB.
- **RRF** = sum of 1 / (60 + rank). Second in both lists beats first in only one.
- **Recall@k** = found good chunks in the first k / all good chunks. This is the main number for the search.
- **Faithfulness** = claims with support in the sources / all claims. A faithful answer can still be wrong, if the source is old.

**Answers are wrong?** Follow the evidence: documents, parsed text, chunk, search result, ranking, prompt. The first step that lost it is the reason.

| Symptom | First idea |
|---|---|
| Part numbers fail | Add keyword search |
| Right document, wrong year | Old versions in the index |
| Tables are wrong | Look at the parsed text |
| Admin gets the answer, user does not | The filter runs after the search |
| Worse after an update | Mixed vectors of two models, or a failed sync |

**Against invented answers:** find the right text, allow "not found", force sources. Check sources and numbers in code. Let a person decide on risky topics. Never promise zero.

::: say
"I measure two things. Did we find the right passage? Is the answer true to it?"
:::

## Sheet 7: Agents, tools, MCP

*Chapter 8. For attacks on agents see Chapter 13.*

**Workflow or agent?** In a workflow, code decides the path. In an agent, the model does. Start with a workflow. Use an agent when three things are true. The steps differ from case to case, the result can be checked, and an error is cheap.

**Why:** 10 steps that are each right in 95% of cases give 60% right runs. 20 steps give 36%.

| Normal code | Model |
|---|---|
| Sums, dates, limits, rights, look-ups, order of fixed steps | Free text, fuzzy categories, drafts, which source could help next |

**A safe loop**

- The model asks. Your code checks, runs and logs.
- Limit steps, money and time. Stop when the same call repeats.
- Every call gets one result with the same id.
- A timeout means "I do not know". Check before you repeat a write.
- Save each run as a trace.

**A good tool** does one whole task and has a clear name. Its text says when to use it and when not. It returns little, and its errors say what to do next. The customer ID comes from the login, never from the model.

**Writes:** an idempotency key for each action. A person approves what is hard to undo, and sees the exact values. If one value changes, ask again.

**Long jobs:** job ID at once, small steps, save after each step, skip what is done, repeat safely.

**Memory:** exact facts go into a database, with source and date. The newest statement wins. Test corrections, not only recall.

**Many agents** only for independent parts, a clean context or separate rights.

| MCP word | Meaning |
|---|---|
| Host, client, server | The AI app. Its connector. The program that offers one system |
| Tool, resource, prompt | A function. Data to read. A text template |
| stdio, Streamable HTTP | Local program. Remote server |
| Version 2026-07-28 (current in December 2026) | No handshake and no sessions any more |
| Token passthrough | Forbidden: the server must not send the user's token on |

Without a standard, 4 apps and 6 systems need up to 24 connections. With MCP it is 10 parts. MCP is a plug, not a security system. A2A connects an agent to another agent.

## Sheet 8: Evaluation

*Chapter 9. For retrieval metrics see Chapter 7.*

**Order:** read about 100 real outputs, name and count the failures, build cases, choose graders, set the gate, watch live samples.

| You measure | Use |
|---|---|
| Sorting, triage | Precision, recall and the cost of each mistake |
| Field extraction | Right fields **and** fully right documents |
| RAG | Search: recall@k. Answer: right, supported, says "not found" |
| Agent | Final state, forbidden actions, steps, cost per solved task |
| Business | Solved without a second contact, people's corrections |

**Graders:** use the cheapest one that can really decide. First code, then an LLM judge, then people. A judge gets one yes-or-no question and gives the reason first. Check it against human labels.

**Formulas** (example: 20 real failures, the judge finds 16 and gives 6 false alarms in 80 good replies)

- **Recall** = found failures / all failures = 16 / 20 = 80%.
- **Specificity** = good replies left alone / all good replies = 74 / 80 = 92.5%.
- **Precision** = real alarms / all alarms = 16 / 22 = 73%.
- **Kappa** = (agreement − luck) / (1 − luck) = 0.70. 1 is perfect, 0 is luck.
- **pass^k:** all k tries work. 0.9 to the power of 5 = 59%. **pass@k:** at least one try works.
- **Rule of three:** no failure in n cases still allows a failure rate of about 3 / n (one-sided, 95%).

| Cases | 90% pass: true rate is probably | Difference that you usually see |
|---|---|---|
| 20 | 70% to 97% | Not even 12 points |
| 100 | 83% to 94% | 10 points |
| 200 | 85% to 93% | 7 points |
| 1,000 | 88% to 92% | 3 points |

The middle column is a two-sided 95% range. The last one compares two versions on the same cases, when 12% of the cases change. "Usually" means in 80 of 100 tries.

**How many cases?** 20 to 50 to find big problems. 200 or more for a release. 299 without one failure to show "under 1%". Keep test cases apart from the cases you tune on.

**The gate blocks a release when:** a critical case fails, the rate is too low, something that worked is broken, or a case disappeared.

**Live:** a random sample gives the rate. A suspicious sample gives ideas. Never mix them.

::: say
"I say every rate with its size. 90% of 20 and 90% of 1,000 are different facts."
:::

## Sheet 9: Prompt, RAG, fine-tuning or normal code

*Chapters 6, 7 and 10. For "when not to use a language model" see Chapter 15.*

Ask one question first: **what is missing?**

| What is missing or needed | Use |
|---|---|
| A fixed rule, exact math, a limit, a right | Normal code |
| Numbers from tables | SQL and a report |
| Fixed labels, thousands of labelled cases | A classic classifier |
| A prediction from many clean rows | Classic machine learning |
| The model does not know what you want | A better prompt, with rules and examples |
| The shape of the answer must be fixed | Structured output with a schema |
| Private or fresh facts, with a source | RAG, or the text in the prompt |
| Live data or an action | A tool |
| Style is not stable, and examples do not help | Fine-tuning |
| A large model works, but costs too much | Fine-tune a small one for this one task |

**Say it in this order:** prompt first, then retrieval or tools for facts, and fine-tuning last. The methods work together: tuned style and RAG for the facts. Never say "never fine-tune". Say how you would test it.

**Why not fine-tune on the company's documents?** The model learns new facts slowly and invents more. It gives no source, ignores user rights, and is outdated after the next change.

**Before you promise fine-tuning, check five things.** A tested prompt with examples is not enough. You have clean examples. You have a separate test set. Somebody owns the next training. The tuned small model is cheaper than a new prompt on a newer model. Then check that the vendor still offers fine-tuning.

**RAG or everything in the prompt?** Small, stable text and many questions in a short time: the full prompt with a cache. Large text, many changes or different rights: RAG.

**Structured output** promises the shape, not the truth. Check values, sums and quotes in code. The model may repair its own mistakes, never the mistakes of the document.

**Hosted or self-hosted?** Hosted is the normal start. Good reasons for your own GPUs: data that cannot leave, no internet, your own weights, or high and steady traffic. You also need a team.

::: say
"I ask what is missing: knowledge, a skill or behaviour. For facts I use retrieval. For behaviour I start with the prompt. I let the test set decide, and I compare the cost per solved task."
:::

## Sheet 10: System design method

*Chapter 24.*

| Step | Minutes | You say or draw (round of 60 minutes) |
|---|---|---|
| 1. Clarify | 10 | Customer, user, goal, volume, worst mistake |
| 2. Estimate | 5 | Requests, tokens, storage, cost |
| 3. Simple path | 8 | One request in five boxes |
| 4. Data path | 7 | Sources, keys, freshness, rights, deletion |
| 5. Model path | 7 | What the model does, what code does |
| 6. Evaluation | 7 | Test set, pass level, live checks |
| 7. Security | 3 | Who asks? What is the worst it can do? |
| 8. Failures | 4 | What breaks, how you notice, what the user sees |
| 9. Scale, rollout | 6 | First bottleneck, first four weeks |
| 10. Summary | 3 | Goal, design, main risk, next step |

**Parts of most systems:** entry with login and limits, app with state, search, model gateway, tool gateway, logs and tests.

**Formulas**

- Requests per second = requests per day / 86,400 × peak factor. 1 million a day is 11.6 per second on average, before the peak factor.
- In progress = requests per second × seconds per request. 200,000 a day, peak 5, 8 seconds: 93 open.
- Storage = items × bytes × copies.
- 99.9% available means 43 minutes down in 30 days.

Finish every estimate with "so that means ...".

| Choice | Take the first when | Take the second when |
|---|---|---|
| Workflow or agent | You can list the steps | The path differs each time |
| Live look-up or copy | Few records, must be fresh | Search over many records |
| Answer now or as a job | A person waits | It takes more than about 30 seconds |
| One model or a mix | Low volume, first version | High volume and good tests |

**Strong details:** the model proposes and code decides about money, rights and limits. Every action has a key. Queues are short, and the "no" comes early. Never add up the p95 values of single steps.

::: say
"I choose A, because you said that yesterday's data is fine. If that changes to minutes, I would switch to B."
:::

## Sheet 11: Decomposition method

*Chapter 23.*

| Word | Steps (round of 60 minutes) | Minutes |
|---|---|---|
| **Ask** | Repeat the problem. Goal, people, one metric with today's value. Data: owner, age, problems | 20 |
| **Break** | Sub-problems and their order | 8 |
| **Build** | Thin first version, numbers, proof | 24 |
| **Close** | Risks, rollout, 60-second summary | 8 |

**Six questions that fit almost every case:**

1. What does the main word mean here?
2. What is the number today, and what would make you happy?
3. Who does this work now? Can I follow one real case?
4. What have you already tried?
5. Which data can we use in week one, and who must agree?
6. What is the worst mistake that the system could make?

**Cut** by time, by type or by access. The parts must cover all and not overlap.

**Order:** high value and low risk first. But test first what can kill the project, often the access to data.

**First version:** one flow, few people, 2 to 4 weeks. A person decides at first. It must change what one person does on Monday morning.

**AI or not:** use a query or a rule where it is enough. Say clearly where a model helps.

**Proof:** baseline, fair comparison, one guardrail that must not get worse.

**Two quick estimates:** say the formula, the round numbers and the meaning. One person works about 130 hours a month. Example: 400,000 emails a month at 2 minutes are 13,333 hours a month, so about 103 people.

**When they say "you decide":** what I assume, why, and what changes if it is wrong.

**When they change the problem:** what stays, what changes, what I decide now.

::: {.say title="60-second summary"}
"The problem is ... Today the number is ..., the target is ... I found that ... So the first version does ... for ... people. We prove it with ... The main risk is ... My next step is ..."
:::

**Usual mistakes:** solution first, twenty questions, no baseline, only happy cases, five options and no choice.

## Sheet 12: Ten discovery questions

*Chapter 15. It has 25 questions and a full dialogue.*

| Question | Why you ask it |
|---|---|
| 1. What should be different in six months? | You get a result, not a feature |
| 2. Which number would show success, and what is it today? | You get the metric and the baseline |
| 3. Why now? Is a date or a budget already promised? | You learn the pressure |
| 4. Can you walk me through the last real case? | Real steps, not the official process |
| 5. How often does it happen, and how long does each step take and wait? | Volume decides the value. Waiting is often bigger than working |
| 6. Can I see twenty real examples, also bad ones? | You check on day one if it can work |
| 7. Where does the data live, who owns it, and what may not leave? | Access is often the longest wait |
| 8. What is the worst thing that a wrong answer can cause? | It decides if a person must check |
| 9. Who uses it every day, and who must approve it? | Security, legal and works council go into the plan |
| 10. What would make you stop the project? | You get honest exit rules |

| Minutes | First call |
|---|---|
| 0 to 15 | Who you are, the goal of the call, their goal and why now |
| 15 to 35 | One real case from last week, step by step |
| 35 to 45 | Data, systems, rules, people |
| 45 to 60 | Say it back, then the next step |

**Three rules:** ask about the past, not about opinions. Ask for real examples. Watch people work.

**Close every call** with a name and a day for each next step.

**Value of a tool** = saved time − review time − cost of new mistakes, times real adoption, minus running cost. Count from the project start. Change the two weakest numbers and look again.

**The scope page needs** a problem with a number and a goal with a date. It also needs an "out of scope" line, yes-or-no acceptance criteria and a named owner.

::: say
"I do not know yet, and I do not want to guess. I will test it until Thursday. On Friday you get a date from me with a range."
:::

## Sheet 13: Enterprise words

*Data: Chapter 11. Cloud and login: Chapter 12. Operations: Chapter 14.*

| Word | In one line |
|---|---|
| SSO, IdP | One login for all apps. The identity provider is the system that does it, such as Okta or Entra ID |
| OAuth 2 | Gives an app limited access to an API, with a token |
| OIDC | Adds login to OAuth 2 |
| SAML | Older login standard with XML documents |
| SCIM | Creates, changes and closes accounts automatically |
| JWT | A token with header, claims and signature. Anyone can read it |
| On-behalf-of | Your API swaps the user's token for a new one for the next system. It still names the user |
| Workload identity | The platform proves who the program is. No stored key |
| VPC, subnet | Private network in a cloud, and a part of it |
| Private endpoint | A service gets a private address in your network. On AWS: PrivateLink |
| NAT gateway | Private machines can call out. Nobody can start a call in |
| Egress control | Rules for traffic that goes out |
| TLS inspection | A company proxy opens encrypted traffic. Your container needs the company's CA file |
| ERP, CRM | System for orders and money, often SAP. System for customer contact |
| System of record | The one place where a value is officially correct |
| CDC | Reads the database's change log: every insert, update and delete |
| Webhook | The source calls you when something happens |
| Idempotent | Doing it twice has the same effect as doing it once |
| Inbox, outbox | Table that refuses double events. Table that saves message and change together |
| At least once | Never lost, but it can come twice |
| DLQ | Dead-letter queue: messages that failed too often wait here for a person |
| Watermark | The highest change time that your sync has seen |
| SLI, SLO, error budget | The number, its target, and the part that may fail |
| Circuit breaker | After many failures, stop calling for some time |
| Runbook | Short guide for one alarm |

**Check a token:** signature, fixed algorithm, issuer, audience, time, small clock skew, scope.

**It works on my laptop, but not there:** test from inside the container: name, port, certificate, HTTP, login. The first broken layer tells you which team to call.

## Sheet 14: Security and law

*Chapter 13. State of 23 December 2026. This is not legal advice. Say: "I will ask your legal team."*

**Security in six lines**

1. Assume that the model will be fooled. Limit what it can do on that day.
2. Private data, untrusted text and a way out: remove one of the three.
3. Rights come from the login. Filter before the search ranks.
4. Hard rules are code: rights, limits, approvals. Filters and prompts are soft layers.
5. No secret in a prompt, a log or Git.
6. Name the OWASP Top 10 for LLM applications, edition 2026. Prompt injection is number 1, excessive agency number 3.

<div class="tight">

| GDPR | What to remember |
|---|---|
| Roles | Controller: usually the customer. Processor: usually you. Sub-processor: often the model vendor |
| Contract | DPA before any data. A new vendor needs a permission or a notice |
| Design | Purpose limit, less data, deletion date for every copy |
| Article 9 | Health, religion and similar data have extra protection |
| Article 22 | No strong decision by a machine alone. Exceptions exist |
| A person's request | The controller has one month to answer |
| Data breach | You, as processor, tell the customer without delay. The customer tells the authority within 72 hours, unless a risk to people is unlikely |
| Outside the EU | Adequacy decision or standard contractual clauses |

| EU AI Act | What applies |
|---|---|
| 2 Feb 2025 | Forbidden practices, AI literacy |
| 2 Aug 2025 | Duties for makers of general-purpose models |
| 2 Aug 2026 | Most other rules: people must know that they talk to AI |
| 2 Dec 2026 | New bans: AI sexual images without consent, child abuse images |
| 2 Dec 2027 | High-risk uses in Annex III, such as hiring and credit |
| 2 Aug 2028 | High-risk AI in regulated products (Annex I) |

</div>

The last three dates come from the change of July 2026, Regulation (EU) 2026/1744. Older texts still say 2 August 2026 for Annex III and 2 August 2027 for products.

**Germany:** talk to the works council in week 1 (section 87(1) no. 6 BetrVG). It is enough that a tool *can* monitor people. C5 is the cloud security catalogue of the BSI.

**Other names:** DORA is EU law on IT risk in finance, in use since 17 January 2025. NIS2 asks for an early warning in 24 hours and a report in 72 hours. HIPAA is US health law and needs a BAA first. SOC 2 is an auditor's report, ISO 27001 a certificate.

**Vendor questions** (training, storage, region): say what you know, what you must check, and by when.

## Sheet 15: Difficult conversations

*Chapter 16.*

**Six steps for every hard talk:** listen, name it, facts, impact, options, next step. If you bring the bad news yourself, say it first. Then stop and listen.

| Situation | Sentence |
|---|---|
| 1. Bad news | "I have bad news, and I want to tell you directly. The new date is 22 February." |
| 2. Your mistake | "This was our mistake. Here is what we change." |
| 3. An angry customer | "I can hear that this caused real trouble. What is the most urgent thing for you right now?" |
| 4. A clear no | "We cannot do this. What we can do is ..." |
| 5. Pressure for a promise | "I do not want to give you a date that I cannot keep." |
| 6. You do not know | "I do not know yet. I will find out by Thursday." |
| 7. "Why not 100%?" | "How do you catch mistakes today, and which mistake would be the worst?" |
| 8. You disagree | "I see it differently. May I explain why?" |
| 9. Many small wishes | "Each one is about two days. What could wait instead?" |
| 10. End of the talk | "Let me repeat the next steps." |

**A good no has four parts:** why the wish makes sense, a clear no, one reason, another way to the same goal.

**Translate for the person:**

| Person | Talk about |
|---|---|
| Executive | Money, risk, date, decision |
| Engineer | How it works and how it fails, with logs |
| End user | Their day, and who is responsible for a mistake |
| Lawyer | Which data, which purpose, who decides |

**Turn a rate into a normal day:** "3% wrong is 30 of 1,000 questions."

**Do not:** say "calm down", blame the users, explain the cause too early, use a soft no, or ask for another person's login.

**Buy time:** "Good question. Give me a moment to think." Count to five before you fill a silence.

End every talk with a name, a task and a date. Then write it down.

## Sheet 16: Eight stories

*Chapter 26*

| Story | It must contain | Use it for |
|---|---|---|
| 1. The big project | Real users, your part, a hard decision, a number | Most complex project |
| 2. The unclear wish | What they asked, what they needed, how you found out | Unclear requirements, little data |
| 3. The failure | Your own mistake, the damage, a change that stayed | Failure, bad news |
| 4. The disagreement | The other person's good argument, how it was decided | Conflict, difficult person |
| 5. The no | Who asked, why it was a bad idea, what you offered | No to an executive, trade-off |
| 6. The change of mind | What you believed, what proved you wrong, the price | A decision you took back |
| 7. The new ground | A field you did not know, or nobody's job | Learning fast, leading without a title |
| 8. The hard moment | Feedback, a conflict or a value. A feeling | Feedback, values |

Write one key word next to each story.

**Form:** situation, task, action, result, learning. The action is the longest part.

- Say "I" for your part and "we" for the team's goal.
- Give one number, before and after. If you did not measure, say so.
- Show one decision and its price.
- End with a habit: "Since then I ..."
- Remember five points, not sentences.

**Project deep dive:** 90 seconds, then stop and let them choose. Start with the user, not with the database. Be ready for these questions:

- Why an LLM, and what was the baseline?
- How did you evaluate it? Is the test set large enough?
- What breaks first at 10 times the use?
- What went wrong, and how did you notice?
- Who was against it, and what was their reason?

**Values round:** their view in your own words, one point where you agree, one doubt, one thing that you do not know. Name one feeling. Never invent a story, a number or a feeling.

::: say
"I have two examples. One with a customer, one with a colleague. Which is more useful?"
:::

## Sheet 17: Questions to ask them

*Chapters 4 and 26.*

Always have three. Choose questions whose answer would change your decision.

**The work**

- What did the last FDE project look like in week one and in week ten?
- Which project did not work, and what did you change after it?
- How much code from a customer project goes back into the product?
- Who decides that a customer wish is too special to build?

**The team**

- Who helps me when I am stuck at a customer at eight in the evening?
- What do your best engineers in this team do differently?
- What would I have to show after six months, so that you say it was a good choice?

**Quality and customers**

- How do you decide that a system is good enough to go live?
- Tell me about a time when you told a customer not to use AI.
- Who takes care of the system when the project ends?

**The company**

- What is the hardest part of this job that the job post does not say?
- Is there anything in my answers that worries you? I would like to answer it now.

| You talk to | Best questions |
|---|---|
| Recruiter | Rounds, level, coding hours, travel, tools, salary range |
| Hiring manager | Last project, first six months, how success is measured |
| Engineer | Code that goes back, help when stuck, a project that failed |
| Executive | What the company disagrees about, the hardest part of the job |

**The evening before**

1. Read the sheet for the round and your page in Chapter 27.
2. Say your 60 seconds and one story aloud.
3. Test camera, microphone, editor and drawing tool.
4. Put paper, a pen and your three questions on the table.
5. Check prices, laws and company facts that you want to use.
6. Stop early and sleep.

## Sheet 18: SQL and data round

*Chapter 22.*

**Six steps:** say the grain of each table. Ask what the words mean. Say the grain of the result. Build with one CTE per step. Test with tiny data. Say the limits.

| Trap | What to remember |
|---|---|
| A join copies rows (fan-out) | Reduce each table to the right grain before you join. Compare the row count before and after |
| NULL | `NULL <> 'x'` is unknown, so `WHERE` drops the row |
| `NOT IN` with a NULL in the list | Returns no rows. Use `NOT EXISTS` |
| `sum`, `avg`, `count(column)` | They skip NULL. `count(*)` counts rows. A `sum` over no rows is NULL, not 0 |
| `WHERE` or `HAVING` | `WHERE` filters rows before the grouping, `HAVING` filters groups after it |
| Top n per group | `row_number`: exactly n rows, add a second sort column. `rank`: ties stay in. `dense_rank`: the n highest values |
| Window function in `WHERE` | Not allowed. Put it into a CTE and filter outside |
| Running total | By default, two rows with the same day get the same sum. Sort by a unique column too |
| Integer division | In PostgreSQL, `4 / 10` is 0. Change the type first |
| Time | Start included, end not included. Agree on the time zone and use its full name |
| Rates | Show the number of rows next to each rate |
| Percentiles | Never take the average of p95 values. Use the raw values |

**Tiny test data:** three to five rows with a duplicate, a NULL and a customer with nothing.

**Slow query:** read the plan with `EXPLAIN ANALYZE` (it really runs the query), change one thing, measure again, check that the result is the same. In an index, the column with `=` comes first, then the range. An index on `created_at` does not help `date(created_at) = ...`, so write a range.

**Data analysis:** first count duplicates, gaps and empty values, and say what you found. For capacity look at the peak and its trend, not at the average. End with a decision, how sure you are, and the next step.

::: say
"Before I write, let me check the grain. Orders has one row per order. Returns has one row per returned parcel, so one order can have many."
:::

</div>
