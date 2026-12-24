# The skills companies ask for

After this chapter you know which skills appear in real FDE job posts, and what "good enough" means for each one. You can score yourself on one page. Then you know which chapters to read first and which ones you may skip for now.

::: {.added title="Start here"}
**In plain words:** This chapter lists the skills that real FDE job posts ask for, and what "good enough" means for each one. It helps you spend your study time on your weakest skills first.

**Time:** about 30 minutes to read and 20 minutes to practise.

**Do this now:** Fill in the table in "Score yourself" in this chapter. Give each skill a score. Circle your two lowest scores. Read the chapters for those two skills first.

**If it goes wrong:** If all your scores look the same, ask a friend or colleague to score you too. An honest low score now saves you a failed round later.

**Go further:** read "Set up your laptop for the labs" and "Terraform from zero" in this edition.
:::

## Where these numbers come from

For this book, 28 job posts from 19 companies were collected on 23 December 2026. 22 are in Europe, and 14 of those are in Germany. All 28 are in the Sources list. Read these limits before you use the numbers:

- **It is a small sample, chosen by hand.** It shows a pattern. It is not a statistic about the market.
- **LinkedIn pages could not be read.** The posts come from the companies' own job pages (10) or from copies on job boards (18).
- **Many posts are already closed.** 13 of 28 are marked as closed and one is unclear. They still show what companies want.
- **Some copies are weeks old.** The tool showed stored copies and gave summaries, not the full text. The Anthropic Munich copy is from 8 October 2026, for example. Read the live post before you apply.
- **"A or B" counts for both.** Mistral asks for fine-tuning, advanced RAG or agents [S16]. All three are counted.

I counted each skill in two ways. **Asked as a skill** means that the post has it in the required or the preferred list. **Only in the list of duties** means that no skill list names it, but the text says you will do it.

## What the posts ask for

<figure class="dia"><img src="code/ch03/skills.png" style="width:100%"><figcaption>How many of the 28 posts name each of 20 skills. Travel, degree and other languages are in the table below.</figcaption></figure>

The light parts of the bars are the hidden part of the job. "Reusable work and product feedback" is a skill in 2 posts, but a duty in 19 more. "Customer discovery" is a skill in 6 posts and a duty in 12 more. If you read only the skill lists, you miss a big part of the work.

The table adds more skills. **Asked** counts the skill lists, **Named** also the duties. **Germany** counts the skill lists of the German posts.

::: {.keep style="break-inside:avoid"}

| Skill | Asked (of 28) | Named (of 28) | Germany (of 14) |
|---|---|---|---|
| Production coding | 25 | 25 | 12 |
| Customer-facing experience | 23 | 28 | 11 |
| Python | 22 | 23 | 13 |
| Explaining tech to mixed audiences | 20 | 20 | 12 |
| LLM apps and prompting | 19 | 21 | 10 |
| Travel to customers | 18 | 18 | 7 |
| Technical degree or equal experience | 16 | 16 | 9 |
| TypeScript, JavaScript, front end | 16 | 17 | 8 |
| Agents, tools, MCP | 15 | 15 | 9 |
| Working with unclear goals | 13 | 16 | 4 |
| Cloud | 13 | 14 | 7 |
| RAG and vector search | 11 | 11 | 7 |
| SQL and data pipelines | 11 | 12 | 7 |
| Scoping and delivery | 11 | 19 | 6 |
| Java, C++, C#, Go, Scala or Apex | 11 | 11 | 5 |
| Evaluation of AI quality | 10 | 13 | 5 |
| Enterprise integration | 10 | 13 | 6 |
| ML depth | 10 | 10 | 4 |
| Knowledge of an industry | 9 | 10 | 5 |
| System design | 7 | 15 | 5 |
| Security, login, networks | 7 | 12 | 3 |
| Monitoring | 7 | 8 | 3 |
| Customer discovery | 6 | 18 | 4 |
| Docker, Kubernetes, Terraform | 3 | 4 | 1 |
| Using AI tools in your own work | 3 | 4 | 2 |
| Reusable work, product feedback | 2 | 21 | 1 |
| User adoption and training | 1 | 10 | 1 |

:::

Four lessons from the table:

1. **Python is the safe language.** 22 posts name it as a skill, and in Germany 13 of 14. A post counts also when it says "Python or a similar language". AWS in Berlin is different: its basic list names Java, C++ or C#, and Python is only preferred [S9]. Do your coding rounds in Python unless the company says something else.
2. **Talking is almost as common as Python.** 20 posts ask for clear explanations to different people.
3. **A silent list can still mean an AI job.** 7 of 28 posts have no LLM, RAG or agent skill in their lists. Only 3 of them have no AI in the job text at all: both Palantir posts and one Celonis post [S5, S6, S26]. The other 4 are at Scale AI, Cohere, ElevenLabs and Databricks, where AI is part of the product [S13, S19, S22, S23]. Prepare the AI chapters for those too.
4. **Containers matter less than you may think.** Only 3 posts list Docker, Kubernetes or Terraform.

**Years.** 22 posts give a number of years. The lowest is 1, the highest is 10, and the middle value is 5. Some want years with customers, not only years of coding.

## Skill by skill

Each part has the same form: what interviewers mean, three levels, one exercise, and the chapter. **Interview-ready** is your goal for every skill, and **Strong** for three or four of them. The levels and times are my own judgement. You do not need to know every word below yet: the chapter named at the end explains it.

### Production coding in Python

They want to see that you can write code that other people can run and change. In most rounds, correct steps matter more than speed: ask, build a simple version, test, extend.

- **Basic:** You solve small tasks with lists, dictionaries and loops without looking things up.
- **Interview-ready:** You build a small class in stages in 45 to 60 minutes. You talk while you work and test the edge cases yourself.
- **Strong:** You also handle concurrent calls, slow outside services and bad input, and you explain the price of each choice.

**Close the gap (3 hours):** Build a rate limiter, which is code that allows only a fixed number of calls per minute. First one limit for all, then a limit per user, then both together. Use a timer, record your voice, and listen to it. *Chapters 19 and 20.*

### Algorithms under time pressure

Some companies also have a classic algorithm round. Google is the clearest case. Several candidates report one algorithm problem in a round of about 60 minutes. Google's hiring page says that AI tools are not allowed in interviews [S29]. Here speed counts too.

- **Basic:** You know lists, hash maps, sorting and simple loops.
- **Interview-ready:** You solve a medium problem in about 30 minutes, say its cost, and test it.
- **Strong:** You find the method inside a business story and can improve a first solution.

**Close the gap (6 hours):** Solve six problems, one hour each, without help. Repeat each one after three days. *Chapter 19b.*

### Full stack: TypeScript and the front end

An FDE often builds the small screen that makes a system usable. Nobody expects perfect design. They want a page that handles slow answers, errors and cancelled requests.

- **Basic:** You can call an API from a page and show the result.
- **Interview-ready:** You show a model answer while it is still coming in, and the user can stop it.
- **Strong:** You think about access rights, empty states and what the user does when the answer is wrong.

**Close the gap (3 hours):** Build one page that streams an answer from a fake model. Add three cases: very slow, broken in the middle, and "not sure". *Chapters 21 and 25.*

### LLM apps, prompts and structured output

**LLM** means large language model, the kind of AI model behind ChatGPT, Claude or Gemini. Interviewers check if you can get stable results, not nice chats. **Structured output** means that the model answers in a fixed form, such as JSON, that your code can read.

- **Basic:** You can call one model API and write a clear prompt.
- **Interview-ready:** You can force a fixed form, check it, try again on errors, and explain tokens, cost and context limits.
- **Strong:** You know when *not* to use a model, and you can compare two models with numbers.

**Close the gap (4 hours):** Take 30 invented emails. Let a model extract eight fields from each. Check every answer with code. Count how many are fully right, and sort the errors. *Chapters 5, 6 and 10.*

### RAG and search

**RAG** (retrieval-augmented generation) means: first search for the right text, then give it to the model with the question. The common interview question is not "What is RAG?" but "Why does it give a wrong answer here?"

- **Basic:** You can explain chunks, embeddings and vector search.
- **Interview-ready:** You can measure how often the right text is in the first five results. You know why keyword search and vector search are often used together.
- **Strong:** You handle access rights, new and deleted documents, tables and scanned pages.

**Close the gap (5 hours):** Take a public manual of about 50 pages. Write 20 questions and note the right page for each. Compare keyword search, vector search and both. Count how often the right page is in the first five results. *Chapter 7.*

### Agents, tools and MCP

An **agent** is a model that works in a loop: it chooses a tool, reads the result and decides the next step. **MCP** (Model Context Protocol) is an open standard for connecting models with tools and data. Interviewers look for control: limits, permissions, and what happens after an error.

- **Basic:** You can explain the loop and write one tool.
- **Interview-ready:** Your agent has a step limit, clear tool errors, and a person who approves risky actions.
- **Strong:** You can say when a fixed workflow is better than an agent. You test the whole path, not only the last answer.

**Close the gap (6 hours):** Write an agent loop without a framework. Give it two tools that read and one that writes and needs approval. Run 20 tasks and write down why each failure happened. *Chapter 8.*

### Evaluation and monitoring

**Evaluation** (often "evals") means measuring the quality of AI answers on a fixed set of cases. **Monitoring** means watching the live system. Normal software tests are not enough here.

- **Basic:** You know that you need a test set with real cases.
- **Interview-ready:** You can define what "good" means with a customer, label examples, sort errors and set a limit for go-live.
- **Strong:** You check your automatic grader against human labels, and you link quality to a business number.

**Close the gap (4 hours):** Take 60 answers from your own system. Mark each as right or wrong by hand and note the error type. Then write an automatic grader and count how often it agrees with you. *Chapters 9 and 14.*

### SQL and data

Customer data is spread, old and dirty. You must find out alone what it says.

- **Basic:** Joins, groups and filters are easy for you.
- **Interview-ready:** You use window functions, which calculate over related rows but keep every row. You handle missing values and duplicates, and you check your result a second way.
- **Strong:** You can read a query plan, make a slow query fast and design a pipeline that can run again after an error.

**Close the gap (3 hours):** Load a public data set into a database. Answer ten questions of a shop manager, for example "Which customers returned more than 30% of their orders last quarter?" *Chapters 11 and 22.*

### Cloud, security and login

You will work inside the customer's cloud with their rules. You must know the usual walls: private networks, company login, keys and logs.

- **Basic:** You can put a service on one cloud.
- **Interview-ready:** You can draw where the data goes, who can read it, how users log in, and how secrets are stored.
- **Strong:** You can talk with a security team, accept their limits and still find a way.

**Close the gap (4 hours):** Put a small service into a private network with Terraform. Then draw it in ten minutes and explain every arrow aloud. *Chapters 12 and 13.*

### Enterprise integration

**Enterprise integration** means connecting to the systems that a large company already has. Examples are SAP for orders and money, a ticket system, and old databases. Another one is a **CRM**, a system for customer data such as Salesforce.

- **Basic:** You can call a REST API and store the result.
- **Interview-ready:** You handle pages, limits, duplicates, retries and a restart in the middle.
- **Strong:** You can say which system owns which fact, and what happens when two systems disagree.

**Close the gap (5 hours):** Write a small fake API that is slow, sends duplicates and sometimes fails. Copy its customers into a database. Stop your program in the middle, start it again, and show that nothing is lost or doubled. *Chapter 11.*

### System design

It is a common interview round (Chapter 4). FDE design rounds start with a customer and not with "one billion users".

- **Basic:** You can draw a web service with a database and a queue.
- **Interview-ready:** In 45 minutes you ask about users, data, risk and size, draw a simple design, and explain what fails first.
- **Strong:** You give two options, name the price of each, and start with the smaller one.

**Close the gap (2 hours):** Take one case from Chapter 24 and solve it aloud with a timer. Read the solution. Solve it again the next day. *Chapter 24.*

### ML depth

This means training, fine-tuning and running models yourself. **Fine-tuning** means training an existing model a little more with your own examples. 10 of 28 posts ask for it, 5 of them as a must: both Databricks posts, Mistral, Google in Zurich and ServiceNow [S8, S12, S13, S16, S21]. It is the centre of the job at Mistral and in the Databricks AI post.

- **Basic:** You can explain training, overfitting, precision and recall.
- **Interview-ready:** You can say when prompts, RAG or fine-tuning is right, and what data you need.
- **Strong:** You have fine-tuned a model and compared it fairly with a good prompt.

**Close the gap (6 hours):** Build a small text classifier with normal machine learning. Compare it with a model and a prompt on the same test set: quality, cost, speed. *Chapter 10.*

### Take-home project

A **take-home** is a small project that you do alone and defend later. It tests many skills of this list together.

- **Basic:** It runs.
- **Interview-ready:** It has tests on real cases, limits for wrong answers, and a short text about your choices.
- **Strong:** You left things out on purpose and can say why.

**Close the gap (5 hours):** Build an answer tool for 20 documents in four hours. Then explain it in ten minutes to a friend who asks "why?". *Chapter 25.*

### Discovery and scoping

This is the skill that makes you an FDE and not only an engineer. The interviewer gives you a vague wish and watches your first five minutes.

- **Basic:** You ask questions before you build.
- **Interview-ready:** You find the user, the goal, today's number, the data and the risk. Then you suggest a small first version.
- **Strong:** You can say no to a bad idea, and the customer still trusts you.

**Close the gap (2 hours):** Ask a friend with another job about one annoying task for 30 minutes. Write one page: the problem, a number of today, the first version, and what is not included. Ask your friend if it is right. *Chapters 15 and 23.*

### Explaining and difficult talks

You must explain the same thing to an engineer, a lawyer and a manager. You must also give bad news.

- **Basic:** Your explanations are correct.
- **Interview-ready:** A person without technical knowledge can repeat your idea in their own words.
- **Strong:** You stay calm and clear when the other person is angry or wrong.

**Close the gap (1 hour):** Explain RAG in two minutes to somebody who does not work in tech. Ask them to say it back. Change your words until it works. Do it in the language of your interviews. *Chapters 16 and 26.*

### Ownership without clear instructions

13 posts ask for it, with words like "ambiguity" or "high autonomy". They mean: nobody tells you the next step, and you still move.

- **Basic:** You ask your lead when something is unclear.
- **Interview-ready:** You have a true story where the goal was unclear, you made it clear, and you decided with incomplete information.
- **Strong:** You can name a wrong decision, how you noticed it, and how you changed it.

**Close the gap (2 hours):** Write two such stories with your own decisions and numbers. Tell each in two minutes. *Chapter 26.*

## Score yourself

Give yourself a score for each line. Be strict, because nobody else sees it.

**0:** I cannot explain it. **1:** I can explain it, but I never did it. **2:** I did it and can defend my choices. **3:** I did it for real users and can also tell what went wrong. So 1 is about Basic, 2 is Interview-ready and 3 is Strong. For pure interview lines, 3 means: done with a timer, and somebody gave me feedback.

::: {.keep style="break-inside:avoid"}

| Can you ...? | Score 0 to 3 | Chapter |
|---|---|---|
| build a small class in stages, with tests, while talking | | 19 |
| solve a medium algorithm problem in 30 minutes without AI | | 19b |
| find a bug in code that you have never seen | | 20 |
| guide an AI coding tool and check its work | | 21 |
| get a fixed, checked form from a model | | 6 |
| find out why a RAG system gives a wrong answer | | 7 |
| build a safe agent with limits and approval | | 8 |
| define and measure quality for an AI system | | 9 |
| estimate cost and response time of an LLM system | | 10 |
| write SQL with window functions and check the result | | 22 |
| connect to a slow and unreliable API safely | | 11 |
| draw a private cloud setup with company login | | 12 |
| explain prompt injection and data protection basics | | 13 |
| say what you watch after go-live | | 14 |
| turn "we want AI" into a one-page first project | | 15 |
| tell a customer that you will be late | | 16 |
| split a vague problem into parts in 45 minutes | | 23 |
| design a full system aloud | | 24 |
| finish a take-home project and defend it | | 25 |
| tell your best project in three minutes with numbers | | 26 |

:::

**How to use the result.** Mark every line with 0 or 1. All 16 exercises together take about 61 hours, so do only the ones for these lines. Start with those that your target company stresses (see the company table near the end). Go for 2 on every line before you go for 3 on any line. In an interview, one empty area hurts more than one extra strength helps.

::: mistake
Many engineers train what they already do well. If coding is your 3 and discovery is your 0, one more coding task changes nothing. One hour of discovery changes a lot.
:::

## What engineers forget

These four areas are named often. In my judgement, engineers rarely practise them.

**Discovery (named in 18 of 28).** Google's German post requires that you have led technical discovery sessions [S7]. If you have not, start small: a friend's shop or another department.

**Reusable work and product feedback (21 of 28).** Prepare one story with this line: "I solved it for one team, then I made it usable for others". Say what you made general, and what you left special on purpose.

**Adoption (10 of 28).** **Adoption** means that people really use the thing. Prepare a number: how many people could use it, how many did, and what you changed.

**Evaluation (13 of 28).** Snowflake's post says the most about it. It names fixed test sets with known answers, comparisons of two versions in live use, and the study of failures [S20]. It helps in design, take-home and project rounds, even if your post does not mention it.

::: say
"I look at two results. First the quality: on a fixed set of real cases, how many answers are right, and which errors remain? Second the use: how many people work with it after four weeks? A system with 95% quality that nobody opens has no value."
:::

## Germany

These facts come only from the 14 German posts (12 companies).

**Language.** 4 of 14 require German: Anthropic, Palantir, one Celonis post and EPAM [S3, S5, S26, S28]. The other 10 do not list German. The Anthropic post asks for fluent German and English, and its form asks about level C1 or above [S3]. **C1** is the second highest level of the European language scale. The other Celonis post asks for French and English instead [S27].

**Place.** Munich is named in 10 of 14 posts and Berlin in 4. Frankfurt is named in 2, Hamburg and Stuttgart in 1 each. No post names Dresden or Leipzig. Two posts name remote work. Databricks (AI post) accepts people in Germany who live near its offices [S12]. EPAM's page says both "remote" and "hybrid" [S28]. Ask before you count on it.

**Office.** OpenAI wants three office days a week in Munich [S1]. Anthropic wants at least 25% of the time [S3]. Palantir and Mistral describe their Munich jobs as in the office [S5, S16].

**Travel.** 7 of 14 posts name it. The range is wide. Databricks (AI post) names one trip every 4 to 8 weeks [S12]. OpenAI says up to 50% [S1]. The Celonis lead travels up to two or three days a week [S27].

**SAP.** Four of the 14 posts name SAP: Databricks (SAP post), SAP itself and both Celonis posts, one of them only as an example [S13, S17, S26, S27]. You do not need to be an SAP expert. You should know what it is and how data gets out of it (Chapter 11).

**Years.** 11 of 14 posts give a number. They go from 2 (Mistral) to 10 (SAP, a principal-level role), and the middle is 5 [S16, S17]. Anthropic asks for 8 years in Munich but 4 in the US [S3, S4].

**Pay.** Only Google's post shows it: 128,000 to 131,000 euros, plus a 15% bonus target and shares. The copy does not say if this is per year [S7]. One number is not a market.

The posts do not say how strictly "German required" is applied. Ask in the first call.

## What each company stresses

This is my short reading of one or two posts per company. Other teams can be different. Chapter 27 has the details.

| Company | What stands out in the post | Chapters |
|---|---|---|
| OpenAI [S1, S2] | Full-stack delivery, scoping, stable production | 15, 19, 25 |
| Anthropic [S3, S4] | Agents, MCP and evaluation by name; discovery | 8, 9, 15 |
| Google Cloud [S7, S8] | Evaluation, monitoring, cost per request, proven value | 9, 10, 19b, 24 |
| Palantir [S5, S6] | Open problems, very large data, ownership | 22, 23 |
| AWS [S9] | Technical leadership, safe operation, agents in production | 14, 24, 26 |
| Microsoft [S10, S11] | Enterprise security, automated delivery, trust of senior people | 12, 13, 16 |
| Databricks [S12, S13] | Two jobs: ML depth and teaching, or Spark and SAP data | 10, 11, 22 |
| Salesforce [S14, S15] | Its own platform, data, secure links (OAuth, SAML) | 11, 12 |
| Mistral AI [S16] | ML depth, open source | 5, 10 |
| SAP [S17] | Enterprise architecture, executive talks, 10+ years | 11, 16, 24 |
| Cohere [S18, S19] | Two jobs: agents with clear success rules, or private cloud | 8, 9, 12 |
| Snowflake [S20] | Evaluation in great detail | 9 |
| ServiceNow [S21] | Wide stack, speed, debugging, shared libraries | 14, 20 |
| ElevenLabs [S22] | Ownership, API work, short clear explanations | 16, 20 |
| Scale AI [S23] | Fast experiments, data work | 20, 22 |
| LangChain [S24] | Demos, trial projects, winning the technical decision | 8, 16 |
| Ramp [S25] | Product judgement: custom work or feature? | 8, 15 |
| Celonis [S26, S27] | Business value, workshops, change | 15, 16 |
| EPAM [S28] | Agents that survive errors, human approval | 8, 14 |

For one post, write two columns: "they ask" and "my proof". One or two lines without proof are normal: apply and prepare them. If half of the lines are empty, it is probably another job.

## Check yourself

1. How many posts are in the sample, and what is its biggest weakness?
   *28 posts from 19 companies. It is small and chosen by hand, so it shows a pattern and not the market.*
2. What does "only in the list of duties" mean, and why is it useful?
   *The post does not ask for it as a skill, but you will do it. It shows interview topics that others miss.*
3. Which duty is named in 21 of 28 posts and is almost never listed as a skill?
   *Reusable work and product feedback.*
4. What separates "basic" and "interview-ready" in evaluation?
   *Interview-ready means you can define "good" with a customer, label cases, sort errors and set a limit for go-live.*
5. How many of the 14 German posts require German?
   *Four: Anthropic, Palantir, one Celonis post and EPAM.*
6. You have a 3 in coding and a 0 in discovery. What do you train this week?
   *Discovery. One empty area hurts more than one extra strength helps.*

## Remember

- Coding in Python, customer work and clear explanations are the three most common wishes.
- Read the duties, not only the skill list. A big part of the job is hidden there.
- A post without the word LLM can still be an AI job. Look at the product.
- Discovery, reuse, adoption and evaluation are where you can be different from other engineers.
- Score yourself honestly. Bring every line to 2 before you polish one line to 3.
- In Germany, check the language line first, then the place, then the travel.
- One real example is worth more than ten product names in a CV.

## Sources

S1. Forward Deployed Engineer - Munich, OpenAI (company job page). https://openai.com/careers/forward-deployed-engineer-munich-munich-germany/ (read 23 Dec 2026)

S2. Forward Deployed Engineer (FDE) - SF, San Francisco, OpenAI (company job page). https://openai.com/careers/forward-deployed-engineer-(fde)-sf-san-francisco/ (read 23 Dec 2026)

S3. Forward Deployed Engineer, Applied AI team, Munich, Anthropic (company job page). https://job-boards.greenhouse.io/anthropic/jobs/5391016008 (read 23 Dec 2026)

S4. Forward Deployed Engineer, Applied AI team, Boston / New York / Seattle / San Francisco / Washington DC, Anthropic (company job page). https://www.anthropic.com/careers/jobs/4985877008 (read 23 Dec 2026)

S5. Forward Deployed Software Engineer, Munich, Palantir (company job page). https://jobs.lever.co/palantir/a8eb96f4-e39b-4c0f-b42e-610165b88f34 (read 23 Dec 2026)

S6. Forward Deployed Software Engineer - UK Government, London, Palantir (job board copy, Built In). https://builtin.com/job/forward-deployed-software-engineer-uk-government/9562665 (read 23 Dec 2026)

S7. Senior Forward Deployed Engineer, Generative AI, Munich, Berlin, Frankfurt or Hamburg, Google Cloud (job board copy, Bundesagentur für Arbeit). https://www.arbeitsagentur.de/jobsuche/jobdetail/17486-114800855487521478-S (read 23 Dec 2026)

S8. Forward Deployed Engineer III, Google Cloud GTM (French, German), Zurich, Google Cloud (job board copy, AnitaB.org). https://jobs.anitab.org/companies/google-24698/jobs/87439075-forward-deployed-engineer-iii-google-cloud-gtm-french-german (read 23 Dec 2026)

S9. Sr Forward Deployed Engineer, AWS Forward Deployed Engineering, Berlin, AWS (company job page). https://www.amazon.jobs/en/jobs/10582029/sr-forward-deployed-engineer-aws-forward-deployed-engineering (read 23 Dec 2026)

S10. Principal Account Aligned FDE - Software Engineer - German Speaking, Zurich, Microsoft (job board copy, AnitaB.org). https://jobs.anitab.org/companies/microsoft-2/jobs/86612866-principal-account-aligned-fde-software-engineer-german-speaking (read 23 Dec 2026)

S11. Senior Software Engineer - FDE, London, Microsoft (job board copy, Built In London). https://builtinlondon.uk/job/senior-software-engineer-fde/10445513 (read 23 Dec 2026)

S12. AI Forward Deployed Engineer - Germany, Munich, Berlin or Frankfurt, Databricks (company job page). https://www.databricks.com/company/careers/professional-services-operations/-ai-forward-deployed-engineer---germany-8930374002 (read 23 Dec 2026)

S13. Sr. Forward Deployed Engineer - FDE (Data and AI Architect, SAP & Databricks), Berlin or Munich, Databricks (job board copy, Thrive Capital). https://jobs.thrivecap.com/companies/databricks/jobs/87930945-sr-forward-deployed-engineer-fde-fullstack (read 23 Dec 2026)

S14. Forward Deployed Engineer, Amsterdam, Salesforce (job board copy, Built In). https://builtin.com/job/forward-deployed-engineer/9760221 (read 23 Dec 2026)

S15. D360 Forward Deployed Engineer, Düsseldorf and Stuttgart, Salesforce (job board copy, Accel). https://jobs.accel.com/companies/airkit-2/jobs/91008812-d360-forward-deployed-engineer (read 23 Dec 2026)

S16. Applied AI, Forward Deployed Machine Learning Engineer - Munich, Mistral AI (job board copy, Built In). https://builtin.com/job/applied-ai-forward-deployed-machine-learning-engineer-munich/9594222 (read 23 Dec 2026)

S17. Forward Deployed AI Engineer Expert / Senior (f/m/d), Munich area, SAP (job board copy, IamExpat). https://www.iamexpat.de/career/jobs-germany/it-technology-positions/forward-deployed-ai-engineer-expert-senior-fmd/omB3Naz1hZVU8Q6akqt5pP (read 23 Dec 2026)

S18. Forward Deployed Engineer, Agentic Platform (Europe), Cohere (job board copy, Built In). https://builtin.com/job/forward-deployed-engineer-agentic-platform-uk-europe/9328104 (read 23 Dec 2026)

S19. Forward Deployed Engineer, Infrastructure Specialist (Europe), Cohere (job board copy, Built In). https://builtin.com/job/forward-deployed-engineer-infrastructure-specialist-uk-eu/7928919 (read 23 Dec 2026)

S20. Forward Deployed Engineer, Applied AI, Menlo Park, California, Snowflake (job board copy, Wing). https://careers.wing.vc/companies/snowflake/jobs/65567988-forward-deployed-engineer-applied-ai (read 23 Dec 2026)

S21. Forward Deployed Solution Engineer, Applied AI FDE, London, ServiceNow (company job page). https://careers.servicenow.com/jobs/744000161877120/forward-deployed-solution-engineer-applied-ai-fde/ (read 23 Dec 2026)

S22. Forward Deployed Engineer - Software Engineer - North America, USA, remote, ElevenLabs (job board copy, Built In). https://builtin.com/job/forward-deployed-engineer-software-engineer/8202515 (read 23 Dec 2026)

S23. Forward Deployed Engineer, Gen AI, India, Scale AI (job board copy, Accel). https://jobs.accel.com/companies/scale-ai/jobs/92806466-forward-deployed-engineer-gen-ai (read 23 Dec 2026)

S24. Deployed Engineer (Germany), LangChain (job board copy, Agentic Engineering Jobs). https://agentic-engineering-jobs.com/jobs/langchain-deployed-engineer-germany-2LP_XU (read 23 Dec 2026)

S25. Software Engineer, Forward Deployed, San Francisco or New York, Ramp (job board copy, General Catalyst). https://jobs.generalcatalyst.com/companies/ramp-2/jobs/97905779-software-engineer-forward-deployed (read 23 Dec 2026)

S26. Forward Deployed Engineer - CPG/Retail, Munich, Celonis (job board copy, Arbeitnow). https://www.arbeitnow.com/jobs/companies/celonis/forward-deployed-engineer-cpg-retail-munich-444279 (read 23 Dec 2026)

S27. Lead Deployment Engineer, Munich, Celonis (company job page). https://job-boards.greenhouse.io/celonis/jobs/7683435003 (read 23 Dec 2026)

S28. AI Solutions Architect (m/f/d), Germany, EPAM (company job page). https://careers.epam.com/en/vacancy/senior-forward-deployed-engineer-m-f-d-blt8gjeak5wewi9jrv4_en (read 23 Dec 2026)

S29. Google interview page, FDE Prep (collects candidate reports). https://fdeprep.dev/companies/google (read 23 Dec 2026)
