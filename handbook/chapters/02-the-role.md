# What a forward deployed engineer does

After this chapter you can explain the job in one minute and say how it differs from five similar jobs. You can read a job post and tell what the work will really be. You can also describe one project from the first call to the handover, which is the base for most interview rounds.

::: {.added title="Start here"}
**In plain words:** This chapter explains what a forward deployed engineer (FDE) does all day. An FDE builds software with one customer, inside the customer's own systems. If you can explain the job clearly, every later answer sounds stronger.

**Time:** about 30 minutes to read and 15 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch02
python3 calc_project.py
python3 -m pytest -q test_ch02_calc.py
```

**You should see:**

```text
hours before              280.000
full-time people            8.000
share with serial           0.550
share without serial        0.300
share other                 0.150
share in scope              0.660
```

The script prints the numbers behind the example project. There is no `out_*.txt` file for it. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Capstone: a policy assistant for a Singapore bank" in this edition.
:::

## The simple definition

A **forward deployed engineer** (FDE) is a software engineer who works directly with customers, usually one or a few at a time. You go into the customer's world: their offices, their data, their systems. You find the problem that matters, build the solution, and stay until people really use it.

The name is borrowed from military language. "Deployed" is about you, not about your code: you are sent to the customer.

Three things must be true at the same time. If one is missing, it is another job.

1. **You write real code.** It runs in production. **Production** means the real system that real users depend on.
2. **You work with the customer directly.** You talk to users, managers, security people and their engineers. You do not wait for a ticket.
3. **You own the result.** Your work is not finished when the code is merged. It is finished when the customer's work is better.

::: {.example title="the same request, two jobs"}
A bank says: "Our staff need two days to check a loan file."

A product engineer may build a general "document check" feature. It will be used by hundreds of customers.

An FDE goes to this one bank. She sits next to three people who check files. She finds that 70% of the time goes into looking for missing pages. She builds a tool for that step, connects it to the bank's archive, and measures the time again. (The numbers are invented.)
:::

## Where the job comes from

The job started at Palantir, a company that sells data software to governments and large companies. Sources do not agree on the exact start. One says the early 2010s [S3]. Another says almost twenty years ago [S4]. Inside Palantir the job was called "Delta", and the normal product engineer was called "Dev" [S3].

The difference between the two is easy to remember. A Dev builds one ability and gives it to many customers. A Delta takes one customer and brings many abilities to them [S3].

```mermaid {caption="Dev and Delta: two directions of the same business"}
flowchart LR
  A["One ability"] -->|"Dev"| B["Many customers"]
  C["Many abilities"] -->|"Delta (FDE)"| D["One customer"]
```

Until about 2016, Palantir had more of these engineers than normal software engineers [S3]. The model is expensive, because one engineer serves only one or a few customers.

## Why AI companies hire for it now

AI models became strong quickly. Companies did not learn to use them at the same speed. OpenAI's head of forward deployed engineering calls this distance "the deployment gap" [S1]. His team started in early 2025 [S1].

Why is it hard for a normal company to use a strong model? You will meet these four reasons in almost every project:

- The model does not know the company's data, and the data is spread over old systems.
- The model is right most of the time, but the process needs a plan for the wrong answers.
- Nobody has defined what a good answer is, so nobody can test it.
- Legal, security and the people who do the work must all agree.

A better model does not remove these four problems. An engineer on site can.

In 2026 this became a business of its own. Know these three examples:

- **OpenAI Deployment Company** (announced in May 2026). OpenAI owns the majority. The announcement named more than 4 billion US dollars of first investment and 19 partner firms. OpenAI also agreed to buy Tomoro, a firm with about 150 deployment people [S2].
- **Ode with Anthropic** (company announced in May, name launched in July 2026). It was founded with Blackstone and Hellman & Friedman, with Goldman Sachs and others as investors [S5, S6]. It builds Claude systems for mid-size companies [S6]. In July it had about 100 engineers, and the venture was reported at 1.5 billion US dollars [S5].
- **AWS Forward Deployed Engineering** (June 2026). Amazon announced 1 billion US dollars for it. By November it worked in 15 countries [S7].

Demand is much higher than supply, say several people who are involved in Ode [S5]. One count from a job site says that FDE posts grew more than ten times from 2024 to 2025 [S8]. Another count says four times in twelve months [S3]. The numbers differ, but the direction is the same. That sounds great for you. But one recruiter guesses that only about 10% of engineers want such a job [S8].

## FDE and the jobs next to it

Be ready to explain how an FDE differs from a solutions architect or a sales engineer. A good answer shows that you know what you are applying for. Titles are not used in the same way everywhere, so compare the work and not the name.

::: {.keep style="break-inside:avoid"}

| Job | Main question | Code | Judged by |
|---|---|---|---|
| Product software engineer | What do many customers need? | Production code for the product | Feature use, stable system |
| **Forward deployed engineer** | What does this customer need, and does it work in their daily life? | Production code inside or next to the customer's systems | Real use, result for the customer |
| Solutions architect | How should this fit together? | Mostly designs and examples, rarely customer production code | Good design, customer moves forward |
| Sales engineer | Can our product do what this buyer wants? | Demos and small tests before the sale | Deals won |
| Consultant | What should the company do? | Often none, or code by contract | Agreed report or delivery |
| Applied AI engineer | How do we make this AI feature work well? | AI parts: prompts, retrieval, tests | Quality of the AI feature |

:::

This table is a simplified picture. The main lines are supported by two articles that interviewed people in the field [S3, S4] and one by a product expert [S9]. The columns "main question" and "judged by" are my summary.

**FDE and consultant.** A classic service company builds what the customer writes in the order, for an agreed price. So it promises the delivery, not the result [S9]. An FDE starts with the result and may tell the customer that the order was wrong. The second difference: an FDE brings what she learns back to the product team.

**FDE and applied AI engineer.** This name has no fixed meaning. At Anthropic the FDEs are part of a team that is called "Applied AI" [S15]. In other companies an applied AI engineer builds AI features for the company's own product and rarely meets a customer. Ask.

::: say
"A solutions architect tells the customer how it could work. A sales engineer shows that it can work. An FDE makes it work in their production system, and stays until people use it. I like the last part most, because there I can see if my work was useful."
:::

## Different jobs with the same title

The title "FDE" hides very different jobs. A former Palantir FDE, now an investor, sees two main kinds [S10]. The first kind builds new software for the customer. The second kind sets up an existing product, brings it into use and cares for the account. He thinks most startups mean the second kind [S10].

In the 28 job posts read for this book (see Chapter 3), I see seven groups. The grouping is mine.

| Kind of job | What you do most | Example post |
|---|---|---|
| AI builder | Build AI apps and agents inside customer systems | OpenAI [S14], Anthropic [S15], AWS [S22] |
| Open problems with data | Build data solutions and custom web apps. AI may not be named | Palantir [S13] |
| Platform and data specialist | Make the vendor's platform work with customer data | Databricks for SAP [S20] |
| Infrastructure specialist | Install the product in private clouds, fix networks and clusters | Cohere [S17] |
| Builder before and after the sale | Win the technical decision with a proof, build agents with the customer's engineers, give workshops | LangChain [S18] |
| Account engineer | Lead the technical work at one large customer, build solutions, hand work to FDE teams | Microsoft Zurich [S19] |
| Value consultant | Find savings, lead workshops, present to top managers | Celonis [S16] |

The last one shows the risk. The post has the FDE title, but its internal title is "Senior Value Engineer", and production coding is not asked for [S16].

### How to tell from the post

Read a post with these six checks.

1. **Is production coding asked for anywhere in the skills?** Look also at lists such as "what we value". Palantir in Munich names coding only there [S13]. If no list has it, the job is probably consulting, operations or support.
2. **Which verbs are used?** "Build, own, ship, debug" means engineering. "Advise, enable, configure, present" means something else.
3. **Which department is it?** Words like "GTM" (go to market, which means sales and marketing) or "Professional Services" show where your boss sits.
4. **Is one product named in every line?** Then you will be a specialist for that platform.
5. **What is said about success?** Real use and business results, or sales targets and billed hours?
6. **How much travel, and to whom?** Users on site, or managers in meeting rooms?

::: mistake
Do not trust the title and do not trust only the post. One engineer left such a job after four weeks. The company wanted someone to lead customer projects and gave no software development at all [S8]. Ask the recruiter: "In a normal week, how many hours does this person write code?" Chapter 4 has the full list of questions.
:::

## The people around you

You are rarely alone. There is often a partner for the business side. Palantir calls this person a Deployment Strategist [S13]. OpenAI's Deployment Company speaks of Deployment Specialists [S2]. Account managers from sales are often there too. In the case below I show only your part, to keep it short.

## The life of one project

Names and lengths differ, but the steps are almost the same everywhere. OpenAI, for example, was described with three phases: early scoping, validation with tests, then delivery [S3]. The table has more detail, and the picture shows the order.

Three words first. The **scope** is the agreement about what is inside and outside the project. A **pilot** is a test with a few real users for a limited time. A **handover** is the moment when the customer's own team takes over.

Every step must leave something behind that others can read or use. This is how you show progress when the customer cannot judge your code.

| Step | Question you answer | What you leave behind |
|---|---|---|
| First call | Is there a real problem, and does somebody own it? | One page: problem, people, next step |
| Discovery | How is the work done today? What does it cost? | Map of the work, numbers of today, sample data |
| Scope | What do we build first, and what not? | Scope page with success number and end date |
| Prototype | Can this work at all on real data? | A small running version, list of risks |
| Tests on real cases | How good is it, and where does it fail? | Test set, first results, list of error types |
| Pilot | Do real users want it and trust it? | Results from a few users, go or stop decision |
| Production | Is it safe, stable and watched? | Live system, access rules, alarms, costs |
| Rollout | Does the whole team use it? | Training, usage numbers, fixes |
| Handover | Can they run it without me? | Guide for daily operation, trained owner |

The steps are not a straight line. Discovery goes on until the last day, because users show you new facts when they see something real. Chapter 15 teaches discovery and scope in detail. Chapter 9 teaches the tests, and Chapter 14 production.

::: key
A demo proves that something can work once. An FDE is paid for the long part after the demo: strange data, access rights, wrong answers, habits of users, and daily operation.
:::

```mermaid {caption="From the first call to the handover, and back to the product"}
flowchart TB
  subgraph one["1. Find the right problem"]
    direction LR
    A["First call"] --> B["Discovery"] --> C["Scope"]
  end
  subgraph two["2. Prove that it works"]
    direction LR
    D["Prototype"] --> E["Tests on real cases"] --> F["Pilot"]
  end
  subgraph three["3. Make it last"]
    direction LR
    G["Production"] --> H["Rollout"] --> I["Handover"]
  end
  one --> two --> three
  three -. "what we learned" .-> P["Product team"]
```

## One project from start to end

The company in this case is invented. So are its people and numbers. The decisions are typical. Twelve weeks is fast: access and security approval alone often take longer.

**Elbwerk Pumps** makes pumps for factories. Its service team gets 1,200 emails a week. Most ask for spare parts. Eleven clerks read each email, find the right part number, check price and stock in SAP, and write an offer. **SAP** is a very common business system for orders, stock and money. One email takes 14 minutes on average. That is 280 hours a week, the work of eight people with a 35-hour week. Customers wait about 2.5 days for an offer.

### Weeks 1 and 2: the wish is not the problem

The head of service says in the first call: "We want a chatbot, so customers find parts themselves."

You ask for 200 emails from last month and read them with two clerks. You find:

- 110 emails (55%) contain the serial number of the machine.
- 60 (30%) ask for a part without a serial number. They describe it: "the black ring at the bottom".
- 30 (15%) are not about parts at all.

You also watch the clerks for one day. The slow step is not the conversation. It is the search in old parts lists, which are PDF files.

**Decision 1: no chatbot.** Customers already explain what they need. A chatbot would only give the hard search to the customer. You propose an assistant for the clerks: it reads the email, suggests the part and writes a draft offer.

### Week 3: a small scope

**Decision 2: start with three pump series.** They cover 132 of the 200 sample emails (66%), and their parts lists are digital. The other series wait. You write this on one page, together with three success numbers. For emails in scope, the average time falls from 14 to 9 minutes. Customers wait less than 1.5 days. No wrong part is sent because of the tool.

**Decision 3: the clerk always sends the offer.** A wrong part can stop a factory. So the tool only prepares.

### Weeks 3 to 5: prototype and tests

**Decision 4: use normal code where it is enough.** If a serial number is in the email, a database query finds the right parts list. No language model is needed for that search. The model reads the free text and compares descriptions.

```mermaid {caption="The Elbwerk assistant: code where possible, a model where needed, a person at the end"}
flowchart LR
  A["Email"] --> B["Find parts list<br>(normal code)"]
  B --> C["Match the part<br>(language model)"]
  C -->|"sure"| D["Draft offer:<br>clerk checks<br>and sends"]
  C -->|"not sure"| E["Clerk searches"]
```

Without a serial number, the model first suggests the pump series, and the clerk confirms it.

Two senior clerks write the right answer for 150 emails. This is your test set. The first version finds the right part in 102 of 150 cases (68%). You read all 48 wrong cases. In 21 of them the parts list was old. You load the current lists and improve the search. Now 129 of 150 are right (86%).

**Decision 5: "not sure" is allowed.** The tool holds back its answer for 18 unclear emails. For the other 132 it shows a part, and 125 of them are right (95%). The clerks trust it more, because it admits when it does not know.

### Weeks 6 to 8: access and integration

The security team allows read access to SAP, but no write access. You wanted write access. You accept, because the first version does not need it. The system runs in the customer's own cloud account. This is not production yet. You build the real connections, so that the pilot can use real data.

In week 8 the head of service asks for warranty cases too. You say: "Good idea. It is about three weeks of work, and it would move the pilot by three weeks. Shall we do the pilot first?" She agrees. The wish goes on a list, with your estimate.

### Weeks 9 and 10: the pilot shows two problems

**Problem 1: wrong prices.** On day two a clerk sees an old price in a draft. The tool was reading a test copy of SAP. 11 drafts were affected. None was sent, because the clerks check. You tell the head of service on the same day: what happened, who was affected, what you do now. After the fix, each draft shows the date of its price.

**Problem 2: people do not use it.** Three clerks have the tool, but they use it for only 38% of the possible emails. You sit with them again. The tool opens in another window, and that costs clicks. **Decision 6: put it inside the mail program.** Use goes up to 85%.

### Weeks 11 and 12: rollout and handover

All eleven clerks get it. Now the system is in production: all users, alarms and an owner. An email with the tool takes 8 minutes. 792 emails a week are in scope. The clerks use the tool for 85% of them, and each saves 6 minutes. That is about 67 hours a week, or 24% of the 280 hours.

Check the three success numbers. The average for emails in scope is 8.9 minutes, so the goal of 9 is met. Customers wait one day. No wrong part was sent because of the tool.

You leave a guide for daily operation, the test set, a dashboard and alarms. Two Elbwerk engineers do the last release alone while you watch. And you take something home: the part that reads parts lists becomes a module that the next FDE can use.

::: say
"The customer asked for a chatbot. I read 200 emails with the clerks and saw that the slow step was the search for part numbers. So we built an assistant for the clerks. The most important fix was not the model. It was old parts lists, and later one click too many."
:::

A good project story has the same parts: the wish, the real problem, and decisions with reasons. Then come numbers, one thing that went wrong, and what you left behind. Chapter 26 helps you to build your own.

## One realistic week

This week is invented. It is built from duties in the job posts and from interviews with FDEs [S3, S11]. Imagine week 7 of the Elbwerk project.

| Day | Main work | Also |
|---|---|---|
| Monday (home) | Fix three error types with an AI coding tool, and review its changes | Plan the week, write a short update to the customer |
| Tuesday (train, then on site) | Meeting with SAP and security teams about read access | Watch a clerk work for one hour |
| Wednesday (on site) | Build the SAP connection next to their engineer | Lunch with a works council member who has questions about logs |
| Thursday (on site, then train) | Demo to the head of service, 30 minutes | Write down decisions, move two wishes to the "later" list |
| Friday (home) | Code review, tests, monitoring | 45 minutes with the product team: what should become a feature |

The Wednesday lunch is not small talk. In Germany the works council, a group that the employees elect, has a say about tools that can watch how people work. Chapter 15 explains it.

In this week you code for about half of the time. The real share depends on the company. Travel also differs a lot. Palantir was described with about 25% of the time at the customer, and one other company with up to 50% [S3]. In the 28 posts, the stated limits go from one trip every 4 to 8 weeks up to 75% (see Chapter 3).

## What good and bad work look like

| Situation | Weak FDE | Good FDE |
|---|---|---|
| Customer asks for a feature | Builds it | Asks what will be different when it exists |
| Demo works | Celebrates | Asks for 50 difficult real cases |
| Model gives wrong answers | "The model is not perfect" | Sorts the errors, fixes the biggest group, shows the number again |
| Something breaks | Hopes nobody sees it | Tells the customer the same day, with a plan |
| Same problem at the third customer | Writes the code a third time | Turns it into a shared module or a product request |
| Last day | Sends a link to the code | The customer's team has already run it alone |

The fifth line is the one that companies talk about most. A former Palantir engineer warns about work that helps one customer and leaves the product as it was. For him, that is an ordinary service business with a new name [S12]. In our 28 posts, 21 name reusable work or product feedback, mostly in the list of duties (see Chapter 3).

Be careful: this is what the posts promise. The author of one large article added a note in 2026. He writes that in practice most FDEs do not seem to bring work back to the product [S3]. So ask in the interview: "Can you give me an example of FDE work that became part of the product last year?"

OpenAI gives an example of the good version. Its team put common parts into shared tools and cut about 90% of the custom code per project. One first setup took two months. Bringing it to a second team took one day [S1].

## How success is measured

There is no single number for FDEs. Expect a mix of these:

- **Real use.** How many people use it, and how often?
- **Change in the work.** Time, cost, errors, waiting time, before and after.
- **Quality of the system.** Test results, wrong answers, failures.
- **Business for your employer.** The customer stays, buys more or tells others.
- **Reuse.** Did the next project start faster because of this one?

Companies say it in different words. OpenAI's Munich post names production use, visible effect on the workflow and feedback based on tests [S14]. AWS says its projects are built around business results and not around billed hours [S7]. A head of talent, who recruited for Palantir before, suggests user adoption, usage or a sales number [S4]. So one FDE has a sales number and another has not. Ask before you sign.

## What is hard about the job

Be honest with yourself here. This is also an interview topic.

::: {.reported title="OpenAI, AI Deployment Engineer (a similar job)"}
If you failed in this job within six months, what would be the reason? One candidate reported this question. The wording here is mine. I read it on a site that collects such reports [S23].
:::

**Travel and strange places.** Plans change. You work in rooms with bad internet or on a customer's laptop where you cannot install your tools. Some places are restricted [S3].

**Context switching.** In one day you are an engineer, a teacher, a project lead and a listener. An FDE who wrote about his work describes clients, project managers, data owners and engineers, partly in other time zones [S11].

**Not knowing.** You enter a new industry again and again. The same FDE writes that he had to learn to say "I don't know yet" to clients [S11].

**Politics.** Two departments want different things. Somebody fears for their job. Your project can stop because of a person, not because of the code. Chapter 16 trains this.

**Code that nobody will care for.** Custom code for one customer can live for years. If each FDE leaves such code behind, the company must repair hundreds of small systems. One product expert warns about exactly this, for companies that use only FDEs and have no strong product team [S9].

**Status and growth.** In some companies the job is seen as less important than product engineering [S8]. If there are only a few FDEs, there may be no clear way up [S3].

::: {.keep style="break-inside:avoid"}

| You will probably like it if you ... | You will probably not like it if you ... |
|---|---|
| want to see the person who uses your code | need long quiet weeks for deep technical work |
| can start with an unclear problem | want a finished specification |
| accept "good enough today, better next week" | suffer when the code is not beautiful |
| like to explain things again in simpler words | see meetings only as lost time |
| can stay calm when others are not | cannot plan around travel in your private life |

:::

::: {.strong title="If you failed in this job, what would be the reason?"}
"The reason would be that I tried to make each system perfect. I like clean systems. In a customer project I must stop at 'good enough for this step'. So I changed one habit: I write down what I left out, why, and what it could cost. Then the customer decides with open eyes. I started this in my current job, when [your real example]."
:::

This answer works because it names a real weakness, shows a method, and gives proof. Use your own weakness, not this one.

## Where the job can lead

Former FDEs at Palantir became heads of product lines, leaders for one industry, account leads, expert engineers or founders [S3]. At Ramp, a finance software company, experienced FDEs become a mix of engineer and product manager [S3]. The common ways are:

- **Up as an expert:** senior, staff or principal FDE with the hardest customers.
- **Lead:** a team of FDEs, or one industry or country.
- **Product:** product manager or product engineer, because you know the customers.
- **Own company:** you saw many problems from inside.

Pay is usually close to the pay of software engineers in the same company, one 2025 article says [S3].

Check one thing before you accept: can you move to product engineering later? In some companies FDEs use the normal software engineering levels [S3]. That makes a change easier. Others sit in sales or services, with other levels.

## What companies say themselves

These are official statements, in my own words. Use them when you prepare "Why us?".

- **OpenAI** says: start with the result, do what is needed to reach it, and then make it work for more teams. It admits that a nice demo is not enough. The long-term aim is that customers will not need FDEs for the same kind of problem again [S1]. One example: about 15 FDEs worked with a chip company on more than ten uses. All were in production after three to six months [S1].
- **Anthropic** wants Claude applications that run inside customer systems. Patterns that appear again and again should go back to Product and Engineering [S15].
- **AWS** describes the work as building together. The customer's engineers first watch, then build with you, then run it alone. They get guides, architecture documents and trained colleagues [S7].
- **Palantir** compares the responsibility with that of a technical head of a startup. Small teams get open problems and little supervision [S13].
- **Google Cloud** wants agents to go from prototype to production, connected to measured value. Lessons from the field become modules or feature requests [S21].

## Check yourself

1. Which three things must be true before you call a job "FDE"?
   *You write production code, you work directly with the customer, and you own the result.*
2. Explain Dev and Delta in one sentence.
   *A Dev brings one ability to many customers. A Delta brings many abilities to one customer.*
3. A post says "advise, enable, present" and names production coding nowhere. What kind of job is it?
   *Probably consulting or account work with an FDE title. Ask how many hours per week are coding.*
4. Why did Elbwerk not get a chatbot?
   *The slow step was the search for part numbers by the clerks, not the conversation with customers.*
5. The first version found 102 of 150 parts. What did the FDE do next?
   *She read all 48 wrong cases, found old lists behind 21 of them, and fixed that first.*
6. Name four things that an FDE leaves behind at the handover.
   *Guide for daily operation, test set, dashboard with alarms, and a trained owner who has done a release alone.*

## Remember

- An FDE is an engineer who makes a solution work in one customer's real life and owns the result.
- The same title hides different jobs. Read the skill lists, the verbs and the department.
- The wish of the customer is the start of the work, not the specification.
- Each step leaves something behind: a page, a test set, a number, a trained person.
- Use normal code where it is enough, and a model where language or judgement is needed.
- Tell bad news on the same day, with facts and a plan.
- Solve it once, then make it reusable.
- Companies differ in how they measure FDEs. Ask before you accept.

## Sources

S1. What FDE means at OpenAI, Colin Jarvis, OpenAI, 22 October 2026. https://openai.com/index/forward-deployed-engineering-means/ (read 23 Dec 2026)

S2. OpenAI launches the Deployment Company, OpenAI, 11 May 2026. https://openai.com/index/openai-launches-the-deployment-company (read 23 Dec 2026)

S3. What are Forward Deployed Engineers, and why are they so in demand?, The Pragmatic Engineer, 12 August 2025, with later notes. https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers (read 23 Dec 2026)

S4. So you want to hire a forward deployed engineer, First Round Review, 24 February 2026. https://review.firstround.com/so-you-want-to-hire-a-forward-deployed-engineer/ (read 23 Dec 2026)

S5. Anthropic, Blackstone bet the next trillion-dollar AI business is implementation, not models, TechCrunch, 15 July 2026. https://techcrunch.com/2026/07/15/anthropic-blackstone-bet-the-next-trillion-dollar-ai-business-is-implementation-not-models (read 23 Dec 2026)

S6. Anthropic, Blackstone, and Hellman & Friedman introduce Ode with Anthropic, Business Wire, 15 July 2026. https://www.businesswire.com/news/home/20260715205134/en/ (read 23 Dec 2026)

S7. AWS invests $1 billion to embed AI forward deployed engineers with customers, About Amazon, 30 June 2026, updated 19 November 2026. https://aboutamazon.com/news/aws/aws-1-billion-forward-deployed-ai-engineers (read 23 Dec 2026)

S8. Is the FDE role becoming less desirable?, The Pragmatic Engineer, 26 March 2026. https://newsletter.pragmaticengineer.com/p/is-the-fde-role-becoming-less-desirable (read 23 Dec 2026)

S9. Forward Deployed Engineers, Marty Cagan, Silicon Valley Product Group, 17 September 2025. https://www.svpg.com/forward-deployed-engineers (read 23 Dec 2026)

S10. There are two completely different roles called FDE, Kabir Sial, CIO, 7 August 2026 (opinion). https://www.cio.com/article/4206312/there-are-two-completely-different-roles-called-fde.html (read 23 Dec 2026)

S11. The reality of being a forward-deployed engineer, Manas Verma, LeadDev, 14 October 2026. https://leaddev.com/career-development/the-reality-of-being-a-forward-deployed-engineer-fde (read 23 Dec 2026)

S12. The Rise of the Forward Deployed Engineer, and How To Do the Job Right, Vinoo Ganesh, Latent Space (copy shows no year). https://latent.space/p/forward-deployed-engineer-best-practices/ (read 23 Dec 2026)

S13. Forward Deployed Software Engineer, Munich, Palantir (job post). https://jobs.lever.co/palantir/a8eb96f4-e39b-4c0f-b42e-610165b88f34 (read 23 Dec 2026)

S14. Forward Deployed Engineer, Munich, OpenAI (job post). https://openai.com/careers/forward-deployed-engineer-munich-munich-germany/ (read 23 Dec 2026)

S15. Forward Deployed Engineer, Munich, Anthropic (job post). https://job-boards.greenhouse.io/anthropic/jobs/5391016008 (read 23 Dec 2026)

S16. Forward Deployed Engineer, CPG/Retail, Munich, Celonis (job board copy). https://www.arbeitnow.com/jobs/companies/celonis/forward-deployed-engineer-cpg-retail-munich-444279 (read 23 Dec 2026)

S17. Forward Deployed Engineer, Infrastructure Specialist, Cohere (job board copy, post closed). https://builtin.com/job/forward-deployed-engineer-infrastructure-specialist-uk-eu/7928919 (read 23 Dec 2026)

S18. Deployed Engineer (Germany), LangChain (job board copy, post closed). https://agentic-engineering-jobs.com/jobs/langchain-deployed-engineer-germany-2LP_XU (read 23 Dec 2026)

S19. Principal Account Aligned FDE, Zurich, Microsoft (job board copy, post closed). https://jobs.anitab.org/companies/microsoft-2/jobs/86612866-principal-account-aligned-fde-software-engineer-german-speaking (read 23 Dec 2026)

S20. Sr. Forward Deployed Engineer (SAP and Databricks), Databricks (job board copy, post closed). https://jobs.thrivecap.com/companies/databricks/jobs/87930945-sr-forward-deployed-engineer-fde-fullstack (read 23 Dec 2026)

S21. Senior Forward Deployed Engineer, Generative AI, Google Cloud (job post), Bundesagentur für Arbeit. https://www.arbeitsagentur.de/jobsuche/jobdetail/17486-114800855487521478-S (read 23 Dec 2026)

S22. Sr Forward Deployed Engineer, Berlin, AWS (job post). https://www.amazon.jobs/en/jobs/10582029/sr-forward-deployed-engineer-aws-forward-deployed-engineering (read 23 Dec 2026)

S23. OpenAI FDE interview page, FDE Prep (prep site that collects candidate reports). https://fdeprep.dev/companies/openai (read 23 Dec 2026)
