# Real customer projects

After this chapter you can talk about 15 real AI projects at real customers. You know what was built, which numbers you may trust, and what went wrong. You can also turn each project into a case answer.

::: {.added title="Start here"}
**In plain words:** This chapter tells the story of 15 real AI projects at real companies. You learn what was built, which numbers you can trust, and what went wrong. Real examples make your answers believable.

**Time:** about 30 minutes to read and 15 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch18
python3 calc_projects.py
python3 -m pytest -q test_calc_projects.py
```

**You should see:**

```text
17 of 20: [0.64, 0.948]
170 of 200: [0.794, 0.893]
time per return falls by 0.333
0.98^6 = 0.886
```

The script checks the numbers in the project stories. There is no `out_*.txt` file for it. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Capstone: a policy assistant for a Singapore bank" and "Track 1: Production RAG service" in this edition.
:::

All facts come from public pages. The part "If this were your case question" is always our own exercise. We made it for this book. It does not describe what the company really did.

## How to read a customer story

A vendor publishes a customer story to sell. It is useful, but it is not proof. Ask four questions each time.

1. **Who measured it?** The seller, the customer, or someone independent?
2. **Compared with what?** Is there a number from before, or a group without the tool?
3. **Which part of the work?** One step, or the whole process?
4. **Is it live?** A demo, a pilot with 60 people, or daily use by thousands?

```mermaid {caption="How strong is the evidence? It grows from left to right"}
flowchart LR
  A["Vendor<br/>story"] --> B["Customer's<br/>own study"]
  B --> C["Audit or<br/>court"]
  C --> D["Controlled<br/>trial"]
```

<div style="break-inside:avoid">

| No. | Customer | Technology from | Evidence |
|---|---|---|---|
| 1 | Commerzbank, Germany | Google Cloud | Vendor story |
| 2 | BMW Group, Germany | AWS | Vendor story, proof of concept |
| 3 | Bayernwerk Netz, Germany | Databricks | Vendor story, pilot |
| 4 | Novo Nordisk, Denmark | Anthropic | Vendor story |
| 5 | France Travail, France | Mistral AI | Vendor story, no numbers |
| 6 | Breast screening, Sweden | AI for X-ray images | Controlled trial |
| 7 | Chip company, not named | OpenAI | Vendor story |
| 8 | Accounting firms (Thrive Holdings) | OpenAI | Vendor story, pilot |
| 9 | Telecom company, not named | OpenAI | Vendor story |
| 10 | Morgan Stanley, USA | OpenAI | Vendor story |
| 11 | UK trade department | Microsoft | Customer's own study |
| 12 | Klarna, Sweden | OpenAI | Company claims, press |
| 13 | NHS England, UK | Palantir | National audit |
| 14 | Commonwealth Bank, Australia | Not stated | Press, bank statement |
| 15 | Air Canada, Canada | Not stated | Tribunal decision |

</div>

In the text, "vendor number" means: reported by the vendor or the customer, not independently checked.

## Six European projects

### 1. Commerzbank: the record of an advice call

**Problem.** German sales advisors must document investment advice in detail, because the rules demand it. This took a lot of their time.

**What was built.** A pipeline on Google Cloud with the model Gemini 1.5 Pro. It cuts long recordings into pieces and writes a transcript with speakers. Then it extracts facts such as risk tolerance and goals. For each form field it writes several German summaries. A second step scores them, picks the best one and explains the choice. The page mentions human review, but does not describe it [S1].

**Result.** More than 60 minutes of work became a few minutes, with human review. This is a vendor number, not independently checked. The article is from November 2024 [S1].

```mermaid {caption="The Commerzbank pipeline, simplified by us"}
flowchart LR
  A["Call<br/>audio"] --> B["Transcript"]
  B --> C["Facts"]
  C --> D["Draft per<br/>form field"]
  D --> E["Human<br/>review"]
```

#### If this were your case question (our own exercise)

- **Clarify:** Which form fields are required by law? Did the client agree to the recording? Where may audio be stored, and for how long?
- **Sub-problems:** dialects, who said what, facts per field, proof for each fact in the audio, and the transfer into the bank's system.
- **First version:** one product type, ten advisors, five form fields. The draft never saves itself.
- **Evaluation:** 200 old calls with checked records. Measure correct facts per field, missed facts, and minutes until the advisor signs.
- **Main risk:** advisors stop reading and just click "OK". Hide some known errors in tests and count how many they catch.

::: say
"I would treat this as fact extraction with proof, not as a summary. Every field links to the place in the call. The number I care about is missed risk statements, not nice text."
:::

### 2. BMW Group: finding the cause of a cloud incident

**Problem.** BMW runs a cloud backend for more than 23 million connected cars. When something breaks, many teams own small parts of the chain. Engineers must search in many systems.

**What was built.** An agent on Amazon Bedrock with four read tools: architecture diagrams, logs, metrics and infrastructure changes. An on-call engineer describes the problem. The agent looks for evidence and returns a ranked list of causes. The engineer decides [S2].

**Result.** The right root cause in 85% of cases, in a proof of concept. This is a number from a joint article of BMW and AWS engineers, not independently checked. The article is from March 2025. It does not say how many cases were tested [S2].

That missing number matters. If 17 of 20 cases were right, the true rate could be anywhere from 64% to 95%. With 170 of 200, the range is 79% to 89%. (Both sizes are our examples. The range is a 95% confidence interval, see Chapter 9.)

#### If this were your case question (our own exercise)

- **Clarify:** What is the average repair time today? Which incidents hurt customers most? What may the agent read?
- **Sub-problems:** a map of dependencies, search in the right time window, ranking of causes, and a good summary for the engineer.
- **First version:** read-only, one service area, only for incidents that were already solved. Then live, beside the engineer.
- **Evaluation:** replay 100 past incidents with known causes. Count "right cause in first place" and "in the first three". Later, compare repair time.
- **Main risk:** a confident wrong cause sends the team in the wrong direction at 2 a.m. Show the evidence, and let the agent say "not sure".

::: say
"I would keep it read-only at first. An agent that finds the cause saves most of the time. An agent that also repairs has a very different risk, so that is a later decision."
:::

### 3. Bayernwerk Netz: safety briefings for field teams

**Problem.** This German grid operator belongs to E.ON. Its safety rules, technical specifications and procedures were spread over several systems. Field workers lost time, and an old version of a rule is a danger.

**What was built.** A retrieval system on Databricks and AWS. The goal is a short briefing for each work order, with links to the sources. Answers use only documents that the user may open. Simple lookups go to small models. Safety questions go to stronger ones [S3].

**Result.** The pilot had 60 users. The next step is about 600 field workers. The full group would be about 4,000. The page speaks of thousands of hours that could be saved, so this is a hope and not a result. It is a vendor story from January 2026 [S3].

#### If this were your case question (our own exercise)

- **Clarify:** What do teams do without network? Who owns each document? Which accidents should this prevent?
- **Sub-problems:** documents and versions, access rights, matching the work order to the rules, offline use, and short text for a phone.
- **First version:** one type of job, one region, 50 workers, current documents only.
- **Evaluation:** safety experts write the must-have points for 100 work orders. Measure how many points the briefing contains. A missing point counts more than an extra one.
- **Main risk:** the briefing looks complete but is not. Say clearly what it covers, and always show the official document.

::: say
"The first metric is not hours saved. It is the share of required safety points that appear in the briefing. If that is not close to 100%, we do not roll out."
:::

### 4. Novo Nordisk: clinical study reports

**Problem.** The Danish pharma company writes clinical study reports of up to 300 pages. Writing was slow, and one writer finished about 2.3 reports a year.

**What was built.** NovoScribe, a platform with Claude models on Amazon Bedrock. It combines retrieval with text blocks that experts have approved. The first use was study reports. Later the team added device protocols and booklets for patients. People review and approve the output [S4].

**Result.** The page claims a change from more than ten weeks to ten minutes for study documents. It also says that review rounds were cut in half. These are vendor numbers, not independently checked. The page has no date, and it does not define what each number covers [S4].

Ask what the ten minutes include. Say the draft took 10 weeks and the review 8 weeks (the 8 is invented). The draft now takes minutes, so the whole process falls from 18 to 8 weeks. That is 56% less time. This is still great, but it is not "10 weeks to 10 minutes".

#### If this were your case question (our own exercise)

- **Clarify:** Which parts of the report are standard text? Where are the approved tables? Who signs?
- **Sub-problems:** structure of the report, numbers from tables, approved wording, a full log of changes, and validation.
- **First version:** two standard sections of a finished study. Compare them with the report that people wrote.
- **Evaluation:** every number in the text must match the source table, checked by code. Experts grade the rest without knowing who wrote it.
- **Main risk:** a wrong number in a document for the authorities. The model must copy numbers from the table by reference, not from memory.

::: say
"I would split the text into numbers, standard wording and judgement. Code owns the numbers. Approved blocks own the wording. The model helps with the rest, and an expert signs."
:::

### 5. France Travail: help for job advisors

**Problem.** The French public employment service wants to help job seekers find suitable work. Its advisors must understand each person's history, and also the rules.

**What was built.** Two tools for staff with Mistral models. One summarises the profile and history of a job seeker. The other is a chatbot with retrieval over labour law and rules for benefits [S5].

**Result.** The page gives no numbers and no date [S5]. This is normal. Many stories tell you what exists, not what it changed. In an interview, say exactly that.

#### If this were your case question (our own exercise)

- **Clarify:** What does the advisor do in the 15 minutes before a meeting? Which data may be used for this purpose?
- **Sub-problems:** a short profile, rules with the exact source, sensitive data in free text, and changes in the law.
- **First version:** the rules chatbot only. It needs no personal data, so approval is easier.
- **Evaluation:** 150 real questions with answers from legal staff. Measure correct answers, correct source, and correct "I do not know".
- **Main risk:** unfair summaries. A note like "long illness" can change how the advisor sees a person. Decide with the customer what must stay out.

::: say
"There are two tools here with very different risk. I start with the one without personal data. It builds trust, and we learn how staff ask questions."
:::

### 6. Swedish breast screening: a real trial

**Problem.** In screening, two radiologists usually read each X-ray image. That is safe but needs a lot of expert time.

**What was built.** An AI system gave each image a risk score. The score decided if one or two radiologists read it. The AI also marked suspicious places. This is image AI, not a language model [S6].

**Result.** About 106,000 women were put into two groups by chance. Reading work fell by 44% with AI. The team also counted cancers found between two screenings, because these may have been missed. There were 82 with AI and 93 without [S6]. That is 12% fewer, but this difference can be chance: the ratio is 0.88, with a 95% range from 0.65 to 1.18 [S18]. With AI, screening found a larger share of all cancers, 80.5% against 73.8% [S18]. The trial was built to show "not worse". So the honest result is: not worse on cancers between screenings, with 44% less reading work. "Fewer missed cancers" is not proven, although the university's own headline says it. The Lancet published the full results in January 2026.

#### If this were your case question (our own exercise)

- **Clarify:** What is the cost of a missed cancer against a false alarm? Who decides on the threshold?
- **Sub-problems:** the score, the routing rule, the screen for the radiologist, and what to do if the AI is down.
- **First version:** run silently for some months. Doctors work as before. You only compare.
- **Evaluation:** a random split, one main measure fixed before the start, and a follow-up long enough to see misses.
- **Main risk:** the score works in one country and fails with other machines or other patients. Test again at each new site.

::: say
"My favourite example of good evaluation is a Swedish screening trial. The AI did not replace the doctor. It decided where a second doctor is worth the time. And they looked for missed cases, not only for saved hours."
:::

## Four projects with a strong method

The first three come from one article by OpenAI's head of forward deployed engineering, from October 2026 [S7]. Read it before an OpenAI interview. It shows how such a team thinks about its work.

The same article holds a small trap. It describes an assistant for farmers at John Deere, and it mentions up to 70% less chemical use. That number belongs to the spraying machine, not to the AI assistant. For the assistant itself, no result is given [S7]. Always ask which part of a story a number belongs to.

### 7. A chip company: tests and debugging

**Problem.** Before a chip is produced, engineers must check the design. The article says that this check, called verification, can take about 70% of the project effort.

**What was built.** From mid-2025, about 15 forward deployed engineers worked on more than ten use cases. Examples are writing tests, finding the cause of failures, and an assistant for architecture. They built evaluations together with the customer's engineers. Later they moved the projects to one common base [S7].

**Result.** All use cases reached production and first use within three to six months. Test writing took about 48% less time. The common base removed about 90% of the custom code in each project. One first rollout took two months. The second team took one day. These are vendor numbers, not independently checked. The customer is not named [S7].

#### If this were your case question (our own exercise)

- **Clarify:** Which test type is the bottleneck? What makes a test useful? May design files leave the company network?
- **Sub-problems:** reading the specification, writing the test, running it, reading the result, and trying again.
- **First version:** one design block where good tests already exist, so you can compare.
- **Evaluation:** put known bugs into a copy of the design. Count how many the new tests find. Add the time an engineer needs to fix a test.
- **Main risk:** tests that pass and check nothing. A high number of tests is not a result.

::: say
"What I take from this story is the second team. The first rollout took two months, the next one a day. So I ask early which part of my work can be used again."
:::

### 8. Accounting firms: tax returns

**Problem.** Tax returns need many values from many documents, and experts are scarce.

**What was built.** A system called Tax AI, for the accounting firms of Current. OpenAI built it with engineers and accountants, together with Thrive Holdings. The hardest part was rental property. It needed six weeks of work with expert review to reach 90% precision and recall [S7].

**Result.** The pilot covered 7,000 returns, with about 50% more returns at the same capacity. Vendor numbers, not independently checked [S7].

Two numbers need care. **Fifty percent more output is not half the time.** The time per return falls by one third, because 100 divided by 150 is 0.67. **And 90% is not "done".** Precision is the share of written values that are right. Recall is the share of needed values that were found. The article does not say what it counts. If it counts values, about 10 of 100 written values are wrong, and 10 of 100 needed values are missing. So the expert review stays.

#### If this were your case question (our own exercise)

- **Clarify:** Which forms are most common? Who is liable for an error? What happens in the weeks before the deadline?
- **Sub-problems:** sort the documents, extract values, map them to form fields, check the sums, and show open points.
- **First version:** the simplest type of return, for clients whose last year is already done.
- **Evaluation:** compare each field with last year's signed return. Weight errors by the money they change.
- **Main risk:** small errors in many returns. Add rules in code: totals must match, and big changes from last year get a flag.

::: say
"I would show the accountant three groups: sure, unsure and missing. The time is saved in the first group. The trust is won in the other two."
:::

### 9. A telecom company: adding voice

**Problem.** The customer already had an AI service platform. But about 90% of its service volume was voice. Voice brings accents, tone and a hard limit on waiting time.

**What was built.** During scoping, the team tested the voice model on the evaluations that mattered for production. It reached only about 60%. That was too low for production. The research team worked on the gaps, and each new model version was tested on the customer's evaluations [S7].

**Result.** In six months the score went from about 60% to 80%, and then above 90%, the level needed to go live. Vendor numbers, not independently checked. The customer is not named [S7].

```mermaid {caption="A gate before launch: the evaluation decides"}
flowchart LR
  A["Agree the<br/>pass level"] --> B["Test on<br/>real cases"]
  B --> C{"Pass?"}
  C -->|yes| D["Small<br/>launch"]
  C -->|no| E["Fix or cut<br/>the scope"]
  E --> B
```

You will usually not be able to change the model. But you can still make the task easier. Look at a call with six steps. Each step is right in 98% of cases, and the errors do not depend on each other. Then the whole call is right in only about 89%. Fewer steps and checks in code bring more than a better prompt.

#### If this were your case question (our own exercise)

- **Clarify:** What are the top call reasons? What is the longest silence that callers accept? How do callers prove who they are?
- **Sub-problems:** hearing, understanding, calling the right system, speaking, and handing over to a person.
- **First version:** one call reason, such as "what is this item on my bill?". No changes to contracts.
- **Evaluation:** 300 recorded calls with permission, in different accents. Score the finished task, not single words. Measure the time to the first sound.
- **Main risk:** the bot is polite and wrong. Read back important data, and send the caller to a person after two failures.

::: say
"What I like is the timing. They measured during scoping, so they knew at 60% that it was not ready. I would agree the pass level with the customer before we see the first result. Later, nobody can be neutral about it."
:::

### 10. Morgan Stanley: evaluation before launch

**Problem.** Financial advisors needed fast answers from a very large internal library. A wrong answer in this business is expensive.

**What was built.** An assistant with GPT-4 that answers questions from the bank's documents. Then came a tool that turns client meetings into notes and draft emails, if the client agrees. The advisor checks before sending. For quality, advisors and prompt engineers graded the summaries for accuracy and coherence. A fixed set of questions runs every day to catch steps back [S8].

**Result.** More than 98% of advisor teams use the assistant. The page also says that access to documents rose from 20% to 80%, without a clear definition. Vendor numbers, not independently checked. The page shows no date [S8].

#### If this were your case question (our own exercise)

- **Clarify:** Which questions come most often? Which documents are out of date? What must never be answered?
- **Sub-problems:** clean documents, search, answers with sources, rights, and feedback from users.
- **First version:** one department and its 500 most used documents.
- **Evaluation:** 200 real questions with expert answers, run each night. A new version goes live only if no group of questions gets worse.
- **Main risk:** use is high but quality is unknown. High use shows that people like it. It does not show that it is right.

::: say
"I would build the test set with the best advisors before I build the product. It forces us to agree on what a good answer is."
:::

## Five projects that disappointed, changed or are disputed

These are the most useful stories in an interview. Many candidates know only success stories.

### 11. UK trade department: people liked it, but where is the gain?

**Problem.** The Department for Business and Trade wanted to know if an AI assistant in office software is worth it.

**What was tested.** 1,000 staff got Microsoft 365 Copilot licences from October to December 2024. The department studied it with diaries, interviews, usage data and a few observed tasks [S9].

**Result.** About 300 people answered the diary study. Of them, 72% were satisfied, and 22% had seen false content. The study found no robust evidence that saved time became higher productivity. But this was not a main goal, so little data was collected on it. In a few observed tasks, a report summary took about 13 minutes instead of 42, with better quality. Slides were also made faster, by more than 7 minutes, but with much lower quality. A spreadsheet task took longer, 25 minutes instead of 21, and was less accurate. There were only 11 sessions in total, so this is a hint, not proof. It is the customer's own study [S9].

#### If this were your case question (our own exercise)

- **Clarify:** Who should use the free time, and for what? Which decision depends on the study?
- **Sub-problems:** choose the tasks, choose the people, measure time and quality, and follow what happens with the saved time.
- **First version:** three tasks where text is long and structure is clear.
- **Evaluation:** give half of the volunteers the tool now and half later. Compare finished cases per week, not only feelings.
- **Main risk:** saved minutes disappear. Ten free minutes a day do not shorten a queue if nobody changes the process.

::: say
"Happy users and saved minutes are not yet business value. I want one number from the process itself, such as finished cases per week, and a group to compare with."
:::

### 12. Klarna: cost had too much weight

**Problem.** The Swedish payment company wanted fast service at low cost, in many languages.

**What was built.** A chat assistant with OpenAI models for refunds, returns, payments and disputes [S10].

**Result.** In February 2024 Klarna reported 2.3 million chats in the first month, two thirds of all chats. It compared this to the work of 700 full-time agents. The time to solve a problem fell from 11 minutes to under 2 [S10]. These are company numbers, not independently checked.

**What changed.** In May 2025 the CEO said that cost had been too dominant when they judged the work, and that quality had become lower. Klarna started a small pilot to hire service people again, so that customers can always reach a human [S11]. But tell the full story. Later that month he said that the AI was doing more work than before, not less. People were for the more complex talks [S12]. So "Klarna gave up on AI" is wrong.

#### If this were your case question (our own exercise)

- **Clarify:** Which problems are simple, and which are emotional or expensive? What does a lost customer cost?
- **Sub-problems:** sort the requests, solve simple ones, hand over with full context, and watch quality.
- **First version:** two simple request types, with a visible button to reach a person.
- **Evaluation:** two numbers side by side: cost per solved case, and quality. For quality, use repeat contacts and graded chats, split by topic.
- **Main risk:** the average hides the pain. Simple chats look great and lift the average. The hard 10% get worse and nobody sees it.

::: say
"Klarna shows why I never report only one number. I pair each cost metric with a quality metric, and I split both by type of request."
:::

### 13. NHS England: a platform with costs and doubts

**Problem.** Hospitals in England plan beds, operations and discharges with separate data. The goal is one connected platform.

**What was built.** The Federated Data Platform, with software from Palantir. It gives hospitals tools for tasks such as planning operations and discharge [S13]. It is mainly a data platform, not a chatbot.

**Result.** The national audit office reported in December 2026 [S13]. (A trust is an organisation that runs one or more hospitals.)

- **Use:** by October 2026, 78 of 118 general hospital trusts had used at least one core tool. The tool for planning operations was used by 40 trusts in June 2026, not by 89 as planned.
- **Cost:** 570 million pounds are expected by March 2029. The first estimate was 163 million, so it is 3.5 times as much.
- **Benefit:** the health service reports 245 million pounds by March 2026. Costs up to then were 241 million. It cannot separate the effect of the platform from other causes. So it counts at most half of each improvement.
- **The other side:** the health service says costs rose because more trusts used it, faster than planned. Trusts also use tools that were not in the first plan.
- **The lesson for you:** many trusts said that parts of the platform repeat what their own systems already do.

One tool is disputed. NHS England said that hospitals with the discharge tool had fewer delays. The Health Foundation, a charity, compared trusts with and without it. It found no meaningful difference, but says that staff may still value the tool [S14]. The statistics regulator did not decide who is right. The two sides counted different patients: all patients, or only stays over seven days. NHS England added a warning about cause, and the tool is now a priority in a national evaluation [S19]. So the fair summary is: the effect is not proven, and not disproven.

#### If this were your case question (our own exercise)

- **Clarify:** Who decides in each hospital? Which local system already does this job? What would make a ward nurse open the tool each morning?
- **Sub-problems:** data from each hospital, one useful decision per tool, local training, trust of patients, and proof of effect.
- **First version:** one decision, such as "who can go home today?", in three different hospitals.
- **Evaluation:** start in groups of hospitals at different times. Compare the early groups with the ones that still wait. Fix the measure before the start.
- **Main risk:** the same work in two systems. Then people will not use the new one.

::: say
"A before-and-after number is weak, because other things change at the same time. I would roll out in waves and use the waiting sites as the comparison."
:::

### 14. Commonwealth Bank: job cuts that were taken back

**Problem.** The Australian bank wanted to reduce the work in its call centre.

**What was built.** A voice bot for customer calls. The public sources say little about the technology.

**What went wrong.** In July 2025 the bank announced that 45 service jobs would go. The union did not accept that the bot had reduced calls. It said that calls were rising, and that team leaders had to answer phones. In August 2025 the bank took the decision back and apologised. It said that its review had not looked at all relevant points [S15, S16].

A simple comparison can prevent this. Say that calls on the bot line fall from 10,000 to 9,000 a week, so by 10%. At the same time, a line without a bot falls by 8%. Then the bot probably explains about 2 points, not 10. (These numbers are invented.)

#### If this were your case question (our own exercise)

- **Clarify:** Which calls should disappear? How do calls change with season and with problems in the app?
- **Sub-problems:** a clean number from before, calls that come back, calls that only move to another line, and staff planning.
- **First version:** the bot takes one call reason. No change in staff for at least one quarter.
- **Evaluation:** solved without a second contact in seven days. Compare with a similar line.
- **Main risk:** the customer acts on a number that you gave too early. Write next to each early number what it cannot prove.

::: say
"If my number can cost people their jobs, I want it checked by someone who does not want the project to win. I also say clearly when it is too early to decide."
:::

### 15. Air Canada: the bot speaks for the company

**Problem.** In November 2022 a man asked the airline's chatbot about cheaper tickets after a death in his family.

**What went wrong.** The bot said he could ask for the lower price up to 90 days after the ticket was issued. The airline's own web page said the opposite. The airline refused to pay. It argued that it was not responsible for what the chatbot said [S17].

**Result.** In February 2024 a tribunal (a small court) in British Columbia decided for the customer. The airline had to pay 812.02 Canadian dollars in total: 650.88 in damages, plus interest and fees. The tribunal said that the bot is part of the website, and the company answers for all of it [S17]. The airline did not tell the tribunal what kind of technology the bot used. So do not call this an LLM error. The lesson is still the same.

#### If this were your case question (our own exercise)

- **Clarify:** Which answers can create a duty to pay? Who owns each rule text? How fast do rules change?
- **Sub-problems:** one source of truth, exact rules, safe wording, a log of each answer, and a path to a person.
- **First version:** for prices and refunds, the bot shows the official text and a link. It does not use its own words.
- **Evaluation:** 100 difficult policy questions, with old and new rules mixed. Test again each time a rule changes.
- **Main risk:** two sources that disagree. Fix the content first. No prompt can repair a rule that exists in two versions.

::: say
"I ask one question for every answer type: if this is wrong, does the company owe money? If yes, the bot quotes the official text and does not improvise."
:::

## What the good projects had in common

This is our own reading of 15 stories. It is not a scientific study. Vendors publish what went well, so the picture is too positive.

| Pattern | Seen in | What you do |
|---|---|---|
| One clear task first | Commerzbank, Bayernwerk, Novo Nordisk | Name one task and one group of users |
| Experts define "good" | Chip company, tax returns, Morgan Stanley | Build the test set with them in week one |
| A pass level before launch | Telecom voice | Agree the number before the first test |
| A person checks | Commerzbank, BMW, Novo Nordisk | Design the check, and measure it too |
| Facts are linked to a source | Bayernwerk | Show the source beside each claim |
| The second use is cheap | Chip company, Novo Nordisk | Ask early what can be used again |
| A fair comparison | Swedish screening | Keep a group without the tool |

The weaker stories have patterns too.

| Warning sign | Seen in | Better |
|---|---|---|
| One number rules everything | Klarna | Pair cost with quality |
| Decision before proof | Commonwealth Bank | Wait, compare, then decide |
| Success is claimed without a comparison | NHS discharge tool | Roll out in waves |
| Minutes are saved, but nothing else changes | UK trade department | Measure the process, not the person |
| Two versions of the truth | Air Canada | Clean the content first |

::: key
In our reading, the model itself was the main barrier in only one or two stories, above all in the voice project. In the others, the difficult parts were mostly data, measurement, trust and the way people work. This is why companies hire forward deployed engineers.
:::

## Use these stories in an interview

A public story is good for three moments. Use it when you are asked for an example of a deployment. Use it to support a design decision. And use it for the question "Which AI project do you find interesting, and why?".

Four rules keep you honest.

1. **Say where you know it from.** "I read a public case study" is enough.
2. **Say who measured the number.** Then the interviewer sees that you think clearly.
3. **Never say "we".** You were not there.
4. **Add your own view.** What would you ask, test or change?

::: weak
"There was a project where we cut report writing from ten weeks to ten minutes with RAG."
:::

This sounds as if you built it. One question about the details will end your interview.

::: strong
"I have not built this myself. I read Novo Nordisk's public story about clinical reports. The page says ten weeks became ten minutes. That is their own number, and I think it covers the draft, not the review. If I did this project, I would measure the days until the signature. I did solve a similar problem in my own work: ..."
:::

The last sentence is the most important one. A public story opens the door. Your own project must follow, see Chapter 26.

::: say
**One good and one bad story in 45 seconds.** "Two public projects shaped how I think. In a telecom voice project, the team found a score of 60% during scoping. They improved it to above 90%, the level they needed. In contrast, an Australian bank announced job cuts linked to a voice bot, and then took them back. The difference was not the model. It was the evidence they had before they decided."
:::

Learn two stories well: one good and one bad. Choose them from the industry of the company where you apply. Then open the source page again one day before the interview, because pages and facts change.

## Check yourself

1. **A page says "85% correct root causes". What do you ask first?** How many cases were tested, and who chose them. 17 of 20 and 170 of 200 are very different proof.
2. **Output rises by 50% with the same team. How much less time does one case need?** One third less. 100 divided by 150 is 0.67.
3. **Why is "Klarna went back to humans" only half true?** Klarna hired people for complex talks, but it said that the AI was doing more work than before.
4. **The Swedish trial counted 82 against 93 cancers between screenings. Why do you not say "12% fewer"?** The difference can be chance. The trial shows "not worse", with less reading work.
5. **What did the telecom team do at a score of 60%?** They knew it was not ready. They improved the model for six months, until it passed the level needed for production.
6. **A tool saves each person ten minutes a day. Is this business value?** Not yet. Something in the process must change, for example a shorter queue.
7. **Which sentence keeps you honest when you use a public story?** "I read about this, I did not work on it, and the number comes from the vendor."

## Remember

- Ask four things: who measured, compared with what, which part, and is it live.
- Most published numbers come from the seller. Say so. It makes you look stronger, not weaker.
- Agree the pass level before the first test.
- Pair every cost number with a quality number.
- A comparison group beats a before-and-after number.
- The company is responsible for what its bot says.
- Tell one good story and one bad story, and then your own.

## Sources

S1. How Commerzbank is transforming financial advisory workflows with gen AI, Google Cloud Blog, 22 November 2024. https://cloud.google.com/blog/products/ai-machine-learning/how-commerzbank-is-transforming-financial-advisory-workflows-with-gen-ai (read 23 Dec 2026)
S2. Innovating at speed: BMW's generative AI solution for cloud incident analysis, AWS Machine Learning Blog, 5 March 2025. https://aws.amazon.com/blogs/machine-learning/innovating-at-speed-bmws-generative-ai-solution-for-cloud-incident-analysis (read 23 Dec 2026)
S3. Bayernwerk Netz customer story, Databricks, 20 January 2026. https://www.databricks.com/customers/bayernwerk-netz (read 23 Dec 2026)
S4. Novo Nordisk customer story, Anthropic, no date shown. https://claude.com/customers/novo-nordisk (read 23 Dec 2026)
S5. France Travail customer story, Mistral AI, no date shown. https://mistral.ai/customers/france-travail/ (read 23 Dec 2026)
S6. AI support in breast cancer screening: fewer missed cancer cases, Lund University, 30 January 2026 (about the MASAI trial, The Lancet 2026). https://www.lunduniversity.lu.se/article/ai-support-breast-cancer-screening-fewer-missed-cancer-cases (read 23 Dec 2026)
S7. What FDE means at OpenAI, by Colin Jarvis, OpenAI, 22 October 2026. https://openai.com/index/forward-deployed-engineering-means/ (read 23 Dec 2026)
S8. Morgan Stanley customer story, OpenAI, no date shown. https://openai.com/index/morgan-stanley/ (read 23 Dec 2026)
S9. The evaluation of the M365 Copilot pilot in the Department for Business and Trade, UK government, August 2025. https://assets.publishing.service.gov.uk/media/68adbe409e1cebdd2c96a19d/dbt-microsoft-365-copilot-evaluation.pdf (read 23 Dec 2026)
S10. Klarna AI assistant handles two-thirds of customer service chats in its first month, Klarna, 27 February 2024. https://www.klarna.com/international/press/klarna-ai-assistant-handles-two-thirds-of-customer-service-chats-in-its-first-month/ (read 23 Dec 2026)
S11. Article on Klarna and human customer service, Fortune, 9 May 2025. https://fortune.com/2025/05/09/klarna-ai-humans-return-on-investment/ (read 23 Dec 2026)
S12. Klarna CEO: We're giving AI more customer service work, not less, CMSWire, 20 May 2025. https://www.cmswire.com/contact-center/klarna-ceo-were-giving-ai-more-customer-service-work-not-less/ (read 23 Dec 2026)
S13. Digital patient records and NHS productivity, summary, National Audit Office, 11 December 2026. https://www.nao.org.uk/wp-content/uploads/2026/12/digital-patient-records-and-nhs-productivity-summary.pdf (read 23 Dec 2026)
S14. Letter from the Health Foundation to the Office for Statistics Regulation, 22 July 2026. https://osr.statisticsauthority.gov.uk/wp-content/uploads/2026/08/Ed-Humpherson-22-July-2026.pdf (read 23 Dec 2026)
S15. CBA reverses AI-driven job cuts, admits "error", Information Age, Australian Computer Society, August 2025. https://ia.acs.org.au/article/2025/cba-reverses-ai-driven-job-cuts--admits--error-.html (read 23 Dec 2026)
S16. CommBank reverses plan to replace call centre staff with AI, Finextra, 2025. https://finextra.com/newsarticle/46482/commbank-reverses-plan-to-replace-call-centre-staff-with-ai (read 23 Dec 2026)
S17. Moffatt v. Air Canada, 2024 BCCRT 149, Civil Resolution Tribunal of British Columbia, 14 February 2024. https://decisions.civilresolutionbc.ca/crt/crtd/en/525448/1/document.do (read 23 Dec 2026)
S18. Randomized trial shows AI-supported mammography improves sensitivity and lowers interval cancer rate, The ASCO Post, February 2026. https://ascopost.com/articles/2026/02-february/randomized-trial-shows-ai-supported-mammography-improves-sensitivity-and-lowers-interval-cancer-rate/ (read 23 Dec 2026)
S19. Reply from the Office for Statistics Regulation to the Health Foundation, 10 August 2026. https://osr.statisticsauthority.gov.uk/correspondence/ed-humpherson-to-jennifer-dixon-health-foundation-analysis-of-the-impact-of-the-optimised-patient-tracking-and-intelligent-choices-application/ (read 23 Dec 2026)
