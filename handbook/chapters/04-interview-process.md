# How the interviews work

After this chapter you know the usual rounds of an FDE interview and what each one tests. You know which facts are safe and which are only stories from candidates. You also have 12 questions for the recruiter, clear rules for AI tools, and a plan for what to train first.

::: {.added title="Start here"}
**In plain words:** This chapter walks through the usual rounds of an FDE interview and what each round tests. It also says which facts are safe and which are only stories from candidates. Knowing the loop makes the day less scary.

**Time:** about 20 minutes to read and 20 minutes to practise.

**Do this now:** Find the twelve questions for the recruiter in this chapter. Pick the five that matter most to you. Say them out loud in under two minutes, with a timer.

**If it goes wrong:** If you run over two minutes, cut each question to one short sentence and try again.

**Go further:** read "How to use this enhanced edition" in this edition.
:::

## What we know, and how sure it is

No company in this book publishes its full FDE interview process. All loops change by team, level and country. So for every fact you must ask: who says it?

| Level | Who says it | How to use it |
|---|---|---|
| **A** | The company itself, on its own page or in its own form | Trust it, but check the page again before your interview |
| **B** | A candidate about their own interview | One true story. The next loop can be different |
| **C** | A preparation site or the press, without a named candidate | A hint. Many sites copy each other |

Some facts of level A or B were not read on the original page. They come through FDE Prep, a site that collects such reports and links to them. I write "relayed" for these.

For this book, 319 reported questions and topics were collected. For only 1 of them the best source is the company itself (A). For 126 it is a candidate (B), and for 192 only a preparation site or the press (C). Chapter 28 has the questions.

::: warn
Preparation sites like exact numbers, for example "40% pass this round". I found no source for any pass rate. Do not plan with such numbers.
:::

## The usual loop

A **loop** is the full set of interviews for one job. One large preparation site describes five to eight steps in three to six weeks (C) [S3]. A typical order looks like this:

```mermaid {caption="A typical FDE loop. No company uses exactly this one."}
flowchart TB
  subgraph a["1. Is there a match?"]
    direction LR
    A["Recruiter call"] --> B["Hiring manager"]
  end
  subgraph b["2. Can you do the work?"]
    direction LR
    C["Coding test"] --> D["Take-home<br>(some companies)"]
  end
  subgraph c["3. Final interviews, often 2 to 6"]
    direction LR
    E["Coding and design"] --> G["Customer case"]
    G --> H["Values and projects"]
  end
  a --> b --> c --> R["Decision and offer"]
```

The largest groups in the question collection are coding (57), system design (47) and decomposition and case questions (34). These five questions are the best supported ones. "Walk me through your most important project" comes right after them, with 5 sources.

::: {.reported title="the five with the most independent sources"}
1. Design an agent system for a given business, from the scope to production (14 sources, 13 of them candidates).
2. One algorithm problem in 60 minutes, sometimes inside a business story (11, all candidates).
3. How do you evaluate an LLM system? (7, with 5 candidates)
4. Which guardrails do you add before launch, and how do you test them? (6, with 3 candidates)
5. Why this company and not another one? (6, with 1 candidate)

The wording is mine. Sites that copy each other are counted once. Numbers 1 and 2 come only from Google reports, because many Google candidates write them. For other companies they count less.
:::

## Round by round

Companies do not publish their scoring sheets for FDEs. OpenAI gives a general hint for engineers: good design, code quality, speed of the program, tests, communication and teamwork. For all jobs it also names openness to feedback (A) [S1]. The lines "How you are judged" below are my summary of candidate reports and preparation sites.

### Recruiter call

- **Format:** a talk of about 30 minutes, by phone or video.
- **Tested:** your motivation, your experience, language, place, travel, salary wishes. Some calls are more technical: one Databricks recruiter asked Spark questions and ended the call after about 15 minutes (B) [S17].
- **How you are judged:** clear, short, honest answers, and a real reason for this company.
- **Prepare:** a 60-second introduction, "Why FDE?", "Why this company?", and your questions. *Chapters 26 and 27.*

### Hiring manager

- **Format:** 30 to 60 minutes with your possible boss.
- **Tested:** your most important project, your own part in it, and how you behave when a project goes badly.
- **How you are judged:** depth. The manager asks "why?" until your knowledge ends. Saying "I", naming a trade-off (what you gave up for what you got) and giving a number all help.
- **Prepare:** one project that you can explain for 30 minutes, with a diagram. *Chapter 26.*

### Coding

- **Format:** 45 to 60 minutes in a shared editor. At Google one problem takes one hour, without AI tools (B) [S7]. Other companies start with an online test. AWS in Singapore used two coding tasks in 100 minutes (B) [S11].
- **Tested:** correct code in small steps. One preparation site describes tasks that grow in stages: a simple version first, then new rules (C) [S27].
- **How you are judged:** you ask before you code and say what you do. You test your own edge cases. Your code survives the next stage.
- **Prepare:** one staged task a day with a timer, aloud. For Google, add algorithm problems (Chapter 19b). *Chapters 19 and 20.*

### Debugging and code review

- **Format:** 30 to 60 minutes with code that you have never seen. Mistral gives Python code to review for 30 to 45 minutes (B) [S32]. Anthropic used bug fixing in a notebook, open book (B) [S5]. **Open book** means that you may look things up.
- **Tested:** a calm method in unknown code.
- **How you are judged:** you make the error happen first, you form one idea at a time, and you explain. Guessing and changing many lines at once looks bad.
- **Prepare:** *Chapter 20.*

### AI coding

- **Format:** 45 to 60 minutes with an AI assistant. Mistral has a 60-minute round where you build an app with such a tool (B) [S14, S32]. Cohere candidates report work in an existing code base with an assistant (B, relayed) [S16].
- **Tested:** can you direct the tool, check its work and say no to bad code?
- **How you are judged:** a plan before the first prompt, small steps, tests, and an explanation for every line that you keep.
- **Prepare:** build one small app per week with a time limit. *Chapter 21.*

### System design

- **Format:** 45 to 60 minutes, drawing and talking. At Google this can be a role-play: the interviewer is a customer's CTO, the top technical manager (B) [S7].
- **Tested:** from the customer's goal to an architecture that survives real life: data, access, quality, cost, failure.
- **How you are judged:** you ask first and start simple. You name the price of each choice. You say how you would measure quality.
- **Prepare:** *Chapters 23 and 24.*

### Decomposition case

**Decomposition** means splitting a vague problem into parts that can be solved.

- **Format:** 20 to 60 minutes, little or no code. Palantir is best known for it (A and B relayed, C) [S9, S10].
- **Tested:** what you do when nobody tells you what to build.
- **How you are judged:** users and goal first, then data, then a small first version. Starting with the solution is called the most common mistake by one site (C) [S3].
- **Prepare:** one case every second day, aloud, with a timer. *Chapter 23.*

### Customer role-play

- **Format:** the interviewer plays a customer. Sometimes it is a part of the design round, as reported for Google and Anthropic (B) [S5, S7]. Salesforce used a written version: an email to a customer who wants the system within one week (B, relayed) [S18].
- **Tested:** listening, clear limits, calm language.
- **How you are judged:** you find the need behind the demand. You do not promise what you cannot keep.
- **Prepare:** *Chapters 15 and 16.*

### Take-home

A **take-home** is a task that you do alone and send back.

- **Format:** the time differs a lot. For OpenAI, one candidate had one week (B) [S24], and an anonymous blog names about five hours plus a video (B, weak) [S23]. For the OpenAI Deployment Company, one candidate had a task planned for three hours (B) [S6].
- **Tested:** your judgement about scope, safety and quality, not only the code.
- **How you are judged:** it runs, it is tested on real cases, and it has limits for wrong answers. You can defend each choice in a talk afterwards.
- **Prepare:** *Chapter 25.*

### Learning round

- **Format:** you get something that you do not know: a library with documentation, a small program, or a product. You must use it at once. This is a Palantir round (A and B relayed, C) [S9, S10].
- **Tested:** how fast you learn, and how you read before you write.
- **How you are judged:** you find the right part of the documentation, try one small example, and ask precise questions.
- **Prepare:** once a week, take a library you never used. Read for 10 minutes, build for 30. *Chapter 19b.*

### SQL, data and AI knowledge

- **Format:** often a part of another round. Databricks reports show whole rounds on ML and LLM theory (B) [S17].
- **Tested:** solid basics under pressure: joins, window functions, retrieval, tokens, evaluation.
- **How you are judged:** a correct and simple explanation, an example, and "I don't know" when you do not know.
- **Prepare:** *Chapters 5 to 10 and 22.*

### Behaviour and values

- **Format:** a full round or 15 to 20 minutes inside each round, as one site describes for Palantir (C) [S9]. AWS spent 14 of 67 minutes of one call on its Leadership Principles, which are its written work rules (B) [S11].
- **Tested:** real stories about conflict, failure, saying no, and responsibility.
- **How you are judged:** true details, your own part, and what you changed afterwards. Two sites warn about smooth, trained answers in Anthropic's values round (C) [S27, S28].
- **Prepare:** six to eight true stories. *Chapter 26.*

### Five signals that help in every round

These five signals are my summary of the reports and guides that were read for this book. The example sentences are mine too.

| Signal | Sounds good | Sounds weak |
|---|---|---|
| Ask first | "Who uses this, and what do they do today?" | "I would use a vector database" |
| Small steps | "First the simple version, then the limits" | Ten silent minutes, then a big block of code |
| Price of a choice | "This is faster, but we must update it each night" | "This is best practice" |
| Proof | "I would test it on 100 real cases" | "It should work well" |
| Your own part | "I decided to stop the rollout" | "We had some problems and we fixed them" |

## How the loop differs by company type

This is a short map. Chapter 27 has a page for each company.

| Type | What is special | Reported examples |
|---|---|---|
| AI lab | Evaluation, agents, take-home, values | OpenAI: take-home with a talk about it (B) [S23, S24]. Anthropic: change an agent loop (B) [S5] |
| Big cloud | Fixed rules, few surprises in the format | Google: two technical rounds of 60 minutes (B) [S7]. AWS: work rules in each call (B) [S11] |
| Data or business platform | Their own product and theory | Databricks: Spark, ML theory (B) [S17]. Salesforce: Agentforce, integrations (B, relayed) [S18] |
| Palantir | Cases and learning during the interview | Decomposition, learning a new library, changing unknown code (A and B relayed, C) [S9, S10] |
| Startup | Case close to the product, sometimes a talk with a founder [S29] | ElevenLabs: case with code (B) [S21]. LangChain: two presentations (C) [S20] |
| Deployment or consulting firm | Probably cases and presentations | One report for the OpenAI Deployment Company (B) [S6] |

The last line is thin. The research for this book found no candidate report for FDE jobs at Ode, EPAM or Celonis. "Probably cases and presentations" is my guess, based on the kind of work. Ask the recruiter.

## What is official, what is reported, what nobody knows

**Official (A):**

- OpenAI, for all jobs: your CV is read within about a week. First calls and one or more skill tests follow. For the last part, plan one or two days with four to six people, four to six hours in total. It is online by default. A decision comes within about one week [S1].
- Anthropic: interviews on Google Meet, live coding in tools such as Colab or CodeSignal (relayed) [S4].
- Google, for all jobs: one or two short calls with the recruiter, then a panel, online or in person [S31]. One Google FDE post says that most cases need interviews in person, but many candidates report online rounds (relayed) [S8].

**Only reported (B, C):** the exact order of rounds, the topics and most lengths.

**Not known:**

- the scoring sheets and the real pass rates,
- how much each round counts,
- the full final rounds for FDEs at AWS and Microsoft, and any FDE loop at Ramp,
- anything about interviews in Munich. I found no candidate report from there for any company.

## Rules for AI tools

The rules are different at each company, and sometimes in each round. Here is the state on 23 December 2026.

::: {.keep style="break-inside:avoid"}

| Company | Rule | Level |
|---|---|---|
| OpenAI | Depends on the interview. The preparation material says it; if not, ask [S1] | A |
| Anthropic | Not in live interviews and not in take-homes, unless they say so. Fine for preparation [S2] | A |
| Google | Not allowed in interviews. A rule for all jobs [S31]. The press reports a test with Gemini for some US teams, not linked to FDE [S8] | A; C |
| Microsoft | No outside help unless clearly allowed. A rule for all jobs. Fine for preparation [S19] | A |
| Salesforce | Not allowed unless the interviewer asks for it [S18] | A, relayed |
| AWS | The press says not allowed unless told [S13]. But an AI helper was built into the debugging task of two online tests [S11, S12] | C, B |
| Mistral | Used in the AI coding round [S14, S32]. One Paris candidate writes that AI is allowed, right after describing that round [S30] | B |
| Palantir | One site says banned, another found no public rule [S9, S10] | C |
| Cohere | No public rule found. One reported round used an AI assistant [S16] | B, relayed |
| Ramp | Mixed and changing: some questions do not allow AI [S35] | A, relayed |
| Databricks, Scale AI, ElevenLabs, LangChain | No public rule found | none |

:::

Anthropic also gives a rule for the application: write the first draft yourself, then you may improve it with Claude. It must describe your own real experience [S2]. The page was last changed on 10 July 2025.

::: key
If nobody told you that AI is allowed, it is not allowed. Never use it secretly. You can lose the offer, and you must explain every line anyway.
:::

::: {.script title="email to the recruiter before each technical round"}
Hello [name], thank you for the invitation. One question so that I prepare in the right way: which tools may I use in this round? I mean AI assistants, my own editor, documentation and web search. Is the rule the same for the take-home? Best regards, [your name]
:::

## Twelve questions for the recruiter

Do not ask all of them in one call. Ask 1 to 5 in the first call and the others by email.

1. Which rounds are there, in which order, and how long is each one?
2. Which round is most important for this team?
3. Which level is this job, and can the level change after the interviews?
4. In a normal week, how many hours does this person write code?
5. How much travel is expected, and to which places?
6. How well must I speak German, and will a part of the interview be in German?
7. Is coding done in a real editor that runs code, or in a document?
8. Which programming languages may I choose?
9. Which tools are allowed in each round: AI, documentation, web search?
10. Is there a take-home? How many hours do you expect, who reads it, and is there a talk about it?
11. Which department does this job belong to: engineering, sales or services? How is success measured?
12. What is the salary range for this level, and which parts does it have?

Question 11 protects you from the wrong job (see Chapter 2). Question 2 is often not answered. Then ask: "Where do good engineers usually have problems in this loop?"

## The time line

| Step | Reported time | Level |
|---|---|---|
| CV review | About 1 week at OpenAI [S1] | A |
| Whole loop | 3 to 6 weeks in general [S3]. About 4 weeks in one Anthropic report [S5] | C, B |
| Take-home | From 3 hours to 1 week [S6, S24] | B |
| Final round | 1 or 2 days at OpenAI [S1] | A |
| Decision | About 1 week after the final round at OpenAI [S1] | A |
| Waiting for a team | Some people passed at Google and waited, because no team had an open place [S8] | B, relayed |

Two practical tips from this:

- **Ask for time.** "I would like to do the coding round in ten days" is a normal request. You only lose something if the job must be filled at once, so ask that too.
- **Order your companies.** Start with one company that you like but that is not your first choice. Keep your favourite for week two or three, when you are warm.

If you have another offer, tell the recruiter the date. One site says that Anthropic was faster for candidates with another offer (C) [S27].

## Why people were rejected

These are real reports. Few of the reasons come from the company. Some are only the candidate's guess.

| Company | Reason | Who says it |
|---|---|---|
| OpenAI Deployment Company | Take-home too simple: not enough safety checks and tool use | Company, says the candidate [S6] |
| OpenAI, UK | Not enough backend experience shown | Candidate write-up [S24] |
| Google | Design answer not technical enough for customer work | Company feedback, relayed [S8] |
| AWS, Singapore | Test problem not solved even with help, a question misread, no real customer example | Candidate's guess [S11] |
| Mistral | Weak API skills | Company, says the candidate [S14] |
| Cohere | Good in all rounds but not in the problem-solving round | Company, says the candidate [S15] |
| ElevenLabs | Needed help, they wanted more independence | Company, says the candidate [S21] |
| Databricks | No deep Spark experience, although the post did not name it | Candidate's guess [S17] |

Preparation sites name other reasons, without proof (C) [S3, S27]:

- starting with a solution,
- no real answer about evaluation, or a general "why us",
- saying "we" all the time, or being silent while coding,
- promising too much in the role-play.

What can you learn from this? The table is small, so it proves nothing. But the pattern is useful:

- **Too simple is a risk.** In a take-home, show safety checks, tests and limits, even if the solution is small.
- **One weak round can be enough.** So first close your biggest gap, then polish.
- **Needing help is normal, but use it well.** Say what you understood from the hint and continue alone.
- **Bring a real customer story.** An internal user is better than nothing, but say honestly that it was internal.

## How to read feedback

Often you get little or nothing. Anthropic says that it gives no feedback after interviews (A, relayed) [S4]. So make your own.

1. **Within one hour, write down everything:** the questions, your answers, where the interviewer helped, where time was lost.
2. **Sort each problem** into one of five groups: knowledge, method, speed, communication, or no match.
3. **Look for the second time.** One bad round is only one data point. The same problem in two loops is a pattern, and you should train it.
4. **Ask one small question** by email, for example: "Which round should I work on most?" That is easier to answer than "Why was I rejected?"
5. **Translate polite words with care.** "We went with another candidate" may be simply true. "Not the right level" often means that your examples were too small.

Also note when you may apply again. Google asks for at least one year for the same type of job (A) [S31]. Anthropic says 12 months (A, relayed) [S4]. For Scale AI one site says 90 days (C) [S22].

::: mistake
Do not change your whole plan after one rejection. A good candidate can fail because no place was free, or because another person fit better. Change one thing, then go to the next interview.
:::

## Salary talk: the basics

You can lose a lot in the first call by naming a number too early. Learn four rules.

**1. Ask for the range before you name a number.** Only 1 of the 14 German job posts in Chapter 3 shows a salary, so you must ask.

**2. Know the parts.** The **base salary** is the fixed part. The **bonus** depends on a target. **Equity** means shares of the company or a right to them. You normally get equity over several years, and it can lose value. Ask for each part alone, and ask what happens to it if you leave early.

**3. The level decides more than the talk.** Each level has its own range. So your best "salary talk" is a strong interview with big examples.

**4. Do not speak about your old salary.** An EU directive gives applicants the right to learn the starting pay or its range early. Examples are the job post, or a message before the interview. It also says that employers may not ask what you earned before [S25, S26]. Germany missed the date for its own law, 7 June 2026 [S25]. In mid-July the government named no new date [S33]. The law was not on the cabinet list of 16 December [S34], and I found no published draft. So do not count on it early in 2027. Until it comes, employees of private companies cannot use the directive directly, one legal magazine writes [S25]. You can still refuse the question politely. This is not legal advice.

::: say
"I would like to understand the job and the level first. Can you tell me the salary range for this level, and how it is split into base, bonus and equity? Then I can tell you quickly if we are close."
:::

If they insist on a number, give a range that you have researched for this level and city. Add that it depends on the full package and the travel. Never invent another offer. If it comes out, the trust is gone.

## What to train first

Read the row for your remaining time from left to right. This is my advice, based on how often the rounds appear and how fast each skill improves.

| Time left | Train first | Then | Only short |
|---|---|---|---|
| **1 week** | Your best project story and "why" answers. One staged coding task a day | Two cases aloud, one design aloud | AI rules, company page in Chapter 27 |
| **2 weeks** | The same, plus evaluation and RAG basics | A case every second day, two designs, bug hunting | SQL, one role-play with a friend |
| **4 weeks** | Week 1: project story, "why" answers, one staged coding task a day, a case aloud every second day. Keep the last two until the end | Weeks 2 and 3: evaluation, RAG, agents, design aloud, role-play. Finish one small project that you can show | Week 4: mock interviews, weak points, company page in Chapter 27 |

If you know the rounds already, the rule is simple: train the next round first, and your weakest round second. Chapter 29 has full mock interviews.

::: {.example title="one training hour that works"}
- 5 minutes: read the task. Write down your questions.
- 35 minutes: solve it aloud with a timer. Record yourself.
- 10 minutes: compare with the solution in this book.
- 10 minutes: listen to two minutes of the recording. Write down one thing to change tomorrow.
:::

## Check yourself

1. A site says "78% fail round three". How do you use this number?
   *Not at all. No pass rate found for this book had a source.*
2. What do the levels A, B and C mean?
   *A: the company says it. B: a candidate says it about their own interview. C: a preparation site or the press, without a named person.*
3. The email for your coding round says nothing about AI tools. What do you do?
   *Ask in writing. Without a clear yes, do not use them.*
4. Which behaviour does one preparation site call the most common mistake in cases?
   *Starting with a solution before asking about users, goal and data.*
5. A candidate failed a take-home because it was "too simple". What was missing?
   *Safety checks and tool use, according to the candidate.*
6. The recruiter asks: "What do you want to earn?" What is your first sentence?
   *Ask for the level and the range, split into base, bonus and equity.*
7. You have one week and three free evenings. What do you train?
   *Your project story and "why" answers, staged coding tasks aloud, and one or two cases aloud.*

## Remember

- No company publishes its full FDE loop. Always ask who says a fact.
- The usual rounds: recruiter, hiring manager, coding, design, customer case, values, sometimes a take-home.
- In every round the same things help: ask first, go in small steps, talk, test, name the price of a choice.
- No clear permission for AI means no AI.
- Ask the recruiter for the rounds, the tools, the level and the share of coding.
- Write down your own feedback within one hour.
- Ask for the range before you name a number.
- Train the next round first and your weakest round second.

## Sources

S1. Interview guide, OpenAI. https://openai.com/interview-guide/ (read 23 Dec 2026)

S2. Guidance on candidates' AI usage, Anthropic. https://www.anthropic.com/candidate-ai-guidance (read 23 Dec 2026)

S3. Forward Deployed Engineer interview: 2026 guide, Aced (prep site). https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read 23 Dec 2026)

S4. Anthropic interview page, FDE Prep (collects reports and company statements). https://fdeprep.dev/companies/anthropic (read 23 Dec 2026)

S5. Anthropic FDE interview review, Glassdoor. https://www.glassdoor.ca/Interview/Anthropic-Interview-E8109027-RVW103221295.htm (read 23 Dec 2026)

S6. OpenAI Deployment Company FDE interview review, London, Glassdoor. https://www.glassdoor.es/Entrevista/OpenAI-Entrevista-E2210885-RVW106499485.htm (read 23 Dec 2026)

S7. FDE interview experience at Google (L4), Blind. https://www.teamblind.com/post/fde-interview-experience-at-google-l4-jk0sa3y6 (read 23 Dec 2026)

S8. Google interview page, FDE Prep. https://fdeprep.dev/companies/google (read 23 Dec 2026)

S9. Palantir FDE interview guide, Aced (prep site). https://www.aced.io/guides/palantir-forward-deployed-engineer-interview (read 23 Dec 2026)

S10. Palantir interview page, FDE Prep. https://fdeprep.dev/companies/palantir (read 23 Dec 2026)

S11. AWS FDE interview experience, Singapore, PracHub. https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read 23 Dec 2026)

S12. Amazon FDE interview experience, Singapore L5, PracHub. https://prachub.com/interview-experiences/amazon-forward-deployed-engineer-interview-experience-singapore-l5-screen-and-refund-workflow (read 23 Dec 2026)

S13. AWS interview page, FDE Prep. https://fdeprep.dev/companies/aws (read 23 Dec 2026)

S14. Mistral Applied AI Engineer interview reports, Taro. https://www.jointaro.com/interviews/companies/mistral-ai/experiences/role/applied-ai-engineer/ (read 23 Dec 2026)

S15. Cohere interview reviews, Glassdoor. https://www.glassdoor.co.uk/Interview/Cohere-Interview-Questions-E6413613.htm (read 23 Dec 2026)

S16. Cohere interview page, FDE Prep. https://fdeprep.dev/companies/cohere (read 23 Dec 2026)

S17. Databricks FDE interview reviews, Glassdoor. https://www.glassdoor.ca/Interview/Databricks-Forward-Deployed-Engineer-Interview-Questions-EI_IE954734.0,10_KO11,36.htm (read 23 Dec 2026)

S18. Salesforce interview page, FDE Prep. https://fdeprep.dev/companies/salesforce (read 23 Dec 2026)

S19. Hiring tips, Microsoft Careers. https://careers.microsoft.com/v2/global/en/hiring-tips.html (read 23 Dec 2026)

S20. LangChain Deployed Engineer interview guide, Aced (prep site). https://www.aced.io/guides/langchain-deployed-engineer-interview (read 23 Dec 2026)

S21. ElevenLabs interview reviews, Glassdoor. https://www.glassdoor.co.uk/Interview/ElevenLabs-Interview-E9081894-RVW103475357.htm (read 23 Dec 2026)

S22. Scale AI FDE interview guide, Aced (prep site). https://www.aced.io/guides/scale-ai-forward-deployed-engineer-interview (read 23 Dec 2026)

S23. OpenAI FDE interview process, Gaijineer (anonymous blog that also promotes a product). https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read 23 Dec 2026)

S24. OpenAI FDE candidate write-ups, Aced (only previews are free). https://www.aced.io/guides/openai-forward-deployed-engineer-interview/experiences (read 23 Dec 2026)

S25. Delay of the German law on pay transparency (in German), Haufe Personalmagazin, 1 June 2026. https://www.haufe.de/personal/arbeitsrecht/eu-richtlinie-fuer-mehr-lohngleichheit_76_538404.html (read 23 Dec 2026)

S26. Pay transparency: new rules from 2027 (in German), Börse Express, 15 July 2026. https://www.boerse-express.com/news/articles/entgelttransparenz-neue-regeln-fuer-millionen-arbeitgeber-ab-2027-928211 (read 23 Dec 2026)

S27. Anthropic FDE interview guide, Aced (prep site). https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read 23 Dec 2026)

S28. Anthropic interview guide (software engineers), interviewing.io. https://interviewing.io/anthropic-interview-questions (read 23 Dec 2026)

S29. ElevenLabs interview page, FDE Prep. https://fdeprep.dev/companies/elevenlabs (read 23 Dec 2026)

S30. Mistral Applied AI Engineer interview report, Paris, September 2026, Taro. https://www.jointaro.com/interviews/companies/mistral-ai/experiences/applied-ai-engineer-paris-ile-de-france-september-14-2026-no-offer-neutral-0de3d375/ (read 23 Dec 2026)

S31. How we hire, Google Careers. https://www.google.com/about/careers/applications/how-we-hire/ (read 23 Dec 2026)

S32. Mistral AI interview reviews, Applied AI Engineer, Glassdoor. https://www.glassdoor.co.nz/Interview/Mistral-AI-Interview-E9945031-RVW104413968.htm (read 23 Dec 2026)

S33. Answer of the government on the pay transparency directive (in German), hib 587/2026, Deutscher Bundestag, 16 July 2026. https://www.bundestag.de/presse/hib/kurzmeldungen-1195086 (read 23 Dec 2026)

S34. Results of the cabinet meeting of 16 December 2026 (in German), Bundesregierung. https://www.bundesregierung.de/breg-de/aktuelles/bundeskabinett-ergebnisse-2466770 (read 23 Dec 2026)

S35. Ramp interview page, FDE Prep. https://fdeprep.dev/companies/ramp (read 23 Dec 2026)
