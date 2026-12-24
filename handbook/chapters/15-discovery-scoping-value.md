# Discovery, scoping and business value

After this chapter you can sit with a customer who says "we want AI" and leave with a clear first project. You can ask the right questions, map the work, calculate the value and write a one-page scope. You can also say when AI is the wrong answer.

::: {.added title="Start here"}
**In plain words:** This chapter teaches you to turn "we want AI" into a clear, small first project. You ask the right questions and work out the money it saves. This is how you win the customer's trust.

**Time:** about 40 minutes to read and 20 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch15
python3 calc_roi.py
python3 -m pytest -q test_calc_roi.py
```

**You should see:**

```text
Time value saved, everybody uses it        286,875 EUR
Cost of extra errors                       -25,500 EUR
Left when 80% of drafts are used           209,100 EUR
Running cost                               -48,000 EUR
Net result per year                        161,100 EUR
```

The full expected output is in `out_base.txt` and `out_sensitivity.txt`. The script writes these two files again, with the same text. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Capstone: a policy assistant for a Singapore bank" in this edition.
:::

**Discovery** means finding out what the customer really needs before you build. **Scoping** means deciding what you will build, what you will not build, and how both sides will know it is done.

Companies ask for this. Chapter 3 uses 28 job posts. Of these posts, 18 name customer discovery and 19 name scoping and delivery. One Google Cloud post in Germany requires experience in leading technical discovery sessions [S1].

One example runs through the whole chapter. Falkenberg Logistics moves goods for other companies by truck. It has 40 dispatchers. A dispatcher plans trucks and solves problems during the day. The company, its people and all its numbers are invented.

## Why projects fail

RAND, a research organisation, has a useful study. In 2023 its researchers interviewed 65 people who build AI: 50 from industry and 15 from universities [S2]. They found five main reasons in industry [S2]:

1. **The problem is misunderstood.** Leaders name the wrong problem or the wrong success number. Or they expect too much, too fast. 84% of the industry group named a leadership reason like this as a main cause.
2. **The data is not good enough.** Either the quality is low, or the data was collected for another purpose. 30 of 50 people spoke about data quality.
3. **The team loves the technology more than the problem.** 16 of 50 named this.
4. **There is no infrastructure.** Nobody planned for deployment, monitoring and data pipelines.
5. **The task is too hard for today's AI.**

Know the limits of this study. Most of the people were engineers, not managers, so they may blame leaders too often. The study also left out projects that only used ready-made language models with prompts [S2]. Good discovery prevents reasons 1, 3 and 5.

::: {.warn title="two famous numbers"}
You will hear "80% of AI projects fail". RAND only repeats that number from a magazine article. It did not measure it [S2]. You will also hear "95% of AI pilots fail". That comes from a 2025 MIT report with 52 interviews and 153 survey answers. I read a news article about it, not the report. The article uses the 95% for three different things: no return, no measured profit, and never in production [S3]. Do not use these numbers as facts in an interview. Say: "Many pilots never show a business result, and the reasons are mostly not the model."
:::

## The people in a customer company

A customer is never one person. Each person can help or stop your project.

| Person | Wants | Fears | What you do |
|---|---|---|---|
| Sponsor: senior person who wants the project | A visible result this year | Looking foolish | Give short, honest updates. No surprises |
| Budget owner: pays | A clear return | Costs that grow | Show the calculation and the running cost |
| Champion: helps you from inside | Success for the team | Being left alone if it fails | Give them facts and credit |
| End user: does the work | An easier day | Losing the job, extra clicks | Watch them work. Fix their biggest daily pain first |
| IT team: runs the systems | Few surprises | One more system to support | Bring a diagram early. Ask about standards |
| Security | Control over data and access | A data leak with their name on it | Ask for their checklist in week one |
| Legal and data protection | Clear purpose, clear contracts | A complaint or a fine | Write down which data goes where |
| Works council | Fair treatment of employees | Hidden monitoring, job cuts | Inform early. Log no more about people than needed |
| Blocker: is against it | Often a past promise kept | Loss of control | Meet alone. Ask what went wrong before |

One person can have two roles. In a small company the sponsor is also the budget owner. In every first meeting, ask: "Who else must say yes before this can go live?"

### Works councils in Germany

A **works council** (Betriebsrat) is a group that employees elect to represent them. Not every company has one, so ask. It has real legal rights. Chapter 13 has the details.

- The employer must inform the works council in good time about planned work processes, including the use of AI. It must also discuss the effects on employees [S4].
- The works council decides together with the employer about technical devices that can monitor behaviour or performance. The law says "designed to monitor" [S4]. But this is read widely (see Chapter 13): it is enough that the tool is able to do it. A purely theoretical chance is not enough [S14]. If they cannot agree, a conciliation board decides [S4].
- When it must judge the use of AI, the law treats calling an expert as necessary [S4].

A German law firm writes that this second right regularly applies when AI systems are introduced [S5]. Your tool is an example. If it logs which dispatcher corrected which message, a manager could compare people. So never say "our tool is not built for monitoring, so this does not matter". Ask early, and build reports by team and not by person. Plan time for a written agreement. This is not legal advice. The customer talks to its own legal team and works council.

## How to run a discovery call

A first call needs 45 to 60 minutes. Do your homework first. Read the company website, the last yearly report and the job posts. Write down your guess about the problem.

Three rules make you good at this.

**Ask about the past, not about opinions.** "Would you use this?" gets a polite yes. "What did you do the last time this happened?" gets the truth.

**Ask for real examples.** Say: "Can you show me the last ten emails like this?" Ask for ugly ones too. If the data is private, ask for a version without names, or look at it on their screen.

**Watch people do the work.** Sit next to one user for one or two hours. Write down each step, each system, each copy and paste, each private Excel file. Ask "why did you do that?" without judging.

A simple agenda for the call:

| Minutes | Part | Your goal |
|---|---|---|
| 0-5 | Say who you are, the goal and the plan | They know what they get from this call |
| 5-15 | Their goal and why now | Find the number behind the wish |
| 15-35 | One real case from last week, step by step | See the work as it is |
| 35-45 | Data, systems, rules, people | Find what can stop the project |
| 45-55 | Say it back in your own words | They correct you |
| 55-60 | Next step with name and date | Real example data, a visit, a second call |

### The 25 best questions

You will not ask all 25 in one call. Pick eight to ten. In an interview, be ready for "why would you ask that?"

#### Goal and money

| Question | Why you ask it |
|---|---|
| 1. What should be different in six months? | You get a result, not a feature |
| 2. Why now? Is a date or a budget already promised? | You learn the pressure and how big the first step can be |
| 3. Which number would show success? | A wish becomes measurable |
| 4. What is that number today, and who measures it? | This is your baseline. Often nobody has it |
| 5. What does one bad case cost you? | You need it for the value calculation |

#### The work today

| Question | Why you ask it |
|---|---|
| 6. Can you walk me through the last real case? | Real steps, not the official process |
| 7. How often does this happen, per day and at peak? | Volume decides value and architecture |
| 8. How long does each step take? How long does it wait? | Waiting is often bigger than working |
| 9. Which cases are the hardest? | These become your test cases |
| 10. What do people do when the system is wrong or down? | You find hidden work and your fallback |

#### Data and systems

| Question | Why you ask it |
|---|---|
| 11. Where does the information live, and who owns it? | Access is often the longest wait |
| 12. Can I see twenty real examples, also bad ones? | You check feasibility on day one |
| 13. Do you have old cases with the right answer? | You can build a test set from them |
| 14. Is there an API, and a test system? | It decides how fast you can connect |
| 15. How fresh must the data be? | "Yesterday" and "now" are two designs |

#### Risk and rules

| Question | Why you ask it |
|---|---|
| 16. What is the worst thing a wrong answer can cause? | It decides if a human must check |
| 17. How many mistakes do people make today? | The fair comparison is not zero |
| 18. Which data may not leave the company or the country? | It can remove whole architectures |
| 19. Who must approve this: security, legal, works council? | Their time goes into your plan |
| 20. What have you tried, and which tools do you already use for this? | You find old pain, and what you must build on |

#### People and decision

| Question | Why you ask it |
|---|---|
| 21. Who will use it every day? Can I watch them? | Users decide if it lives |
| 22. Who owns it after we leave? | No owner means it dies |
| 23. Who decides, and how do you decide? | You learn the way to a yes |
| 24. What would make you stop the project? | You get honest exit rules |
| 25. What should I have asked you, but did not? | It often opens the most useful part of the call |

::: {.practice title="what to ask first"}
"What questions would you ask the customer before designing anything?" A prep site lists this as a sample question for OpenAI interviews. It does not say that a candidate reported it [S6].

Give a short, ordered answer. Take one question from each group: result and number, last real case, data and access, worst mistake, user and owner. For each, say how the answer would change your plan.
:::

## A full discovery dialogue

This situation is close to what candidates report. At Google Cloud, one had a 60-minute design round. The interviewer played a CTO (chief technology officer), and discovery and scoping were part of the talk [S10]. At Anthropic, one had a round with an imaginary client [S11]. The dialogue below is made for this book. It is shorter and friendlier than real life. Chapter 16 has the hard version.

This is the first call with Falkenberg. Dr. Keller is head of operations and the sponsor. Mr. Brandt leads the dispatch team. The notes explain each move. Read the "You" lines aloud once.

::: {.script title="first call, 45 minutes"}
**Keller:** We want to use AI to reduce delays. Our board asks about it every month. What can you build?

**You:** I would like to understand the delays first, so that we build the right thing. When we talk again in six months, what should be different?

*Note: You do not offer a solution. You ask for the result.*

**Keller:** Fewer late deliveries. About 8% arrive late now.

**You:** How many shipments is that per day? And what does one late delivery cost you?

*Note: Percent alone means nothing. You need volume and cost.*

**Keller:** We move 2,500 a day, so about 200 are late. The cost depends on the contract. Finance can tell you.

**You:** Thank you. I will ask finance. Mr. Brandt, think of the last late delivery you remember. What happened, from the beginning?

*Note: You leave opinions and go to one real case. You also bring in the person who knows the work.*

**Brandt:** Yesterday. A truck from Poznań broke down at seven. The carrier wrote us an email at ten past seven. We saw it at nine. By then the customer had already called, angry.

**You:** So the information was there for almost two hours. Is that usual?

*Note: You say the fact back and test if it is a pattern.*

**Brandt:** Every day. All carriers write to one shared inbox. About 600 messages a day with a new, later time. Most delays are small and we still arrive in time. German, Polish, English, some with a PDF.

**You:** What does a dispatcher do with one message?

**Brandt:** Open it, find the shipment, type the new arrival time into the TMS.

**You:** TMS is your transport management system, correct? How long does that take?

*Note: You check the abbreviation. A wrong guess is expensive.*

**Brandt:** Yes. Maybe four minutes. More if the shipment number is missing.

**You:** Four minutes of work, but two hours of waiting. Do you know how many late deliveries had such an early warning?

*Note: This is the key question. It checks if this step matters for the real goal.*

**Brandt:** No. Nobody has counted that.

**You:** Could we count it together? We take 100 late shipments from last month and look for the reason. It takes one day. If the warning was there in only a few cases, we should solve something else.

*Note: You offer a cheap test that can prove you wrong. This builds trust.*

**Keller:** Good. But honestly, I hoped for a system that predicts delays before they happen.

**You:** That may be a good second step. Prediction needs clean history about traffic, trucks and reasons. Do you store the reason for a delay today?

*Note: You do not say no. You name the condition and ask for the fact.*

**Brandt:** No. There is a field, but nobody fills it.

**You:** Then prediction has nothing to learn from yet. The first step could also create that data. What is the worst thing that happens if a new arrival time in the TMS is wrong?

*Note: You connect their wish to the first step. Then you ask about risk.*

**Brandt:** We tell the customer the wrong time. Extra calls, sometimes we pay. Say 40 euros each.

**You:** How often does this happen today, when people type it?

**Brandt:** One in two hundred, perhaps.

**You:** That helps. A tool will not be perfect, so we should compare it with that. Who else must agree before a tool like this can go live?

*Note: The human error rate is your fair comparison. Then you look for hidden decision makers.*

**Keller:** IT, our data protection officer, and the works council.

**You:** I would like to meet them in the first two weeks, not at the end. Let me say back what I heard. Around 200 shipments a day are late. Carriers often warn you by email, but the message waits. We do not know yet how often this is the reason. Did I miss something?

*Note: The summary is your most powerful tool. People correct you, and they feel heard.*

**Brandt:** The night shift. Nobody reads the inbox between ten and five.

**You:** Good point, thank you. Next steps: Mr. Brandt sends me 20 real messages by Wednesday, with names removed. On Thursday I sit next to one of your dispatchers for two hours. On Friday we count the 100 late shipments. Dr. Keller, on Monday I tell you if this is the right first project. Is that fine?

*Note: Every next step has a person and a day. You promise an answer, not a product.*
:::

## From a wish to a problem statement

"Use AI to reduce delays" is a wish. You cannot test it or finish it. Turn it into a problem statement with this pattern:

> When [situation], [person] must [work]. Today this takes or costs [number]. It causes [effect]. We want [measurable result] by [date], without [limit].

The team counted 100 late shipments. In 38 cases a carrier had warned in time, but nobody acted on it in time. 27 had traffic or weather as the reason. 20 were loaded late in the warehouse. 15 had a wrong address or wrong data. Now you can write:

::: {.example title="problem statement for Falkenberg"}
When a carrier reports a delay by email, a dispatcher must read it, find the shipment and type the new time into the TMS. Today half of these messages wait more than 95 minutes before someone opens them (inbox time stamps, two weeks). In 38 of 100 checked late shipments, a warning came but nobody acted on it in time. By the end of June, we want 90% of delay messages in the TMS within 15 minutes. This counts for messages that arrive in staffed hours, from 5:00 to 22:00. At most 1 in 100 entries may be wrong.
:::

**Say what the project does not do.** It does not stop trucks from breaking down. It gives dispatchers the news early enough to act and to tell the customer. Say this to Dr. Keller now, because her wish was "fewer late deliveries".

**Use the night fact.** Nobody checks a draft between ten and five, and about one message in ten arrives then. You have three choices. Measure only staffed hours, send night delays to a person on call, or later book very sure cases automatically. The first project takes the first choice. At five in the morning, the early shift finds a sorted list of about 60 messages.

::: {.reported title="use AI to reduce delays (a site that sells training calls it a real example, no company named)"}
A logistics company says: "Use AI to reduce delays." Turn it into a first project. [S7]

The page says that the process is scored, not the final answer [S7]. Use the path of this chapter: number, real case, step, data, small first project, exit rule. Chapter 23 has more cases of this kind.
:::

## Map the workflow and find the step

Draw the work before you draw the software. For each step write: who, which system, minutes of work, minutes of waiting, and what goes wrong.

| Step (times in minutes) | Work | Wait | What goes wrong |
|---|---|---|---|
| Message lies in the shared inbox | 0 | 95 | Nobody reads it, above all at night |
| Open and read | 1.5 | 0 | Three languages, PDFs |
| Find the shipment | 1 | 0 | Number missing or typed wrong |
| Type the new time into the TMS | 1.5 | 0 | Typing mistakes |
| Decide what to do | differs | 0 | Too late to change anything |

The work is 4 minutes. The wait is 95 minutes. So for a typical message, nothing happens in 96% of the time. This changes the design. Faster typing saves some money. Reading the message at once changes the result for the customer.

```mermaid {caption="The new workflow at Falkenberg. AI works only in the green steps. A person checks every draft."}
flowchart LR
  B["AI reads and sorts<br>every message"] --> C{"Sure<br>enough?"}
  C -- yes --> E["AI writes<br>a draft"]
  C -- no --> F["Dispatcher does it<br>by hand, now"]
  E --> G["Dispatcher checks<br>and accepts"]
  style B fill:#d9efdf
  style E fill:#d9efdf
```

The new list replaces the old inbox. It also helps when the AI is not sure: the message still stands at the top, with an alarm. This is why the 90% goal is possible, although only 85% of messages get a draft. Check the load too. In staffed hours, about 32 messages arrive per hour, with about 2 minutes of work each. That is little work for a whole shift.

AI often fits a step with four signs. There are many cases. The input is free text or images. A person can check the result quickly. A mistake can be repaired. AI fits badly where the step is a decision with high damage and no time to check.

## Choose the first use case

Customers bring a list of ideas. Score them together in a workshop. Give 1 (bad) to 5 (good) for each point and multiply by the weight. For risk, 5 means low risk.

| Point (weight) | Read carrier messages | Customer chatbot | Predict delays |
|---|---|---|---|
| Value (3) | 4 | 3 | 5 |
| Feasible today (2) | 4 | 4 | 2 |
| Data ready (2) | 4 | 2 | 1 |
| Low risk (2) | 4 | 2 | 3 |
| Clear owner (1) | 5 | 2 | 2 |
| **Total (of 50)** | **41** | **27** | **29** |

The talk about each score is worth more than the total. Two rules help. First, a 1 in "data ready" or in "clear owner" stops an idea for now, even with a high total. Second, the first project should be useful alone, small, and visible.

## When not to use a language model

A **large language model (LLM)** is a model that reads and writes text. It is flexible, but it costs money per call and can be wrong in new ways. An AWS candidate was asked when to use an LLM and when to write a normal program [S12]. Google's own rules for machine learning start with this point: do not be afraid to launch without it [S8].

| Situation | Better choice |
|---|---|
| The rule is clear and fixed ("over 5,000 euros needs two signatures") | Normal code |
| The data is already in tables ("sales per region") | SQL and a report |
| You need exact math | Code. The LLM may only choose which function to call |
| Predict a number from many clean rows | Classic machine learning |
| The input could be fixed at the source | A web form or an API for the carriers |
| Twenty cases per month | Do it by hand, with a checklist |
| A mistake is very expensive and nobody can check | Do not automate this step |

At Falkenberg, ten big carriers may send half of all messages. For them, a direct data connection is better than AI. Say this to the customer.

## Success metrics and the baseline

A **baseline** is the number before you change anything. Without it you cannot prove that you helped. Measure it before the pilot, for about two weeks. Use three levels and one guard.

| Level | Falkenberg example | Today | Goal |
|---|---|---|---|
| Business: does the company win? | Late deliveries the customer heard about too late | count in the baseline | half of it |
| Product: does the work get better? | Delay messages in the TMS in time (staffed hours) | half wait over 95 min | 90% within 15 min |
| Model: is the AI good? | Right shipment and time, in a test | no value yet | 97% of drafts |
| Guard: what may not get bad? | Wrong entries after the check | 0.5% (a guess, measure it) | at most 1% |

The "38 of 100" was a one-time hand count. For every week, take a business number that the TMS can report. And watch all levels. A model can be 97% right and nobody uses it. Then the business number does not move.

## The value calculation

**ROI** (return on investment) means: what you get back, minus what you paid, divided by what you paid. The same AWS candidate had "saved working days" on the CV and was asked how this number was calculated [S12]. These are the inputs of a small model:

```{.python include="code/ch15/calc_roi.py" region="inputs"}
```

**Coverage** is the share of messages where the tool gives a draft. For the other 15% it says "not sure", and a person does the work by hand. **Review** is the time to check one draft. **Adoption** is the share of drafts that people really use. Some will ignore it and type everything again.

### Step by step

1. **Today.** 600 messages times 4 minutes is 2,400 minutes. That is 40 hours per day.
2. **With the tool.** 85% need a 1 minute check. 15% still need 4 minutes. The average is 0.85 + 0.6 = 1.45 minutes. That is 14.5 hours per day.
3. **Saved time.** 40 minus 14.5 is 25.5 hours per day. Times 250 days and 45 euros, this is 286,875 euros per year. The hourly cost must come from the customer's finance team. Do not guess it.
4. **Cost of mistakes.** The tool makes a draft for 510 messages per day. After the check, 1% are wrong instead of 0.5%. That is 2.55 more mistakes per day. At 40 euros each, this costs 25,500 euros per year. One assumption is hidden here: 3% of the drafts are wrong, and the person catches two of three. Test this in the pilot.
5. **Real use.** People use only 80% of the drafts. Some will always type it again. So 261,375 euros become 209,100 euros.
6. **Running cost.** 48,000 euros per year. This is 3,000 for model calls (150,000 messages at 2 cents) and 45,000 for hosting, monitoring and part of a person who owns it.
7. **One-time cost.** 150,000 euros. The project team costs 120,000 (about 85 days at 1,400 euros). This is 55 build days and 30 pilot days, see the estimate below. The customer's own people cost 30,000 (60 days at 500 euros). Many calculations forget the second part.
8. **The clock.** Full use starts after 20 weeks: 9 weeks of build, 6 of pilot, 5 of roll-out. Before that, count no benefit.

```{.text include="code/ch15/out_base.txt"}
```

A beginner would say 450,000 euros per year: all the time that people spend today. The honest answer is 161,100. Always say which clock you use. From full use, the money is back in 11 months. From the project start it takes 16 months, and the first year ends with minus 51,000 euros. Finance counts from the first euro. So give the second number.

### Is saved time saved money?

Only if something changes. 80% of 25.5 hours is 20.4 hours per day, about two and a half full-time jobs. Ask the sponsor what will happen with this time: less overtime, no new hiring, or more time to save late shipments? If the answer is "nothing", write zero in the money line.

There is also possible extra value. On 76 late shipments per day, nobody acts on a warning in time. If early news saves 10% of them, that is 1,900 per year. At 30 euros each, it would be 57,000 euros. Show this as a separate line called "possible, not proven". Never mix proven and hoped money.

### Sensitivity check

A **sensitivity check** changes one input at a time and looks at the result.

```{.text include="code/ch15/out_sensitivity.txt"}
```

Read the table like this:

- Payback counts from the project start. Mistakes after the check, adoption and review time move the result most. The price of the model hardly matters here: 3,000 of 48,000 euros.
- If the check takes 3.1 minutes instead of 1, the yearly gain is zero. So measure the review time in the pilot, in week one.
- Two medium problems together hurt much more than each one alone. With 2 minutes of review and 50% use, the payback is 56 months, not 16.
- "At the Go limits" is the weakest pilot result that still counts as a success. See the pilot plan.

This is the core of the model:

```{.python include="code/ch15/calc_roi.py" region="model"}
```

::: {.say title="how do you estimate the value?"}
"I start with the volume and the time per case today. Then I subtract the time people still need to check the result. I subtract the cost of new mistakes, and I multiply by real adoption, not 100%. Then I take away the running cost. At the end I change the two weakest numbers to see if the project still makes sense. I would check the inputs with the customer's finance team, because they must believe them."
:::

## The scope document

A scope document is one page that both sides sign or confirm by email. The most important part is the list of things you will **not** do. The middle column is the template. The right column is the filled example.

| Part | Question it answers | Falkenberg |
|---|---|---|
| Problem | What hurts, with a number? | Delay messages wait 95 minutes (median). In 38 of 100 late shipments nobody acted on a warning in time |
| Goal | What will be true, and when? | 90% of delay messages from staffed hours in the TMS within 15 minutes, by 30 June |
| Users | Who uses it? | 8 dispatchers in the pilot, then 40 |
| In scope | What do we build? | Read emails and PDFs in German, Polish, English. Every delay message in a sorted list within 2 minutes, with or without a draft. Review screen |
| Out of scope | What do we not build? | Night alarms, phone calls, photos, customer messages, delay prediction, automatic booking |
| Data and access | What do we need, from whom, until when? | Read access to the inbox and TMS test system. From IT, by 18 January |
| Limits | Which rules apply? | Data stays in the EU. No reports about single employees |
| Acceptance | How do we know it is done? | See the list below |
| Roles | Who decides, who owns it later? | Decides: Keller. Owns: Brandt. Technical owner: IT |
| Risks | What can go wrong, what do we do? | Late TMS access: start with exported files |
| Time and cost | When, how much? | Start 11 January. 9 weeks build, 6 weeks pilot, 5 weeks roll-out. Full use from 31 May. 150,000 euros |

**Acceptance criteria** are checks that everyone can answer with yes or no. These are:

- The dispatch team draws 470 random messages from last month. This gives about 400 drafts. At least 96% (384 of 400) have the right shipment and the right time.
- The tool says "not sure" for at most 84 of the 470 messages (18%).
- Every message is in the sorted list within 2 minutes.
- If the model or the TMS is down, the message stays visible in the old inbox. Nothing is lost.
- A dispatcher can correct a draft without leaving the screen.
- IT can install a new version and go back to the old one with the written guide, without our help.

Why 96% and 18%, when the goals are 97% and 15%? Because a test has noise. If 388 of 400 are right (97%), the true rate is probably between 94.8% and 98.3%. With 97 of 100, it is between 91.5% and 99% (95% range, Wilson method, see Chapter 9).

Now turn it around. A tool that is truly 97% right passes the 96% line in 9 of 10 tests. With a line at 97%, the same good tool would fail 4 times in 10. A tool that is only 94% right passes the 96% line in about 1 of 20 tests. So put the line a little below the goal, and say why. And let the customer draw the messages by chance. Then nobody can say later that the test was too easy.

## Start with a walking skeleton

An **MVP** (minimum viable product) is the smallest version that gives real value to real users. A **walking skeleton** is even earlier. It is a very thin version that goes through every system from start to end.

At Falkenberg, the walking skeleton reads one email from the real inbox. It finds one shipment number with a simple rule, shows it on an ugly page and writes one value to the TMS test system. There is almost no AI in it. But now you know that access, network, login and write-back work. Google gives similar advice for machine learning: keep the first model simple and get the infrastructure right [S8]. The wrong order is common: three weeks of prompt work, and then nobody can give access to the TMS.

## Pilot plan with exit rules

A **pilot** is a limited test with real users and real data. Write the exit rules before you start. Later, everyone will find reasons to continue.

| Weeks | What happens | You learn |
|---|---|---|
| Before | Measure the baseline for two weeks | What you compare with |
| 1-2 | Shadow mode: the tool runs, but nobody acts on it | Quality on real messages, without risk |
| 3-6 | 8 of 40 dispatchers use it every day | Review time, adoption, real mistakes |
| End of 6 | Decision meeting, 60 minutes, date fixed now | Go, fix or stop |

One fifth of the carriers goes to the new list, and eight dispatchers handle them. That is about 120 messages per day, or 2,400 in four weeks. How do you find wrong entries? Each week, a second person compares 200 used drafts with the original message. After four weeks you have 800 checks. At 1% you find about 8 mistakes, at 3% about 24. Do the same check in the baseline, because today's 0.5% is only Mr. Brandt's guess.

- **Go** if all four are true. 90% of delay messages from staffed hours are in the TMS within 15 minutes. At most 12 of the 800 checked entries are wrong (1.5%, the goal is 1%). People use at least 70% of the drafts. A check takes at most 1.5 minutes.
- **Fix** if one of these is missed, but not by much. One extra round of two weeks. Only one.
- **Stop** if 24 or more of the 800 are wrong (3%), or a check takes 3 minutes or more. 3% is six times as many mistakes as today. With a 3 minute check, the yearly gain falls to about 8,000 euros.

A pilot at exactly the Go limits brings about 84,000 euros a year, half of the base case. The payback is then 26 months. Show this to the sponsor before the pilot.

```mermaid {caption="Decide with rules that were written before the pilot."}
flowchart LR
  A["Shadow mode"] --> B["Pilot with<br>8 users"]
  B --> C{"Exit rules"}
  C -- "all met" --> D["Roll out to 40"]
  C -- "close" --> E["Fix once,<br>2 weeks"]
  C -- "far away" --> F["Stop and<br>write lessons"]
```

## The first 30, 60 and 90 days

A prep guide lists a question about your first 30, 60 and 90 days in a new FDE role, without naming a company [S13]. It can mean two things. Ask: "In the job, or with a new customer?"

**In the job.** Days 1 to 30: learn the product, build one small thing with it, follow two running projects. Days 31 to 60: own one part of a customer project and ship it. Days 61 to 90: lead a small project and give one reusable part back to the product team.

**With a new customer.** Give results, not activities. This is the Falkenberg plan:

| Time | What you do | What exists at the end |
|---|---|---|
| Days 1-30 | Meet all roles. Watch users. Collect real cases. Build the walking skeleton | Problem statement, one-page scope, thin version in the test system |
| Days 31-60 | Build with two or three users each week. Test set. Security review. Measure the baseline | Baseline, tool ready for the acceptance test, approvals |
| Days 61-90 | The pilot starts in week 10: two weeks of shadow mode, then daily use | First real numbers from 8 users. Handover has started |

The decision comes after day 90, at the end of week 15 (day 105). Say this openly.

Ask for access on day one because it depends on other people. Your code depends only on you.

## Estimates, and saying "I do not know yet"

Customers ask "how long?" in the first meeting. Give a range, say what it depends on, and say when you will know more.

For each task, write the best, the likely and the worst case in days. This is a **three-point estimate** (also called PERT). The expected time is: best plus four times likely plus worst, divided by six.

| Task | Best / likely / worst | Expected |
|---|---|---|
| Access and data connection | 3 / 8 / 25 | 10.0 |
| Extraction and rules | 5 / 8 / 15 | 8.7 |
| Test set and evaluation | 3 / 5 / 8 | 5.2 |
| Review screen | 4 / 6 / 10 | 6.3 |
| Write back to the TMS | 4 / 10 / 30 | 12.3 |
| **Build days for one engineer** | 19 / 37 / 88 | **42.5** |

These are only the build tasks. Deployment, security papers, meetings, training and handover are missing. Here you add 30%, about 13 days, and a colleague does them at the same time. Say what you added.

Look at the two tasks with the big range. Both depend on the customer's systems, not on AI. So tell the customer: "I expect eight to nine weeks until the pilot. If access and TMS write-back both go badly, it can be fifteen. You can help most by giving us a test account this week."

::: {.say title="I do not know yet"}
"I do not know yet, and I do not want to guess. Here is what I know today: reading the messages works on the first 50 examples. What I do not know is how the TMS accepts changes. I will test that until Thursday. On Friday you get a date from me with a range."
:::

This answer has four parts: what you know, what you do not know, how you will find out, and when.

## Adoption: people must want to use it

**Change management** means helping people to move from the old way of work to the new way. In the calculation above, going from 80% to 50% use costs almost half of the yearly gain.

What helps:

1. **Users help to design it.** Two dispatchers join every weekly demo. They decide which button comes first.
2. **It lives where they work.** A result inside the TMS screen is better than a new website with a new password.
3. **Start with the part they hate,** for example the Polish PDFs.
4. **Say honestly what it means for jobs.** Do not promise what you cannot know. The sponsor must answer this in person.
5. **Make correction useful.** Show that a correction on Monday improves the tool on Friday.
6. **Name local helpers,** one trained colleague per shift.
7. **Watch use every week,** by team. If it falls, go there and watch the work.

## Handover

A handover is done when the customer can run, change and repair the system without you. Give them:

- a named business owner and a named technical owner
- a runbook: a short guide for normal work, alarms and going back to an old version
- the test set and the command that runs it, so they can check a new model or prompt
- a dashboard with cost, quality, "not sure" rate and errors
- a list of known limits and open decisions

Then test it. Their engineer releases a small change alone. You watch and do not help.

## When to stop a project

Good reasons to stop:

- The baseline shows that the problem is small.
- After an agreed date there is still no access to data and nobody can change that.
- No business owner exists, or the sponsor left and nobody took the role.
- The pilot missed an exit rule clearly, and one fix round did not help.
- A simpler solution appeared, for example an API from the carrier.

Say it early, with facts and with an offer: "The numbers say we should stop this part. Here is where the same work can help more."

## Turn field work into product feedback

21 of the 28 job posts in Chapter 3 name reusable parts or product feedback, mostly as a duty.

OpenAI writes that lessons from customers go to its product and research teams. In one example, the first deployment took two months, and adding a second team later took one day [S9]. These are the company's own numbers.

"Customers want better PDF support" is weak feedback. Write it like this:

- **Problem:** Scanned PDFs with two columns are read in the wrong order.
- **Evidence:** 31 of 400 test files at one customer. Two other customers reported the same.
- **Effect:** The "not sure" rate goes from 7% to 15%.
- **Workaround today:** We split the page before reading. It cost us four days.
- **Ask:** A setting for reading order. We can share a test set without private data.

In the interview, tell one story where work for one customer became something others could use.

## Check yourself

1. A customer says "we need a chatbot". What is your first question?
   *What should be different when it works, and which number would show it. Then ask for the last real case.*
2. Why do you ask how many mistakes people make today?
   *It is the fair comparison. Without it, the tool is compared with perfection.*
3. A task takes 5 minutes, 300 times a day. The tool covers 80%, a check takes 1 minute. How much time is saved per day?
   *Today 1,500 minutes. New: 240 times 1 plus 60 times 5 is 540 minutes. Saved: 960 minutes, or 16 hours, before adoption and mistakes.*
4. What is the difference between an MVP and a walking skeleton?
   *The skeleton proves that all systems connect. The MVP already gives value to users.*
5. Name three signs that you should not use an LLM.
   *A clear fixed rule, exact math, or an expensive mistake that nobody can check.*
6. The goal is 97% right. Why can the acceptance line be 96%?
   *A test has noise. With the line at 97%, a tool that is truly 97% right fails about 4 times in 10.*
7. "Our tool is not made for monitoring." Why is this a bad answer to a works council?
   *It is enough that the tool can monitor. Show which data you store and who sees it.*

## Remember

- Ask for the result and the number before you talk about any solution.
- Ask about the last real case. Look at real data. Watch a real user.
- Map working time and waiting time.
- Value is saved time minus review time, minus new mistakes, times real adoption, minus running cost. Count from the project start.
- The scope page needs an "out of scope" line, yes-or-no acceptance criteria and a named owner.
- Build a thin path through all systems first. Ask for access on day one.
- Write go, fix and stop rules before the pilot.
- "I do not know yet, I will know on Friday" is a professional answer.

## Sources

S1. Senior Forward Deployed Engineer, Generative AI, Google Cloud (job post), Bundesagentur für Arbeit. https://www.arbeitsagentur.de/jobsuche/jobdetail/17486-114800855487521478-S (read 23 Dec 2026)

S2. The Root Causes of Failure for Artificial Intelligence Projects and How They Can Succeed, RAND, August 2024. https://www.rand.org/pubs/research_reports/RRA2680-1.html (read 23 Dec 2026)

S3. MIT Report: Most Organizations See No Business Return on Gen AI Investments, Campus Technology, August 2025. https://campustechnology.com/articles/2025/08/26/mit-report-most-organizations-see-no-business-return-on-gen-ai-investments.aspx (read 23 Dec 2026)

S4. Works Constitution Act (Betriebsverfassungsgesetz), English translation, Sections 80, 87 and 90, Federal Ministry of Justice. https://www.gesetze-im-internet.de/englisch_betrvg/englisch_betrvg.html (read 23 Dec 2026)

S5. IT co-determination and AI (in German), CMS, June 2024. https://cms.law/en/deu/legal-updates/it-mitbestimmung-und-ki (read 23 Dec 2026)

S6. OpenAI Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/openai-forward-deployed-engineer-interview (read 23 Dec 2026)

S7. Forward Deployed Engineer Interview Questions, A10X (prep site that sells training). https://a10x.dev/blog/forward-deployed-engineer-interview-questions (read 23 Dec 2026)

S8. Rules of Machine Learning, Google for Developers. https://developers.google.com/machine-learning/guides/rules-of-ml (read 23 Dec 2026)

S9. What FDE means at OpenAI, OpenAI, October 2026. https://openai.com/index/forward-deployed-engineering-means/ (read 23 Dec 2026)

S10. FDE interview experience at Google, L4, Blind (candidate post, July 2026). https://www.teamblind.com/post/fde-interview-experience-at-google-l4-jk0sa3y6 (read 23 Dec 2026)

S11. Anthropic Forward Deployed Engineer interview review, Glassdoor (candidate, posted March 2026). https://www.glassdoor.ca/Interview/Anthropic-Interview-E8109027-RVW103221295.htm (read 23 Dec 2026)

S12. Amazon AWS Forward Deployed Engineer interview experience, PracHub (candidate report, November 2026). https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read 23 Dec 2026)

S13. Forward Deployed Engineer Interview: The Definitive 2026 Guide, Aced. https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read 23 Dec 2026)

S14. Co-determination: technical devices, "designed to monitor" (in German), Haufe. https://www.haufe.de/id/beitrag/br-mitbestimmung-technische-einrichtungen-3-bestimmung-zur-ueberwachung-HI3646415.html (read 23 Dec 2026)
