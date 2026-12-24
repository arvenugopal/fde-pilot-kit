# Difficult customer conversations

After this chapter you can give bad news, say no and calm an angry customer without breaking trust. You can explain AI to people who do not write code. You also get eleven role-plays with a weak and a strong version. Read the strong versions aloud. You learn this by speaking, not by reading.

::: {.added title="Start here"}
**In plain words:** This chapter shows how to give bad news, say no, and calm an angry customer without losing trust. Role-play rounds test exactly this.

**Time:** about 40 minutes to read and 30 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch16
python3 calc_numbers.py
python3 -m pytest -q test_calc_numbers.py
```

**You should see:**

```text
policy assistant {'right': '92%', 'unsure': '5%', 'wrong': '3%'}
wrong per day at 1,000 30.0
human errors 0.03 tool errors 0.0133 not sure 0.133
mistakes with people on the unsure cases 5.2 of 300
```

The script checks the numbers used in the role-plays. There is no `out_*.txt` file for it. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. Then practise one role-play from this chapter out loud.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Capstone: a policy assistant for a Singapore bank" in this edition.
:::

All companies, people and numbers in the examples are invented.

## How role-play rounds work

In a **role-play round** (also called client simulation) the interviewer plays a customer. You play yourself, as the engineer on the project. You may have to present a solution, defend a choice or give bad news.

What candidates and prep sites say about it:

| Where | What is reported |
|---|---|
| Google Cloud | A candidate (July 2026) had an agent design round as a role-play with a CTO, 60 minutes [S1] |
| Anthropic | A candidate (review of March 2026) lists one stage that mixed role-play and ML system design with an imaginary client [S2] |
| OpenAI | A candidate for a deployment lead role (June 2026) prepared a talk for colleagues. Then the interviewer asked for the talk as if to customer executives [S3] |
| Salesforce | An online test (August 2026) asked for a reply to a customer who demands an AI system within one week [S4] |
| Company not named | A guide by the prep site Aced describes a 45-minute round. The customer can be friendly, annoyed or not technical [S5] |

So the role-play is often mixed with a design or a presentation. An Aced course page lists the pure customer simulation as one of the less common rounds [S6]. One OpenAI candidate sums up what the hiring manager needs to know. Can I trust this person in front of a customer, and can they build the solution? [S7]

I found no official scorecard from any company. The author of one blog says that the prep guides they read do not publish one either [S8]. The Aced guide says the round looks at communication, judgement and ownership [S5]. It gives these signs:

| Strong people do this [S5] | What it sounds like |
|---|---|
| Use words of ownership | "I will send it by Friday", not "the team is on it" |
| Ask before they propose | "What must work on that day?" |
| Say where the customer is right | "You are right, we told you too late" |
| Offer options with their price | "Option B is faster, but without PDFs" |
| Never promise what they cannot keep | "I will know on Thursday" |

The biggest risk is to treat the round as small talk, or to promise too much to end the pressure [S5].

In the round, ask for one minute to read the case, and ask two questions before you start. If you make a mistake, repair it inside the role: "Let me correct what I just said."

## One structure for every hard talk

Use the same six steps each time. Then your head is free for the person.

| Step | What you do | Example sentence |
|---|---|---|
| 1. Listen | Let them finish. Write down their words | "Tell me what happened on your side." |
| 2. Name it | Say the problem in one sentence | "So the wrong time went to your customer." |
| 3. Facts | What you know and do not know | "It was 14 messages, all from one carrier." |
| 4. Impact | What it means for them | "Three of your customers got a wrong promise." |
| 5. Options | Two or three, with the price of each | "We can stop it now, or check by hand until Monday." |
| 6. Next step | Who does what by when | "I will call you today at four." |

There is one exception to "listen first". When you bring the bad news, say it at once. A long introduction feels like hiding. Then stop talking and listen.

::: {.mistake title="explaining too early"}
An upset customer cannot hear the cause yet. First show that you understand the effect on them. Then give the cause in one or two sentences. Offer details in writing.
:::

```mermaid {caption="Two ways into the same structure. It depends on who brings the bad news."}
flowchart TD
  A["They are upset"] --> B["Listen, then<br>name the problem"]
  C["You bring bad news"] --> D["Say the news in the<br>first two sentences"]
  D --> E["Stop. Let them react"]
  B --> F["Facts and impact"]
  E --> F
  F --> G["Options with<br>a recommendation"]
  G --> H["Next step: name,<br>task, date"]
```

## Speak to the person in front of you

The same fact needs different words. This is the fact: "The tool makes a wrong entry in 1 of 100 cases."

| Person | What they care about | How you say it |
|---|---|---|
| Executive | Money, risk, date, decision | "99 of 100 entries are right. The extra mistakes cost about 20,000 euros a year. The time we save is worth more than ten times that. I need your yes for the roll-out." |
| Engineer | How it works, how it fails | "Most errors come from two-column PDFs. Here are the 8 wrong ones from 800 checks, with the logs." |
| End user | Their day, their responsibility | "It is wrong about once in a hundred. Please check the number here. One click corrects it." |
| Lawyer | Which data, which purpose, who is responsible | "A person accepts each entry. We store the message for 90 days, in the EU. Here is the data flow." |

Three habits help with every group. Give the answer first and the reason after it. Use one number, not five. End with a question or a decision.

## Explain AI in plain words

In 20 of the 28 job posts read for this book, explaining technology to mixed groups is a listed skill (see Chapter 3). Learn these sentences. Say them in your own way.

| Idea | What you can say | Avoid |
|---|---|---|
| Hallucination | "The model writes the words that fit best. Sometimes a sentence fits well but is not true. It sounds sure in both cases. So we show the source and check important answers." | "It is lying" or "that is just AI" |
| RAG (retrieval-augmented generation) | "Think of an open-book exam. First the system looks for the right pages in your documents. Then it writes an answer from these pages. If it finds the wrong page, the answer can be wrong." | Vector, embedding, chunk |
| Evaluation | "It is a driving test for the system. We collect 200 real questions with the right answers. After each change, the system takes the test again." | "We tested it, it looks good" |
| Tokens | "The model reads text in small pieces. In English, 100 pieces are about 75 words. You pay per piece, for reading and for writing." | Price per million tokens as the first sentence |
| Agent | "A chat gives an answer. An agent also does steps, like looking up an order. We decide which steps it may do alone and where a person must agree." | "It works like an employee" |
| Accuracy | "It is right in 92 of 100 test questions. The important question is: what happens with the other 8? In 5 it says it does not know. In 3 it is wrong." | One number without the kind of mistake |

The token rule comes from OpenAI and is for English. Other languages can need more [S9]. Other vendors cut text in their own way, so always measure.

Be ready for this doubt: "But with our own documents it cannot invent things, right?" It can. A Stanford team tested legal research tools that use this method, with over 200 questions. Two tools gave false answers in more than 17% of cases, a third one in more than 34% [S10]. They were still better than a general chatbot. These were tools from 2024, in a hard field. The lesson stays: it reduces mistakes, but does not remove them.

::: {.say title="check that they understood"}
Do not ask "do you understand?" People say yes. Ask: "How would you explain this to your team?" The answer shows what they understood.
:::

## Write it down

These examples continue the Falkenberg case from Chapter 15.

### The weekly status update

Send it on the same day every week. It must be readable in 30 seconds. Green means on plan, yellow means at risk, red means we need help now. Never hide a yellow.

::: {.example title="status update by email"}
**Subject: Message tool, week 3: YELLOW, pilot start 15 March at risk**

In one sentence: The tool works on test data, but we cannot write to the test version of the transport system (TMS) yet.

- **Done:** Reads German and English emails. 291 of 300 test messages are right (97%).
- **Next week:** Polish emails, first test with two dispatchers.
- **Risk:** TMS test access was planned for 18 January. It is still open. Owner: IT, Mr. Weiß. After 2 February, each week of delay moves the pilot by one week.
- **I need from you:** Please help us get the access by Tuesday, 2 February.
:::

### The escalation email

**Escalation** means asking a higher person to decide or help, because you are blocked. It is not a complaint. First tell the person who blocks you: "I will have to raise this on Friday. Can we solve it before?" Then write without blame.

::: {.example title="escalation email"}
**Subject: Decision needed by 2 February: TMS test access**

Dear Dr. Keller,

I need your help with one decision. We asked for TMS test access on 11 January. The planned date was 18 January. Today is 29 January and it is still open. The IT team told us that a system update has priority. I understand that.

**Effect:** Without access by 2 February, the pilot cannot start on 15 March.

**Options:**

- A: IT gives one engineer half a day next week. The date stays.
- B: We start with exported files. The pilot starts on time, but dispatchers must copy results by hand.
- C: We move the pilot to 22 March.

I recommend A. Mr. Weiß has read this email. Could you decide by Tuesday, 2 February? You can call me at any time on Monday.

Kind regards
:::

## Run a workshop or an executive demo

A **workshop** is for finding things out together. Invite five to eight people, and at least two who do the work.

| Minutes | 90-minute workshop | Result |
|---|---|---|
| 0-10 | Goal, rules, who is here | One sentence on the wall |
| 10-35 | Draw today's process with a real case | A map with waiting times |
| 35-55 | Everyone marks the worst step, alone and in silence | Honest votes, not only the boss |
| 55-75 | Score three ideas (see Chapter 15) | One first project |
| 75-90 | Open questions, owners, dates | A list you send the same day |

If the boss speaks first, the others agree. So start with silent writing. If one person talks too much, say: "Thank you, that is clear. I would like to hear the night shift too."

An **executive demo** is for a decision. Ten minutes are enough:

1. The problem with one number (1 minute).
2. One real case, from start to end (3 minutes).
3. One case where the tool is not sure and asks a person (2 minutes). This builds more trust than five perfect cases.
4. Results of the pilot next to the baseline (2 minutes).
5. The decision you need, then silence (2 minutes).

Prepare for failure. Run the demo twice on the real network. Keep a recording and saved results on your laptop.

## Silence and anger

**Silence** feels long, above all in a second language. Often the person is only thinking. Count to five in your head. Then ask: "What are you thinking about?" or "Which part worries you?" Do not fill the silence with a discount or a new promise.

**Anger** usually has a reason behind it. Do this:

- Speak slower and lower than they do.
- Do not say "calm down". Say: "I can hear that this caused real trouble."
- Ask one question: "What is the most urgent thing for you right now?"
- Write down their answer and read it back.
- Give one action with a time: "In 30 minutes I will tell you if we can switch it off for this carrier."

If it becomes personal, set a polite limit: "I want to solve this with you. I cannot do it well like this. Shall we take ten minutes?"

## Say no and offer something else

A good no has four parts. Say why the wish makes sense. Say no clearly. Give one reason. Offer another way to the same goal.

"I understand that you want answers faster. We cannot give the tool access to all mailboxes, because private emails would be visible. What we can do is connect the shared sales mailbox by next Friday. Would this solve most of it?"

Do not use a soft no like "that could be difficult". Many customers hear "yes, with some work". If it is a no, use the word.

```mermaid {caption="Ask first what they need it for. Then find out which kind of no it is."}
flowchart LR
  B["What do you<br>need it for?"] --> C{"Safe and<br>allowed?"}
  C -- no --> D["Clear no, reason,<br>other way to the goal"]
  C -- yes --> E{"In the<br>scope?"}
  E -- yes --> F["Yes, with a date"]
  E -- no --> G["Swap it, move it,<br>or change the price"]
```

## Useful phrases in English

You need calm, short and exact sentences. Learn ten of these by heart.

| Situation | Phrase |
|---|---|
| You did not understand | "Sorry, I want to get this right. Can you say it in another way?" |
| You need time to think | "Good question. Give me a moment to think." |
| You do not know | "I do not know yet. I will find out by Thursday." |
| Check a fact | "Did I understand correctly that this happens every day?" |
| Too many topics | "Let us take one after the other. First the date, then the cost." |
| Bad news | "I have bad news, and I want to tell you directly." |
| Your mistake | "This was our mistake. Here is what we change." |
| Disagree politely | "I see it differently. May I explain why?" |
| Say no | "We cannot do this. What we can do is ..." |
| Someone interrupts you | "Let me finish this one point. Then I will listen." |
| Pressure for a promise | "I do not want to give you a date that I cannot keep." |
| Discussion goes in circles | "What would you need to see to decide?" |
| A decision is needed | "I recommend option B. Does that work for you?" |
| End of the meeting | "Let me repeat the next steps." |

## Ten German phrases for meetings

Use the formal **Sie** with customers until they offer you the informal "du". Say Herr or Frau with the family name, and keep the title: Frau Dr. Keller. It is fine to start in German and go on in English.

| German | Meaning | When |
|---|---|---|
| Mein Deutsch ist leider noch nicht so gut. Können wir auf Englisch weitermachen? | Unfortunately my German is not so good yet. Can we continue in English? | After the greeting |
| Können Sie das bitte noch einmal erklären? | Can you please explain that again? | You lost the thread |
| Habe ich Sie richtig verstanden, dass die Daten im Haus bleiben müssen? | Did I understand you correctly that the data must stay in the company? | Check a fact |
| Was wäre für Sie ein gutes Ergebnis? | What would be a good result for you? | Discovery |
| Wer ist bei Ihnen dafür zuständig? | Who is responsible for this at your company? | Find the owner |
| Das kann ich Ihnen heute noch nicht sagen. | I cannot tell you that yet. | You do not know yet |
| Ich kläre das und melde mich bis Freitag bei Ihnen. | I will find out and get back to you by Friday. | Promise with a date |
| Das sehe ich etwas anders. | I see that a little differently. | Polite disagreement |
| Wie ist der aktuelle Stand? | What is the current status? | Start of a status call |
| Ich fasse kurz zusammen. | Let me sum up briefly. | End of the meeting |

Four words you will hear often: **Betriebsrat** (works council), **Datenschutz** (data protection), **Abnahme** (formal acceptance of the work) and **Ansprechpartner** (contact person).

## Eleven role-plays

Role-plays 1 to 5 use questions that the Aced guide lists as reported by candidates. It names no company for them and shows no single report [S5]. Role-plays 6 to 11 were made for this book. All facts and answers are mine.

### Role-play 1: Three weeks late

::: {.reported title="tell a CTO about a three-week slip (company not named)"}
The deployment is three weeks late. The customer's CTO is on the call. Tell them. [S5]

**Facts for practice:** You build a tool for the shift planners. Go-live was planned for 1 February. The new date is 22 February. Security asked for a log of every change. You did not ask about this rule early enough. The CTO promised the start to the board, which meets on 10 February.
:::

::: {.weak title="hiding, blaming, promising"}
**You:** Hi Mr. Hoffmann, how are you? So, the project is going well in general. The team made great progress. There are some small topics with security.

**CTO:** Are we going live on 1 February or not?

**You:** It could be a bit difficult. Your security team came with a new rule very late.

**CTO:** So when?

**You:** Maybe mid February. We will work weekends. It will be fine.
:::

::: {.strong title="news first, then a way forward"}
**You:** Mr. Hoffmann, I have bad news and I want to tell you directly. We will not go live on 1 February. The new date is 22 February, three weeks later.

**CTO:** Three weeks? I told the board it would be done!

**You:** I understand. This puts you in a difficult position, and I am sorry. The reason is short. Your security team needs a log of every change in the planning system. We should have asked for this rule in the first week. We asked too late. That is our mistake.

**CTO:** And next month you will tell me another three weeks?

**You:** Fair question. Two things are left. The log is built and in test now. The security check is booked for 8 to 12 February. That check is the part I do not control. If they find something serious, you will hear it from me on the same day. And you will get a short update every Friday.

**CTO:** What do I tell the board on the 10th?

**You:** I have a proposal. Eight planners start on 1 February with drafts only. The tool writes nothing into the planning system. I asked Ms. Weber from security yesterday, and she agrees to this. So on the 10th you can show real numbers from the first week. The full start stays on 22 February.

**CTO:** I am not happy. But that helps.

**You:** Thank you. May I start with the eight people on 1 February? Then I will send you one page for the board by five o'clock today.
:::

**Why it works.** The date comes in the second sentence. The mistake is named once, without drama. "Two things are left" shows control, and the open risk is named. The offer solves his real problem, the board, and security agreed to it before the call.

### Role-play 2: A feature that breaks data rules

**Data governance** means the rules for who may use which data and for what.

::: {.reported title="push back on a data governance problem (company not named)"}
The customer wants a feature that breaks data governance. Push back without hurting the relationship. [S5]

**Facts for practice:** You build a search assistant. Ms. Lang, head of sales, wants it to search the mailboxes of all employees. Company rules allow access only to shared mailboxes.
:::

::: {.weak title="two bad ways"}
**Ms. Lang:** The assistant should search all mailboxes. Then nobody misses a customer promise.

**You (too hard):** That is not allowed. Data protection. We cannot do it.

**You (too soft):** Technically it is easy. Let me see what I can do.
:::

::: {.strong title="protect the goal, not the feature"}
**You:** You want to be sure that no promise to a customer gets lost. Is that the goal?

**Ms. Lang:** Yes. Last month we lost an order because a promise was in the mailbox of someone on holiday.

**You:** That is a real problem and I want to solve it. But I will not connect all personal mailboxes. People get private emails there, from doctors or from HR. Your own rules allow only shared mailboxes. If this goes wrong, the whole project stops, and it has your name on it.

**Ms. Lang:** Other companies do it.

**You:** That may be. I cannot judge their rules. Let me show you what gets you most of the way. First, we connect the three shared sales mailboxes and the notes in your customer system. Second, each person sees only what they may see today. Third, we add a button "save as customer promise". That covers the holiday case.

**Ms. Lang:** And if this is not enough?

**You:** Then we take real missed cases to your data protection officer, and to the works council if you have one. We ask for a clean solution. I will prepare the paper. Can you give me five cases from last quarter? By next Wednesday I will test how many we would have found.
:::

**Why it works.** You find the goal behind the feature. The no is clear and has a reason that also protects her. The alternative is concrete, and you bring in the people who may decide.

### Role-play 3: Why is it not 100% right?

::: {.reported title="explain RAG accuracy to a non-technical VP (company not named)"}
Explain to a non-technical vice president why your RAG system cannot guarantee 100% accuracy. [S5]

**Facts for practice:** An assistant answers questions about insurance rules for employees. On 200 test questions, 184 answers were right, 10 times it said "I do not know", and 6 were wrong. People ask about 1,000 questions a day.
:::

::: {.weak title="true, but useless for her"}
**You:** LLMs are probabilistic. The retriever has a recall problem with some chunks, and the generator can hallucinate. We can tune the embeddings and add a reranker, but you never get 100%.

**VP:** So it is not reliable. Why should I pay for it?
:::

::: {.strong title="picture, numbers, decision"}
**VP:** Why can you not guarantee that it is always right?

**You:** Think of a new colleague with a big library. For each question she does two things. She looks for the right page. Then she writes an answer from it. Both can go wrong. She can pick last year's page. Or she can read the right page and miss a small exception. The system works in the same way.

**VP:** How often does that happen?

**You:** We asked 200 real questions. It was right in 92 of 100. In 5 of 100 it said "I do not know". That is good, because then a person helps. In 3 of 100 it was wrong. With 1,000 questions a day, that is about 30 wrong answers. 200 questions are a small test, so the true number may be between 15 and 60.

**VP:** That is a lot.

**You:** It depends on the question. A wrong answer about opening hours is annoying. A wrong answer about a claim costs money. So I suggest three things. Every answer shows the page it comes from. Questions about payments always go to a person. And every week we check 50 answers and show you the number.

**VP:** Will it get better?

**You:** Yes, the 3 can get smaller. I will not promise zero. My question to you: for which topics is a wrong answer not acceptable? We keep those with people for now.
:::

**Why it works.** There is one picture and no jargon. The number is translated into a normal day, with its uncertainty. At the end she decides about risk, and that is her job.

### Role-play 4: No production credentials

**Credentials** are the data for a login, like a password or a key. **Production** is the live system.

::: {.reported title="security will not give production credentials (company not named)"}
The customer's security team will not give you production credentials. How do you unblock yourself? [S5]

**Facts for practice:** You must deploy into the customer's cloud. Mr. Demir leads security. The go-live is in two weeks.
:::

::: {.weak title="pressure and a dangerous shortcut"}
**You:** Without access we cannot deliver. Then you are responsible for the delay. Or can one of your developers give me his login, only for one day?
:::

::: {.strong title="ask for the result, not for the key"}
**You:** Mr. Demir, you said no to production access for us. I think that is a good rule. I do not need the key. I need three results: our software is installed, it can read two tables, and I can see the errors. How do you usually do this with suppliers?

**Demir:** Suppliers do not log in to production. Our platform team deploys everything.

**You:** That works for me. Then I will give your platform team a package and a written guide. We practise it once in your test system, and your colleague does the typing. For the two tables, the software needs its own account. Read-only, only these two tables, and the key stays in your key store. We never see it. Is that possible?

**Demir:** Possible. But who looks at errors at night?

**You:** Could you send the logs without personal data to a dashboard that I may see? If that is not allowed, your team sends me the error text, and I will answer within one hour during the first two weeks.

**Demir:** I need this on paper.

**You:** You will get one page today: accounts, rights, data flow, and how to switch it off. What else is on your checklist, so that I do not come back three times?
:::

**Why it works.** You agree with the rule. You separate the need from the method. You offer least privilege, which means only the rights that are really needed. Two more options: access for a few hours that is approved and recorded, or a shared screen where their engineer types. Never ask for the login of another person.

### Role-play 5: You disagree with the architecture

::: {.reported title="you disagree with the customer's architecture (company not named)"}
You disagree with the architecture that the customer has chosen. How do you raise it? [S5]

**Facts for practice:** Ms. Vogel is the lead architect. She wants to fine-tune a model on 10,000 policy documents. **Fine-tuning** means training an existing model further with your own examples. The documents change every week. Users must see the source of each answer. You prefer RAG.
:::

::: {.weak title="right, but alone"}
**You (in front of her team):** Fine-tuning is the wrong approach here. Everybody uses RAG for this. I would change the design.
:::

::: {.strong title="ask, test, decide"}
**You (alone with her, before the meeting):** Ms. Vogel, I would like to understand your design better. What was the main reason for fine-tuning?

**Vogel:** Operations. RAG needs a vector database. We are three people, and nobody wants to run another system at night.

**You:** That is a strong reason. I did not know it. May I share three worries?

**Vogel:** Please.

**You:** First, the documents change every week. A fine-tuned model does not learn a new rule until we train it again. Second, your users must see the source. A trained model cannot reliably say which page an answer comes from. Third, training on documents does not make the model remember each rule exactly. It can still mix two rules and sound sure. How did you plan to solve this?

**Vogel:** Retraining once a month. The source is still open.

**You:** Then I have an idea that respects your operations point. You already run PostgreSQL. It has an extension for vector search, so there would be no new database. We would add one small job that updates the index when documents change. Can we test both? 100 real questions, two weeks, and the same three checks: right answer, right source, hours of operations work per month.

**Vogel:** And if fine-tuning wins?

**You:** Then we build it, and I support it fully. We write down the decision and the reason. Either way, you present the result. It is your architecture.
:::

**Why it works.** The first question finds the real reason. You raise facts, not a taste. A small test decides, and she keeps her role. If she still says no, you write down the risk and do good work with her choice. The only exception is a real danger for safety or law. Then you escalate.

### Role-play 6: "We need 100%"

::: {.practice title="the customer wants 100% accuracy"}
Mr. Schulte leads accounting. A tool reads data from invoices. He says: "In accounting, everything must be 100% correct." You tested the same 300 invoices, before the second check. People made 9 mistakes. The tool made 4 mistakes and said "not sure" 40 times.
:::

::: {.weak title="a promise you cannot keep"}
**You:** With more training data and a better model we will get very close to 100%.
:::

::: {.strong title="move from a perfect model to a safe process"}
**You:** You are right that wrong payments are not acceptable. May I ask how you catch mistakes today?

**Schulte:** A second person checks everything above 5,000 euros.

**You:** So today you have a safe process, even though people make mistakes. We counted: 9 wrong in 300, so 3%. The tool had 4 wrong, and 40 times it asked a person. The test is small, so I do not say "better". I say: about as good as people. No model gives 100%, and I will not promise it. But we can build a process where mistakes are found before money moves.

**Schulte:** How?

**You:** Normal code checks the sums and the bank account against your supplier list. Your second check above 5,000 euros stays. What the tool is not sure about goes to a person. Which mistake would be the worst for you?

**Schulte:** A wrong bank account.

**You:** Then the tool never changes a bank account alone. We write this into the scope as a hard rule.
:::

**Why it works.** You accept the goal (no wrong payments) and correct the measure (a perfect model). You use his own baseline. You find the one mistake that really must not happen, and you block it with normal code. Be exact if he asks more. The 40 unsure cases go to people, who also make mistakes (3%). So the whole process has about 5 mistakes in 300, not 4.

### Role-play 7: An impossible deadline

::: {.practice title="an executive wants it in four weeks"}
Dr. Keller wants the message tool for all 40 dispatchers in four weeks. Your estimate is eight to nine weeks, and up to fifteen if access is late (see Chapter 15).
:::

::: {.weak title="yes now, pain later"}
**You:** That is ambitious, but we will do our best. We can add two more engineers.
:::

::: {.strong title="keep the date, change the content"}
**You:** Four weeks for everything will not work, and I want to say that now and not in week three. What happens on that day?

**Keller:** The trade fair. I want to show our biggest customer that we are ahead.

**You:** Then let us build for that moment. In four weeks I can have this running: German emails from your five biggest carriers, three dispatchers, drafts only. It is real, not a fake. The other languages and the other people come in week nine.

**Keller:** Why not simply more engineers?

**You:** The slow part is not coding. It is access to the TMS and the security check. More people do not make that faster. But you can. If we have the test account by this Friday, the four weeks are realistic. Without it, they are not. Can you ask IT today?
:::

**Why it works.** You say no to the full content, not to the person. The reason behind the date shows what is really needed. You give the executive one task that only she can do. Aced lists pushing back on an unrealistic timeline as a likely follow-up in OpenAI interviews [S7]. So prepare a real story too.

The same problem can come as a writing task.

::: {.reported title="email about a one-week demand (reported for Salesforce)"}
A customer demands that you ship an AI system within one week. Write the reply. [S4]
:::

::: {.strong title="a clear no and a real offer"}
**Subject: What you can have by next Friday**

Dear Ms. Klein,

Thank you for your message. I understand that this is urgent for you.

The full system will not be ready in one week. The security check alone needs about two weeks. I do not want to promise a date and then miss it.

What you can have by next Friday is a working test version for three people. It answers questions from your 50 most used help articles and shows the source. It has no customer data yet.

For this I need two things by Monday: the 50 articles, and three people who test it for 30 minutes a day. After the test week you get a plan with a date for the full system.

May I ask what must happen on your side in one week? If I know the reason, I can perhaps help faster. I am free tomorrow at ten and at two.

Kind regards
:::

**Why it works.** The no comes early and has a reason. The offer is small, real and has a date. The last question looks for the goal behind the date.

### Role-play 8: Nobody uses the tool

::: {.practice title="users do not use it"}
40 dispatchers had training. Last week only 9 of the 40 used the tool. You see this number for the team, not per person. The sponsor says: "Make it mandatory." Ewa, a dispatcher, agreed to talk to you.
:::

::: {.weak title="selling to the user"}
**You:** The tool saves you two minutes per message. You should really give it a chance. Shall I show you the training slides again?
:::

::: {.strong title="watch, then fix"}
**You:** Ewa, thank you for your time. How do you handle these messages now? With the tool or without?

**Ewa:** Without. I tried it for two days.

**You:** That is useful for me. What was annoying?

**Ewa:** It is slower.

**You:** Can you show me with the next message? I will only watch.

**Ewa:** Look. I open the other website. Log in again, it always forgets me. Then I copy the shipment number back to the TMS.

**You:** So one extra login and one extra copy. By hand you would be done already.

**Ewa:** Exactly. And if it is wrong, they ask me why.

**You:** Two things then. The draft should appear inside the TMS, without a login. And it must be clear that a wrong draft is our problem, not yours. If I fix the login by Tuesday, would you test it for one shift and tell me what is still bad?

**Ewa:** One shift, okay.
:::

To the sponsor you say: "An order would give us clicks, not trust. We found the reason: a second login and one extra copy step. The fix comes on Tuesday. My goal is 25 active users by the end of the month. If we miss it, we talk about stopping. And please talk to the works council before you make a tool mandatory or look at use per person." (see Chapter 13)

**Why it works.** You do not defend the tool. You watch real work and find a small, real reason. You also hear the fear behind it: blame.

### Role-play 9: The demo fails live

::: {.practice title="the demo breaks in front of executives"}
You show the tool to six executives. You click "read message". The screen loads for 20 seconds. Then an error appears.
:::

::: {.weak title="panic"}
**You:** Oh no. This never happened before. Wait, I try again. Maybe it is your network. One second. Sorry, sorry.
:::

::: {.strong title="calm, honest, continue"}
**You:** That was not planned. It looks like the model did not answer in time, but I do not know the cause yet. I will not repair it while you wait. Here is the same message from this morning, recorded.

*(You play the recording.)*

**You:** You also saw something useful. When the model does not answer, the message must stay in the inbox. Let me show you: here it is, nothing was lost. A person can handle it as before.

**Executive:** How often will this happen in real life?

**You:** I do not have a good number for your network yet. We measure it in the pilot. The rule in our scope is: no message is lost, and after two minutes a person gets it. I will send you the cause of today's error by tomorrow noon. May I use the last three minutes for the pilot results and the decision?
:::

**Why it works.** You say what you see and what you do not know. Then you move on. The recording was ready. You use the failure to show the safe path. You promise the cause with a time, and you still ask for the decision.

### Role-play 10: Small wishes without end

**Scope creep** means that a project grows with many small extra wishes, without more time or money.

::: {.practice title="four small extras"}
Mr. Brandt asks for "four tiny things": an Excel export, a second colour theme, SMS alerts and Czech emails. Each needs about two days. You have 20 working days left until the pilot.
:::

::: {.weak title="friendly today, late tomorrow"}
**You:** Sure, these are small. We will squeeze them in.
:::

::: {.strong title="make the price visible"}
**You:** Good ideas. I am glad that your team thinks about the tool. Each one is about two days. Together that is 8 of our 20 days, so 40% of the time that is left. We cannot do all four and keep the pilot date.

**Brandt:** But the SMS alert is really important for the night shift.

**You:** Then let us swap. What could wait instead? The weekly report page is also about two days, and nobody needs it in the pilot.

**Brandt:** Okay. SMS in, report out.

**You:** Good. The other three go on our list for after the pilot. We look at it together every second Tuesday. I will send you a short note today: SMS in, report later, date stays the same. Please answer with "yes", then we start tomorrow.
:::

**Why it works.** You do not say "that is not in the contract". You show the price in days, and he chooses. The written yes protects both sides.

### Role-play 11: The tool made a real mistake

::: {.practice title="an angry customer after an incident"}
Yesterday the tool wrote 14 wrong arrival times, and people accepted them. Three customers of Falkenberg got a wrong promise. Dr. Keller calls you. You know: all 14 are from one British carrier, all one hour too early. You do not know the cause yet.
:::

::: {.weak title="defending the tool"}
**You:** That is strange, our tests were very good. But your dispatchers accepted these entries. They should check better.
:::

::: {.strong title="effect first, then facts, then her decision"}
**Keller:** Your tool told three customers the wrong time! I want it switched off!

**You:** I understand. Three of your customers planned with a wrong time because of our tool. I am sorry. Here is what I know. 14 entries were one hour too early, all from one British carrier. I suspect the time zone, but I am not sure yet.

**Keller:** And how many other mistakes are there?

**You:** I do not know yet. By two o'clock I will check all carriers outside Germany and a sample of the others. You have two options now. A: we stop the drafts for this carrier, and your team types them by hand. B: we stop all drafts. That is safer, but it is a lot of work today. I recommend A until two o'clock. You decide.

**Keller:** A. But one more mistake and it is off.

**You:** Agreed. In 30 minutes the carrier is off. Mr. Brandt gets the list of the 14 shipments now, so that his team can call the customers. I will call you at two with the result. By Friday you will get a written report: what happened, why the check did not catch it, and what we change.
:::

**Why it works.** The effect on her customers comes first. You do not blame the users. You separate facts from guesses. She decides with two clear options. The list for the calls comes before the search for the cause. Chapter 14 shows the written report.

## How to practise

1. Take one role-play per day. Read the facts, close the book and speak your answer aloud. Record it.
2. Check the recording. Did the news come in the first two sentences? Was there an owner and a date? Did you promise too much?
3. Practise with a friend or with an AI voice assistant. Say: "You are the CTO. Be angry. Interrupt me twice."
4. Change the facts. The delay is now eight weeks. Security never answers.

## Check yourself

1. When do you say the news first, and when do you listen first?
   *You bring bad news: news first. They come to you upset: listen first.*
2. What are the four parts of a good no?
   *Why the wish makes sense, a clear no, one reason, another way to the same goal.*
3. A customer asks: "Why not 100%?" What do you ask back?
   *How they catch mistakes today, and which mistake would be the worst.*
4. What must happen before you send an escalation email?
   *The person who is blocking you knows it first and had a chance to solve it.*
5. Security says no to credentials. What is your first sentence?
   *That the rule is good, and which results you need instead of access.*
6. Say "I do not know yet" in German, politely.
   *Das kann ich Ihnen heute noch nicht sagen. Ich kläre das und melde mich bis Freitag bei Ihnen.*

## Remember

- Listen, name it, facts, impact, options, next step.
- Bad news: exact date in the first two sentences. Own your part once.
- Find the goal behind the wish. Protect the goal and change the way.
- Translate numbers into a normal day: 3% wrong is 30 of 1,000.
- Never promise 100%, never promise a date to end the pressure.
- End every talk with a name, a task and a date. Then write it down.

## Sources

S1. FDE interview experience at Google, L4, Blind (candidate post, July 2026). https://www.teamblind.com/post/fde-interview-experience-at-google-l4-jk0sa3y6 (read 23 Dec 2026)

S2. Anthropic Forward Deployed Engineer interview review, Glassdoor (candidate, posted March 2026). https://www.glassdoor.ca/Interview/Anthropic-Interview-E8109027-RVW103221295.htm (read 23 Dec 2026)

S3. OpenAI interview reports, FDE Prep (prep site that passes on candidate reports). https://fdeprep.dev/companies/openai (read 23 Dec 2026)

S4. Salesforce interview reports, FDE Prep (passes on a Reddit post). https://fdeprep.dev/companies/salesforce (read 23 Dec 2026)

S5. Forward Deployed Engineer Interview: The Definitive 2026 Guide, copy of an Aced guide on the site of Harvard's Mignone Center for Career Success. https://careerservices.fas.harvard.edu/blog/2026/08/01/forward-deployed-engineer-interview-the-definitive-2026-guide-fde/ (read 23 Dec 2026)

S6. The FDE loop, course page, Aced (only the first part is public). https://www.aced.io/courses/forward-deployed-engineering/intro-fde-interviews/fde-loop (read 23 Dec 2026)

S7. OpenAI Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/openai-forward-deployed-engineer-interview (read 23 Dec 2026)

S8. The FDE customer round, angry customer role-play, ExplainX (blog). https://explainx.ai/blog/fde-customer-round-angry-customer-role-play-2026 (read 23 Dec 2026)

S9. What are tokens and how to count them, OpenAI Help Center. https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them (read 23 Dec 2026)

S10. AI on Trial: Legal Models Hallucinate in 1 out of 6 (or More) Benchmarking Queries, Stanford HAI, May 2024. https://hai.stanford.edu/news/ai-trial-legal-models-hallucinate-1-out-6-or-more-benchmarking-queries (read 23 Dec 2026)
