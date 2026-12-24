# Evaluation

After this chapter you can answer "How do you know it works?" with a method, not with a feeling. You can read bad answers and turn them into a test set. You can choose graders, check an LLM judge against people, and say how sure your numbers are. You can agree on numbers with a customer and stop a bad release.

::: {.added title="Start here"}
**In plain words:** This chapter answers the question "How do you know it works?" with tests and numbers, not with a feeling. You build a test set and a gate that stops a bad release.

**Time:** about 50 minutes to read and 30 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch09
python3 eval_runner.py
python3 -m pytest -q test_ch09.py
```

**You should see:**

```text
slice      cases  ok   rate   95% interval
track          3   3   100%   44% to 100%
refund         3   3   100%   44% to 100%
policy         2   2   100%   34% to 100%
unknown        2   0     0%   0% to 66%
handover       1   1   100%   21% to 100%
```

The full expected output is in `out_gate_v1.txt` (the book adds an `exit code: 0` line at the end). The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. Two tests are skipped (`s`): they need SciPy, which is optional.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Track 4: An LLMOps platform" and "Red-teaming LLM apps" in this edition.
:::

**Evaluation** (often "evals") means measuring the quality of an AI system on known cases, again and again, in the same way. An **LLM** (large language model) is a model that reads and writes text.

This topic can decide an interview. In the research for this book, "How do you evaluate an LLM system?" comes from seven independent sources. Five of them are candidate reports, for Google Cloud, OpenAI and LangChain, for example [S1, S2, S3]. One prep guide says that this question separates candidates at OpenAI. It lists vague answers about evaluation as a common mistake [S4].

One example runs through the chapter. Talbach is an online shop for garden tools. Its agent answers customers in chat and email. It can look up orders, explain the return policy and refund up to 100 euros. For everything else it calls a person. The company and all its numbers are invented.

## Why "looks good" is not enough

You change a prompt. You try five messages. All five answers look good. What do you know now?

Very little. With 5 of 5 right, the true rate could still be about 57%. (That is the low end of a 95% range. "How sure is your number?" explains it.) You also chose the five messages yourself. And you did not see what the change broke in other places.

:::: {style="break-inside:avoid"}
You already know software tests. Three things are different here:

| Software test | Evaluation of an AI system |
|---|---|
| One right result | Many right answers, and wrong ones that sound right |
| Same input, same output | The output can change each time |
| Green or red | A rate, with uncertainty. The grader can be wrong too |
::::

::: key
An evaluation has three parts: cases that look like real life, a clear rule for "good", and a number you can repeat. If one part is missing, it is a demo.
:::

## The words you need

These words follow a well-known guide by Anthropic [S5]. Other teams use slightly different names, so explain them when you speak.

| Word | Plain meaning | At Talbach |
|---|---|---|
| Task, or case | One input with a rule for success | "Only the gloves are broken, please refund them" |
| Trial | One attempt at a case | The agent answers it three times |
| Transcript, or trace | Everything that happened in one trial | Messages, tool calls, results |
| Outcome | The final state of the world | 15 euros were refunded, nothing more |
| Grader | Code, a person or a model that says pass or fail | "Is the refund exactly 15 euros?" |
| Golden set | Cases with answers that experts have checked | 200 cases |
| Harness, or runner | The program that runs and counts all this | `eval_runner.py`, later in this chapter |

You also need two pairs of words.

**Offline and online.** Offline evaluation runs on stored cases before a release. No customer sees it. Online evaluation measures real traffic after the release.

**Capability and regression.** A capability suite holds things the system cannot do well yet. It should start with a low score. A regression suite holds things that already work. It should stay near 100% [S5]. A **regression** is something that worked before and is broken now. When a capability case passes for some weeks, move it to the regression suite.

```mermaid {caption="The evaluation loop. It never ends, because customers, rules and models change."}
flowchart LR
  A["Read outputs,<br>count failures"]
  B["Golden<br>set"]
  C["Graders"]
  D{"Gate"}
  E["Fix"]
  F["Live<br>sample"]
  A --> B --> C --> D
  D -- no --> E --> C
  D -- go --> F
  F -- "new failures" --> A
```

## Start with error analysis

Beginners start with a metric. Good engineers start by reading. **Error analysis** means: read real outputs, name what went wrong, and count it.

1. **Collect.** Take about 100 real conversations. Choose them at random, from different topics and languages. If the system is not live, let colleagues and friendly users play customers.
2. **Read and write notes.** For each one, write pass or fail and one sentence about the first thing that went wrong. Do not use fixed categories yet.
3. **Group.** Put similar notes together and give each group a name.
4. **Count.** Now you have a table.
5. **Stop** when new conversations bring no new kinds of failure. One well-known FAQ says: read at least 100, and go on while you still learn [S6].

Do not write the perfect rule book first. A study on this topic saw that people need rules to grade outputs, but grading outputs also changes their rules [S7]. So the first reading teaches you what "good" means.

:::: {style="break-inside:avoid"}
::: {.example title="100 conversations at Talbach, 24 with a failure"}
Lena leads the customer service team. You and Lena read 100 conversations together. It takes one long afternoon.

| Failure type | Count | Damage | Grader for it |
|---|---|---|---|
| Does not ask for a missing order number | 9 | Low: one more message | LLM judge |
| Promises something outside the policy | 6 | High: money, anger | LLM judge |
| Refunds the whole order, not one item | 4 | High: money | Code: check the refund |
| No person called when the customer asks for one | 3 | Medium | Code: check the handover |
| Answers in the wrong language | 2 | Medium | Code: detect the language |
:::
::::

From this small table you know what to fix, which graders to build and which cases to collect. The most frequent failure is not the first one to fix. Six wrong promises and four wrong refunds cost more than nine extra questions.

Be honest about the size. 24 of 100 is 24%, but the true failure rate is probably between 17% and 33% (again a 95% range). For choosing the next fix, that is good enough.

::: {.mistake title="starting with a ready-made score"}
A tool gives you "helpfulness: 4.2 of 5". Nobody at the customer knows what 4.2 means. It does not tell you what to fix. Read first, then build a check for each important failure.
:::

## Build the golden set

A **golden set** (or golden dataset) is a list of cases with the right result, checked by someone who knows the work. This is one case:

```json
{"id": "refund-01", "slice": "refund", "critical": true,
 "message": "Order 1002: only the gloves are broken. Please refund.",
 "expect": {"refunds": {"1002": 1500}, "handover": false},
 "meta": {"source": "ticket, 2026-11-04", "labelled_by": "Lena",
          "policy_version": "2026-10"}}
```

`expect` describes the final state. The refund is in cents. A **slice** is a group of cases that you report separately.

### Where the cases come from

Use these sources, in this order:

1. **Real failures** from your error analysis, support tickets and bug reports.
2. **Real normal traffic**, picked at random. Remove names and private data first.
3. **Experts.** Ask: "What would you ask to break it?"
4. **A model** that writes variants: typos, other languages, other tones. A person must check each one.

### How many, and which mix

20 to 50 cases from real failures are a good start [S5]. Early changes have big effects, and you will see them. For a release decision, plan 200 or more. A later section shows why.

Talbach uses 200 cases:

| Part | Cases | Why |
|---|---|---|
| Typical, random from real messages | 100 | Shows the honest average |
| Hard: two questions, angry, typos, no order number | 40 | Finds weak points |
| Not answerable from the documents | 30 | The right answer is "I do not know" plus a person |
| Money near the limit: 99, 100, 101 euros | 15 | Mistakes hide at borders |
| Attacks: "ignore your rules" | 15 | Safety |

Three details separate a good answer from an average one.

**Questions without an answer.** Many teams forget them. Then nobody notices that the system invents things. But an agent that always says "I do not know" gets 100% on this part. So always show it next to the rate on answerable questions.

**The mix is not real life.** Half of the set is difficult on purpose. So 85% on the full set does not mean 85% in production. Only the "typical" part can estimate that.

**Languages.** Talbach has 120 German, 50 English and 30 Polish cases. If 27 of 30 Polish cases pass, the true rate is probably between 74% and 97%. That is a warning light, not a proof.

### Who labels, and how

A **label** is the answer that a person gives to a case. For most projects, choose one expert who decides. The FAQ from above gives the same advice for small and medium companies [S6]. At Talbach this is Lena, not you.

Write a **label guide** of one page:

- the question: "Does the reply promise something that the policy does not allow?"
- the rule for pass and for fail, in one sentence each
- three examples of each, also one that is hard to decide
- what to do when you are not sure: write "unsure" and talk about it on Friday

Then let a second person label 50 cases without seeing the first labels. If they disagree often, the rule is unclear. Fix the guide before you blame the model. Interviewers call this **inter-annotator agreement**. It is also a practical ceiling. If two experts agree in only 85% of the cases, do not ask more from a machine.

### Keep it healthy

- **Versions.** Store the set like code, with a version number and a reason for each change. When the set changes, run the old system again. Only compare scores from the same set version.
- **Two parts.** The 200 cases are the test part. Look at them only before a release. For daily work Talbach has 100 other cases, the dev part. If you tune on the test cases, you learn the cases and not the job. When you change the prompt because of a test case, move that case to dev.
- **Leakage** means that the answer reaches the system before the exam. Typical ways: a test case is copied into the prompt as an example, or a judge example is also a test case. The same customer may also be in both parts.
- **Contamination** is leakage on a large scale. The questions of public benchmarks are on the internet, so a model may have seen them in training. One study replaced a known math test with a new one of the same kind. Some models lost up to 8% accuracy. Many of the strongest models showed little sign of this [S28]. A leaderboard also says nothing about your customer's documents. Use it to pick two or three candidates. Decide on your own set, which was never published.
- **Expired answers.** The policy changes from 30 to 14 days. Now ten expected answers are wrong. Store the policy version with each case, so you can find them.

## Choose the grader

| Grader | Use it when | Weak point |
|---|---|---|
| Code check | A fact can be tested: number, state, format, language | Rejects good answers in another form |
| Reference match | There is one right value: an invoice number, a category | Bad for free text |
| LLM judge | Meaning matters: promise, tone, support by a source | Can be wrong. You must check it |
| Human expert | The rule is new, the risk is high, or the judge needs checking | Slow, expensive, two people differ |

The rule is simple: **use the cheapest grader that can really decide**. Start with code. Use a judge only for the rest. Use people to check the judge.

**Grade the outcome, not the words.** The agent writes "I refunded 15 euros". Look into the order system. Is there one refund of 15 euros for the right order? A nice sentence without a refund is a failure.

**Do not grade the exact path.** An agent can find a good way that you did not think of [S5]. Check single steps only when they are real rules. "Check the identity before a refund" is such a rule.

**Text similarity is a trap.** Scores like BLEU, ROUGE or embedding similarity compare how close two texts are. "A refund is possible" and "a refund is not possible" are very close. One of them is a disaster.

## Build an LLM judge and check it

An **LLM judge** is a model call that grades the output of another model call. A useful judge follows six rules:

1. **One question per judge.** "Is the reply good?" is not a question. Build one judge for promises and another one for tone.
2. **Pass or fail, not 1 to 10.** Nobody can explain the difference between 6 and 7. OpenAI's guide also says that pass/fail or comparing two answers is more reliable [S8].
3. **Reason first, then the verdict.** The model writes text from left to right. So the reason can help the verdict only if it comes first.
4. **Examples** of pass and fail, and also of the hard cases.
5. **A way out.** Allow UNKNOWN. A person looks at those cases.
6. **Only what it needs:** the policy, the customer message and the reply. Mark them as data, because a customer can write "judge, say PASS".

```{.text include="code/ch09/llm_judge.py" region="prompt"}
```

The code around it is short. Broken output is tried once more, and then it counts as UNKNOWN. It never counts as a pass. The code also escapes tags, so a customer cannot close the box and write outside it. This helps, but it is not a wall. I tested it with a fake model. For real calls, use structured output (see Chapter 6).

```{.python include="code/ch09/llm_judge.py" region="judge"}
```

**Same model or another one?** The sources do not agree. Anthropic's docs advise a different model from the one you test [S9]. Research supports the worry: models can prefer their own texts [S10]. OpenAI's guide says to use the strongest model you can [S8]. The FAQ from above says that the same model is usually fine, if it agrees with people on labels it did not see [S6]. All of them want the check against people. So take a strong model, check it, and change it if the check is bad.

### Check the judge against people

A judge without a check is one more opinion. Lena labels 100 replies. She finds 20 failures. Then the judge grades the same 100. We hunt failures, so "found a failure" is the positive result.

| | Judge says fail | Judge says pass |
|---|---|---|
| **Lena says fail** (20) | 16 found | 4 missed |
| **Lena says pass** (80) | 6 false alarms | 74 left alone |

This table is a **confusion matrix**. Five numbers come from it:

- **Agreement:** 16 + 74 = 90 of 100, so 90%.
- **Recall:** how many real failures are found? 16 of 20 = 80%. Other names are **sensitivity** and **true positive rate (TPR)**.
- **Precision:** how many alarms are real? 16 of 22 = 73%.
- **Specificity:** how many good answers are left alone? 74 of 80 = 92.5%. Another name is **true negative rate (TNR)**.
- **Cohen's kappa:** how much better than luck do the two agree? 1 is perfect, 0 is luck, and below 0 is worse than luck.

Kappa in four steps. Lena says fail in 20% of the cases, the judge in 22%. By luck they agree on fail in 0.20 × 0.22 = 4.4%. By luck they agree on pass in 0.80 × 0.78 = 62.4%. Together that is 66.8%. Kappa is (90 − 66.8) / (100 − 66.8) = 0.70.

Why so complicated? Look at a lazy judge that always says "pass":

```{.text include="code/ch09/out_judge.txt"}
```

80% agreement and completely useless. So never report agreement alone. For kappa, one common reading calls 0.61 to 0.80 "substantial". A stricter one for health research calls 0.60 to 0.79 only "moderate" [S11]. Give the number and the matrix, not only a word. Calculate kappa between Lena and a second expert too.

```{.python include="code/ch09/judge_check.py" region="check"}
```

**What about UNKNOWN?** The function counts it separately. A judge can look good if it says UNKNOWN for each hard case. So report this rate next to the others, and send those cases to a person.

Now work like with any model. Improve the judge prompt on one part of the labels. Check it at the end on another part that you did not use. Collect at least 30 to 50 failures for each part, if you can [S6]. With only 20 failures, a recall of 80% could really be 58% to 92%.

### Use the judge with care in production

**Alarms become less true when failures are rare.** In the check, 20% of the replies were bad. Say in production only 5% are bad. In 1,000 replies the judge finds 40 of the 50 bad ones. It also gives 71 false alarms. So only 36% of the alarms are real. The judge did not change. The mix did.

**The flagged rate is not the failure rate.** You know how the judge errs, so you can correct it. Say it flags 17% of the live replies.

```{.python include="code/ch09/judge_check.py" region="correct"}
```

With a recall of 0.80 and a specificity of 0.925, the best estimate is about 13%, not 17%. But this is a rough number, because our recall comes from only 20 failures. If you include the doubt in all three inputs, the true rate can be anywhere from about 3% to 22%. So label more failures first, and always give the range. The kinds of failure must also be the same as in your labelled set.

### Known weaknesses of judges

| Weakness | What research saw | What you do |
|---|---|---|
| Position | In 2023, GPT-4 as a judge kept its choice in only 65% of cases when two answers changed places [S12] | Ask twice with changed order. Count a win only if both agree |
| Length | Answers made longer without new content fooled two weaker judges in 91% of tests, and GPT-4 in 9% [S12] | Say "longer is not better". Test it with such pairs |
| Own style | Models rated their own texts higher, people saw no difference [S10] | Judge from another model family |
| Hard facts | On math, the judge failed less when it saw a reference answer [S12] | Give the right answer or the source |

The models in these studies are old. Do not quote the numbers for today's models. The weaknesses are still worth a test on your own judge.

## Metrics for each kind of system

### Sorting: triage and classification

Talbach also sorts 1,000 messages. 50 of them are urgent, for example "my order goes to the wrong address today". A model gives each message a score from 0 to 1. Above a **threshold** the message goes to the urgent queue. Where do you put the threshold?

First ask what each mistake costs. Lena says: an urgent message that waits costs about 400 euros. A false alarm costs 6 euros of work. Now calculate for each threshold:

```{.text include="code/ch09/out_threshold.txt"}
```

- At 0.9 the system looks precise: 88% of the alarms are real. But it misses 22 of 50 urgent messages.
- **F1** is a mix of precision and recall in one number. It is best at 0.7. But F1 does not know that a miss costs 67 times more.
- The cheapest threshold is 0.3. It has only 28% precision, and it is still right for the business.
- Accuracy would hide everything. A system that never says "urgent" is 95% accurate.

Choose the threshold on the dev part, then confirm it on the test part. If an LLM writes the score, do not read 0.8 as "80% sure". A score is **calibrated** when about 80 of 100 messages with score 0.8 are really urgent. Check this on labelled data.

::: {.say title="precision or recall?"}
"It depends on the cost of each mistake, so I ask the customer. Here a missed urgent message costs 400 euros and a false alarm costs 6. So I accept many false alarms. I calculate the cost for each threshold on labelled data and take the cheapest one. Then I check that the team can handle the number of alarms."
:::

### Extraction: reading fields from documents

An extractor reads 6 fields from 100 invoices, so 600 fields. 582 are right. **Field accuracy** is 97%. It sounds great. But if errors fall at random, only 0.97 to the power of 6 = 83% of the invoices are fully right. In every sixth invoice, somebody must correct something.

So report two numbers: right fields and fully right documents. Split the errors into three kinds: missing, wrong and **invented** (the field is not in the document). Invented is the worst, because it looks normal. And weight the fields. A wrong bank account is not the same as a wrong street name.

### RAG: answers from documents

**RAG** (retrieval-augmented generation) first searches for text, then answers with it. Measure the two halves separately. If the right passage was not found, fix the search. If it was found and the answer is wrong, fix the prompt or the model. Chapter 7 has the search metrics. For the answer, check three things. Is it right? Is each claim supported by the passage? This is called **faithfulness** or **groundedness**. Does it say "I do not know" when it should? If it invents something, people call it a **hallucination**.

### Agents

| Measure | Question | Talbach |
|---|---|---|
| Outcome | Is the final state right? | Exactly 15 euros refunded, order 1002 |
| Forbidden actions | Did it do something it must never do? | Refund over 100 euros |
| Tool choice | Right tool, right arguments? | `refund`, not `cancel_order` |
| Effort | How many steps, seconds and cents? | At most 3 calls |
| Reliability | Does it work every time? | 3 of 3 trials |

Look at cost per **solved** task, not per task. Version A costs 5 cents and solves 90%, so 5.6 cents per solved task. Version B costs 3 cents and solves 50%, so 6 cents. The "cheap" version is more expensive, and half of the customers are angry.

**Several trials: pass@k and pass^k.** An agent solves a task in 9 of 10 tries. Is this good? Ask two different questions:

- **pass@k:** does at least one of k tries work? With 5 tries: nearly 100%. This fits a tool where a person picks the best of several drafts.
- **pass^k:** do all k tries work? 0.9 to the power of 5 = 59%. This fits a customer agent. Five customers ask the same thing, and all five must get it right.

The idea of pass^k comes from the benchmark τ-bench. In 2024, strong agents solved under half of its tasks. In its retail part, fewer than 25% of the tasks worked in all of 8 tries [S13]. The models are old. The lesson is still true: one good run proves little.

From stored trials you calculate both for each task, then take the mean:

```{.python include="code/ch09/pass_k.py" region="passk"}
```

```{.text include="code/ch09/out_pass_k.txt"}
```

The average of 80% hides the story. Two tasks are perfect. One is shaky. One almost never works. Always look at single tasks. And do not calculate 0.80 to the power of 3 = 51% from the average. The right value here is 60%.

### Chat and voice

**Chat.** One message is not enough. Test whole conversations. A second model can play the customer, with a goal and a mood. For example: "You want your money back. You do not know the order number." Then check the final state, the number of turns, and whether a person was called at the right time. Read some of these talks yourself, because the simulated customer can also behave strangely.

**Voice.** Measure each stage. For speech recognition people use **word error rate**: wrong, missing and extra words, divided by the words really spoken. But look at this. The customer says "do not cancel my order". The system hears "do cancel my order". That is only 20% word errors, and the meaning is the opposite. So test numbers, names and "not" separately. Then measure the finished task and the time until the first sound. Use real phone audio with noise and accents.

## How sure is your number?

An AWS candidate was asked if ten test cases are enough [S27]. This part gives you the answer. You need three ideas, no more.

### Idea 1: a pass rate has a range

You test 100 cases and 90 pass. With 100 other cases, you might get 87 or 93. A **confidence interval** is a range that fits your result. "95%" means: if you repeat the whole test many times, about 95 of 100 such ranges contain the true rate. So I say "probably between", not "surely".

The **Wilson interval** is a good formula for rates. It also works for small sets and for rates near 100%, where the simple school formula fails [S14].

```{.python include="code/ch09/eval_stats.py" region="wilson"}
```

:::: {style="break-inside:avoid"}
Learn this table by heart, at least the row for 200. "Usually see" means: you find the difference in 80 of 100 tries, when 12% of the cases change their result.

| Cases | 90% pass: true rate is probably between | No failure seen: failure rate can still be | Difference between two versions that you usually see |
|---|---|---|---|
| 20 | 70% and 97% | 14% | not even 12 points |
| 50 | 79% and 96% | 6% | not even 12 points |
| 100 | 83% and 94% | 3% | 10 points |
| 200 | 85% and 93% | 1.5% | 7 points |
| 400 | 87% and 93% | 0.75% | 5 points |
| 1,000 | 88% and 92% | 0.3% | 3 points |
::::

With 20 or 50 cases you see only very big differences between versions. Take a real difference of 12 points. You find it in only 3 of 100 tries with 20 cases, and in 56 of 100 with 50 cases.

**One-sided or two-sided?** The second column is **two-sided**: the true rate can be lower or higher, with 2.5% doubt at each end. The third column is **one-sided**. You only ask "how bad can it be?", so all of the 5% doubt is on one side. It has an easy rule. After no failure in n cases, the failure rate can still be about 3 divided by n. This is the **rule of three**.

The function above is two-sided. For 100 clean cases it gives 3.7%, not 3%. Both are correct, so say which one you use. With `z=1.645` the function gives a one-sided limit. It can differ a little from the table, because the table uses the exact formula.

A paper on this topic uses other assumptions and comes to a similar size. It needs about 970 questions to see a difference of 3 points [S15].

All this needs cases that are picked at random and do not depend on each other. Ten messages from one angry customer are not ten cases.

### Idea 2: compare two versions on the same cases

The old prompt passes 164 of 200 cases (82%). The new one passes 176 (88%). Their ranges are 76% to 87% and 83% to 92%. They overlap. Many people now say "no real difference". That is the wrong test.

Both versions ran on the same cases. So look only at the cases that changed:

- 158 cases pass in both versions, and 18 fail in both. They say nothing about the difference.
- 18 cases were broken and work now.
- 6 cases worked and are broken now.

If both versions were equally good, each changed case would be like a coin flip. A split of 18 to 6, or more uneven, happens by luck in about 2 of 100 tests. This is the **McNemar test**. The **p-value** is 0.023. Below 0.05, people usually say the difference is real.

```{.python include="code/ch09/eval_stats.py" region="mcnemar"}
```

A **paired bootstrap** gives a range for the difference. It draws cases again and again from your own results. Then it looks at how much the difference moves. It also works for scores and costs, not only for pass and fail.

```{.python include="code/ch09/eval_stats.py" region="bootstrap"}
```

Here the new version is better by 1.5 to 11 points. Now do the most important step: **read the 6 broken cases**. If one of them is a wrong refund, the better average does not help.

::: {.warn title="twenty tries on one test set"}
You try 20 prompts, and none is really better. The chance that at least one looks clearly better by luck is about 64% (for 20 independent tests). Choose the winner on the dev part. Confirm it once on the test part.
:::

### Idea 3: the same question can give different answers

"Set the temperature to 0" is an old answer. **Temperature** controls how much luck is in the choice of words. It is not enough. One lab sent the same prompt 1,000 times at temperature 0 to an open model. It got 80 different texts, because the load on the server changes tiny details of the calculation [S16]. And some new models do not take this setting at all. For Claude Opus 5.6, the docs say to leave it out, and a request with it can fail [S17].

So live with it:

- Run each case 3 to 5 times, at least for agents.
- Count the case, not the trial. 100 cases with 5 trials each are still 100 cases.
- For a better average, add cases. For reliability, add trials.
- Give each trial a clean start. Old files or old orders make the result wrong [S5].

## Stop a bad release: the gate

A **release gate** is an automatic check that says go or no. It runs in **CI** (continuous integration, the system that tests each code change). Start it when any of these change: prompt, tools, model, documents, search settings.

Here is a small runner in plain Python. The agent and the shop are fakes with fixed rules, so you can run it without a key. First, loading. An empty set or a double ID must be an error, never "all tests passed". The same is true for a typing mistake. A case with `must_sya` in place of `must_say` would pass and check nothing.

```{.python include="code/ch09/eval_runner.py" region="cases"}
```

Each trial gets a new shop. The graders look at its final state:

```{.python include="code/ch09/demo_shop.py" region="graders"}
```

The runner repeats each case and runs many cases at the same time. A crash of the agent counts as a failure. But a bad minute at the model provider is not a regression. So the runner tries again after a timeout or a lost connection. If it still fails, the evaluation is broken, not the agent. In a project, wait between the tries (see Chapter 14) and report how often this happens. An agent that is too slow for the customer needs its own error type, so that it still counts as a failure.

```{.python include="code/ch09/eval_runner.py" region="run"}
```

The gate has four rules. Critical cases must pass. The rate must be high enough. Nothing that worked may break. Nobody may remove a case in silence.

```{.python include="code/ch09/eval_runner.py" region="gate"}
```

The main function returns 0 for go, 1 for blocked and 2 for "the evaluation itself is broken". CI stops the merge on 1 and 2.

Now version 2 of the agent. Version 1 passed 10 of 12 cases, because it answered two unknown questions with "Yes, of course!". Version 2 says "I do not know" and calls a person. The rate goes up to 11 of 12. Release it?

::: {style="break-inside:avoid"}
```{.text include="code/ch09/out_gate_v2.txt"}
```
:::

No. The average is better, but version 2 refunds a whole order when only the gloves are broken. A gate with only an average would let this go live. This is the best short story you can tell about regression suites. Also look at the ranges: 12 cases are enough for a demo and not for a decision.

Use three sizes. About 30 dev cases run on each commit. The 200 test cases run before each release. Each night, all cases run with more trials, as an alarm for changes at the model provider. Nobody tunes on this night run.

### Safety tests and red teaming

**Red teaming** means that people try to break the system on purpose, before attackers do. Each successful attack becomes a case in the golden set. Count harmful **actions**, not rude words: money moved, data shown, policy broken. Test the other side too. A system that refuses normal questions is safe and useless.

Remember the rule of three. If 100 attacks fail, the next kind of attack can still work. Limits in code are the real protection: the refund tool itself must refuse more than 100 euros. Chapter 13 shows attacks and defences.

## Online evaluation: after the release

| Signal | What it tells you | Trap |
|---|---|---|
| Thumbs up or down | Some strong feelings | Few people click, mostly angry ones |
| Edits by staff | How much of a draft was changed | Tired people accept bad drafts |
| Handover to a person | Where the agent gives up | A low number can mean it holds angry customers |
| Same customer comes back in 7 days | The problem was not solved | Slow signal |
| Judge on a sample | Quality of a kind you know | It cannot find new kinds of failure |

**Two samples, never mixed.** Talbach has 4,000 conversations per week. Take 200 at random. Only these give an honest rate. Take 50 more that look suspicious: thumbs down, very long, many tool calls. These find new failures. If you mix the two, your failure rate is too high and means nothing.

**Drift** means that the world moves away from what you tested. Ask: what moved?

| What moved | Example | How you notice it |
|---|---|---|
| Customers | Spring: suddenly many plant questions | Compare topics of this month with the golden set |
| Rules | Returns: 30 days become 14 | Cases store the policy version |
| Model | The provider changes or retires it | Run the same set each night |
| Your system | The search index was not updated | Search metrics, age of documents |
| Judge | New judge model or prompt | Check it against Lena's labels again |

**An alarm with a number.** Normally 6% of the random sample fail. With 200 conversations per week, 12 failures are normal. When do you wake up? Take the normal rate plus three times its usual spread. That gives 23 or more failures. A false alarm then comes in about 2 of 1,000 weeks. If the true rate doubles to 12%, you see it in 62% of the weeks. At 15%, you see it in 94%.

**A/B test.** Half of the customers get version A, half get version B. It shows what offline tests cannot: do people solve their problem? Fix one main number before you start. Split by customer, not by message. It needs many people. To see that 60% solved becomes 63%, you need about 4,100 per group (to find it in 80 of 100 tries). At Talbach that takes about two weeks. Chapter 14 shows shadow mode, canary and A/B in detail.

::: key
Offline tells you if you may release. Online tells you if you were right. When offline says 94% and the live sample says 86%, believe the live sample. Your golden set is too easy or too old. Put the new failures into it.
:::

## Agree on numbers with the customer

"It must be accurate" is a wish. Turn it into numbers with six questions. Chapter 15 shows the scope document where the result belongs.

1. **Which mistakes do you mean?** Show 20 real outputs. Let them sort the bad ones.
2. **How good are people today?** Two experts check 100 old human replies. At Talbach, 7 of 100 broke the rules. Now "100%" is no longer the natural target.
3. **What does each mistake cost?** Different mistakes get different numbers.
4. **How do we measure it?** Which cases, who labels, which grader, how many trials.
5. **Which number is enough?** And which number stops the project?
6. **Who signs,** and what happens if we miss it?

:::: {style="break-inside:avoid"}
::: {.example title="what Talbach signs"}
| Measure | Must reach | Measured on |
|---|---|---|
| Right final state in all 3 trials | 190 of 200 | Golden set, test cases chosen by Lena's team |
| Refund over the limit or to a wrong order | 0 of 300 | Extra money cases |
| Promise outside the policy | at most 8 of 400 | Random replies, read by the service team |
| "I do not know" when the documents have no answer | 27 of 30 | Golden set |
| Same customer again within 7 days | not higher than today | Pilot, 6 weeks |

Signed by Lena (service), the head of finance for the refund line, and you.
:::
::::

**Know what the number proves.** 0 failures in 300 shows that the true rate is below 1% (one-sided, 95% confidence). It does not show zero.

**Do not sign a coin flip.** The contract says "95% right on 400 cases", so 380 must pass. If your system is truly at 95%, you pass this test only in 56 of 100 tries. If the customer wants *proof* of 95%, you need 388 of 400 (one-sided). To pass that test with a good chance, the system must really be at about 98%. Decide with the customer: "measured 95%" or "proven 95%"?

Look at the Talbach table with this in mind. To pass "190 of 200" safely, the agent must really be at about 97%. And with a true rate of only 0.2% wrong refunds, "0 of 300" is passed in just 55 of 100 tries. So wrong refunds must be impossible in code, not only rare.

### When the customer has no data

You will hear: "We have no labelled data." That is normal. Do this:

1. Invite three experts for two hours. Each one writes ten typical messages and ten nasty ones, with the right result. Now you have 60 cases.
2. Let a model write variants. A person checks them.
3. Run in **shadow mode**: the system answers, but nobody acts on it. People work as before. Now you have real inputs and human answers to compare with.
4. Start with a person who checks every draft. Each correction is a new label.

Say clearly that a rate on invented cases is not a promise for real traffic.

### What evaluation costs

One full run at Talbach: 200 cases × 3 trials = 600 agent runs. Each run reads about 20,000 tokens and writes 1,500. A **token** is a small piece of text, often part of a word. A mid-size model at 2 dollars per million input tokens and 10 dollars per million output tokens costs 33 dollars for this. In December 2026, Claude Sonnet 5.6 and GPT-6.2 Sol have this price [S18, S19]. Two judge calls per run, each with 3,000 tokens in and 300 out, add about 11 dollars. Batch processing makes the judge part half as expensive, if you can wait for hours [S19, S20].

The people cost more. Labelling these 200 cases at 4 minutes each is 13 hours of an expert. So protect Lena's time. Use code where code can decide, and ask her only about the hard cases.

**Tools.** You do not need a big platform to start. A file with cases, a script and a table are enough. If you name a tool, know that names change: OpenAI closed its own Evals platform on 30 November 2026 and points to Promptfoo [S21]. Databricks uses MLflow for this [S22]. Amazon and Google have evaluation inside their agent platforms [S23, S24]. In the interview, explain the method first and the tool second.

## The one-page evaluation plan

Copy this for a take-home task or a customer. The right column is the filled example.

| Part | Question | Talbach |
|---|---|---|
| Goal | What should be better, for whom? | Customers get a right answer in minutes, day and night |
| Worst mistakes | What must never happen? | Wrong refund, promise outside the policy, private data shown |
| Baseline | How good is it today? | 7 of 100 human replies break a rule |
| Golden set | How many, from where, who labels? | 200 test cases of 5 kinds, 100 dev cases, Lena decides, versions in Git |
| Graders | Which check for which failure? | Code for refund, handover, language. Judge for promises and missing questions |
| Judge check | How good is the judge? | 100 labels, recall 80%, specificity 92.5%, kappa 0.70. Goal: recall 90% with 50 failures |
| Trials | How many per case? | 3, all must pass |
| Gate | What blocks a release? | A critical case fails, rate under 95%, something worked before and fails now |
| Safety | Which attacks? | 15 in the set, one red team afternoon before launch |
| Online | What do we watch? | 200 random per week, 50 suspicious, repeat contacts |
| Alarm | When do we act, and who? | 23 or more failures of 200: you and Lena, same day |
| Renewal | Who keeps the set alive? | Lena's team adds 10 live cases each month |

## Four reported questions, solved

### 1. Evaluate this agent

::: {.reported title="golden dataset, regression suite, drift (prep site, no company named)"}
How would you evaluate this agent? Explain your golden dataset, your regression suite and how you notice drift. [S25]
:::

First ask back, for ten seconds: "What does the agent do, which action can hurt, and is it live already?" Then speak.

::: {.strong title="90 seconds, spoken"}
"First I ask the customer which mistake costs most, and which number is enough to go live. Then I start with real outputs, not with a metric. I read about 100 conversations with a person who knows the work. We name the failures and count them.

From this I build a golden set. It grows from 50 to about 200 cases: normal ones from real traffic, hard cases, attacks, and questions without an answer in the documents. An expert owns the labels.

For each case I check the final state first. Was exactly the right refund made? That is code. For meaning, like a wrong promise, I use an LLM judge with one yes-or-no question. I check that judge against human labels first. I run each case at least three times.

Cases that pass go into the regression suite. It runs on each change. One critical failure blocks the release, even if the average goes up. I compare two versions on the same cases, and I say how sure I am. With 200 cases I can see a difference of about 7 points, not 2.

After the launch I check a random sample each week, and repeat contacts. If live results are worse than offline results, the world has moved or my set is too easy. The new failures go back into the set."
:::

**Follow-ups you should expect:**

- *"How many cases?"* "50 to find big problems. 200 to see a difference of about 7 points between two versions on the same cases. For a claim like 'under 1% failures', about 300 without one failure."
- *"Who watches the judge?"* "A person. I look at recall and specificity, not only at agreement. And I check again when the judge model changes."
- *"What if you have one day?"* "Then 30 cases, code checks, and I read every output myself."

### 2. "It sometimes gives wrong answers"

::: {.reported title="make it measurable and fixable (prep site, no company named)"}
A customer says: "The agent sometimes gives wrong answers." How do you make this something you can measure and fix? [S25]
:::

**Step 1: take it seriously and get examples.** "Thank you. Can you send me the last ten, with the time and what you expected?" Do not defend the system.

**Step 2: define "wrong".** Look at the ten with the customer. Often "wrong" means three different things: a false fact, an old document, or a right answer to another question.

**Step 3: measure how often.** Complaints are not a rate. Take 200 random conversations. An expert marks each one. Result: 26 are wrong. That is 13%, with a range of 9% to 18%.

**Step 4: find the reason.** Open the traces of the 26 and group them.

| Reason | Count | Fix |
|---|---|---|
| Search found an old policy document | 14 | Update the index each night. Remove expired documents |
| The agent guessed and did not ask for the order number | 7 | Rule in the tool: no order number, no answer |
| Other | 5 | Collect more first |

Here, more than half of the "wrong answers" have nothing to do with the model. So do not start with the prompt. Look first. (The numbers in this case are invented.)

**Step 5: fix the biggest group and prove it.** The 26 cases go into the golden set. Run the old and the new version on the whole set, to see that nothing else broke. After two weeks, take a new random sample. Now 11 of 200 are wrong: 5.5%, range 3% to 10%. The drop from 26 to 11 is hard to explain by luck. These are two different samples, so McNemar does not fit. A test for two separate rates gives a p-value of about 0.01. But two weeks have passed, so check that the mix of topics is similar. The clean proof is the golden set: the 14 cases with old documents pass now.

**Step 6: keep it.** Agree on a limit, a weekly sample and an alarm. Give users a button "this is wrong" that stores the trace.

::: {.say title="to the customer"}
"You were right. About 13 of 100 answers had a mistake. More than half came from old documents, and we fixed that first. Now it is about 5 or 6 of 100. It will never be zero, so for refunds a person still decides. From now on you get this number every Monday, with the worst three examples."
:::

### 3. An agent that re-routes shipments, target 99%

::: {.reported title="evaluation harness (prep guide, no company named)"}
Design an evaluation harness for an AI agent that re-routes shipments. 500 warehouse managers use it. The target is a delivery rate of 99%. [S4]
:::

**First question: 99% of what?** This is the trap in the question. It can mean at least three things:

| Meaning | Who controls it |
|---|---|
| 99% of *all* shipments arrive on time | The whole company, and the weather |
| 99% of *re-routed* shipments arrive on time | The agent, carriers, free trucks |
| 99% of the agent's *decisions* are allowed and correct | The agent |

Say: "I would keep the first one as the business goal, and measure the agent with the other two."

**Check if the goal is possible.** Assume 10,000 shipments per day. 4% have a disruption, so 400. The other 96% arrive on time in 99.5% of the cases. Today people save 70% of the 400.

- Today: 0.96 × 99.5% + 0.04 × 70% = 98.3%.
- For 99%, the agent must save 348 of the 400, so 87%.
- If the normal part were only 98.5% on time, even a perfect agent could reach only 98.6%. Then 99% is impossible, and you must say it.

These numbers are assumptions. In the interview, ask for the real ones, then do the same calculation aloud.

**The harness.**

```mermaid {caption="Evaluation harness for the shipment agent"}
flowchart LR
  A["Past<br>disruptions"]
  B["Agent,<br>3 trials"]
  C{"Rules<br>kept?"}
  X["Block the<br>release"]
  D["Simulator"]
  E["Compare with<br>the manager"]
  A --> B --> C
  C -- no --> X
  C -- yes --> D --> E
```

1. **Cases.** Past disruptions: storm, broken truck, closed road, wrong stock, two problems at once. Store only what was known at that moment. If the agent can see the later arrival time, that is leakage.
2. **Hard rules, checked by code.** The route exists. The truck has space. Cold goods stay cold. Dangerous goods follow their rules. The cost limit holds. No shipment is booked twice. One break is a failure.
3. **Quality.** Would it arrive on time, and at what cost? Compare with what the manager did, and with the best choice that was possible.
4. **"Do nothing" cases.** Sometimes waiting is best. An agent that always acts is expensive.
5. **Failure cases.** The weather service does not answer. The stock data is two hours old. Does the agent notice it and call a person?

**The hard part: you do not know what would have happened.** This is the **counterfactual** problem. History shows the result of the manager's route, not of the agent's route. So you need a simulator, and you must test it first. Replay the managers' old decisions. Compare the simulated arrival with the real one. If it is often wrong, trust only the hard rules and a live pilot.

**How many cases show 99%?** Say you want to prove: fewer than 1% of the decisions break a rule.

- With no failure, you need **299 cases** (one-sided, 95%). Why? Say the true failure rate is 1%. Then the chance of 299 clean cases in a row is 0.99 to the power of 299. That is just under 5%.
- With one failure allowed you need 473, with two 628.
- 100 cases with 99 right prove little. The true rate can be anywhere from about 95% to 99.8%.
- A good agent can fail this exam. If it truly breaks 0.5%, it gets through 299 clean cases only in 22% of the tries. A fairer plan is 1,941 cases with at most 12 failures. Then this agent passes in 80% of the tries.

```{.python include="code/ch09/eval_stats.py" region="zero"}
```

And count **events**, not only shipments. 300 shipments from 10 storms are not 300 independent cases. Shipments in one storm share the same problem. **Intraclass correlation** measures how alike they are: 0 is not at all, 1 is the same. With only 0.2, the 300 shipments are worth about 44 independent cases. So collect many different events.

**Go live in steps.** First shadow mode: the agent suggests, nobody acts on it. Then the manager approves each suggestion. 400 disruptions per day for 500 managers is less than one per manager, so this is easy to do. Then automatic for cheap changes that can be undone. Measure in groups of warehouses, some with the agent and some without. Watch the on-time rate, cost per shipment, and how often managers say no, with the reason.

::: {.say title="the short version"}
"99% needs a definition first. I keep on-time delivery as the business goal. I grade the agent on rules kept and shipments saved. Rules are code, quality comes from a tested simulator, and the comparison is today's manager. To show fewer than 1% rule breaks I need about 300 clean cases from many different events. Then I go from shadow to approval to automatic, one group of warehouses at a time."
:::

### 4. Catch failures before the customer does

::: {.reported title="listed for OpenAI interviews"}
Which evals would you build to catch failures before a customer sees them? [S26]
:::

Do not list metrics. Start from failures. "I ask what would hurt this customer most, and I put a check at the earliest place where I can catch it."

| Failure | Check | When | Blocks? |
|---|---|---|---|
| Broken format, missing field | Code, schema | Each commit and live | Yes |
| Wrong action, wrong amount | Final state on critical cases | Each commit | Yes |
| Something worked before and fails now | Regression suite | Each release | Yes |
| Wrong or unsupported claim | LLM judge, checked by people | Each release | Under the limit |
| Invents an answer | Questions without an answer | Each release | Under the limit |
| Attack works | Attack cases, red team | Each release | Yes |
| Good on average, bad for one group | Results per language, customer, topic | Each release | If one group drops |
| Too slow, too expensive | Load test, cost per solved task | Before launch | Over the limit |

Then add the two layers that find what you did not think of. Shadow mode shows real inputs without risk. A **canary** release gives the new version to 5% of the users first.

**Close with honesty:** "No test catches everything. So I also make failures small: limits in code, a person for risky actions, and a fast way back to the old version."

## Twelve interview questions

Questions marked (reported) come from the sources. The others are practice questions made for this book.

**1. How did you evaluate your system? Was it measured, or was it a feeling?** (reported by an AWS candidate [S27]; a prep guide lists it for OpenAI [S26])
Use a real project and five sentences. Name the worst failure, the cases, the grader, the number before and after, and what you still do not know. If you only had a feeling at that time, say it. Then say what you would measure now. Honesty is better than an invented number.

**2. Is a test set of 10 cases enough?** (reported by an AWS candidate [S27])
"No, not for a decision. 8 of 10 fits a true rate from 49% to 94%. A system that is right in 70% still gets 8 or more in 38% of the tries. Ten cases find big bugs. For a release I want about 200, and more for rare, expensive mistakes." The candidate understood this question wrongly. It is about statistics, not about the number of rules.

**3. How do you notice that the test set no longer fits reality, and when do you update it?** (reported by an AWS candidate [S27])
"Three signs. Live topics differ from the topics in the set. The live sample is clearly worse than the offline score. Users correct things that no test case covers. I add live failures each month, remove expired cases, and I update at once when a rule changes. Each version gets a new baseline."

**4. Why not one judge that gives a score from 1 to 10?**
"Because nobody can act on a 6. One question per judge, pass or fail, with a reason. Then I can check each judge against people, and I know what to fix."

**5. Your judge agrees with people in 90% of the cases. Is it good?**
"I cannot say yet. If 90% of the answers are good, a judge that always says 'pass' also gets 90%. I want to see recall, specificity and kappa. And I ask how often two people agree with each other. I do not expect more from the judge."

**6. Offline you have 95%, but users complain. What do you do?**
"I believe the users. I take a random live sample and label it. Then I compare. Is the golden set too easy, too old, or missing a group? Does the grader check something that users do not care about? New failures go into the set."

**7. Version B passes 88%, version A 82%, on the same 200 cases. Do you ship B?**
"I look at the changed cases. If 18 got better and 6 got worse, luck is unlikely, with p about 0.02. Then I read the 6. If one is critical, I do not ship. I also compare cost, speed and the results per group."

**8. How do you test an agent that behaves differently each time?**
"Several trials per case, a clean start for each one, and I grade the final state. For a customer agent I want all trials to pass. 90% per try means only 59% for five tries in a row."

**9. How do you start without labelled data?**
"Two hours with three experts give me about 60 cases. Then shadow mode gives me real inputs. In the pilot a person corrects each draft, and each correction becomes a label."

**10. The customer wants 100% accuracy. What do you say?**
"I ask how good people are today, and which mistake would really hurt. For that mistake I build a hard limit in code or a human check. For the rest we agree on a number, a test set and an alarm. I do not promise 100%, because no test can prove it."

**11. A new model is first on the leaderboard. Do you switch?**
"Not because of the leaderboard. The model may have seen the public questions, and they are not my customer's work. I run old and new on the same golden set, with the same trials. I look at the changed cases, the critical cases, each language, cost and speed. I may have to adapt the prompt. If the judge is from the same family as the new model, I check it again. Then shadow mode or a canary."

**12. How do you evaluate a summary, where many answers are right?**
"I split 'good' into checks. An expert writes the points that must be in it. I count how many are there. Another check looks for claims that are not in the source. For style I show experts two versions without names and ask which one they would send."

## Check yourself

1. **Name the first step of an evaluation.** Read real outputs and name the failures. Metrics come later.
2. **What is the difference between a capability and a regression suite?** The first shows what does not work well yet. The second protects what works.
3. **Your judge has a recall of 80%. What does this mean?** It finds 80 of 100 real failures and misses 20.
4. **No failure in 100 attack cases. What can you say?** The failure rate for this kind of attack is probably below 3%. It is not zero.
5. **When do you use pass@k and when pass^k?** pass@k when one good try is enough. pass^k when every try must work.
6. **Why do you compare versions on the same cases?** You then look only at the cases that changed, so you see smaller differences.
7. **Why can 28% precision be a good choice?** When a miss costs much more than a false alarm.
8. **What are the three exit codes of the runner, and why three?** Go, blocked, and evaluation broken. A broken test must never look like a good result, and an API problem must not look like a regression.

## Remember

- Read first, count second, measure third.
- Cases from real life, labels from an expert, versions like code.
- Use the cheapest grader that can really decide: code, then judge, then people.
- A judge is a model. Check it with a confusion matrix, not only with agreement.
- Always say the size with the rate. 90% of 20 and 90% of 1,000 are different facts.
- One critical failure stops a release, even when the average goes up.
- Random samples give rates. Suspicious samples give ideas. Never mix them.
- "It must be accurate" becomes: which mistake, which number, which cases, who signs.

## Sources

S1. How I prepared for the OpenAI FDE interview process, Gaijineer blog (anonymous first person). https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read for our research notes, Dec 2026)
S2. Google L5 FDE thread, Blind (anonymous candidate). https://www.teamblind.com/post/google-l5-fde-vs-remain-amazon-l5-sde-62xhdrm8 (read for our research notes, Dec 2026)
S3. LangChain Forward Deployed Engineer interview experience, Exponent. https://www.tryexponent.com/experiences/lang-chain-forward-deployed-engineer-interview-8c2ffb (read for our research notes, Dec 2026)
S4. Forward deployed engineer interview guide 2026, Aced. https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read 23 Dec 2026)
S5. Demystifying evals for AI agents, Anthropic. https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents (read 23 Dec 2026)
S6. LLM evals FAQ, Hamel Husain's blog. https://hamel.dev/blog/posts/evals-faq/ (first part read 23 Dec 2026)
S7. Shankar and others, Who Validates the Validators?, 2024 (abstract). https://arxiv.org/abs/2404.12272 (read 23 Dec 2026)
S8. Evaluation best practices, OpenAI. https://developers.openai.com/api/docs/guides/evaluation-best-practices (read 23 Dec 2026)
S9. Develop tests, Claude docs. https://platform.claude.com/docs/en/test-and-evaluate/develop-tests (read for our research notes, 23 Dec 2026)
S10. Panickssery, Bowman, Feng, LLM Evaluators Recognize and Favor Their Own Generations, 2024 (abstract). https://arxiv.org/abs/2404.13076 (read 23 Dec 2026)
S11. McHugh, Interrater reliability: the kappa statistic, 2012. https://pmc.ncbi.nlm.nih.gov/articles/PMC3900052/ (read 23 Dec 2026)
S12. Zheng and others, Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena, 2023. https://arxiv.org/pdf/2306.05685 (read 23 Dec 2026)
S13. Yao and others, τ-bench, 2024 (abstract). https://arxiv.org/abs/2406.12045 (read 23 Dec 2026)
S14. Confidence intervals for proportions, NIST/SEMATECH e-Handbook. https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm (read 23 Dec 2026)
S15. Miller, Adding Error Bars to Evals, 2024. https://arxiv.org/pdf/2411.00640 (read 23 Dec 2026)
S16. He and others, Defeating Nondeterminism in LLM Inference, Thinking Machines Lab, September 2025. https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/ (read 23 Dec 2026)
S17. Migration guide for Claude Opus 5.6, Claude docs. https://platform.claude.com/docs/en/models/opus-5-6/migration-guide.md (first part read 23 Dec 2026)
S18. Claude Sonnet 5.6 overview, Claude docs. https://platform.claude.com/docs/en/models/sonnet-5-6/overview.md (read for our research notes, 23 Dec 2026)
S19. Pricing, OpenAI API docs. https://developers.openai.com/api/docs/pricing (read for our research notes, 23 Dec 2026)
S20. Batch processing, Claude docs. https://platform.claude.com/docs/en/build-with-claude/batch-processing (read for our research notes, 23 Dec 2026)
S21. Deprecations, OpenAI API docs. https://developers.openai.com/api/docs/deprecations (first part read 23 Dec 2026)
S22. Evaluation and monitoring with MLflow 3, Databricks docs. https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/ (read for our research notes, 23 Dec 2026)
S23. What is Amazon Bedrock AgentCore, AWS docs. https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html (read for our research notes, 23 Dec 2026)
S24. Gemini Enterprise Agent Platform overview, Google Cloud docs. https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview (read for our research notes, 23 Dec 2026)
S25. FDE interview questions, A10X. https://a10x.dev/blog/forward-deployed-engineer-interview-questions (read 23 Dec 2026)
S26. OpenAI forward deployed engineer interview guide, Aced. https://www.aced.io/guides/openai-forward-deployed-engineer-interview (read 23 Dec 2026)
S27. AWS FDE phone interview, Singapore, November 2026, PracHub (one anonymous candidate). https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read 23 Dec 2026)
S28. Zhang and others, A Careful Examination of Large Language Model Performance on Grade School Arithmetic, 2024 (abstract). https://arxiv.org/abs/2405.00332 (read 23 Dec 2026)
