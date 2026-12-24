# Decomposition cases

After this chapter you can turn a vague problem into a small and safe first project in 45 to 60 minutes. You learn one method that fits every case. Then you see nine cases, solved from the first question to the final summary.

::: {.added title="Start here"}
**In plain words:** This chapter teaches one method to turn a vague problem into a small, safe first project in under an hour. Nine worked cases show the method in action.

**Time:** about 70 minutes to read and 45 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch23
python3 calc_method.py
python3 -m pytest -q test_ch23_calc.py
```

**You should see:**

```text
plan60: 60.00
plan45: 45.00
per_second_1m_day: 11.57
hours_month_from_1600: 133.33
tokens_page_low: 666.67
```

The script checks the quick estimates of the method. There is no `out_*.txt` file for it. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. One test is skipped (`s`): it needs PostgreSQL.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Capstone: a policy assistant for a Singapore bank" in this edition.
:::

All companies, people and numbers in the cases are invented. A number from the real world has a source mark. Model prices are assumptions too.

## What this round tests

"Decomposition" means that you break a big, unclear problem into parts that a team can build. The interviewer gives you one or two sentences. You ask, plan, draw and explain. There is usually little or no code [S2]. But one candidate report from August 2026 describes 20 minutes of decomposition and then 20 minutes of coding [S20].

The round takes 45 to 60 minutes [S3, S4, S5]. One guide says that Palantir started it, and that OpenAI, Scale AI and ElevenLabs have a case round too [S4]. See Chapter 27.

How hard is it? One prep site says that no other Palantir round removes so many good candidates [S3]. Another gives it 30% of the decision and a pass rate near 40% [S5]. Neither shows data. So trust the message, not the numbers: prepare this round early.

What do they look for? The guides agree on most points [S2, S3, S4, S7]. But three of them come from one company, Aced, so this is less proof than it seems.

| They look for | You show it like this |
|---|---|
| Goal before solution | You ask what success means before you name a tool |
| Care for the user | You name the person and what changes in the work day |
| Clean parts | Your parts cover the whole problem and do not overlap |
| Feeling for data | You ask who owns it, how fresh it is and what is wrong with it |
| Realistic size | Your first version is small and complete |
| Clear thinking | You speak while you think, and you change the plan when a fact changes |

Palantir gives its own advice for open questions. Talk about alternatives, but then choose. The page says: "Deliver a functioning idea first" [S1]. You can improve it after that.

One candidate wrote about the follow-up questions in a Palantir case round [S6]. The role was Deployment Strategist, a sister role. The interviewers asked what "fix" means, which causes exist and how the data sets connect. They also wanted a query to test the idea, and a pilot. So be ready to write a short SQL query. Case 1 shows one. Other candidates report smaller Palantir prompts. One was a product for taxi drivers, made from London trip data, that ships in one week [S19]. Another was an app that connects people with the same interests [S20]. The nine cases here are larger, but the method is the same.

## The method: Ask, Break, Build, Close

Remember four words. Behind them are nine steps.

| Word | Step | You answer |
|---|---|---|
| **Ask** | 1. Goal | What hurts? For whom? What happens if we do nothing? |
| | 2. People and metric | Who uses it, who can say no? Which one number shows success, and what is it today? |
| | 3. Data | Which data exists? Who owns it? How fresh, how dirty? |
| **Break** | 4. Sub-problems | Which parts add up to the whole problem? |
| | 5. Order | Which part gives value soon and shows early if we are wrong? |
| **Build** | 6. Thin first version | One place, one user group, one flow from start to end |
| | 7. Proof | Compared with what? What must not get worse (the guardrail)? |
| **Close** | 8. Risks and rollout | What can hurt people? Who gets it next? |
| | 9. Summary | The whole plan in 60 seconds |

**How to cut a problem into parts.** There are three good ways. Cut by time: follow one item through the process (Cases 1, 7 and 9). Cut by type: sort the items into kinds (Cases 3, 4 and 8). Cut by access: ask who may see what (Case 6). Then check two things. Do the parts cover everything? Does each item fall into only one part?

**How to order the parts.** Give each part a value and a risk: low, medium or high. Start with high value and low risk. There is one exception. If one part can kill the whole project, test that part first. Access to data is often such a part.

**What "thin" means.** A thin first version works from start to end for a few people. It is not "first the database, then the interface". A full layer without a user proves nothing.

::: key
The first version must change what one person does on Monday morning. If you cannot name the person and the change, your plan is still too vague.
:::

### A time plan

| Part | 60 min | 45 min |
|---|---|---|
| Repeat the problem in your own words | 2 | 2 |
| Ask: goal, people, metric | 10 | 7 |
| Ask: data | 8 | 6 |
| Break: parts and order | 8 | 6 |
| Build: first version, drawing, numbers | 17 | 13 |
| Build: proof | 7 | 5 |
| Close: risks and rollout | 5 | 3 |
| Close: summary | 3 | 3 |

This plan is ours. One guide has a similar split [S7]. After each part, ask: "Shall I go deeper here or move on?" The interviewer often wants to steer.

### How to draw

Draw three columns before you write anything else. They remind you of the method.

```text
+------------------+--------------------------+------------------+
| GOAL + NUMBER    | FLOW                     | DATA             |
| today -> target  | user -> step -> step     | source, owner,   |
|                  |            |             | fresh?, problem  |
| ASSUMPTIONS      |            v             |                  |
| A1 ...           |         result           | RISKS / LATER    |
| A2 ...           |                          | R1 ...           |
+------------------+--------------------------+------------------+
```

Write a verb in each box: "check papers", not "module 2". Draw a thick line around the first version. Everything outside the line is "later". For a remote interview, ask which drawing tool you may use and test it before the day.

### Good questions and clear assumptions

A good question changes your plan. Before you ask, think of two possible answers. If both lead to the same plan, do not ask. Six questions fit almost every case:

1. What does the main word mean here? ("Delay", "fraud", "triage")
2. What is the number today, and what would make you happy?
3. Who does this work now? Can I follow one real case from start to end?
4. What have you already tried?
5. Which data can we use in the first week, and who must agree?
6. What is the worst mistake that the system could make?

Often the interviewer says: "You decide." Then state an assumption in three parts: what, why, and what changes if it is wrong.

::: say
"I assume that dispatchers use this, not the ambulance crews, because dispatchers decide who drives. If that is wrong, the screen changes, but the data work stays the same. Is that fine for you?"
:::

### Quick estimates

An estimate answers one question: is this big enough, small enough or cheap enough to change the plan? Say the formula, then the round numbers, then the meaning.

| Helper | Value |
|---|---|
| Work time of one person | About 130 hours a month, 1,600 a year, without holidays and breaks |
| 1 million events a day | About 12 per second on average; ask for the peak |
| One page of English text | About 500 words, or 700 to 900 tokens; it depends on the model |
| Little's law | Items in progress = arrivals per hour x hours per item |
| Rule of three | 0 errors in n tests still allows an error rate of up to about 3/n |

A token is a small piece of text that a language model reads (see Chapter 5). Little's law works for queues of any kind. If 30 tickets arrive per hour and each takes 1.5 hours, then 45 tickets are in progress.

Here is a full example. An insurer gets 400,000 emails a month, and reading one takes 2 minutes. That is 13,333 hours, or about 103 people. If software sorts 60% of them, it frees the work time of about 62 people. Now the model cost: 400,000 emails with 1,500 tokens each are 600 million tokens. At an assumed price of 1 euro per million tokens, that is 600 euros a month. The meaning: model cost does not decide this case. Quality does.

### When you are stuck

Everybody gets stuck. Silence is the problem, because nobody can judge a thought that you do not say [S7]. Do one of these:

- **Walk one case through.** "Let me follow one late parcel from the order to the door." New ideas come from the details.
- **Make it smaller.** "Let me solve it for one hospital first."
- **Offer two ways.** "I see two options. A is faster, B is safer. I would start with A because we can undo it."
- **Say it openly.** "I do not know how insurance reserves work. I would ask a claim handler. For now I assume this."

### When the interviewer changes the problem

A change is part of the test. It is not a sign that you failed. Answer in three steps: what stays, what changes, what I decide now.

::: say
"Good, that is new. The goal and the metric stay the same. What changes is the data: we can no longer copy it. So I move the calculation to their side and bring back only the results. The first version gets one week longer. Is that acceptable?"
:::

### Score yourself

This table is our own. No company has published its table, as far as we know. Record your practice, then give 0, 1 or 2 points per line.

| Point | 0 | 2 |
|---|---|---|
| Goal | You started with a solution | One goal, one number, today and target |
| People | "The users" | A named role, plus who can block it |
| Data | "We have the data" | Owner, freshness and one problem per source |
| Parts | A list of features | Parts that cover all and do not overlap |
| First version | A platform | One flow, few users, 2 to 4 weeks |
| Numbers | None | Two estimates that changed the plan |
| Proof | "We check the accuracy" | Baseline, fair comparison, one guardrail |
| Risks | "Security" | The worst mistake and how you prevent it |
| Change | You defended the old plan | You said what stays and what changes |
| Voice | Long silence | Clear sections and a 60-second summary |

With 16 points or more you are ready for a mock interview with a stranger (see Chapter 29). With fewer than 12, practise the two weakest lines, not the whole case.

### The usual mistakes

- **Solution first.** You say "I would build a RAG system" (search plus a language model, see Chapter 7) in minute one. One guide calls this the most common reason for a no [S4].
- **Twenty questions.** You ask for 25 minutes and build nothing.
- **Everything is AI.** A query or a rule is often faster, cheaper and easier to trust. Say so.
- **No baseline.** "90% correct" means nothing if people reach 95% today.
- **Only happy cases.** You forget the empty field, the wrong clock and the angry user.
- **No choice.** You list five options and take none.

### Where the cases come from

The prompts of Cases 1 to 6 come from prep sites. No candidate report confirms them. Treat them as realistic practice, not as leaked questions. Cases 7 to 9 are marked as practice.

## Case 1: Emergency response time

::: {.reported title="A city wants faster ambulances"}
A city wants to cut its emergency (911) response time. It has data on calls, traffic and ambulance GPS. You have 60 minutes. Two guides from one prep company list this question, without a company name [S3, S4].
:::

**This case teaches:** split the time into steps before you build anything.

### Ask

::: {.script title="The first minutes"}
**You:** What does "response time" mean here? Where does the clock start and stop?\
**Interviewer:** It starts when the call comes in. It stops when the crew arrives.

**You:** For all calls, or only for the life-threatening ones?\
**Interviewer:** Priority 1 only. That is 18,000 of 120,000 calls a year.

**You:** What is it today, and what is the target?\
**Interviewer:** The mean is 10.5 minutes, but 10% take over 16. The mayor wants 12.

**You:** Who will use what we build?\
**Interviewer:** The dispatchers. They choose the ambulance.

**You:** May I also look at what happens at the hospitals?\
**Interviewer:** Good question. Yes, assume they will talk to us.
:::

**Goal and metric.** The main number is the 90th percentile, short p90. It is the time that 90 of 100 calls beat. Today it is 16 minutes, and the target is 12. Show it per district, so that a fast centre cannot hide a slow suburb. The guardrail is the waiting time of priority 2 calls.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| Call system | Control room | Seconds | "Arrived" is pressed late or never |
| Ambulance GPS, status | Ambulance service | 15 seconds | Gaps in tunnels, wrong status |
| Road speeds | Traffic office | 5 minutes | Ambulances drive faster than this |
| Handover times | Five hospitals | Next day | Each hospital defines it differently |

### Break

Follow one call through time. Use means here: they add up, percentiles do not.

| Step | Mean | First idea | Tool |
|---|---|---|---|
| Take the call, find the address | 2.4 min | See which questions take long | Query |
| Wait for a free ambulance | 1.6 min | Shorter handover at hospitals | Query |
| Crew leaves | 1.4 min | Early warning during the call | Rule |
| Drive | 5.1 min | Send the unit with the shortest drive | Old GPS trips |

The first three steps take 5.4 of 10.5 minutes. So 51% of the time is gone before the ambulance moves. A better route cannot fix that half. Then make the same split only for the calls over 12 minutes. The slow calls can look different from the average call, and the target is about them.

The interviewer may ask for the query. This one works in PostgreSQL 14 or later. `send` covers the first two steps, because this table has no time stamp between them. The `slow_` columns show only the calls over 12 minutes. The query also counts missing arrival times and wrong clocks. Repair those calls before you trust the averages.

```{.sql include="code/ch23/response_segments.sql" region="segments"}
```

**Order.** First measure the steps per district: high value, no risk. Then suggest the closest unit. Better standby places come later.

### Build

```mermaid {caption="Case 1: the panel suggests, the dispatcher decides."}
flowchart LR
  A["Call:<br/>address, priority"] --> C["Rank free units<br/>by drive time"]
  B["GPS and status"] --> C
  R["Road speeds,<br/>old trips"] --> C
  C --> D["Panel shows<br/>3 closest"]
  D --> E["Dispatcher<br/>decides"]
  E --> F["Log choice<br/>and times"]
```

**First version (4 weeks).** In weeks 1 and 2, replay the last 12 months of calls without touching the live system. Show the steps per district. Count the calls where a closer free ambulance existed. In weeks 3 and 4, add a panel next to the dispatch screen. It shows the three closest free ambulances. The dispatcher decides and can note a reason.

**AI or not.** Start with the median drive time per road and hour from old GPS trips. Use a machine learning model only if it beats that. A language model has no place in this decision.

**Quick numbers.** About 90,000 calls a year need an ambulance. That is 10.3 per hour on average, and about 18.5 at peak. One job takes 65 minutes. So 20 ambulances are busy at peak, and the city has 24 on duty. Of the 65 minutes, 25 are waiting at the hospital. With 15 minutes there, only 17 would be busy. Then 7 are free instead of 4. The best lever may be the hospital door, not the route.

**Proof.** The baseline is the same months of last year, per district and hour of the week. Do not split single calls into two groups, because all districts share the ambulances. Switch the panel on and off by day, in random order, for the whole city. This is a switchback test. Days give more comparisons than weeks.

### Close

**Risks.** The old screen must work if the panel fails. Addresses and health facts need access rules and logs. In the EU, the high-risk list of the AI Act covers AI that classifies emergency calls. It also covers AI that is used to dispatch ambulances or to set their priority [S9]. The duties start on 2 December 2027 [S10]. Our panel suggests a unit, so it may count, unless a plain rule is not "AI" for the law. Ask the city's legal team.

**Twist 1: "The GPS position comes only every 2 minutes."** At 40 km/h an ambulance moves about 1.3 km in that time. I show the age of each position. I rank only units that stand still or have a fresh position, and I ask the vendor for faster updates.

**Twist 2: "The mayor wants the city centre first."** The centre already has the best times. Assume our replay shows that the slow calls come from the northern district. Then the p90 will not move. I show the map and ask for a minimum standard in every district. The decision belongs to the city, but it must see this fact.

::: {.say title="60-second summary"}
"The city wants 9 of 10 life-threatening calls reached within 12 minutes. Today it is 16. I split the time into four steps. Half of it passes before the ambulance moves, so better routes alone will not solve this. First I replay one year of calls and show the time per step and district. Then the dispatchers get a small panel with the three closest free ambulances. They decide, not the tool. We switch it on and off by day and compare. At the same time I bring the handover numbers to the hospitals, because ten minutes less gives about three more free ambulances at peak. The main risks are wrong time stamps and unfair service between districts. My next step is to check the time stamps with two dispatchers."
:::

## Case 2: Three fraud systems, 90 days

::: {.reported title="One view of fraud"}
A bank has bought three companies. Each one has its own fraud detection, and the labels do not match. How do you unify them? Plan the first 90 days. The same two guides list this question [S3, S4].
:::

**This case teaches:** agree on the words before you join the data.

### Ask

::: {.script title="The first minutes"}
**You:** What hurts most: lost money, analyst time or blocked customers?\
**Interviewer:** The analysts use three tools. The board cannot compare numbers.

**You:** Must the three systems be switched off after 90 days?\
**Interviewer:** The board hopes so.

**You:** I would promise one view in 90 days, not one engine. I will explain why.

**You:** What does "fraud" mean in each system?\
**Interviewer:** I do not know. Assume it differs.

**You:** Do they block payments in real time?\
**Interviewer:** A and B block in under a second. C sends a list every night.

**You:** May we bring the customer data of all three together?\
**Interviewer:** Legal is still checking.
:::

**Goal and metric.** After 90 days all analysts work in one list, and "fraud" means the same everywhere. The main number is real fraud cases found per analyst hour. Guardrails: good customers who are blocked by mistake, and no minute without fraud protection.

| Payments a month | Owner | Freshness | What "fraud" means there |
|---|---|---|---|
| System A: 4.0 million | Data team | Seconds | An analyst confirmed it |
| System B: 1.5 million | Vendor | Seconds | The card bank took the money back |
| System C: 0.5 million | One person | Nightly | Every blocked payment |
| Customer data | Three teams | Daily | One person has three numbers |

### Break

| Part | Why it matters | How | Days |
|---|---|---|---|
| Same labels and format | No number can be compared | Review 200 cases per system | 1-30 |
| One list of cases | No jumping between tools | Read-only copies of alerts | 15-45 |
| Link the same customer | Fraud moves from A to C | Same bank account, email, phone | 30-60 |
| One risk score | Fewer useless alerts | Model on table data, silent first | 60-90 |
| Switch a system off | Saves money, high risk | Written conditions | Later |

### Build

```mermaid {caption="Case 2: the old systems keep blocking. The new layer only reads."}
flowchart LR
  A["System A"] --> F["Common format<br/>and labels"]
  B["System B"] --> F
  C["System C"] --> F
  F --> L["Link<br/>customers"]
  L --> Q["One<br/>case list"]
  Q --> N["Analyst<br/>decides"]
  N -->|"clean label"| F
```

**First version (4 weeks).** Take the alerts of A and B from the last three months. Bring them into one format. Five analysts work with the common list for one week, next to their old tools. C joins as soon as legal agrees.

**AI or not.** The link between customers starts with exact rules. For the risk score, use a classic model for tables, for example gradient boosted trees. A language model may write a short case note for the analyst. It does not score payments and does not block anybody.

**Quick numbers.** In one month, system A reports 1,000 frauds, which is 0.025% of its payments. B reports 900, or 0.06%. C reports 4,000, or 0.8%. So C looks 32 times worse than A. Now review 200 random cases of C. Only 12 are real, so 6%. The sample is small: it could also be 3.5% or 10%. But the true rate of C is then about 0.05%, similar to B. C has a label problem, not a fraud problem.

The analysts get 30,000 alerts a month at 8 minutes each. That is 4,000 hours, or 31 people. A better order of the list has real value.

**Proof.** The baseline is each old system alone. Compare with the same amount of work: if analysts read 30,000 alerts, how many real frauds does each order find? Do not judge the last weeks. The card bank takes money back only weeks later (a chargeback), so new payments look too clean. Also review a small random sample of payments that nobody flagged. Without it, you never see the fraud that everybody misses.

### Close

**Risks.** The biggest one is switching off a protection that works. Next come the legal basis for joining customer data, and the one person who knows C. Sit with this person in week 1 and write everything down. A bank also has a team that checks every new risk model. Invite it before the common score goes live.

**Twist 1: "The board insists: two systems off by day 90."** I do not say no. I give a condition. A system can go when the new one finds at least the same fraud on the same payments for eight weeks. C is small and works at night, so it is the first candidate.

**Twist 2: "Data of C must stay in its country."** Then the data stays there and our code goes there. Only alerts and totals leave, if legal agrees. I do not call hashed customer numbers anonymous, because they can still point to a person. The dictionary and the list for A and B go on as planned.

::: {.say title="60-second summary"}
"The three companies use the word fraud in three ways, so nobody can compare the numbers. I promise one view in 90 days, not one engine. In month one we agree on labels and one format, and we check this with 200 reviewed cases per system. In month two all analysts work in one list, and exact rules link the same customer across companies. In month three a common risk score runs silently. The old systems keep blocking all the time. We compare how many real frauds analysts find with the same number of alerts. A system goes only when the new one is at least as good for eight weeks. The main risks are the legal basis and late labels. My next step is a workshop with one analyst from each company."
:::

## Case 3: Hospital network, 38,000 tickets

::: {.reported title="Automate triage"}
A hospital network gets 38,000 support tickets a month. Many contain patient data. They want to automate triage. Where do you start? A prep site lists this question [S5].
:::

**This case teaches:** automate only where the system is sure, and treat privacy as part of the design.

### Ask

::: {.script title="The first minutes"}
**You:** What does "triage" mean for you: the right team, the urgency, or the answer?\
**Interviewer:** The right team and the urgency. Not the answer.

**You:** Who writes the tickets, and who sorts them today?\
**Interviewer:** 60% are from patients, 40% from staff. A desk of 12 people sorts them.

**You:** What goes wrong today?\
**Interviewer:** 14% go to the wrong team first. That costs about a day.

**You:** Can a medical emergency be in there?\
**Interviewer:** It is rare, but yes. Someone writes "chest pain" into a billing form.

**You:** Where may the text be processed?\
**Interviewer:** We are in the US and have a health data contract with one cloud.

**You:** Do we have old tickets with the team that solved them?\
**Interviewer:** Two years.
:::

**Goal and metric.** The main number is the share of tickets that go to the wrong team first. Today it is 14%. The guardrail is missed urgent tickets.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| Ticket system | Service desk | Live | The final team is hidden in the history |
| Portal form | Portal team | Live | Free text with names and diagnoses |
| List of teams | Nobody | Old | 70 teams, some do not exist any more |
| Urgent words | Head nurse | Not written yet | Needs a medical owner |

### Break

| Part | Why it matters | How | Order |
|---|---|---|---|
| Find urgent messages | Patient safety | Word rules plus model, then a nurse | 1 |
| Clean the team list | Bad labels, bad model | People, one workshop | 1 |
| Protect patient data | Law and trust | Remove what the task does not need | 1 |
| Choose the team | Saves most time | Model with the option "not sure" | 2 |
| Draft answers | More value, more risk | Language model, a person sends | Later |

### Build

```mermaid {caption="Case 3: urgent first, then confident, then human."}
flowchart LR
  T["New<br/>ticket"] --> U{"Urgent?"}
  U -->|"yes, maybe"| N["Nurse<br/>looks now"]
  U -->|no| P["Remove<br/>names"]
  P --> M["Model<br/>chooses team"]
  M -->|sure| R["Send to team"]
  M -->|"not sure"| H["Desk sorts"]
```

**First version (4 weeks).** On day 1 the form gets a fixed line that tells people to call 911 in an emergency. We also ask who reads urgent tickets at night. Week 1: two staff members label 1,000 old tickets. Weeks 2 and 3: silent mode, also called shadow mode. The system decides, but nobody acts on it, and we compare. Week 4: the desk sees suggestions for the five largest teams in one hospital. Automatic sending comes only after that.

**AI or not.** With two years of history, a small text classifier may be enough. A language model helps when a team has few examples or when teams change. Test both on the same 1,000 tickets. For urgent words, a simple list comes first, because a nurse can read and check it.

**Quick numbers.** 38,000 a month is 1,267 a day, less than one per minute. So this is no scaling problem. Sorting takes 2.5 minutes, which gives 1,583 hours or 12 people.

Assume the test shows this: the system is sure for 62% of tickets, and 3% of those are wrong. Then 23,560 tickets go automatically, with 707 errors. If people sort the rest with 14% errors, that is 2,022 more. Together it is about 2,730 wrong tickets instead of 5,320, so 49% fewer. The desk saves up to 982 hours a month.

Say that this is the best case. The model is sure on the easy tickets, and people are better on those too. If they make only 7% errors on them today, the gain is 18%, not 49%. So measure this human error rate before you promise a number. Hard tickets also take longer than 2.5 minutes.

The test itself has limits too. 3% means 19 errors in 620 tickets, so the true rate is between 2% and 4.7%. And 300 old urgent tickets without a miss still allow a miss rate of 1%. With 1,200 tokens in and 100 out per ticket, the model costs about 65 dollars a month at the prices from Case 5. So cost decides nothing here.

**Proof.** Take a random half of the tickets for the new flow and sort the other half by hand, in the same weeks. Count easy and hard tickets separately, because the desk now gets only the hard ones.

### Close

**Risks.** HIPAA is the main US law for the privacy of health data. A cloud provider that stores patient data for a hospital needs a special contract, the business associate agreement. This is true even if the data is encrypted and the provider has no key [S11]. Check that the contract covers the model service itself, not only the storage. In the EU, health data is a special category with extra protection [S12]. Prompts and logs contain patient data too, so they need the same rules. If the tool ranks patients by medical urgency, ask the legal team two questions. Is it high-risk under the EU AI Act [S9]? Is it a medical device?

The 12 people at the desk may fear for their jobs. Tell them early that they handle the unsure tickets, and that their labels make the system better.

**Twist 1: "No patient text may leave our own network."** Then we run the model inside. A small classifier runs on a normal server, and we have about 900,000 old tickets to train it. The flow, the test and the metric stay the same. New categories take longer, because we must label examples first.

**Twist 2: "Our CEO also wants automatic answers."** I start with three boring topics, such as opening hours or a copy of a bill. The system writes a draft and a person sends it. If people send 95% of the drafts without a change, we talk again.

::: {.say title="60-second summary"}
"The hospital gets 38,000 tickets a month, and 14% go to the wrong team first. The volume is small, so the hard parts are safety and privacy, not speed. Every ticket passes an urgency check first. If a rule or the model sees danger, a nurse looks at once. Then we remove personal details that we do not need, and a model chooses the team. If it is not sure, the desk decides. We run silently for two weeks and compare with 1,000 labelled tickets. Then the desk of one hospital sees suggestions for its five largest teams. How many wrong routes disappear depends on how well people sort the easy tickets today, so we measure that first. Everything runs in the cloud with the health data contract. My next step is a workshop to clean the list of teams."
:::

## Case 4: "Use AI to reduce delays"

::: {.reported title="A wish, not a problem"}
A logistics company says: "Use AI to reduce delays." Turn this into a first project. A prep site lists this question [S5]. Another lists a bigger version, where an agent moves shipments to a new route [S4].
:::

**This case teaches:** a prediction has value only if somebody can act on it in time.

### Ask

::: {.script title="The first minutes"}
**You:** Late for whom? Late at the customer, or late inside your network?\
**Interviewer:** At the customer. We send 40,000 shipments a month, and 18% arrive late.

**You:** Late against which date?\
**Interviewer:** The date that sales promised.

**You:** Do you know the reasons?\
**Interviewer:** There is a reason code. In 45% of cases it says "other".

**You:** Then I want to read 400 late shipments by hand before I choose a project. Can we assume a result?\
**Interviewer:** Good. Take this table.
:::

| Reason (400 late shipments) | Share | When can we know it? | Can we act? |
|---|---|---|---|
| Papers missing or wrong | 31% | At booking | Yes, ask the customer |
| Missed the last loading time | 27% | Hours before | Partly |
| Carrier was late | 22% | On the road | Yes, but it costs money |
| Weather, traffic | 12% | One day before | Hardly |
| Wrong address | 8% | At booking | Yes, simple check |

**Goal and metric.** The goal is fewer late shipments, not better forecasts. The main number is the late share: 18% today. The guardrail is the time a clerk needs for one booking.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| Booking system | Operations | Live | The promised date can be changed later |
| Papers (PDF, photos) | Customers | At booking | Bad scans, many layouts |
| Tracking events | Carriers | Up to one day | Different names for the same event |
| Rules per country | Two experts | In their heads | Not written down |

### Break

The table with the reasons already cuts the problem into parts. Now choose. Papers are the largest part. We know the problem at booking, days before the truck leaves. And one short message can fix it. Wrong addresses are the second project, because a normal address service can find them. A model that predicts late trucks sounds more like AI. But it speaks too late, and it gives the clerk nothing to do.

### Build

```mermaid {caption="Case 4: AI reads the papers. A rule table decides what is missing."}
flowchart LR
  B["Booking<br/>with papers"] --> X["Model reads<br/>fields"]
  X --> C{"Rules:<br/>complete?"}
  C -->|yes| S["Ship"]
  C -->|no| D["Draft<br/>message"]
  D --> K["Clerk checks,<br/>sends"]
  K -->|"new papers"| X
```

**First version (4 weeks).** One cross-border route, ten customers, three clerks. In week 1 we write the rule table with the two experts. In weeks 2 and 3 we build the flow. In week 4 the clerks use it for real bookings.

**AI or not.** A language model turns messy papers into fields such as sender, weight and goods code. The rule table then decides, so the result is easy to explain. The clerk sends the message.

**Quick numbers.** 18% of 40,000 are 7,200 late shipments. Papers cause 31% of them, so 2,232 a month. Assume the check finds 60% of these in time, and the clerks can fix 70% of what it finds. That avoids 937 late shipments. The late share falls from 18% to 15.7%. With 40 euros of cost per late shipment, this is about 37,500 euros a month.

**Proof.** Only cross-border shipments can improve: 16,000 a month, 28% late today. We expect 22%. To see this difference we need about 850 shipments per group, with the usual settings (5% false alarm, 80% power). Power is the chance that the test sees a real effect of this size. One week brings 3,700 in total. After the first route works, give the check to half of the cross-border customers, chosen at random. Split by customer, not by shipment, because a customer learns from the first message. Then 850 shipments are not enough, because shipments of one customer are similar. Now the number of customers counts. Say we have 50 per group, with a similarity of 0.1 on a scale from 0 to 1. Then four weeks are worth only about 470 independent shipments, and twelve weeks about 490. So first ask how many customers exist. If there are few, also compare each customer with its own earlier months.

### Close

**Risks.** The model may read a wrong weight or code. Show the original next to the field. Papers contain prices and names, so set access rights.

**Twist 1: "The CEO wants an agent that changes routes on its own."** I build this in three steps. First the system suggests. Then a person approves with one click. Later it acts alone, but only under a limit, for example 50 euros of extra cost and no dangerous goods. It needs a booking interface to the carriers, a log and a way back. I also say that new routes help mainly with late carriers and weather, which are 34% of the late cases.

**Twist 2: "The warehouse managers say that sales promises impossible dates."** This may be a sixth reason, so I check it with one query. How many late shipments had a promise shorter than the normal time for that route? If the number is high, the fix is a rule in the booking screen, not AI. I would tell the CEO exactly that.

::: {.say title="60-second summary"}
"You asked for AI against delays. I first looked at why shipments are late. The largest reason, 31%, is missing or wrong papers. We know this at booking, so somebody can still act. In four weeks we build a paper check for one route, ten customers and three clerks. A model reads the documents, a rule table says what is missing, and a clerk sends the message. If our assumptions hold, the late share falls from 18% to under 16%. Then half of the customers get it and half do not, and we compare. A model that predicts late trucks comes later, because today nobody could act on it. My next step is two days with your two experts, to write their rules down."
:::

## Case 5: 30 million insurance claims

::: {.reported title="Claim summaries at scale"}
An insurer has 30 million old claims. It wants summaries from a language model, and the rules differ from state to state. How do you scope this? Two guides from one prep company list this question [S3, S4].
:::

**This case teaches:** at large scale, first ask which part of the work anybody needs.

### Ask

::: {.script title="The first minutes"}
**You:** Who reads a summary, and what do they do next?\
**Interviewer:** Claim handlers. They plan the next step on an open claim.

**You:** Do they ever open all 30 million?\
**Interviewer:** No. About 1.2 million a year: new ones, and old ones that come back.

**You:** How long do they read today?\
**Interviewer:** 12 minutes for a typical file of 40 pages.

**You:** What is a bad summary for you?\
**Interviewer:** One that leaves out an injury or a payment limit.

**You:** May the summary influence whether you pay?\
**Interviewer:** No automatic decisions. And we work in twelve US states, each with its own rules.
:::

**Goal and metric.** The main number is reading time per claim: from 12 to 4 minutes. The guardrail is the share of summaries that miss a must-have fact.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| Claim system | Claims IT | Live | Old codes from two migrations |
| Documents, letters | Records team | Daily | 30% are scans, some handwritten |
| Phone notes | Handlers | Live | Short forms that nobody explains |
| Rules per state | Compliance | Changes often | Only in text documents |

### Break

| Part | Why it matters | How | Order |
|---|---|---|---|
| Choose the claims | 96% cheaper in year one | Only when a claim is opened | 1 |
| Status, dates, amounts | Worst kind of error | Query the claim system, no model | 1 |
| Read documents | Bad scans, bad text | Text recognition, mark bad pages | 1 |
| Summarise and check | The main benefit | Model writes, code checks pages | 2 |
| State rules, records | A regulator can ask | A switch per state, a full record | 2 |

### Build

```mermaid {caption="Case 5: facts from the database, text from the model, every sentence with a page."}
flowchart LR
  O["Handler<br/>opens claim"] --> R{"State<br/>allows it?"}
  R -->|no| F["File as before"]
  R -->|yes| Q["Query: status,<br/>dates, amounts"]
  R -->|yes| M["Model: text with<br/>page numbers"]
  M --> C["Check pages<br/>and numbers"]
  Q --> S["One screen,<br/>one record"]
  C --> S
```

**First version (4 weeks).** One kind of claim (car damage), one state, 20 handlers. The summary appears next to the file. Each sentence links to its page.

**AI or not.** Amounts, dates and status come from the claim system by query. The model gets only free text. After that, normal code checks two things for each sentence. Does the page exist? Do the numbers in the sentence stand on that page? If not, the sentence is not shown.

**Quick numbers.** 40 pages with 800 tokens are 32,000 tokens per claim. For all 30 million claims that is 960 billion tokens. Assume 1 dollar per million input tokens and 5 dollars per million output tokens, a middle price today (see Chapter 10). A summary has 600 output tokens. Then "all claims" costs about 1.05 million dollars. "Only opened claims" costs 42,000 a year, and the handlers get the same benefit. To finish all in 90 days, you need 7.4 million tokens per minute without a break. And after each change of the prompt you start again. The benefit: 8 minutes for 1.2 million claims is 160,000 hours a year, the work of about 100 people.

**Proof.** Choose 300 claims, mixed by kind, length and scan quality. Two experts write the list of must-have facts for each. Count missing facts, wrong facts and wrong page links. Then do the same with the notes that handlers write today. That is the fair baseline, because people forget facts too. After that, measure the time: the same handlers, half of their claims with the summary, chosen at random.

### Close

**Risks.** In the US, the states supervise insurance. The NAIC, the association of the state supervisors, has published a model text about AI use by insurers. A map from 3 December 2026 lists 30 states and jurisdictions that adopted it [S13]. California, Colorado and New York appear there with their own rules [S13]. The version of Minnesota, for example, names claim handling. It asks for a written AI program, tests and checks of vendors, but does not force them. It also lists documents that the state can ask for [S14]. So plan the records from day one. For each summary, store the claim, the document versions, the model and prompt version, and the reader. The compliance team explains the rules, not you.

Handlers may also trust the summary too much. Check by sample if anybody opens the page links.

**Twist 1: "One state now forbids this."** The table has a switch per state. We turn it off, and handlers there see the file as before. No code changes. Compliance decides if we delete the old summaries or keep them as records.

**Twist 2: "After a month we learn that 1 of 200 summaries missed a payment limit."** That sounds small. For 1.2 million claims it is 6,000 a year. I stop the summaries for claims with limits today. The limit moves out of the model and into the query part. The bad cases go into the test set. Then people look up the limit in the files of 3,000 claims, which takes about 50 hours. If none has a miss, the true rate is very likely under 0.1%. A test of 600 would only show "under 0.5%", and that is the rate that we started with.

::: {.say title="60-second summary"}
"You have 30 million claims, but your handlers open 1.2 million a year. So I create a summary only when a handler opens a claim. That costs about 4% and helps the same people. Status, dates and amounts come from your claim system by query. The model writes only about the free text, and each sentence links to a page. Code checks these links. We start with car damage, one state and 20 handlers for four weeks. We compare missing facts with the notes that people write today, and we measure reading time. Each state has a switch, and each summary has a record for the regulator. The summary never decides about a payment. My next step is a list of must-have facts from two senior handlers."
:::

## Case 6: Assistant for pharma compounds

::: {.reported title="Questions about secret compounds"}
A pharma company wants an AI assistant for its internal compound data. There are legal, compliance and IP limits. Where do you start? A prep guide lists this question [S4]. IP means intellectual property: patents and trade secrets.
:::

**This case teaches:** access rights are the first part of the design, and not every question is a text search.

### Ask

::: {.script title="The first minutes"}
**You:** Who asks, and what is the most common question?\
**Interviewer:** 600 chemists. "Did anybody test this compound against that target?"

**You:** Where is the answer today?\
**Interviewer:** Numbers are in a database. Reasons are in reports and lab notebooks.

**You:** Who may see what?\
**Interviewer:** It depends on the project. Some compounds belong to partner companies.

**You:** May data leave your network?\
**Interviewer:** Only to a provider that does not train on it. Partner compounds never.

**You:** What is the worst mistake?\
**Interviewer:** Partner A sees data of partner B. That is worse than a wrong answer.

**You:** Then access rights are part 1 of my plan, not part 5.
:::

A compound is a chemical substance. A target is the place in the body where it should work, often a protein. µM and nM are units for how much of a compound is in a liquid.

**Goal and metric.** The main number is the time until a chemist has a correct answer with its source. The guardrail is zero answers from data that the person may not see.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| 2.4 million compounds | Chemistry IT | Live | One substance, several IDs |
| 90 million test results | Biology | Daily | Units: 1 µM is 1,000 nM |
| 400,000 reports, notebooks | Project teams | Weekly | Old scans, old conclusions |
| Rights, partner contracts | Legal, projects | By hand | Three lists that do not agree |

### Break

Ask for 500 real questions from the last months and sort them. We assume this result. 55% want a number, and 25% want a reason from a report. 15% want both, and 5% look for similar molecules. So a pure document search would fail for more than half of the questions.

| Part | Why it matters | How | Order |
|---|---|---|---|
| One list of rights | Can stop the project | Join three lists; in doubt no access | 1 |
| Number questions | 55% of all | Fixed queries; model fills in names | 1 |
| Report questions | The "why" | Search only what the user may open | 2 |
| Similar molecules | Special task | Chemistry software, no language model | 3 |

### Build

```mermaid {caption="Case 6: rights are checked before every search, outside the model."}
flowchart LR
  U["Chemist<br/>asks"] --> A["Assistant<br/>chooses tool"]
  A --> G["Rights check:<br/>person, project"]
  G --> N["Number<br/>query"]
  G --> D["Report<br/>search"]
  N --> W["Answer: unit,<br/>source, log"]
  D --> W
```

**First version (4 weeks).** One research area, 30 chemists, only compounds that the company owns. Three fixed queries, plus search in 3,000 reports. The assistant reads and never writes.

**AI or not.** The model understands the question, chooses a tool and writes the sentence. The number itself comes from the query and is shown with unit, date and test name. The rights live in the database, never in the prompt.

**Quick numbers.** 12% of the register are partner compounds, which is 288,000. They stay outside at first. All reports would give 400,000 x 30 pages x 2 pieces, so 24 million pieces of text. For the search, each piece becomes a vector: here a list of 1,024 numbers with 4 bytes each. All vectors together need about 98 GB. The first version has 180,000 pieces and needs 0.7 GB, so one normal database is enough. The value: 600 chemists search about 5 hours a month. If we save a third, that is 1,000 hours a month.

**Proof.** Chemists write 120 questions with known answers. Numbers must match exactly, including the unit. The baseline is the same chemists with today's tools: time and correct answers. For the rights, test users ask 400 questions about data they may not see. One leak stops the release. But 0 leaks in 400 still allows a rate of about 0.75%. So the test alone is not enough. The design itself must prevent leaks: the model never receives data that the user may not see.

### Close

**Risks.** Even "you may not see this" tells a secret, because it says that the compound exists. Answer: "I found nothing that you can open." Unpublished structures are trade secrets and future patents. Ask the patent team what may leave the network, and read the partner contracts with legal. Old reports may contain a conclusion that was later proved wrong, so show the date.

**Twist 1: "No structure may go to an outside model."** Then we replace each structure with an internal ID before the call. The model sees only "CMP-00123". Our own tools find the structure inside the network. Reports contain names and structures in the text. For them we use a model that runs inside, or we leave them out at first.

**Twist 2: "One user asked 3,000 questions last week."** A normal user asks perhaps 40. It may be a script, a big project or a thief. A limit per day and an alert go to the security team, and the log shows what the person saw. I would build the limit into the first version.

::: {.say title="60-second summary"}
"600 chemists lose time because numbers sit in a database and reasons sit in reports. The worst error is to show one partner the data of another. So I start with one clean list of access rights, and the database checks it before each search. More than half of the questions want a number. For them the model only chooses a fixed query, and the answer shows unit, date and source. Reasons come from reports that the person may open. We start with 30 chemists, one research area and only your own compounds. We test 120 questions with known answers and 400 attempts to see forbidden data. One leak stops the release. My next step is to compare your three lists of rights."
:::

## Case 7: Airport delays for an airline

::: {.practice title="A lesson title, not a report"}
"Reduce airport delays for a major airline." This is the title of a lesson in the Aced course for this role [S8]. It is not a report from a candidate. We did not open the lesson, and the solution here is our own.
:::

**This case teaches:** delays travel through the day, so find the place where they start.

### Ask

::: {.script title="The first minutes"}
**You:** Is my customer the airline or the airport?\
**Interviewer:** The airline. It has 100 aircraft and 500 flights a day. 40 aircraft start their day at the main airport.

**You:** What counts as a delay?\
**Interviewer:** You tell me.

**You:** I use "arrives 15 minutes or more after the plan". US statistics use the same line. I also count all delay minutes, because the line can hide things.\
**Interviewer:** Fine. Today 24% of the flights are late.

**You:** Which causes can you control?\
**Interviewer:** Not the weather, not air traffic control. But ground work, crews and aircraft: yes.

**You:** Do you know where a bad day begins?\
**Interviewer:** People say that it begins in the morning.
:::

The US transport statistics office uses this 15-minute line [S18]. Its data shows that delays travel. In October 2026, 19.5% of the counted US flights were delayed. The largest cause, with about 42%, was an aircraft that came in late from its flight before [S17, S18].

**Goal and metric.** The main number is delay minutes per day, over all flights. Next to it stands the share of flights that arrive 15 minutes late or more. Guardrails: missed connections, and no safety check gets shorter.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| Plan and real times | Operations | Live | "Departure": doors or take-off? |
| Ground steps | Ground company | By hand | Typed in later and rounded |
| Crew plan | Crew planning | Live | Personal data, strict access |
| Delay codes | Station staff | After the flight | Each team blames another team |

### Break

One aircraft flies about five times a day. Between two flights it has some spare minutes. A late start uses them up, flight after flight. This small function shows the effect.

```{.python include="code/ch23/calc_case7.py" region="chain"}
```

With 10 spare minutes per stop, a first flight that is 40 minutes late gives delays of 40, 30, 20, 10 and 0. That is 100 minutes. If the first delay is only 30, the day has 60. So 10 minutes saved in the morning save 40 minutes over the day. So start with the first flights of these 40 aircraft, not with all 500.

| Part | Value | Risk | Order |
|---|---|---|---|
| First flights leave on time | High | Low | 1 |
| Help the late aircraft that hurts most | High | Medium | 2 |
| Faster ground work during the day | Medium | Medium | 3 |
| Storm days | High | High, other rules | Own project |

### Build

```mermaid {caption="Case 7: compare the plan with the real steps, then alert one named person."}
flowchart LR
  P["Plan: 6 steps<br/>per flight"] --> C["Compare<br/>every minute"]
  R["Real times"] --> C
  C -->|"step is late"| A["Alert to one<br/>named person"]
  C --> K["Rank late aircraft<br/>by cost"]
  K --> O["Operations<br/>centre chooses"]
```

**First version (4 weeks).** Only the 40 first flights at the main airport. A board shows six steps: crew, fuel, cleaning, bags, boarding, doors. If a step is late, one named person gets a message. In weeks 3 and 4, a second list ranks the late aircraft with the function above.

**AI or not.** The board needs a clock and rules. Later, a machine learning model may predict the ground time of each stop. It must beat the median per aircraft type and airport. A language model can read the free-text notes and find the real cause behind the delay codes.

**Proof.** The weather changes every day, so "before and after" is not fair. Choose half of the 40 first flights at random each day. Only they get the board. Both halves have the same weather. Then compare delay minutes over the whole day of the aircraft. Check also that the other half does not get worse, because the staff may run to the flights with alerts.

### Close

**Risks.** People can cheat the number, for example by closing the doors on passengers with a late connection. Crews and mechanics must never feel pressure to skip a check. Alerts name a step, not a person who is guilty.

**Twist 1: "The ground company does not share its data."** Then I start with the times from the aircraft and our own gate staff. They tick the missing steps on a tablet. I offer the ground company its own view of the data.

**Twist 2: "A storm closes the airport for three hours."** The board does not solve this, and I say so. On such a day the goal changes from "on time" to "recover fast". Somebody must decide which flights to cancel early, so that the rest can fly. I write it on the list "later".

::: {.say title="60-second summary"}
"The airline has 500 flights a day, and 24% arrive 15 minutes late or more. Many delays begin earlier, because the same aircraft came in late. In my simple model, 40 late minutes in the morning become 100 over the day. So I start with the first 40 flights at your main airport. A board compares six ground steps with the plan and alerts one named person. Then we add a list that ranks late aircraft by the minutes they cost later. This is rules, not AI. We choose half of the first flights at random each day and compare. We watch missed connections and never touch safety checks. Storm days are a separate project. My next step is one early morning at the gate, to see which time stamps are true."
:::

## Case 8: Service agents at a furniture retailer

::: {.practice title="Too much searching"}
A furniture retailer says: "Our service agents spend too long finding product and order information." What do you do?
:::

**This case teaches:** watch the work first, because one sentence can hide two problems. If you know this industry from your own job, use only public facts. Never use internal numbers of an employer.

### Ask

::: {.script title="The first minutes"}
**You:** How long is too long, and how do you know?\
**Interviewer:** A contact takes 8.5 minutes. We think that half of it is searching.

**You:** May I sit next to the agents for two days first?\
**Interviewer:** Assume you did. You watched 60 of our 9,000 contacts per working day. Here is your table.

**You:** Where do they search?\
**Interviewer:** Orders are in four systems. Product facts are in a database, in PDFs and in people's heads.

**You:** This is in Germany. Does the works council know about the project?\
**Interviewer:** Not yet.

**You:** Then I invite them in week 1.
:::

The works council is an elected group that represents the employees in many German companies.

| Contact | Share | Search time | Why it takes long |
|---|---|---|---|
| "Where is my order?" | 40% | 2.5 min | Four systems, four logins |
| Product question | 30% | 4.6 min | Fact is missing or hidden in a PDF |
| Return | 18% | 3.0 min | Rules differ by product group |
| Other | 12% | 2.7 min | Mixed |

**Goal and metric.** The main number is search time per contact, by type of contact. The guardrail is the share of questions that are solved at the first contact.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| Orders (4 systems) | Four teams | Up to one day | No common order number |
| Product database | Product data team | Daily | 22% of articles miss facts |
| Data sheets (PDF) | Suppliers | Irregular | Old versions, other languages |
| Stock per store | Stores | Hourly | "1 left" is often wrong |

### Break

The sentence hides two problems. Order questions are an access problem: the answer exists, but in four places. Product questions are a knowledge problem: the answer is hidden or missing. They need different tools. The table comes from only 60 contacts, so a share can be more than 10 points off. The contact system has the real mix.

| Part | How | AI? | Order |
|---|---|---|---|
| One order page | Ask four systems at once | No | 1 |
| Product answers | Search data and sheets, answer with link | Yes | 2 |
| Missing product facts | Fix the 200 most asked articles first | No | 2 |
| Return rules | One decision table | No | 3 |
| Customers see the order status | Tracking page, messages | No | Later |

### Build

```mermaid {caption="Case 8: a live lookup for orders, a search with sources for products."}
flowchart LR
  A["Agent"] --> O["Order page"]
  O --> S["4 systems,<br/>live lookup"]
  A --> P["Product<br/>question"]
  P --> F["Find article<br/>number"]
  F --> D["Search only<br/>its documents"]
  D --> W["Answer<br/>with link"]
```

**First version (4 weeks).** Weeks 1 to 3: the order page for 20 volunteers. The agent types an email address or any number, and the page asks all four systems at once. Week 4: the product assistant for one product group, for example wardrobes.

**AI or not.** The order status must come from the system, never from a model. For products, first find the article number, then search only in the documents of this article. If the fact is missing, the assistant says so. For electricity, chemicals and heavy loads it shows the passage from the data sheet and gives no advice of its own.

**Quick numbers.** The mean search time is 3.2 minutes. That is 38% of a contact, not half. It costs 487 hours per day. The order page may save 1.5 minutes on 40% of the contacts, which is 90 hours a day. The product assistant may save 2 minutes on 30%, which is also 90 hours. The value is the same, but the order page has less risk. So it goes first. The biggest step comes later: 3,600 contacts a day only ask for an order. If customers see the status themselves, many of these disappear. I still start with agents, because a person catches a wrong answer. If 60% of the agents use the order page, we get 54 hours a day, or 13,500 hours in 250 days. At 32 euros per hour that is 432,000 euros a year.

**Proof.** Ten teams get the page now, and ten get it three weeks later. So nobody loses a tool, and we can compare for three weeks. Compare each type of contact separately, because the mix can change. For the product assistant, first collect 200 real questions with answers from the best agents.

### Close

**Risks.** Wrong product advice can hurt somebody. Old data sheets are the usual reason, so show the date, mark old versions and take them out of the search. German law gives the works council a right to co-decide on technical systems that are made to monitor staff [S15]. If the two sides do not agree, a conciliation board decides [S15]. The Federal Labour Court reads the rule widely: the system only has to be suited to monitoring [S16]. So plan an agreement before you start most agent tools with logs. Ask the customer's HR and legal teams early.

**Twist 1: "The works council stops the project."** I ask what exactly worries them. Often it is the control of single persons. I offer clear rules in writing. We show numbers only for groups of eight or more. Logs are deleted after 30 days. Nobody uses the data for personnel decisions. The council sees each report first, and the pilot is for volunteers only. The result is a written works agreement.

**Twist 2: "Put the product assistant on the website for customers."** Now no agent checks the answer. Customers may try to trick it with hidden instructions, which is called prompt injection (see Chapter 13). Order data needs a login. So I start with public product facts for one group. I use only question types where agents accepted the answer without a change.

::: {.say title="60-second summary"}
"Your agents search 3.2 minutes per contact, and I saw two different problems. For order questions, the answer exists but sits in four systems. For product questions, it is hidden in documents or missing. So we start with one order page. It needs no AI and could save up to 90 hours a day. Then we add a product assistant for one group of articles. It answers only from the product data, always with a link. Ten teams start now and ten start three weeks later, so we can compare. Later, customers can see the order status themselves. We watch the share of questions solved at the first contact. The works council is with us from week 1, and we report only on groups. My next step is access to the four order systems, because that can delay everything."
:::

## Case 9: Quality problems found too late

::: {.practice title="A German car supplier"}
A German car supplier says: "We find quality problems too late on the production line." What do you do?
:::

**This case teaches:** move the measurement closer to the cause. A first version without a language model is a good answer.

### Ask

::: {.script title="The first minutes"}
**You:** What do you make, and where do you find the problem today?\
**Interviewer:** Pump housings. The last step, a leak test, finds 2.4% bad parts.

**You:** Where does the problem start?\
**Interviewer:** Mostly in casting, where hot aluminium goes into a form.

**You:** How many parts are between casting and the leak test?\
**Interviewer:** On line 1 about 1,500. That line makes 6,000 a day in 16 hours.

**You:** So the line can make bad parts for four hours before anybody knows. Is the scrap spread evenly, or does it come in waves?\
**Interviewer:** In waves. About six times a month the process on line 1 drifts away.

**You:** Can we link one housing to its casting data?\
**Interviewer:** On line 1, yes, by a code on the part. On lines 2 and 3 only by batch.
:::

Scrap means parts that you must throw away. A drift is a slow change, for example a form that gets hotter each hour.

**Goal and metric.** The main number is the time from the start of a drift to the alarm: four hours today, one hour as the target. The guardrail is two false alarms a week at most.

| Data source | Owner | Freshness | Typical problem |
|---|---|---|---|
| Casting: heat, pressure | Maintenance | Seconds | Its clock is 7 minutes wrong |
| Part code, station | Production IT | Live | Lines 2 and 3 know only the batch |
| Leak test | Quality team | 4 hours later | Stores "pass" or "fail", no value |
| Shift book | Shift leaders | By hand | Short notes on paper |

### Break

| Part | Value | How | Order |
|---|---|---|---|
| Link casting data to test | Needed for all | Join by part code, correct the clock | 1 |
| Find early signals | High | Look at the hours before past waves | 1 |
| Raise an alarm | High | Control chart, a few simple rules | 2 |
| Decide what to do then | High | One action card for the shift | 2 |
| Camera, prediction model | Unknown | Only if the chart misses drifts | Later |

### Build

```mermaid {caption="Case 9: read machine data, raise an alarm early, let people act."}
flowchart LR
  M["Casting machine<br/>(read only)"] --> J["Join by<br/>part code"]
  T["Leak test"] --> J
  J --> C["Control chart,<br/>3 signals"]
  C -->|alarm| S["Shift<br/>leader"]
  S --> A["Action card:<br/>test 5 parts"]
  A -->|"real or false?"| C
```

A control chart compares each new value with the normal range of the process. The normal range is the mean plus and minus 3 sigma. Each value here is the mean of the last 30 minutes. Sigma is the usual size of its random changes. The core fits in one function:

```{.python include="code/ch23/control_chart.py" region="chart"}
```

**First version (4 weeks).** Line 1 only. Weeks 1 and 2: join the data and replay the last 12 months, with about 72 drifts. Week 3: the alarm runs silently on a screen. Week 4: it goes to the shift leader with an action card. One cheap change: store the measured leak value, not only "pass" or "fail". Then we see parts get worse before they fail.

**AI or not.** Not in the first version. If the chart misses drifts, try a classic model on table data next. Later, a language model could search the shift book.

**Quick numbers.** Line 1 makes 375 parts per hour, so 1,500 parts are four hours. In a drift, about 20% are bad. That gives 300 bad parts per drift. With an alarm after one hour it is 75. Six drifts a month: 1,350 fewer bad parts, or 24,300 euros at 18 euros each. Drifts cause about 60% of the scrap on line 1 (21 working days), so this is the right part to attack.

One hour is a target, not a result. In our simulation of rule 1, a signal that moves by 3 sigma per hour gives an alarm after 1.2 hours on average. With 1 sigma per hour it takes 2.8 hours. So the replay must show how fast real drifts are. For slow drifts, EWMA and CUSUM charts are usually better. They add up small changes. Even an alarm after two hours saves 900 parts a month, or 16,200 euros.

Now the false alarms. Suppose we watch 12 signals every 5 minutes. That is 2,304 checks a day. Even a healthy process leaves the 3-sigma range in 0.27% of the checks. This assumes a normal curve and values that do not depend on each other. That is about 6 false alarms a day. Nobody will listen after a week. With 3 signals every 30 minutes, rule 1 gives one false alarm in about 4 days. That is already close to our limit of two a week. Rule 2 gives even more: one in about 3 days, and many more if each value depends on the one before. It is also slow, because eight points take four hours. So only rule 1 calls a person, and rule 2 turns the screen yellow. A missing value (rule 0) goes to maintenance.

**Proof.** The replay is the main evidence. How many of the 72 drifts does the rule find, how early, and with how many false alarms? Set the limits on the first eight months and test them on the last four. These have only about 24 drifts, so the hit rate is rough. Live data alone would be even slower.

### Close

**Risks.** We only read from the machine network and never write to a machine. A change of process settings may need the approval of the car maker, so ask the quality manager. Shift data can point to single persons. Use machine data only, and talk to the works council early, as in Case 8.

**Twist 1: "We already bought an AI camera. Use it."** I test it before I promise anything. We take 250 good and 250 leaking parts, and the camera does not know which is which. A leak often starts from small holes inside the metal, and a camera cannot see those. If the test shows that, we use the camera for scratches and wrong shapes.

**Twist 2: "The alarm works, but the operators ignore it."** Then the project has failed so far. I go to the line and ask. The usual reasons are too many false alarms, no clear action, or fear of blame. We cut the signals, improve the card with two operators, and add a button "real or false". Each week the shift sees how many parts it saved.

::: {.say title="60-second summary"}
"Your line can make bad housings for four hours before the leak test shows it. Scrap comes in waves, about six times a month. So I do not start with a camera or a language model. I link the casting data of line 1 with the leak test and find the three signals that move first. A simple control chart should raise the alarm much earlier, and a card tells the shift leader what to check. One hour is the target, and the replay will show what we reach. Then we run silently for a week and go live on one line. At one hour this avoids about 1,350 bad parts a month. False alarms are the main risk, so we allow two a week at most. We only read from the machines. My next step is a night shift on line 1."
:::

## How to practise these cases

Take one case per day. Read only the prompt, set a timer for 45 minutes, speak aloud and record yourself. Then compare with the solution and use the score table. Your plan may differ from ours, and that is fine if you can defend it. After five cases, ask a friend to play the interviewer and to use the twists. Chapter 29 has full mock interviews, and Chapter 24 has cases that go deeper into system design.

## Check yourself

**1. What are the four words of the method, and what is the result of each?** Ask gives a goal, a number, people and data. Break gives parts and an order. Build gives a thin first version and a proof. Close gives risks and a summary.

**2. Why do you use means, not percentiles, when you split a time into steps?** Means of the steps add up to the mean of the whole. Percentiles do not. Use p90 for the target and means for the split.

**3. System C reports 32 times more fraud than system A. What do you ask first?** What the label means. Then review a random sample by hand before you compare anything.

**4. You tested 300 urgent tickets and missed none. What may you say?** The miss rate is probably under 1%, by the rule of three. You may not say that it is zero.

**5. When is a prediction worthless?** When nobody can act on it in time. Look for a problem that you know early and that one person can fix.

**6. An archive has 30 million files. What is your first question?** How many of them does somebody open in a year? Then compare the cost of "all" with the cost of "when opened".

**7. Why should the access check not be in the prompt?** A model can ignore or misread a prompt. If the database never returns the data, the model cannot leak it.

**8. The interviewer changes a fact after 30 minutes. What do you say?** What stays, what changes and what you decide now.

## Remember

- Ask, Break, Build, Close. Speak in this order and say where you are.
- One goal, one number with today's value and target, one guardrail.
- Cut by time, by type or by access. The parts must cover all and not overlap.
- The first version is one flow for a few people in 2 to 4 weeks. A person decides at first.
- Use a query or a rule where it is enough. Say clearly where AI helps.
- Two quick estimates are enough, if they change the plan.
- Without a baseline and a fair comparison you have an opinion, not a proof.
- End with 60 seconds: problem, finding, first version, proof, risk, next step.

## Sources

S1. Navigating open-ended questions, Palantir Careers. https://www.palantir.com/careers/getting-hired/navigating-open-ended-questions/ (read 23 Dec 2026)

S2. Palantir forward deployed engineer interview guide, Aced (prep site). https://www.aced.io/guides/palantir-forward-deployed-engineer-interview (read 23 Dec 2026)

S3. Decomposition interview guide, Aced (prep site). https://www.aced.io/blog/decomposition-interview (read 23 Dec 2026)

S4. Forward deployed engineer interview: the definitive 2026 guide, by Aced (prep site), copy on the Harvard FAS career page. https://careerservices.fas.harvard.edu/blog/2026/08/01/forward-deployed-engineer-interview-the-definitive-2026-guide-fde/ (read 23 Dec 2026)

S5. Forward deployed engineer interview questions, a10x (prep site). https://a10x.dev/blog/forward-deployed-engineer-interview-questions (read 23 Dec 2026)

S6. A candidate's report about a Palantir interview, Aced. The page title says Deployment Strategist, the address says forward deployed engineer. https://www.aced.io/experiences/palantir-forward-deployed-engineer-interview-414e04 (read 23 Dec 2026)

S7. What is the Palantir decomposition interview?, Design Gurus (prep site). https://www.designgurus.io/answers/detail/what-is-the-palantir-decomposition-interview-how-the-fde-round-works (read 23 Dec 2026)

S8. Forward deployed engineering course, list of lessons, Aced. https://www.aced.io/courses/forward-deployed-engineering (read 23 Dec 2026)

S9. EU AI Act, Annex III, Future of Life Institute copy. https://artificialintelligenceact.eu/annex/3/ (read 23 Dec 2026)

S10. EU AI Omnibus enters into force, amending the AI Act, White & Case. https://www.whitecase.com/insight-alert/eu-ai-omnibus-enters-force-amending-ai-act (read 23 Dec 2026)

S11. Guidance on HIPAA and cloud computing, US Department of Health and Human Services. https://www.hhs.gov/hipaa/for-professionals/special-topics/health-information-technology/cloud-computing/index.html (read 23 Dec 2026)

S12. GDPR, Article 9, gdpr-info.eu. https://gdpr-info.eu/art-9-gdpr/ (read 23 Dec 2026)

S13. Map of states that adopted the model bulletin on AI, 3 Dec 2026, NAIC. https://content.naic.org/sites/default/files/legal-adoption-map-ai-model-bulletin.pdf (read 23 Dec 2026)

S14. Administrative Bulletin 2026-4 on AI use by insurers, Minnesota Department of Commerce. https://mn.gov/commerce-stat/insurance/industry/bulletins/2026/minnesota_ai_bulletin_november_2026.pdf (read 23 Dec 2026)

S15. Works Constitution Act (BetrVG), section 87, German Federal Ministry of Justice. https://www.gesetze-im-internet.de/betrvg/__87.html (read 23 Dec 2026)

S16. Decision 1 ABR 31/19, German Federal Labour Court. https://www.bundesarbeitsgericht.de/entscheidung/1-abr-31-19/ (read 23 Dec 2026)

S17. Understanding the causes of flight delays, US Bureau of Transportation Statistics. https://www.bts.gov/topics/airlines-and-airports/understanding-reporting-causes-flight-delays-and-cancellations (read 23 Dec 2026)

S18. Airline on-time statistics and delay causes, October 2026, US Bureau of Transportation Statistics. https://www.transtats.bts.gov/OT_Delay/OT_DelayCause1.asp (read 23 Dec 2026)

S19. Palantir learning and decomposition interview, a candidate's post, Blind. https://www.teamblind.com/post/palantir-learning-decomposition-interview-okrwj5jc (read 23 Dec 2026)

S20. Palantir interview reports by candidates, collected by fdeprep.dev (prep site). https://fdeprep.dev/companies/palantir (read 23 Dec 2026)
