# Company guides

After this chapter you know what is special about the FDE job and the interview at each large company. You know how sure each fact is, what to study first, and what to read before the call. At the end you get a method to research any other company in 60 minutes.

::: {.added title="Start here"}
**In plain words:** This chapter gives a short guide to the FDE job and interview at each large company. It says how sure each fact is. It ends with a method to research any other company in 60 minutes.

**Time:** about 40 minutes to read and 60 minutes to practise.

**Do this now:** Pick the company you want most. Use the 60-minute research method at the end of this chapter. Write one page with the three things you will study first.

**If it goes wrong:** If your company is not in the chapter, the method still works. Start from its own job post.

**Go further:** read "System design on four clouds" in this edition.
:::

::: {.warn title="read this first"}
Interview processes change. They also differ by country, team and level. No company here publishes its full FDE process. I found **no candidate report that names Munich**. Only one short report is from Germany (Mistral, no city named). So use this chapter to choose what to train. Then ask the recruiter for the real rounds.
:::

## How to use a guide

Every guide has the same parts. The letters are the same as in Chapter 4:

- **A:** the company says it. **A, relayed:** I read it on FDE Prep, a site that quotes the company's page.
- **B:** a candidate says it about their own interview. **B, relayed:** read through FDE Prep.
- **C:** a preparation site or the press says it.

The company order is not a ranking. All facts about the jobs come from the posts in Chapter 3. Some of these posts are closed now, so check the link.

How do you decide if a reported round is worth your time? Use this path.

```mermaid {caption="How much can you trust a claim about an interview?"}
flowchart LR
  A["Is it on the<br>company's page?"]
  B["Two candidates,<br>same job, this year?"]
  A -->|"no"| B
  A -->|"yes"| C["Prepare it fully"]
  B -->|"yes"| D["Prepare it well,<br>ask the recruiter"]
  B -->|"no"| E["Prepare only<br>the basics"]
```

## All companies in one table

The second column counts the candidate reports in our collection that gave at least one question. It is not the number of interviews in the world.

| Company | Reports | What makes the loop special | Read chapters |
|---|---|---|---|
| OpenAI | 8 | Take-home and a talk about it | 25, 9, 19 |
| OpenAI Deployment Company | 1 | Take-home with an agent pipeline | 25, 8, 13 |
| Anthropic | 4 | Agent loop, customer role-play, values | 8, 16, 26 |
| Google Cloud | 17 | Two rounds: coding and agent design | 19b, 24, 8 |
| Palantir | 18 | Decomposition, learning, unknown code | 23, 20, 22 |
| AWS | 2 | Leadership Principles, test with bugs | 26, 20, 14 |
| Microsoft | 2 | Coding plus your own project | 19b, 26, 12 |
| Databricks | 5 | Spark, ML and LLM theory | 22, 5, 10 |
| Mistral AI | 9 | Python code review, AI coding | 20, 21, 7 |
| Salesforce | 5 | Its own platform, a customer email | 11, 16, 7 |
| Scale AI | 3 | Coding in steps, very large codebase | 19, 20 |
| ElevenLabs | 2 | Case with code, talk with a founder | 20, 23 |
| Cohere | 6 | AI coding in old code, debugging | 21, 20, 24 |

Not every report is about the exact title. All nine for Mistral are about the Applied AI Engineer job. Old reports and reports from students count too. Of the 18 for Palantir, 12 are from 2022 to 2025, and one has no date. Of the 3 for Scale AI, one is from 2018, and one does not say the company.

### Germany at a glance

| Company | Place in the post | German | Travel |
|---|---|---|---|
| OpenAI [S1] | Munich, 3 office days | Not asked | Up to 50% |
| Anthropic [S2] | Munich, office at least 25% | **Required**, C1 or above | 25-50% |
| Google Cloud [S3] | Munich, Berlin, Frankfurt, Hamburg (closed) | Not in this post, but in another one | Not stated |
| Palantir [S4] | Munich, on site | **Required**, fluent | 25-50% preferred |
| AWS [S5] | Berlin | Not asked | 30-50% |
| Databricks, AI job [S6] | Munich, Berlin, Frankfurt, remote | Not asked | Every 4-8 weeks |
| Databricks, SAP job [S7] | Berlin, Munich (closed) | Not asked | Up to 20% |
| Mistral [S8] | Munich, in the office (closed) | Not asked | Not stated |
| Salesforce [S9] | Düsseldorf, Stuttgart (closed) | Not asked | Not stated |
| SAP [S10] | Munich area | Not asked | Not stated |
| Celonis, FDE post [S11] | Munich | **Required**, near-native | Not stated |
| Celonis, lead post [S12] | Munich | Not asked, but French | 2-3 days a week |
| LangChain [S13] | Germany (gone) | Not asked | Not stated |
| EPAM [S14] | Germany, remote or hybrid | **Required**, C1 | Not stated |

"Not asked" means that the post does not list it. It does not mean that nobody will speak German with you. A German customer team often works in German. Ask in the first call.

## OpenAI

**The job.** You own the full way from the first talk with the customer to stable production. You write front-end and back-end code in Python, JavaScript or similar [S1]. The company page puts the customer's result first, then repetition for more teams [S15].

**What is different.** The post names no cloud, no RAG tool and no agent tool [S1]. It stresses scoping, speed and calm judgement. So a candidate who only shows AI knowledge misses the point.

**Process**

- For all jobs: CV review, first call, one or more skill tests, then four to six hours of final interviews (A) [S16]. Details are in Chapter 4.
- US, May 2026: recruiter, one-week take-home, team talk about it, a separate coding screen with AI, onsite (B) [S17].
- UK, July 2026: recruiter, then a phone screen on the most complex project and customer questions. It ended there (B) [S17].
- An anonymous blog tells of a five-hour take-home with a video. Then came a 60-minute talk about it and three more hours of interviews (B, weak) [S18].
- AI tools: the rule depends on the interview. The preparation material says it (A) [S16].

**Question themes.** Defend your take-home: why this chunking, what changes with 100 times the data [S18]. How do you know that it works? Prompting, RAG or fine-tuning? The app is slow, find the reason. A task in several steps where you explain time and memory [S17, S18, S19]. Why FDE, and a no to a customer [S18].

**Study first.** Chapter 25 (take-home), then Chapters 9, 19 and 15.

**Read or try before.** The text "What FDE means at OpenAI" [S15]: learn two of its customer examples. The Charter for the values part (Chapter 26). Then build one small thing with the API and note three places where it failed.

**Nobody knows.** The content of the FDE final day from a checked source. The only detailed story is the anonymous blog.

**Germany.** Munich, three office days, German not asked [S1].

## OpenAI Deployment Company

**The job.** OpenAI started this company in May 2026. Engineers sit inside client companies, find the best use and build production systems [S20]. No separate job post was found under this name.

**What is different.** The first call may include this question: "How is it different from OpenAI?" (B) [S21]. You can answer with four facts from its launch page [S20]:

- It is a business unit of its own. OpenAI owns the majority and controls it.
- 19 investment and consulting firms are partners. It started with more than 4 billion US dollars.
- A project starts with a short diagnosis. Then the client's leaders choose a few workflows.
- OpenAI agreed to buy Tomoro, a firm with about 150 deployment people. In May this was not finished. Check the state today.

**Process.** One report only (London, posted in December 2026, B) [S21]. A recruiter wrote first. After a first call there was a take-home planned for three hours: an agent pipeline that helps a member of council. It should turn weeks of work on application drafts into about 15 minutes. The candidate used three days, sent a simple solution and was rejected within hours. The reason given: not enough safeguards and tool use.

**Study first.** Chapters 25, 8 and 13. In your take-home, show limits for the agent, checks before any action, and tests with bad input.

**Nobody knows.** If the loop is the same as at OpenAI. If the take-home is checked by a person or by a program: the candidate believes it was automatic, but that is a guess [S21].

**Germany.** No information found.

## Anthropic

**The job.** You build production applications with Claude inside customer systems. The post names MCP servers, sub-agents, agent skills and evaluation frameworks [S2]. Patterns that repeat go back to the product teams.

**What is different.** It names agent work more exactly than most posts. The German post also asks for more years: 8 or more in a technical, customer-facing role. A software engineer with consulting experience also fits [S2]. The US and London posts ask for 4 or more [S22, S23].

**Process**

- All interviews are on Google Meet. Live coding uses tools such as Colab and CodeSignal (A, relayed) [S24].
- The application form, also for Munich, has a required "Why Anthropic?" text. Good answers often have 200 to 400 words (A) [S2].
- AI tools: fine for preparation. Not allowed in take-homes and live interviews, unless they say so (A) [S25].
- Best report (posted in March 2026, no offer): recruiter, hiring manager, agent coding. Then role-play or ML design, bug fixing in a notebook, and culture (B) [S26].
- One site lists a technical use-case screen, step-by-step coding, a hiring manager talk and a final panel, in four to six weeks (C) [S27].

**Question themes.** Add tool calls to an agent loop, then say what you would improve [S26]. An imaginary client wants AI: ask before you design [S26]. Coding that grows in steps, such as an LRU cache with new rules (C) [S27]. Feedback, values and a critique of the company (C) [S27].

**Study first.** Chapters 8, 9 and 16. Then the values part of Chapter 26 with your own opinion.

**Read or try before.** "Building effective agents" [S28] and "Demystifying evals for AI agents" [S29]. The core views on AI safety (Chapter 26). Build one small MCP server.

**Nobody knows.** How many people fail in which round. Preparation sites call the values round the stage where the most candidates fail, but none shows a number (C) [S27].

**Germany.** The Munich post asks for fluent German and English. The form asks if you have professional German at level C1 or above [S2]. An older copy of the post, from October, said native German. If your German is below C1, ask the recruiter before you spend time. The London post names no second language [S23]. The rule for a new application is 12 months, or earlier if something important changed (A, relayed) [S24].

## Ode with Anthropic

**The job.** Ode is a separate company for AI services. It says that it brings strong AI models into real business use, together with Anthropic's Applied AI team. It does not leave when the code is written [S30]. Anthropic founded it with Blackstone, Hellman & Friedman, Goldman Sachs and others. In July 2026 it had about 100 engineers [S31].

**What is different.** The engineering jobs on a job board are called "Member of Technical Staff" and not FDE. The board describes them as about 75% coding and 25% work with clients [S32].

**Process.** No official page and no candidate report found.

**Study first.** My guess: the same base as for Anthropic, plus Chapters 15 and 18.

**Germany.** The board listed jobs in San Francisco, New York, North Carolina and the United Arab Emirates, and some remote ones [S32]. I saw none in Germany.

## Google Cloud

**The job.** You take agents and MCP servers from prototype to production. You connect Google's AI to old systems, data in many places, and security limits [S3]. The post wants proof that you have led technical discovery sessions.

**What is different.** This is the best documented process in this chapter, and it is short. Candidates report two technical rounds. Preparation sites list four or five.

**Process**

- For all jobs: one or two recruiter talks, then a panel with clear, private scoring rules. No AI tools in interviews (A, relayed) [S33].
- L4 (a mid level), July 2026, no offer: two rounds of 60 minutes. One was an agent design as a role-play with a CTO. The other was one coding problem (B) [S34].
- Zurich, October 2026, no offer, three weeks: coding with a big-data follow-up, and a design round. The candidate could choose between agents and generated media (B) [S35].
- Paris, November 2026, no offer, three weeks: coding, and a case like the real job (B) [S35]. (On a second look, Glassdoor showed other reviews. Without login you see only a few.)
- Poland, August 2026: the interviewer kept the system vague on purpose, and the time ran out (B) [S36].
- FDE posts say that most cases need interviews in person. Many candidates still report video calls (A and B, relayed) [S33].

**Question themes.** One algorithm problem, sometimes hidden in a business story, then "what changes at 100 times the size?". Design an agent system for a business: scope, architecture, safety, evaluation, way to production. An agent runs in an endless loop, what now? (weak) [S33, S34, S35]

**Study first.** Chapter 19b for the algorithm hour. Then Chapters 24, 8 and 9. Practise code in a plain document, because one candidate got a page that does not run code [S33].

**Read or try before.** The overview of the Gemini Enterprise Agent Platform [S37]. It replaced Vertex AI in April 2026 [S38]. The job posts still use the old name, so know both. Build a small agent there.

**Nobody knows.** The exact coding problems. Candidates may not share them. Also, a pass is not an offer: several people passed and then waited for a free position (B, relayed) [S33].

**Germany.** The senior post named four cities and did not ask for German. It is closed now [S3]. Another Munich post, FDE III in Google Cloud Consulting, required fluent German. It is closed too [S39]. The Zurich post required French or German [S40]. So read the minimum list of each post. The closest candidate reports are from Zurich, Paris and Poland.

## Palantir

**The job.** Small teams get an open problem at a customer and very large data. The Munich post does not mention AI or LLMs at all. It names general software and data skills [S4].

**What is different.** The job started here (see Chapter 2). The interview tests how you think when nobody gives you a clear task. The London post, for the UK government, asks for only one year of experience. Both posts want a security clearance, or the ability to get one [S4, S41]. This is a check by the state, and it can depend on your citizenship and your past. Ask early.

**Process**

- One or two phone interviews of 20 to 45 minutes, then an onsite, in person or by video. The format is made for each candidate (A, relayed) [S42].
- New York, December 2026, offer: online coding test, recruiter, two interviews back to back, hiring manager (B) [S43].
- London, December 2026, no offer, about four weeks: decomposition, learning, and a third talk about motivation. This person applied through a university, so it may be the student path (B) [S43].
- Place not named, December 2026, no offer: recruiter, a coding round, then an onsite with decomposition and system design (B) [S43].
- One site: three hours from five types, namely decomposition, learning, coding, re-engineering and system design. Then the hiring manager (C) [S44].
- AI tools: one site says banned (C) [S44], another found no public rule [S42]. Ask.
- The application form often asks if a program may write down your interview talks. It says that your answer does not matter for the decision (A, relayed) [S42].

**Question themes.** Taxi data: which product would you build for drivers in one week? (This one is probably some years old.) Learn an unknown library and use it at once. Repair code you have never seen. What drives you? (B) [S42, S43]. What were the numbers in your project? (C) [S44]

**Study first.** Chapters 23, 20 and 22, then your motivation in Chapter 26.

**Read or try before.** The Ontology overview [S45]. The **Ontology** is Palantir's map of the business: things (such as a truck), links between them, and actions that people may do. Then the "Mission mode" text (Chapter 26).

**Nobody knows.** Which of the round types you will get.

**Germany.** Munich on site, fluent German required [S4].

## AWS

**The job.** The Berlin post is senior. You set the architecture, the rules for production, and you hire and mentor other FDEs [S5]. The new FDE organisation started in June 2026 with 1 billion US dollars. AWS says that customers should be able to run the system alone when the team leaves [S46].

**What is different.** The basic list names Java, C++ or C#. Python, TypeScript, React and Go are only preferred [S5]. It also asks for spec-driven development with agents: you write an exact description first, and the agent codes from it.

**Process**

- Amazon in general: two to seven interviewers (A, relayed). One of them may be a **Bar Raiser**. This is a person from another team who protects the standard [S47].
- Singapore, November 2026, no offer: online test with two coding tasks in 100 minutes. Then a call of 67 minutes about an LLM project, the Leadership Principles, and the test problem that the candidate had failed (B) [S48].
- Singapore, L5 (a mid level), November 2026, no offer: online test with coding and a bug hunt. Then a call with easy coding, a refund workflow and one principle (B) [S49].
- AI tools: the press says not allowed unless told (C) [S47]. But both online tests had an AI helper built in (B) [S48, S49].

**Question themes.** Your own LLM project in great depth. Why one call per rule? Is a test set of 10 enough? What do the confidence scores mean? [S48]. A web app like Jira with two bugs [S48]. One bug in a blog site, and the design of a refund process [S49].

**Study first.** Chapter 26 with the 16 principles and the 25 follow-ups. Then Chapters 20, 14 and 24.

**Read or try before.** The launch text [S46] and the overview of Amazon Bedrock AgentCore, the platform to run agents [S50].

**Nobody knows.** The full final loop. No report covers it.

**Germany.** Berlin, German not asked. The company page still showed the job on 23 December, but one job board says closed. Both known reports are from Singapore.

## Microsoft

**The job.** You build inside large customer companies, with security from the start, success numbers and automated delivery [S51]. In the Zurich job you stay with one customer and hand clear packages of work to FDE teams [S52].

**What is different.** Experience with LLMs is only preferred in both posts. General engineering and trust with senior people come first [S51, S52].

**Process**

- In general: two to four talks of up to one hour. A technical round can be 45 minutes with real code. No outside help unless allowed (A, relayed) [S53].
- Microsoft's own tips: explain your approach aloud, ask questions, say your assumptions, and use STAR with a reflection (A) [S54].
- US AI agent team, April 2026, no offer: three interviews. Each had one easy or medium coding problem, and about half of the time was on the candidate's project (B, relayed) [S53].

**Question themes.** Standard data structures. Your project. Explain something technical to a person without technical knowledge.

**Study first.** Chapters 19b and 26. Then Chapters 12 and 13.

**Read or try before.** The overview of Microsoft Foundry [S55]. Do not mix it up with Palantir Foundry. These are two different products.

**Nobody knows.** Almost everything. One FDE report is not a pattern.

**Germany.** No German post in our data. The Zurich post has "German Speaking" in its title and says that you must speak fluent German. (The line stands in the preferred list.) It is closed [S52].

## Databricks

**The job.** There are two different jobs with this title. The AI job is about RAG, systems with several agents, questions to databases in normal language, and fine-tuning [S6]. The other one is about Spark, data architecture and moving SAP data [S7]. Read the post twice.

**What is different.** More theory than at other companies: how a transformer works, how models are trained, how Spark works.

**Process**

- For all jobs: recruiter, one screen, then four to six interviews. Some roles add a presentation. Databricks says that it takes two to three months (A) [S56]. A preparation site says four to six weeks (C) [S57].
- France, August 2026, no offer, five interviews: hiring manager, live ML coding, two rounds of LLM theory, architecture (B) [S58].
- Another report, August 2026, no offer: phone screen, then a hiring manager with more math than announced. After that two screens on ML operations and Spark, and a presentation (B) [S58].
- One recruiter asked Spark questions. That call ended after about 15 minutes (B) [S58].

**Question themes.** Explain RAG and the transformer part by part. **Spark** is a system that processes large data on many machines. Know the difference between its two ways to handle data, RDDs and DataFrames. What is an ETL pipeline? [S58]

**Study first.** Chapters 5, 10 and 22. Read about Spark even if the post does not name it. One candidate thinks that this was the reason for the rejection (B) [S58].

**Read or try before.** The interview page [S56] and the guide to agent evaluation with MLflow [S59]. Do one small project on the platform.

**Nobody knows.** Which of the rounds belong to which of the two jobs.

**Germany.** The AI job: Munich, Berlin, Frankfurt or remote. German not asked, and one trip every four to eight weeks [S6].

## Mistral AI

**The job.** The Munich title is "Forward Deployed Machine Learning Engineer". It asks for real ML depth: fine-tuning, PyTorch, open source. You work with researchers and join calls before the sale [S8]. The text of the post itself says "Applied AI Engineer". The interview reports are about that job.

**What is different.** You must find mistakes in Python code that others wrote. And one round is coding with an AI tool. Candidates call it vibe coding. One of them writes that AI use is allowed, right after describing this round (B) [S60]. I found no rule for the other rounds. Ask in writing.

**Process**

- For science, product and engineering jobs: a first talk, normally two to five technical exercises, then a talk about values (A) [S61].
- Reported order, August to October 2026: recruiter, Python code review (30 to 45 minutes), AI coding (60). Then system design (45), technical manager (45) and culture (30) (B) [S62, S63].
- Paris, November 2026: a talk about Kubernetes and infrastructure. Then vibe coding with the Mistral command line tool, Docker and Helm. The candidate had to explain the generated code (B) [S62].
- June 2026: the first step was a small React app (B) [S62].

**Question themes.** Code review of a messy change. Bugs in a RAG pipeline. Search, embeddings and KV caching in depth (a report from 2025). How does React update its state? [S62, S63]

**Study first.** Chapters 20, 21, 5 and 7.

**Read or try before.** The careers page with the five values [S61] and one customer story. France Travail is a start, but it is very short [S64]. Run one of its open models on your own computer.

**Nobody knows.** If the FDE loop is the same as the Applied AI loop.

**Germany.** The Munich post was in the office and asked for fluent English, not for German. It closed in July 2026 [S8].

## Salesforce

**The job.** You build agents on Agentforce, the agent platform of Salesforce. You work inside the customer's Salesforce system [S9, S65]. Travel can be up to 60% in the Amsterdam post [S65].

**What is different.** Knowledge of its own products counts more than at an AI lab. You may meet Apex (its programming language) and Lightning Web Components (its front-end parts).

**Process**

- Most interviews are on Google Meet with the camera on. One interview in an office comes before an offer. Salesforce advises not more than three applications in 12 months (A) [S66].
- No AI tools in the interview unless the interviewer asks for it (A, relayed) [S67].
- December 2025, offer: online coding test, hiring manager, one technical and behavioural round about RAG, vector databases and Agentforce (B, relayed) [S67].
- May 2026: no coding test, but questions about integrations, Apex and web components (B, relayed) [S67].
- August 2026: a test with a string task, basic SQL and AI questions. Also an email to a customer who wants everything in one week (B, relayed) [S67].

**Question themes.** See the three reports. They do not agree about a coding test, so ask.

**Study first.** Chapters 11, 16 and 7. Then Chapter 22 for the SQL.

**Read or try before.** The page "Agentforce APIs and SDKs" [S68]. One detail helps you to look current: what was called a "topic" is called a "subagent" since April 2026 [S68].

**Nobody knows.** If all FDE teams (data platform, Agentforce) use the same loop.

**Germany.** Düsseldorf and Stuttgart, German not asked. The post is closed. It wants OAuth, SAML and MCP, and a clear explanation of chunking and indexing [S9]. See Chapters 7 and 12.

## Scale AI

**The job.** Our post is from India: full stack, fast experiments, data work for AI labs and government [S69]. Details in Europe may differ.

**What is different.** You must find your way in a very large codebase. A site also says that Scale has three FDE groups, for companies, for US defence and for other governments. So there may be no single loop (C) [S70].

**Process.** August 2025, offer: online test, recruiter, a talk, coding. Then came five rounds: values, coding, system design, debugging of a very large repository, and the hiring manager (B, relayed) [S71]. A site says about two months and up to ten calls (C) [S72].

**Question themes.** A system gives no model output: find out why (C) [S72]. A comment on Blind describes a task in three steps: build, extend, talk about scale. But it does not name the company, so do not count it for Scale.

**Study first.** Chapters 19 and 20.

**Read or try before.** The six credos on the careers page, for the values round [S73].

**Nobody knows.** Which of the three groups uses which rounds.

**Germany.** No post found.

## ElevenLabs

**The job.** You connect voice technology to the systems of important partners. You talk with their engineers and executives every day [S74]. The list of requirements is short, and small customer projects count as experience.

**What is different.** It wants independence. One candidate says that the company gave this reason: the candidate needed help, and they wanted more autonomy (B) [S75].

**Process**

- A first screen, video interviews, sometimes a case or a take-home. Then the hiring manager, and at the end a founder or a Bar Raiser (A, relayed) [S76].
- Madrid, July 2025, no offer, two weeks: online test with three tasks. Then a live design of a permission system on a tree (B) [S75].
- April 2026, no offer: a talk about fit, then a case where you write code for a client's problem (B) [S75].

**Question themes.** Access rights in a file system, with a hierarchy and time stamps. An airline case: staff move delayed flights by hand, automate it. Both are from one preparation site (C) [S77].

**Study first.** Chapters 20, 23 and 21.

**Read or try before.** Build a small voice agent with the documentation [S78]. Note what happens when you interrupt it.

**Nobody knows.** What the founder talk contains.

**Germany.** There was a post for Germany, but its page is gone (23 December), so its rules are not known here. The company names offices in London, New York, San Francisco and Warsaw, and people in many countries [S79].

## Cohere

**The job.** There are two jobs. One is about agents with clear success rules and evaluation [S80]. The other is about Kubernetes, Helm and networks, for customers who want AI in their own data centre [S81].

**What is different.** Private installation is a central topic. Cohere offers its models on its own service, in the big clouds, in a customer's private cloud, and on machines without internet [S82].

**Process**

- A 30-minute call with a recruiter, then the hiring manager. After that a practical test: a technical screen, a case or a take-home. At the end you meet future teammates. Everything is by video (A) [S83].
- September 2026, no offer, six rounds: HR, hiring manager, online coding, system design, debugging, live coding (B) [S84].
- Paris, August 2026, no offer. Three tasks: design a code review system with an LLM, debug a system, write code with an AI assistant (B, relayed) [S85].

**Question themes.** Change an existing Python codebase with an assistant in about 45 minutes. Repair a system together with the interviewer. Present an old project [S85].

**Study first.** Chapters 21, 20 and 24. For the infrastructure job, Chapter 12.

**Read or try before.** The platform page [S82]. Try the reranker on your own search project from Chapter 7.

**Nobody knows.** The rule for AI in each round. No public rule was found.

**Germany.** Both posts are for Europe, remote or hybrid [S80, S81]. The careers page lists an office in Berlin [S83]. German is not asked. The infrastructure post is closed.

## Shorter guides

| Company | The job | What is known about the interview | Germany |
|---|---|---|---|
| LangChain | Trial projects before the sale, demos and workshops, then advice in production [S93] | A 20-minute product talk for non-technical people, then an agent that you build and present (C) [S86] | The post for Germany is gone. A UK post was online on 23 December |
| Snowflake | AI agents on its data platform, very strong on evaluation [S87] | Engineering in general: 30-minute screen, 60-minute rounds, a panel. No AI in coding rounds, one round in person (A, relayed) [S88] | No German post in our data |
| Ramp | Software for its largest customers. You decide: custom work or product feature [S89] | No FDE report. A director says that some questions allow AI, and they watch how you guide it (A, relayed) [S90] | No post found |
| SAP | Architect level, 10 or more years, SAP's own AI tools [S10] | Nothing found | Munich area |
| ServiceNow | Wide stack, speed, debugging, 10 or more years [S91] | Nothing found | Our post was from London (removed in December 2026) |
| Celonis | Value consulting with an FDE title. Workshops, change, SQL [S11] | Nothing found | Munich, German required |
| EPAM | Agents that survive errors, for many clients [S14] | Nothing found | German and English C1 |

What to do when nothing is known? Go by the job post. For SAP and ServiceNow study Chapters 11, 24 and 16. For Celonis study Chapters 15, 16 and 22. For EPAM study Chapters 8, 9 and 14. For LangChain, build one agent with LangGraph and look at its steps in LangSmith. LangGraph runs the agent. LangSmith records and tests it [S92]. For Snowflake, make a test set as in Chapter 9 and show what you learned from the failed cases.

## Research any other company in 60 minutes

Set a timer. This also works for a small company in your city.

| Minute | Do this | Write down |
|---|---|---|
| 0-10 | Read the post twice. Mark verbs, product names, travel, language | The three things they repeat |
| 10-20 | Find the official interview page. Search for "how we hire" plus the name | Rounds, tools, AI rule, waiting time |
| 20-30 | Read one customer story and one text about the FDE team | One number, one detail that you like |
| 30-45 | Try the product or read its start page. Build something tiny | One thing that failed |
| 45-55 | Look for candidate reports: Glassdoor, Blind, Reddit, Taro, FDE Prep | Date, job, country, result |
| 55-60 | Write one page: your proof, your gaps, your "why" | Three questions for the recruiter |

Rules for reading reports:

1. **Date.** Older than one year: only a hint.
2. **Same job?** A report from a product engineer or a student describes another loop.
3. **Same country?** The rounds may differ. For Germany you will often find nothing.
4. **Copies.** If five sites give the same five-hour take-home, this can be one story copied five times.
5. **Numbers without a source,** such as pass rates: ignore them.
6. **Respect secrets.** Some candidates may not share the questions, for example at Google. Do not ask them to break a promise. Ask about topics and format.

::: {.script title="message to somebody who works there"}
Hello [name], I am a software engineer and I am applying for the FDE job in [city]. I read your post about [topic] and tried [product]. May I ask two short questions? What is different in the daily work from what the job post says? And which skill did you need most in your first three months? Two lines are enough. Thank you, [your name]
:::

This page becomes your "Why this company?" answer from Chapter 26. The tiny project gives you the part "I used it, and here it failed". The customer story gives you the real use. The question that is still open is your honest concern.

## Check yourself

1. Which companies in this chapter require German in their German posts?
   *Anthropic, Palantir, EPAM and one Celonis post.*
2. How many candidate reports from Munich were found?
   *None.*
3. What are the two reported technical rounds at Google Cloud?
   *One coding problem and one agent design, 60 minutes each.*
4. Why was the candidate at the OpenAI Deployment Company rejected?
   *The take-home was too simple: not enough safeguards and tool use.*
5. Databricks has two different FDE jobs. What are they?
   *One about AI (RAG, agents, fine-tuning), one about Spark and SAP data.*
6. When do you prepare a round fully?
   *When the company's own page names it. If two candidates report it for the same job this year, prepare it well and ask.*

## Remember

- The process changes by team, level, country and month. Ask the recruiter.
- Google and Palantir are well documented. Microsoft, AWS and the OpenAI Deployment Company are not.
- German is required in 4 of the 14 German posts.
- Read the post first, then the reports.
- Try the product before the call and find one weak point.
- One report is a story. Two independent reports are a hint. The company's own page is a fact with a date.
- Passing is not always an offer. Keep more than one company open.

## Sources

S1. Forward Deployed Engineer, Munich, OpenAI job post. https://openai.com/careers/forward-deployed-engineer-munich-munich-germany/ (read 23 Dec 2026)

S2. Forward Deployed Engineer (Applied AI), Munich, Anthropic job post. https://job-boards.greenhouse.io/anthropic/jobs/5391016008 (read 23 Dec 2026)

S3. Senior Forward Deployed Engineer, Generative AI, Google Cloud, Germany (job board copy). https://jobs.anitab.org/companies/google-24698/jobs/93057193-senior-forward-deployed-engineer-generative-ai-google-cloud (read 23 Dec 2026)

S4. Forward Deployed Software Engineer, Munich, Palantir job post. https://jobs.lever.co/palantir/a8eb96f4-e39b-4c0f-b42e-610165b88f34 (read 23 Dec 2026)

S5. Sr Forward Deployed Engineer, Berlin, AWS job post. https://www.amazon.jobs/en/jobs/10582029/sr-forward-deployed-engineer-aws-forward-deployed-engineering (read 23 Dec 2026)

S6. AI Forward Deployed Engineer, Germany, Databricks job post. https://www.databricks.com/company/careers/professional-services-operations/-ai-forward-deployed-engineer---germany-8930374002 (read 23 Dec 2026)

S7. Sr. Forward Deployed Engineer (Data and AI Architect, SAP and Databricks), job board copy. https://jobs.thrivecap.com/companies/databricks/jobs/87930945-sr-forward-deployed-engineer-fde-fullstack (read 23 Dec 2026)

S8. Applied AI, Forward Deployed Machine Learning Engineer, Munich, Mistral AI (Built In copy). https://builtin.com/job/applied-ai-forward-deployed-machine-learning-engineer-munich/9594222 (read 23 Dec 2026)

S9. D360 Forward Deployed Engineer, Germany, Salesforce (job board copy). https://jobs.accel.com/companies/airkit-2/jobs/91008812-d360-forward-deployed-engineer (read 23 Dec 2026)

S10. Forward Deployed AI Engineer Expert/Senior, SAP (IamExpat copy). https://www.iamexpat.de/career/jobs-germany/it-technology-positions/forward-deployed-ai-engineer-expert-senior-fmd/omB3Naz1hZVU8Q6akqt5pP (read 23 Dec 2026)

S11. Forward Deployed Engineer, CPG/Retail, Munich, Celonis (Arbeitnow copy). https://www.arbeitnow.com/jobs/companies/celonis/forward-deployed-engineer-cpg-retail-munich-444279 (read 23 Dec 2026)

S12. Lead Deployment Engineer, Munich, Celonis job post. https://job-boards.greenhouse.io/celonis/jobs/7683435003 (read 23 Dec 2026)

S13. Deployed Engineer, Germany, LangChain (gone on 23 Dec 2026, read in a stored copy). https://www.whynotremote.com/jobs/deployed-engineer-germany-6298c90c (read 23 Dec 2026)

S14. AI Solutions Architect (Senior Forward Deployed Engineer), Germany, EPAM job post. https://careers.epam.com/en/vacancy/senior-forward-deployed-engineer-m-f-d-blt8gjeak5wewi9jrv4_en (read 23 Dec 2026)

S15. What FDE means at OpenAI, October 2026. https://openai.com/index/forward-deployed-engineering-means/ (read 23 Dec 2026)

S16. Interview guide, OpenAI. https://openai.com/interview-guide/ (read 23 Dec 2026)

S17. OpenAI Forward Deployed Engineer, candidate write-ups, Aced. https://www.aced.io/guides/openai-forward-deployed-engineer-interview/experiences (read 23 Dec 2026)

S18. OpenAI Forward Deployed Engineer interview process, Gaijineer (anonymous blog, March 2026). https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read 23 Dec 2026)

S19. OpenAI interview reports, FDE Prep. https://fdeprep.dev/companies/openai (read 23 Dec 2026)

S20. OpenAI launches the Deployment Company, May 2026. https://openai.com/index/openai-launches-the-deployment-company (read 23 Dec 2026)

S21. OpenAI Deployment Company, FDE London, interview review, Glassdoor (posted 2 December 2026). https://www.glassdoor.es/Entrevista/OpenAI-Entrevista-E2210885-RVW106499485.htm (read 23 Dec 2026)

S22. Forward Deployed Engineer, US, Anthropic job post. https://job-boards.greenhouse.io/anthropic/jobs/5302966008 (read 23 Dec 2026)

S23. Forward Deployed Engineer, London, Anthropic job post. https://job-boards.greenhouse.io/anthropic/jobs/5423029008 (read 23 Dec 2026)

S24. Anthropic interview reports, FDE Prep (quotes the careers page and the application form). https://fdeprep.dev/companies/anthropic (read 23 Dec 2026)

S25. Guidance on candidates' AI usage, Anthropic. https://www.anthropic.com/candidate-ai-guidance (read 23 Dec 2026)

S26. Anthropic Forward Deployed Engineer interview review, Glassdoor (posted March 2026). https://www.glassdoor.ca/Interview/Anthropic-Interview-E8109027-RVW103221295.htm (read 23 Dec 2026)

S27. Anthropic Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read 23 Dec 2026)

S28. Building effective agents, Anthropic. https://www.anthropic.com/engineering/building-effective-agents (read 23 Dec 2026)

S29. Demystifying evals for AI agents, Anthropic. https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents (read 23 Dec 2026)

S30. Ode with Anthropic, company site. https://www.ode.com/ (read 23 Dec 2026)

S31. Anthropic, Blackstone bet the next trillion-dollar AI business is implementation, TechCrunch, July 2026. https://techcrunch.com/2026/07/15/anthropic-blackstone-bet-the-next-trillion-dollar-ai-business-is-implementation-not-models (read 23 Dec 2026)

S32. Ode with Anthropic, jobs, Built In. https://builtin.com/company/ode-with-anthropic/jobs (read 23 Dec 2026)

S33. Google interview reports, FDE Prep (quotes Google's hiring pages). https://fdeprep.dev/companies/google (read 23 Dec 2026)

S34. FDE interview experience at Google, L4, Blind (July 2026). https://www.teamblind.com/post/fde-interview-experience-at-google-l4-jk0sa3y6 (read 23 Dec 2026)

S35. Google FDE interview reviews, Glassdoor (Zurich and Paris reviews seen first, San Francisco later). https://www.glassdoor.ca/Interview/Google-Interview-E9079-RVW104361318.htm (read 23 Dec 2026)

S36. Google Forward Deployed Engineer, candidate write-ups, Aced. https://www.aced.io/guides/google-forward-deployed-engineer-interview/experiences (read 23 Dec 2026)

S37. Gemini Enterprise Agent Platform overview, Google Cloud documentation. https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview (read 23 Dec 2026)

S38. Introducing Gemini Enterprise Agent Platform, Google Cloud blog, April 2026. https://cloud.google.com/blog/products/ai-machine-learning/introducing-gemini-enterprise-agent-platform (read 23 Dec 2026)

S39. Forward Deployed Engineer III, Google Cloud Consulting (German), Munich, Google (job board copy, August 2026). https://jobs.anitab.org/companies/google-24698/jobs/91510731-forward-deployed-engineer-iii-google-cloud-consulting-german (read 23 Dec 2026)

S40. Forward Deployed Engineer III, Google Cloud, Zurich (job board copy). https://jobs.anitab.org/companies/google-24698/jobs/87439075-forward-deployed-engineer-iii-google-cloud-gtm-french-german (read 23 Dec 2026)

S41. Forward Deployed Software Engineer, UK Government, Palantir (Built In copy). https://builtin.com/job/forward-deployed-software-engineer-uk-government/9562665 (read 23 Dec 2026)

S42. Palantir interview reports, FDE Prep (quotes Palantir's hiring pages). https://fdeprep.dev/companies/palantir (read 23 Dec 2026)

S43. Palantir Forward Deployed Engineer interview reviews, Glassdoor (December 2026). https://www.glassdoor.com.au/Interview/Palantir-Technologies-Forward-Deployed-Engineer-Interview-Questions-EI_IE236375.0,21_KO22,47.htm (read 23 Dec 2026)

S44. Palantir Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/palantir-forward-deployed-engineer-interview (read 23 Dec 2026)

S45. Ontology overview, Palantir documentation. https://www.palantir.com/docs/foundry/ontology/overview/ (read 23 Dec 2026)

S46. AWS launches Forward Deployed Engineering, Amazon, June 2026. https://www.aboutamazon.com/news/aws/aws-1-billion-forward-deployed-ai-engineers (read 23 Dec 2026)

S47. AWS interview reports, FDE Prep. https://fdeprep.dev/companies/aws (read 23 Dec 2026)

S48. AWS Forward Deployed Engineer interview experience, Singapore, PracHub (November 2026). https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read 23 Dec 2026)

S49. Amazon Forward Deployed Engineer interview experience, Singapore L5, PracHub (November 2026). https://prachub.com/interview-experiences/amazon-forward-deployed-engineer-interview-experience-singapore-l5-screen-and-refund-workflow (read 23 Dec 2026)

S50. What is Amazon Bedrock AgentCore, AWS documentation. https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html (read 23 Dec 2026)

S51. Senior Software Engineer, FDE, London, Microsoft (Built In copy). https://builtinlondon.uk/job/senior-software-engineer-fde/10445513 (read 23 Dec 2026)

S52. Principal Account Aligned FDE, Zurich, Microsoft (job board copy). https://jobs.anitab.org/companies/microsoft-2/jobs/86612866-principal-account-aligned-fde-software-engineer-german-speaking (read 23 Dec 2026)

S53. Microsoft interview reports, FDE Prep. https://fdeprep.dev/companies/microsoft (read 23 Dec 2026)

S54. Interview tips, Microsoft Careers. https://careers.microsoft.com/v2/global/en/hiring-tips/interview-tips.html (read 23 Dec 2026)

S55. What is Microsoft Foundry, Microsoft documentation. https://learn.microsoft.com/azure/foundry/what-is-foundry (read 23 Dec 2026)

S56. Interview preparation, Databricks careers. https://www.databricks.com/company/careers/interview-prep (read 23 Dec 2026)

S57. Databricks Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/databricks-forward-deployed-engineer-interview (read 23 Dec 2026)

S58. Databricks Forward Deployed Engineer interview reviews, Glassdoor (August 2026). https://www.glassdoor.ca/Interview/Databricks-Forward-Deployed-Engineer-Interview-Questions-EI_IE954734.0,10_KO11,36.htm (read 23 Dec 2026)

S59. Agent evaluation and monitoring with MLflow 3, Databricks documentation. https://docs.databricks.com/aws/en/mlflow3/genai/eval-monitor/ (read 23 Dec 2026)

S60. Mistral AI, Applied AI Engineer interview report, Paris, September 2026, Taro. https://www.jointaro.com/interviews/companies/mistral-ai/experiences/applied-ai-engineer-paris-ile-de-france-september-14-2026-no-offer-neutral-0de3d375/ (read 23 Dec 2026)

S61. Careers, Mistral AI. https://mistral.ai/careers (read 23 Dec 2026)

S62. Mistral AI interview reviews, Glassdoor (2026). https://www.glassdoor.co.nz/Interview/Mistral-AI-Interview-E9945031-RVW104413968.htm (read 23 Dec 2026)

S63. Mistral AI, Applied AI Engineer interview experiences, Taro. https://www.jointaro.com/interviews/companies/mistral-ai/experiences/role/applied-ai-engineer/ (read 23 Dec 2026)

S64. France Travail, customer story, Mistral AI. https://mistral.ai/customers/france-travail/ (read 23 Dec 2026)

S65. Forward Deployed Engineer, Amsterdam, Salesforce (Built In copy). https://builtin.com/job/forward-deployed-engineer/9760221 (read 23 Dec 2026)

S66. How we hire, Salesforce. https://www.salesforce.com/company/careers/culture/how-we-hire/ (read 23 Dec 2026)

S67. Salesforce interview reports, FDE Prep. https://fdeprep.dev/companies/salesforce (read 23 Dec 2026)

S68. Agentforce APIs and SDKs, Salesforce developer documentation. https://developer.salesforce.com/docs/einstein/genai/guide/get-started-agents.html (read 23 Dec 2026)

S69. Forward Deployed Engineer, Gen AI, Scale AI (job board copy). https://jobs.accel.com/companies/scale-ai/jobs/92806466-forward-deployed-engineer-gen-ai (read 23 Dec 2026)

S70. Interview guides, The Forward Deployed (prep site). https://www.theforwarddeployed.io/interviews (read 23 Dec 2026)

S71. Scale AI Forward Deployed Engineer interview, candidate write-up, Exponent (August 2025; relayed by FDE Prep). https://www.tryexponent.com/experiences/scale-ai-forward-deployed-engineer-interview-f232b4 (read 23 Dec 2026)

S72. Scale AI Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/scale-ai-forward-deployed-engineer-interview (read 23 Dec 2026)

S73. Careers, Scale AI. https://scale.com/careers (read 23 Dec 2026)

S74. Forward Deployed Engineer, North America, ElevenLabs (Built In copy). https://builtin.com/job/forward-deployed-engineer-software-engineer/8202515 (read 23 Dec 2026)

S75. ElevenLabs interview reviews, Glassdoor (2025 and 2026). https://www.glassdoor.co.uk/Interview/ElevenLabs-Interview-E9081894-RVW103475357.htm (read 23 Dec 2026)

S76. ElevenLabs interview reports, FDE Prep (quotes the careers page). https://fdeprep.dev/companies/elevenlabs (read 23 Dec 2026)

S77. ElevenLabs Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/elevenlabs-forward-deployed-engineer-interview (read 23 Dec 2026)

S78. Documentation overview, ElevenLabs. https://elevenlabs.io/docs/overview/intro (read 23 Dec 2026)

S79. Careers, ElevenLabs. https://elevenlabs.io/careers (read 23 Dec 2026)

S80. Forward Deployed Engineer, Agentic Platform, Europe, Cohere (Built In copy). https://builtin.com/job/forward-deployed-engineer-agentic-platform-uk-europe/9328104 (read 23 Dec 2026)

S81. Forward Deployed Engineer, Infrastructure Specialist, Europe, Cohere (Built In copy). https://builtin.com/job/forward-deployed-engineer-infrastructure-specialist-uk-eu/7928919 (read 23 Dec 2026)

S82. The Cohere platform, documentation. https://docs.cohere.com/docs/the-cohere-platform (read 23 Dec 2026)

S83. Careers, Cohere. https://cohere.com/careers (read 23 Dec 2026)

S84. Cohere interview reviews, Glassdoor (September 2026). https://www.glassdoor.co.uk/Interview/Cohere-Interview-Questions-E6413613.htm (read 23 Dec 2026)

S85. Cohere interview reports, FDE Prep. https://fdeprep.dev/companies/cohere (read 23 Dec 2026)

S86. LangChain Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/langchain-deployed-engineer-interview (read 23 Dec 2026)

S87. Forward Deployed Engineer, Applied AI, Snowflake (job board copy). https://careers.wing.vc/companies/snowflake/jobs/65567988-forward-deployed-engineer-applied-ai (read 23 Dec 2026)

S88. Snowflake interview reports, FDE Prep (quotes Snowflake's careers pages). https://fdeprep.dev/companies/snowflake (read 23 Dec 2026)

S89. Software Engineer, Forward Deployed, Ramp (job board copy). https://jobs.generalcatalyst.com/companies/ramp-2/jobs/97905779-software-engineer-forward-deployed (read 23 Dec 2026)

S90. Ramp interview reports, FDE Prep. https://fdeprep.dev/companies/ramp (read 23 Dec 2026)

S91. Forward Deployed Solution Engineer, Applied AI FDE, London, ServiceNow (Built In copy, November 2026). https://builtinlondon.uk/job/forward-deployed-solution-engineer-applied-ai-fde/11738965 (read 23 Dec 2026)

S92. LangGraph overview, LangChain documentation. https://docs.langchain.com/oss/python/langgraph/overview (read 23 Dec 2026)

S93. Deployed Engineer (UK), LangChain job post. https://jobs.ashbyhq.com/langchain/5f5f8239-603c-47ca-a1ee-5a7ed34b502d (read 23 Dec 2026)
