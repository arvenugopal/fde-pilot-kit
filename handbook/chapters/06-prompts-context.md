# Prompts, context and structured output

After this chapter you can write a prompt that a team can run in production. You can get data back in a fixed format and check it in code. You can also decide what goes into the model's limited input, and handle a document that does not fit. The last part prepares you for an interview round where the prompt is all you hand in.

::: {.added title="Start here"}
**In plain words:** This chapter teaches you to write prompts that a team can run every day, and to get answers back in a fixed format. It also shows what to cut when the text does not fit the model.

**Time:** about 30 minutes to read and 20 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch06
python3 ch06_context_demo.py
python3 -m pytest -q test_ch06_practice.py
```

**You should see:**

```text
budget               2500     1000      600
used                 1638      999      595
rules                full     full     full
search_results       full     full      cut
history              full      cut  dropped
old_summary          full  dropped  dropped
```

The full expected output is in `out_ch06_context.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Guardrails and prompt versioning" in this edition.
:::

## The parts of a good prompt

A model call has two kinds of text. Your own instructions come from the developer. The other text comes from users, documents and tools. Each API has a special place for your instructions:

| API | Your instructions | Text of the user |
|---|---|---|
| Claude, Messages | `system` | message with role `user` |
| OpenAI, Responses | first message with role `developer` | message with role `user` |
| Gemini, Interactions | `system_instruction` | `input` |

OpenAI's guide says that developer messages have priority over user messages [S2]. This is a trained habit of the model, not a hard wall (see Chapter 13).

A production prompt has seven parts. You do not always need all of them, but check each one.

| Part | Question it answers |
|---|---|
| Role | Who are you, for whom do you work, who reads the result? |
| Task | What is the one job? |
| Context | Which facts may you use? |
| Rules with reasons | What must hold, and why? |
| Examples | What does a good result look like in hard cases? |
| Output format | Which fields, which length, which language? |
| When unsure | What do you do if a fact is missing? |

The last part is easy to forget. Without it, the model has only one way to finish the job: it must answer.

### Before and after

The company in these examples is invented. Velotal sells bicycles online. A person checks each reply before it goes out. This is the first prompt:

```{.text include="code/ch06/prompts/reply_v1.txt" caption="reply_v1.txt"}
```

It works in a demo. In real use it fails in ways you can predict. It promises refunds that nobody approved, and it guesses when a fact is missing. It also writes 200 words, and no program can read the result. Here is the second version:

```{.text include="code/ch06/prompts/reply_v2.txt" caption="reply_v2.txt"}
```

What changed, and why does it help?

- **Rules have reasons.** "Most customers read our mails on a phone" lets the model handle cases that no rule names. Anthropic's guide gives the same advice [S1].
- **Rules can be tested.** "At most 80 words" is a check in code. "Be short" is not.
- **There is an honest way out.** `needs_human` turns a guess into a normal result.
- **The second example shows the hard case.** The first one only shows the format.
- **The fixed text comes first, the changing text last.** This makes prompt caching work. The provider can then reuse the first part at a lower price (see Chapter 10).

::: mistake
Fixing each bug with one more line in capital letters: "NEVER do X!!!". After 30 such lines, some rules fight each other. Say what the model should do, give the reason, and delete rules that no test needs.
:::

### Keep instructions and data apart

A mail can contain the text `{{policy}}`. It can also contain `</mail>` and then a false rule. Two small functions keep your structure clean:

```{.python include="code/ch06/ch06_template.py" region="template"}
```

`render` replaces all slots in one pass, so a slot inside a mail stays plain text. It also stops if a slot has no value. A silent empty `<policy>` is a common cause of invented answers.

```{.python include="code/ch06/test_ch06_code.py" region="test_template"}
```

XML-style tags are a good default. Anthropic, OpenAI and Google all describe them as a way to mark parts of a prompt [S1, S2, S3]. Google adds a useful tip: choose tags or Markdown headings, and do not mix them [S3].

Tags make the prompt clear. They do not stop an attack. **Prompt injection** means that text in the data gives the model new orders. Chapter 13 shows the real defence: limit what the system can do.

### Examples

Examples are one of the best tools for format and for edge cases. This is called few-shot prompting. Anthropic advises 3 to 5 examples [S1]. Google recommends a few and warns that too many make the model copy them too closely [S3].

- Show the cases where people disagree, not the easy ones.
- Mix the labels. If three of three examples say "delivery", the model learns "delivery".
- Use the same format in each example, down to the line breaks.
- Never use a test case as an example. Then your test only shows that the model can copy.
- Check the examples in code. A wrong example teaches the mistake.

### Reasoning and effort

An old tip was to write "think step by step". Current reasoning models think before they answer. You control how much with a setting:

| | Setting | Values | Default |
|---|---|---|---|
| Claude | `output_config.effort` | `low` to `max` | `medium`, Fable 5.2 `high` |
| OpenAI | `reasoning.effort` | `none` to `max`, by model | `medium` |
| Gemini | `thinking_level` in `generation_config` | `minimal` to `high`, by model. The SDK also has `xhigh` | Argon and 3.8 Flash `medium`, 3.5 Flash-Lite `minimal` |

The table shows what we could check in December 2026 [S4, S5, S6]. Google's page did not list the newest model, `gemini-helium`. Four things to know:

- **Thinking costs money and counts as output.** In all three APIs it also uses up your output limit. This is `max_tokens` on Claude and `max_output_tokens` on OpenAI and Gemini [S4, S5, S6]. OpenAI advises to leave at least 25,000 tokens free when you start [S5]. If the limit is too low, you pay and get no answer.
- **Effort is a signal, not a budget.** Test two or three levels on your own cases. Sorting mails often works on `low`. A contract analysis may need more.
- **Give goals, not a script.** Anthropic's guide prefers general advice to a fixed list of thinking steps [S1]. Google says that you usually do not need to ask for the steps in the output [S3].
- **Ask for evidence, not for thoughts.** A field `quote` before the field `label` is useful. A person can check it, and it comes before the decision.

Older books tell you to set `temperature` to 0. Several current models refuse this setting or ignore it [S7, S3]. Stable results come from clear rules and tests.

### Long documents

Put long documents first and the question after them. Anthropic reports up to 30% better answers in its tests when the question comes at the end [S1]. Google also puts data first and the question last [S3]. OpenAI puts the documents near the end of the developer message, after the rules [S2]. In all three cases, the user's question comes after the documents.

Why does the place matter? A 2023 study is called "Lost in the Middle". Models used facts at the start or the end of a long input best. Facts in the middle were often missed [S10]. The study used older models, so test this with your own documents.

And the fixed text for the cache? Both rules fit together. The fixed rules go into the system or developer message. The long document and then the question go into the user message.

Two more habits help. Give each document an ID, a title and a date. And ask for the exact quotes first, then for the answer.

## Prompts are code

A prompt decides what your product does. So treat it like code.

- **It lives in Git**, in its own file, and each change gets a review. OpenAI's guide also says to keep production prompts in the application code [S2].
- **It has a version**, and each log line stores this version with the model name.
- **It has tests**, and a change cannot go live if an important test fails.
- **It goes live in steps** with a quick way back. Chapter 14 shows the canary, the A/B test and the rollback.

A small test runner:

```{.python include="code/ch06/ch06_run_cases.py" region="runner"}
```

`must_pass` marks the cases that may never break, for example "do not promise a refund". `unstable` is important too. A case that passes two times of three is not a pass. Chapter 9 explains graders, sample sizes and judges.

::: {.reported title="A robust prompt (OpenAI)"}
How do you make a prompt robust, so that small changes in the input do not break it?

One candidate lists "prompt engineering for robustness" as a topic of the OpenAI screen [S11]. The wording here is ours.
:::

::: strong
"First I define what must not change: the format, the facts, the label. Then I collect variants of each case. I use typos, another language, a very long mail and an empty one. I also use two requests in one mail, and a mail with orders for the model. I run each one several times. When a case breaks, I look for the reason. Usually a rule is missing or two rules disagree. I fix the rule, not only the case. What code can do, I move into code: the schema, the maximum length, the date format. The new cases stay in the test set for ever."
:::

## Structured output

A program cannot work with "Sure! The total is about 1,300 euros". It needs fields. **Structured output** means that you send a JSON Schema and the API makes the answer follow it. JSON Schema is a standard way to describe fields and types.

First define the data. We use Pydantic, a Python library that checks data against a class. It can also write the JSON Schema for you.

```{.python include="code/ch06/ch06_structured.py" region="schema"}
```

The three APIs use different names for the same idea [S7, S8, S9]:

```{.python include="code/ch06/ch06_vendor.py" region="claude"}
```

```{.python include="code/ch06/ch06_vendor.py" region="openai"}
```

```{.python include="code/ch06/ch06_vendor.py" region="gemini"}
```

We ran these three functions with the real SDKs, but against a fake server. This proves the names and the request format. It does not prove what a live model answers.

The schema promise holds only for a finished answer. If the answer was cut, the Claude and OpenAI helpers raise a `ValidationError` inside the call. On Claude, a refusal does the same. This error does not say why. So catch it, and also check the stop reason or status.

On Claude, use the result only if the stop reason is `end_turn`. Other values are `max_tokens` and `refusal`. In rare cases it is `schema_enforcement_failed`: the answer did not match the schema. Throw it away and send the request again. After a second failure, log it or give it to a person [S23].

### Design a schema that helps the model

- **Clear names, short descriptions.** The model reads both. "Not the customer number" prevents a real mistake.
- **A missing value must be allowed.** Use `null`. If a field is required and cannot be empty, the model has to invent something.
- **Fixed choices as an enum**, a closed list of values, with one for "other" or "unsure".
- **Evidence before decision.** The model writes required fields in the order of the schema. So put `quote` before `label`, and make both required. On Claude, an optional field can appear at any place [S12].
- **Let the model copy and let code convert.** Our fields are texts such as "1.357,79". Code turns them into numbers. Then we can check that each value is really on the page.
- **Flat and small.** For 80 fields, use several calls with a clear topic each.

The rules for schemas differ. This matters when a customer changes vendors:

| | Claude [S12] | OpenAI [S8] |
|---|---|---|
| `additionalProperties: false` | Needed on every object | Needed on every object |
| Optional field | Allowed. Better: required and `null` | Not allowed. Use `null` |
| `minimum`, `maximum` | Error 400 | Supported |
| Text length limits | Accepted, not enforced | Supported |
| Schema that contains itself | No | Yes |

On Claude, a changed schema also breaks the prompt cache, and JSON output does not work together with the citations feature [S7]. Gemini ignores limits on text length [S9].

::: key
Structured output promises the shape. It does not promise the truth. `"gross": "9.999,00"` is perfect JSON and can be completely wrong.
:::

### Check and repair

So check the content in code. There are two kinds of problems, and they need different reactions:

- **The model made a mistake.** The value is not on the page, or a field is missing in the JSON. The model can repair this.
- **The document has a problem.** The numbers do not add up, or the date is missing. Or an amount has a format that our code cannot read, such as "85,-". The model must *not* repair this. A person must see it.

```{.python include="code/ch06/ch06_structured.py" region="convert"}
```

```{.python include="code/ch06/ch06_structured.py" region="loop"}
```

The loop sends the exact problems back, at most two times. The sentence "Never invent a value" is there for a reason. If you only say "gross is wrong, try again", you push the model to make up a number that passes.

The fake model in these tests gives prepared answers:

```{.python include="code/ch06/test_ch06_code.py" region="test_loop"}
```

The second test is the one to remember. The invoice itself is wrong. A careless loop would ask again until the model "fixes" the sum, and you would pay the wrong amount.

Know the limits. A wrong value that is on the page passes, for example the last day to pay as the invoice date. The sum check protects only the amounts. For other fields, let people read a sample. Invoices with two VAT rates or without VAT, and dates such as "3. April 2026", go to a person here. That is safe.

## Context engineering

The **context window** is everything the model can see in one call. Prompt engineering asks: "How do I say it?" **Context engineering** asks: "Which tokens should the model see at this step?" Anthropic describes attention as a budget, and more text can make the model worse at finding the right fact [S13].

Current large models have windows of about one million tokens. Three reasons speak against filling them: quality, cost and speed. Here is an invented example for one step of a support agent:

| Part of the context | Tokens |
|---|---|
| Rules, tool descriptions, examples | 6,000 |
| Search results | 8,000 |
| Chat history | 10,000 |
| Customer record | 1,000 |
| Question | 200 |
| **Sum** | **25,200** |

An agent sends this again at every step. With 20 steps, that is 504,000 input tokens. At 2 dollars per million it costs about 1 dollar per task, without caching. So each block needs a limit and a reason to be there.

### Build the context in code

Give each block a priority and a way to get shorter. Rules and question must always fit. The rest is filled by priority, and then printed in reading order. `Fits` is a small function that says if a text still fits into the free space. An empty block is left out and reported. If it is a must-have block, the code stops.

```{.python include="code/ch06/ch06_context.py" region="build"}
```

How a block shrinks depends on its content. In a chat, the newest lines matter most. In ranked search results, the first parts do.

```{.python include="code/ch06/ch06_context.py" region="shrink"}
```

The demo counts words instead of tokens. In production you pass the token counter of your model. Keep a few percent free, because message roles and tool descriptions also use tokens.

```{.text include="code/ch06/out_ch06_context.txt"}
```

A random test with 300 cases checks that the result is never over the budget. Log the report in production. "Search results were cut" explains many strange answers.

### Seven ways to keep the context small

| Method | What you do | Risk |
|---|---|---|
| Just in time | Keep only IDs, paths or links. The model opens what it needs | More steps, slower |
| Trim tool results | Send 20 rows, not 5,000 | The model thinks it saw all |
| Clear old results | Remove tool output from old steps | It may be needed again |
| Compaction | Replace old turns with a summary | Small facts get lost |
| Notes | The agent writes decisions to a file or table | Old notes stay and mislead |
| Subagents | A helper reads much and returns ten lines | The helper drops the key detail |
| Retrieval | Search the best passages (Chapter 7) | The right passage is not found |

**Trimmed results must tell the truth.** If the model gets 20 rows and no note, it will say "there are 20 open orders".

```{.python include="code/ch06/ch06_context.py" region="tool"}
```

**Compaction** can run on the server. Claude has it as a beta feature. The default start is at 150,000 tokens [S14]. A second beta feature clears old tool results [S15]. OpenAI has a `compact_threshold` setting [S16]. If you write it yourself, say what the summary must keep. That is the goal, decisions with reasons, open points, IDs and exact numbers.

**Notes** survive compaction, because they live outside the window. Give each note a date and a source. For a customer project, also decide who may read and delete them. Notes can contain personal data (see Chapter 13).

## A document larger than the window

::: {.reported title="A very large document"}
How do you manage the context window and memory with a very large document?

A prep guide lists this for Anthropic FDE interviews [S17]. A candidate for Applied AI at Mistral got a close version: a PDF of 2,000 pages that does not fit [S18]. The question was if you would fine-tune a model or set up retrieval.
:::

**First calculate.** Say a page has 400 words. Then 2,000 pages have 800,000 words. Anthropic says that one million tokens hold about 555,000 words on its current models [S19]. So you need about 1.44 million tokens. It does not fit into a window of one million. Other vendors count differently, so count with the tokenizer of your model.

**Then ask what the questions look like.** This decides the method:

| Question type | Example | Method |
|---|---|---|
| One fact | "What is the notice period?" | Retrieval |
| Everything about a topic | "List all penalties" | Map-reduce over all pages |
| One section in depth | "Explain chapter 12" | Structure first, then load the chapter |
| The whole picture | "What are the main risks?" | Hierarchical summary |

- **Retrieval** cuts the text into passages, finds the best ones and sends only those. It is cheap for many questions. It is weak when the answer is spread over 60 places. Chapter 7 covers it.
- **Map-reduce** asks the same question for each part (map) and then joins the notes (reduce). It reads every page. It is slower and costs more, but nothing is skipped by a search.
- **Hierarchical summary** builds a tree: section, chapter, book. You make it once and keep links to the pages. A short table of contents always stays in the prompt, and the agent opens chapters when needed.
- **Fine-tuning is usually the wrong tool here.** It changes behaviour. It does not store facts in a way that you can check or update. But do not say "never" in an interview: Chapter 10 tells you about one interviewer who preferred it for one case [S18].

```mermaid {caption="Map-reduce over a long document. The map calls can run in parallel."}
flowchart LR
  A["2,000 pages"] --> B["286 parts<br/>with overlap"]
  B --> C["Map: copy the<br/>useful sentences"]
  C --> D["Reduce:<br/>merge notes"]
  D --> E["Answer with<br/>page labels"]
```

```{.python include="code/ch06/ch06_big_document.py" region="mapreduce"}
```

`MAP`, `REDUCE` and `ANSWER` are three short prompts in the same file. The map prompt asks for exact sentences with page labels. It allows the answer `NONE`.

A part can start in the middle of a page. Then the model cannot know the page number. So the code writes a label in front of each piece of a page. `answer_size` is the limit for the last call. It can be much larger than one part.

Our test puts one important sentence at each possible place in a text. The model is a fake that copies matching sentences:

```{.python include="code/ch06/test_ch06_code.py" region="test_overlap"}
```

So make the overlap at least as long as the longest sentence that you must not lose. A table or a clause that is longer can still be cut.

What does it cost? With 3,000 words per part and 200 words of overlap, you get 286 parts and about 1.6 million input tokens. On a small model at 0.10 dollars per million, this is about 0.16 dollars per question. On a model at 2 dollars it is about 3.18 dollars. The output, the thinking and the merge calls come on top. For one question a day this is fine. For 10,000 users it is not. Then build an index once.

::: {.say title="A 40-second answer"}
"2,000 pages are about 1.4 million tokens, so it does not fit. Even if it did, I would not send it with every question. First I ask for ten real questions. For single facts I use retrieval with page numbers. For 'list all' questions I read every part and merge the notes, because a search can miss some. I keep a small table of contents in the prompt, so the model knows what exists. Then I test with questions whose answer sits on a known page, also at borders and in tables."
:::

## The prompt-writing round

::: {.reported title="Four prompts in 55 minutes (Anthropic)"}
A report from March 2025 describes an online round only for prompt engineering. It took 55 minutes and had four problems. You write plain text into a file, and a test program uses the whole file as your prompt [S20].

Be careful with this one. It is a single second-hand report. The role was Applied AI Product Engineer, not FDE. The page does not describe the tasks, and it found no published grading.
:::

The person who took it needed about 10 minutes to understand that the whole file is the prompt [S20]. So your title, your notes and "Version 2" would also go to the model. Even if you never get this round, the training is worth it. The same skill appears in take-homes and live builds.

**How to train.** Do each task below in 13 minutes, with a real model from two vendors.

1. **Two minutes:** read the task and the test inputs. Write down what the checker can check: format, labels, length, facts.
2. **Four minutes:** write the prompt with the seven parts. Put the input in a clear place.
3. **Five minutes:** run all inputs. Read each wrong answer, and find the missing or unclear rule.
4. **Two minutes:** delete what does not help. Run everything again.

`{{input}}` marks the place where the test program puts the text. We could not run these prompts on a live model for this book. We did check that the examples, the labels and the expected answers agree with our checkers in code. So run them yourself, and expect to change something.

### Task 1: sort support mails, with an "unsure" class

The mail goes to one of four teams. A wrong team costs a day. Weak prompt:

```{.text include="code/ch06/practice/task1_weak.txt" caption="task1_weak.txt"}
```

Test inputs and the expected label. The last mail is empty:

```{.text include="code/ch06/practice/task1_cases.txt" caption="task1_cases.txt"}
```

The weak prompt has no answer for "Please call me back". It does not say what wins when a mail asks for two things. It may answer "This is a billing issue." and break the program. Strong prompt:

```{.text include="code/ch06/practice/task1_strong.txt" caption="task1_strong.txt"}
```

**Why it is better.** Each label has a definition, not only a name. The rules decide the conflict cases, and each hard rule has a reason. "Unsure is a good answer" matters, because models like to choose a real class. In production you would add an enum schema. You would also measure how often the model says "unsure" (see Chapter 9).

### Task 2: read a German invoice

The accounting system needs exact JSON. Weak prompt:

```{.text include="code/ch06/practice/task2_weak.txt" caption="task2_weak.txt"}
```

The first test input has five traps:

```{.text include="code/ch06/practice/task2_input1.txt" caption="task2_input1.txt"}
```

Can you name them? One is the number format. One is the customer number. There are three dates: invoice, delivery and last day to pay. The day comes before the month. And there is a lower price for quick payment (Skonto). The expected answer:

```{.text include="code/ch06/practice/task2_expected1.txt" caption="task2_expected1.txt"}
```

Two more inputs test the borders. One is a small business that shows no VAT. The other is a payment reminder, which is not an invoice:

```{.text include="code/ch06/practice/task2_input2.txt" caption="task2_input2.txt"}
```

```{.text include="code/ch06/practice/task2_input3.txt" caption="task2_input3.txt"}
```

For input 2 we expect `net` and `gross` 85.00, `vat` 0 and the date `2026-05-07`. For input 3 we expect `is_invoice` false and `null` everywhere else.

```{.text include="code/ch06/practice/task2_strong.txt" caption="task2_strong.txt"}
```

**Why it is better.** It uses the words that stand on the page, such as Rechnungsnummer. It explains the number format with an example. It forbids the model to calculate. The example shows a missing value, because that is the hard case.

This round asks for a prompt only, so the model converts the numbers itself. In a real project, let it copy and let code convert, as shown above.

### Task 3: rewrite a text under rules

An engineer wrote this note. Customers must get a message.

```{.text include="code/ch06/practice/task3_input.txt" caption="task3_input.txt"}
```

```{.text include="code/ch06/practice/task3_weak.txt" caption="task3_weak.txt"}
```

"Better" and "more friendly" can mean anything. The model may add a discount, or keep "it will never happen again". That is a promise nobody can keep.

```{.text include="code/ch06/practice/task3_strong.txt" caption="task3_strong.txt"}
```

A result that passes our checks:

```{.text include="code/ch06/practice/task3_good.txt" caption="task3_good.txt"}
```

Part of this can be checked in code:

```{.python include="code/ch06/ch06_checkers.py" region="rewrite"}
```

**Why it is better.** The prompt names the reader and the three questions in the reader's head. Each rule can be checked with yes or no. Code cannot check the tone or find each added fact. For this you need a person or a judge model, which is the next task.

### Task 4: judge an answer against a source

```{.text include="code/ch06/practice/task4_weak.txt" caption="task4_weak.txt"}
```

A score from 1 to 10 has no meaning here. Is a polite answer with one wrong number a 7? Test input:

```{.text include="code/ch06/practice/task4_input.txt" caption="task4_input.txt"}
```

```{.text include="code/ch06/practice/task4_strong.txt" caption="task4_strong.txt"}
```

| Claim | Expected | Why |
|---|---|---|
| 1 | SUPPORTED | Same fact in other words |
| 2 | WRONG | It costs 29 euros |
| 3 | NOT_IN_POLICY | The policy does not say it |
| 4 | WRONG | The 14 days start when the parcel arrives |
| 5 | WRONG | The condition about the seal is missing |
| 6 | SUPPORTED | Same fact |

Claim 3 is the best trap. It is a real EU rule for most online purchases [S21]. A judge that uses its own knowledge says SUPPORTED. But your question was if *our source* backs the answer.

**Why it is better.** Labels have definitions, so two people will more often choose the same one. The quote comes before the label, and code can check that the quote exists. Each claim is judged alone. So one wrong sentence cannot hide behind five good ones.

## Interview questions and answers

**1. "Why one model call per rule, and not one big prompt?"** (Reported for AWS, about a candidate's own project that checked contracts [S22].)

One call per rule is easier to test, and it fails alone. I can improve rule 7 without a risk for rule 3. The calls run in parallel, and easy rules can use a small model. The price is more calls and the same contract sent many times. Prompt caching lowers this cost if the contract comes first and the rule last. Then I send one call before the others, so that they can read the cache. With 5 simple rules I start with one call and a list. With 60 rules I group them.

**2. "Your prompt works in 80% of cases. How do you improve it?"** (Practice question.)

I read the 20% before I change anything, and I sort them into groups. Sometimes one group causes most of the errors. Then I ask for each group: is a fact missing? Is a rule unclear? Is the expected answer wrong? Is the task too hard for one step? I change one thing and run all cases again. If the last errors need exact arithmetic or fresh data, more prompt text is the wrong tool. Then I use code or a tool.

**3. "Can you guarantee valid JSON?"** (Practice question.)

With structured output, I can rely on the shape of a finished answer in almost all cases. The API tells me when it could not keep the schema. I still handle a cut answer, a refusal and an API error. I cannot guarantee that the values are true. For this I check that values are on the page, that sums are right, and I send open cases to a person.

**4. "The model ignores one of my rules. What do you check?"** (Practice question.)

First I look at the final text that was really sent. Maybe the rule was cut or a slot was empty. Then I look for a second rule or an example that says the opposite. Then I check the length: is the rule lost between 50,000 tokens? If the rule is critical, I also enforce it in code.

**5. "How do you move a prompt to another vendor's model?"** (Practice question.)

I keep the content and change the shell: message roles, schema limits, effort setting. Then I run the same test set on both models and read the differences. I expect to remove old workarounds. A rule that helped one model can hurt another.

## Check yourself

1. Which part of a prompt gives the model an honest way out?
2. Why should the changing text come last?
3. Structured output returned valid JSON. What can still be wrong?
4. The net amount and the VAT do not add up to the total on the page. Does your loop ask the model again?
5. Your tool returns 20 of 5,000 rows. What must the result say?
6. When is map-reduce better than retrieval?
7. In the judge task, why does the quote come before the label?

::: answer
1. The rule for the unsure case, for example `needs_human` or `null`.
2. The first part stays the same, so the cache can be used. Also, the question at the end often gives better answers.
3. Every value. The schema checks the shape, not the truth. The answer can also be cut if you did not check the stop reason.
4. No. If all three values are really on the page, the document has the problem. A person decides.
5. The total number, how many are shown, and how to get the rest.
6. When the answer is spread over the whole document, as in "list all penalties".
7. The model writes required fields in the order of the schema. It must find the evidence first and can then use it for the decision. Code can check the quote.
:::

## Remember

- Seven parts: role, task, context, rules with reasons, examples, format, and what to do when unsure.
- Write rules that a test can check. Give the reason, so the model can handle new cases.
- Schema means shape, not truth. Let the model copy and let code convert and check.
- Repair the model's mistakes. Never let the model repair the document's mistakes.
- Every token in the context needs a reason. Use a budget, priorities and a report of what was cut.
- For a huge document, look at the question type first. Then choose retrieval, map-reduce or a summary tree.
- A prompt is a release: Git, version, tests, small steps, a way back.
- In a prompt round, the whole file is the prompt. Read the test inputs before you write.

## Sources

S1. Prompting best practices, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md (read 23 Dec 2026)
S2. Prompt engineering, OpenAI API docs. https://developers.openai.com/api/docs/guides/prompt-engineering (read 23 Dec 2026)
S3. Prompt design strategies, Gemini API docs, Google. https://ai.google.dev/gemini-api/docs/prompting-strategies (read 23 Dec 2026, stored copy from 2 Nov 2026)
S4. Effort, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/effort.md (read 23 Dec 2026)
S5. Reasoning models, OpenAI API docs. https://developers.openai.com/api/docs/guides/reasoning (read 23 Dec 2026)
S6. Thinking, Gemini API docs, Google AI Studio. https://aistudio.google.com/docs/thinking (read 23 Dec 2026, stored copy from 26 Oct 2026). The value `xhigh` was seen only in the SDK google-genai 3.12.0.
S7. Structured outputs, and migration guide for Opus 5.6, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md and https://platform.claude.com/docs/en/models/opus-5-6/migration-guide.md (read 23 Dec 2026)
S8. Structured outputs, OpenAI API docs. https://developers.openai.com/api/docs/guides/structured-outputs (read 23 Dec 2026)
S9. Structured output, Gemini API docs, Google. https://ai.google.dev/gemini-api/docs/structured-output (read 23 Dec 2026). The current parameter names were checked in the SDK google-genai 3.12.0.
S10. Lost in the Middle: How Language Models Use Long Contexts, Liu and others, 2023. https://arxiv.org/abs/2307.03172 (read 23 Dec 2026)
S11. OpenAI Forward Deployed Engineer interview process, a candidate's blog, March 2026. https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read 23 Dec 2026)
S12. JSON Schema rules for structured outputs, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules.md (read 23 Dec 2026)
S13. Effective context engineering for AI agents, Anthropic. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (read 23 Dec 2026)
S14. Compaction at a threshold, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/compaction-threshold (read 23 Dec 2026)
S15. Context editing, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/context-editing (read 23 Dec 2026)
S16. Compaction, OpenAI API docs. https://developers.openai.com/api/docs/guides/compaction (read 23 Dec 2026)
S17. Anthropic Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read for the research files of this book, Dec 2026)
S18. Mistral Applied AI Engineer interview reports, Taro. https://www.jointaro.com/interviews/companies/mistral-ai/experiences/role/applied-ai-engineer/ (read for the research files of this book, Dec 2026)
S19. Models overview, Claude docs, Anthropic. https://platform.claude.com/docs/en/about-claude/models.md (read 23 Dec 2026)
S20. Anthropic interview page with collected candidate reports, fdeprep. https://fdeprep.dev/companies/anthropic (read 23 Dec 2026)
S21. Returns and the right of withdrawal, Your Europe, European Union. https://europa.eu/youreurope/citizens/consumers/shopping/returns/index_en.htm (read 23 Dec 2026)
S22. AWS Forward Deployed Engineer interview experience, PracHub, November 2026. https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read for the research files of this book, Dec 2026)
S23. Troubleshooting structured outputs, Claude docs, Anthropic. https://platform.claude.com/docs/en/build-with-claude/structured-outputs/troubleshooting (read 23 Dec 2026)
