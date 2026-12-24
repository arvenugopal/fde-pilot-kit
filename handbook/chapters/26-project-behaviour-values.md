# Project, behavioural and values rounds

After this chapter you have a plan for eight true stories. You can defend one project against any follow-up question. You know what the most repeated personal questions look for. You also have a worksheet that helps you to say your real opinion in the values round.

::: {.added title="Start here"}
**In plain words:** This chapter helps you prepare eight true stories from your own work. You learn to defend one project against any follow-up question. These rounds often decide the offer.

**Time:** about 50 minutes to read and 30 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch26
python3 calc_examples.py
python3 -m pytest -q test_calc_examples.py
```

**You should see:**

```text
hours_before             90.000
hours_after              37.500
hours_saved              52.500
hours_saved_real         45.341
```

The script checks the numbers in the example stories. There is no `out_*.txt` file for it. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. Then write the first line of your own project story.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Capstone: a policy assistant for a Singapore bank" in this edition.
:::

The strong answers come from **Mara**. She is an invented engineer, and so are her customers and her numbers. She built software for property managers for eight years. Copy the shape of her answers, never the content.

## What these rounds look like

These questions appear in almost every talk. The letters mean the same as in Chapter 4: A is the company, B is a candidate, C is a preparation site. "Relayed" means that I read it on FDE Prep, a site that collects reports.

| Where | What is reported |
|---|---|
| AWS, Singapore | One call of 67 minutes: 25 about the candidate's LLM project, 14 about the Leadership Principles (B) [S1] |
| Microsoft, US | Three interviews. About half of the time went to the candidate's own project (B, relayed) [S2] |
| OpenAI, UK | A phone screen about the most complex project and about customer work (B) [S3] |
| Palantir | About 15 to 20 minutes of behaviour questions inside each technical round (C) [S4] |
| Anthropic | One round about culture and behaviour (B) [S5] |

How sure are the questions? The collection for this book has 35 items about behaviour and values. Only 7 of them rest on a candidate's report. The other 28 come from preparation sites. So the topics are well known, but the exact words are not. That is why you prepare stories and not sentences.

## Eight stories cover almost everything

Do not prepare 40 answers. Prepare eight true stories that you know well. Then you choose the right one in the interview.

| Story | It must contain |
|---|---|
| 1. The big project | Real users, your own part, a hard decision, a number |
| 2. The unclear wish | What they asked for, what they really needed, how you found out |
| 3. The failure | Your own mistake, the damage, a change that stayed |
| 4. The disagreement | The other person's good argument, how it was decided |
| 5. The no | Who asked, why it was a bad idea, what you offered |
| 6. The change of mind | What you believed, what proved you wrong, what it cost |
| 7. The new ground | A field you did not know, or a problem that was nobody's job. You had to win people who did not report to you |
| 8. The hard moment | Feedback, a conflict or a value. Something you felt |

The next table is your map. Learn it, then replace the numbers with your own choice.

| Question | Main story | Second choice |
|---|---|---|
| Most complex project. Project from start to end | 1 | 2 |
| Unclear or changing requirements | 2 | 1 |
| Decision with little data | 2 | 6 |
| Failure, missed goal, bad deployment | 3 | 6 |
| Bad news to a customer | 3 | 2 |
| Disagreement, difficult person | 4 | 8 |
| No to a customer or an executive | 5 | 4 |
| Explained a trade-off, and the other person decided | 5 | 2 |
| Decision you took back, change of direction | 6 | 3 |
| Learned something fast, did more than your job | 7 | 2 |
| Led without being the boss, made others better | 7 | 4 |
| Hard feedback, conflict, values, safety against pressure | 8 | 5 |

How to find them: take 30 minutes and write down 20 real moments from the last five years. Think of angry people, wrong plans, late nights and thank-you messages. Then choose eight. Check your choice with these rules:

- At least three stories have a customer or a user from outside your team.
- At least two are about AI systems, if you have built any.
- At least two end badly or half badly.
- You are allowed to tell them. Remove names and secret numbers. Say "a large insurer", not the company name.

**You never had an outside customer?** Then use an inside one. Take another department that asked for something, had its own goals and could say no. Say who decided and who paid. In the AWS report such a customer counted. End users of the candidate's side project did not [S1]. Your own product with real users is still good for other questions.

Note after each interview which story you told to whom. The interviewers may compare notes, and the same story three times looks thin.

## The form of a story

The common form is called **STAR**: situation, task, action, result. Microsoft recommends it on its own page and adds a fifth part, reflection [S7]. In this book the fifth part is called learning.

```mermaid {caption="A story of two minutes. The longest part is what you did and why."}
flowchart LR
  A["Situation<br>20 s"] --> B["Task<br>10 s"]
  B --> C["Action<br>60 s"]
  C --> D["Result<br>20 s"]
  D --> E["Learning<br>10 s"]
```

**Say "I" for your part.** Use "we" for the team's goal and "I" for what you did. Test: replace each "we" with a name. If you cannot, you do not know who did it, and the interviewer will ask.

**Use numbers.** Give size, time, before and after. "It got faster" is weak. "From 6 minutes to 2.5" is strong. If you did not measure, say so and explain how you would measure today. Never invent a number.

**Show a decision and its price.** A story without a choice is only a report. "I chose A. B was also good. The price of A was three more weeks." This part shows your judgement.

**End with a habit.** "I learned that communication is important" says nothing. "Since then I count messages in and out in the first week of every project" shows a change.

## The project deep dive

In a **deep dive** the interviewer asks "why?" again and again about one project. The question before it is always similar: walk me through the most complex or important project you led.

*Reported: AWS, OpenAI, Microsoft and Cohere (B) [S1, S2, S3, S6]. Preparation sites list it for many others (C) [S12].*

### Choose the right project

Take a project with real users where you made decisions yourself. Something must have gone wrong. If you have an AI project with users, take it. The largest project is a bad choice if you only did a small part of it.

The answers below use Mara's project.

::: {.example title="Mara's project in five sentences (invented)"}
A property manager with 14,000 flats gets 900 repair messages a week. For each message, one of 22 clerks finds the flat, chooses the type of repair and creates a work order. This took 6 minutes. Mara built a system that prepares a draft, and the clerk only checks it. Now it takes 2.5 minutes.
:::

Your first answer should take about 90 seconds. Then stop and let them choose the direction.

::: {.strong title="walk me through your most complex project"}
"A property manager got 900 repair messages a week, and clerks typed each one into another system. I led the work with one more developer. I was responsible for the design, the tests and the talks with the customer. A language model reads the message and prepares the work order. Normal code looks for emergencies like gas or water. A clerk confirms almost every order.

The hardest part was not the model. It was the first version of the screen, which many clerks did not use. I will explain that if you like. Today 19 of 22 clerks use it, and it saves about 45 hours a week. I can go deeper into the design, the tests or the rollout. What is most interesting for you?"
:::

**Weak:** "We built an AI platform with a vector database, Kubernetes and several agents." This names tools. It has no user, no problem, no result and no "I".

### Draw it in two minutes

Practise until you can do it without thinking.

```mermaid {caption="Mara's drawing. Seven boxes are enough. A person decides before almost anything leaves the system."}
flowchart TD
  A["Message from<br>a tenant"] --> C["Model: flat,<br>problem, urgency"]
  A --> D["Rules: gas,<br>water, fire"]
  C --> E["Draft order"]
  D --> E
  E --> F["Clerk checks"]
  F -->|"confirmed"| G["Work order<br>system"]
  F -->|"corrected"| T["Test set"]
```

- Start with the user, not with the database.
- Follow one real case through the boxes while you talk.
- Write on the arrow what moves there: "draft", "corrected".
- Show where a person decides, and where outside data comes in.
- Say one number for size: "900 a week, so load is not the problem."

### The 25 follow-ups

Write your own answer to each question, two or three sentences. **R** means that a source lists this question or topic. Sources 1 and 10 are candidates, the others are preparation sites. Questions without R were made for this book.

#### Problem and value

| Question | A good answer contains |
|---|---|
| 1. What was the problem, in one sentence? | Who, how often, what it cost. No technology |
| 2. Who was the customer? How did you choose what to build first? (R) [S12] | A person's role, two other options, one reason |
| 3. What was your part? | Three things you did, one thing others did |
| 4. What were the numbers? How did you calculate them? (R) [S1] | The formula, said aloud. What was measured, what was estimated |
| 5. What would have happened without you? | An honest guess, not "everything would have failed" |

#### Design

| Question | A good answer contains |
|---|---|
| 6. Why this design? What did you give up? (R) [S1] | One rejected option and the price of your choice |
| 7. Why an LLM and not normal code? (R) [S1, S8] | A comparison on the same cases (see below) |
| 8. Why several model calls, not one big prompt? (R) [S1] | Easier tests and repairs, against more cost and time |
| 9. MCP or a plain tool call? Which cloud, and why? (R) [S1] | What you needed, not what is modern. See Chapter 8 |
| 10. Which data went to the model? Who allowed it? | The fields, the contract, the person who said yes |
| 11. What would you build differently today? | One concrete change and what taught you that |

#### Quality and failure

| Question | A good answer contains |
|---|---|
| 12. How did you evaluate it? (R) [S1, S9] | Number of cases, who labelled them, the baseline (the simple way you compare with) |
| 13. Is your test set large enough? How do you see that it is out of date? (R) [S1] | What the size can prove, and new real cases every month |
| 14. Does the confidence score mean anything? (R) [S1] | Of 100 answers with score 0.9, about 90 should be right. Did you count? |
| 15. Tell me about a deployment that went badly (R) [S10, S12] | Damage, cause, repair, and a check that stayed |
| 16. How did you notice it? | A monitor, or honestly: "a user called" |
| 17. What happens when the model is down? | A plan B that people can use at once |

#### Scale, cost and safety

| Question | A good answer contains |
|---|---|
| 18. What happens at 10 or 100 times the use? (R) [S9, S10] | The first thing that breaks, and the first change |
| 19. What does one case cost? | A rough sum per case and per week |
| 20. What can an attacker do with a message? | Hidden orders in the text (prompt injection, Chapter 13), and what the model may not do |
| 21. What does the system never do alone? | One hard limit, and the reason |

#### People and you

| Question | A good answer contains |
|---|---|
| 22. How did users adopt it? How long to production? (R) [S8] | Use in numbers over time, what you changed for users |
| 23. Who was against it? | Their reason in fair words, and what you did |
| 24. What was the most frustrating part? (R) [S8] | A real feeling and what you did with it |
| 25. What happened after you left the project? | Who owns it now, and what they can do alone |

Three of these need extra care, because the easy answer is wrong.

**Question 4: do not count people who do not use it.** Mara saves 3.5 minutes for each of 900 messages. That is 52.5 hours a week. But only 19 of 22 clerks use the tool. If every clerk gets the same number of messages, the real value is about 45 hours. She says 45.

**Question 13: a perfect result on a small test proves little.** Mara's system found all 31 emergencies in the test. Her answer: "31 of 31 does not mean 100%. The real miss rate could still be up to about 9%. So the model is not alone. Fixed rules look for gas, water and fire, and a clerk sees every message of this kind." Where does the 9% come from? A system that misses 9% still finds 31 of 31 in about 5 of 100 such tests. So your result does not rule it out. For a quick estimate use the rule of three from Chapter 9: 3 divided by 31 is about 10%.

**Question 18: often people break first, not servers.** Say 9,000 messages a week all come in office hours. Then the server gets about 4 a minute. That is easy. But checking them takes 375 hours a week. So at ten times the use, Mara's first change is not a bigger server. It is a safe way to let more easy cases pass without a check.

### Why did you use an LLM here?

*Reported: AWS (B) [S1], Anthropic (C) [S8].*

They want to see that you did not use AI because it is modern. Compare it with the simplest thing that could work.

::: {.strong title="why an LLM?"}
"I started without one. I wrote rules with keywords in one day. I tested them on 240 real messages that I had not used to build anything. They were right in 148 cases, so 62%. Tenants write 'the thing under the sink is crying'. No keyword finds that. The model was right in 221 of the same 240 cases, 92%, for about one cent per message. So the model reads the text. But I kept normal code where it is better: emergencies, the flat number and the check of the final form. If all messages came from a form with fixed fields, I would not use a model at all."
:::

**Weak:** "LLMs are the best tool for text." There is no baseline, no number and no limit. **They may ask next:** "What would make you remove the model again?"

### How did people start to use it?

*Reported: Anthropic (C) [S8].*

::: {.strong title="how did adoption go?"}
"Badly at first, and that was my decision. I had built a separate web page, because that was quick for me. After two weeks only 9 of 22 clerks used it. I sat next to four who did not. Their mail program is open all day. For each message they had to change the window, and then they lost their place in the list. I told my lead that my choice was wrong. It cost us three weeks of finished work. I moved the draft into the mail program, and in week six 19 of 22 used it. Now I test the place of a new tool with a paper drawing before I write code."
:::

This story also answers "Tell me about a decision you took back". One true story often has two uses.

**Weak:** "The users were resistant to change, so we did a training." It blames the users and shows no curiosity.

### A five-minute talk for a mixed room

One site describes four to five slides for OpenAI (C) [S13]. A Cohere candidate also presented a past system (B, relayed) [S6]. Plan for five minutes of talk and long questions.

| Minute | Content | For whom |
|---|---|---|
| 0:00 | The problem with one number and one real case | Everybody |
| 0:45 | The result first: before and after | Executives |
| 1:30 | The drawing. Follow one case through it | Engineers |
| 3:00 | One decision and its price. One failure and its repair | Everybody |
| 4:00 | What comes next. Then your question to the room | Everybody |

Write a full sentence as the title of each slide: "Clerks save 3.5 minutes per message". Explain each short form or remove it. Test the first minute on a friend who does not write code. Can they repeat the problem?

Be ready to change the audience. One OpenAI candidate for a similar job (Technical Deployment Lead) had prepared a talk for colleagues. Then the interviewer asked for it as if customer executives were in the room (B, relayed) [S11]. In that case, show less of the drawing, and talk about money, risk and the next decision.

### If your project was small

You do not need millions of users. Never make a number bigger than it was. Say the size first, then show what was hard.

- **Many kinds of cases:** 14 customers with 14 ways to write an address.
- **Expensive mistakes:** one lost message can mean a flat without heating.
- **Old systems:** no API, a file every night, no documentation.
- **People:** three departments with different wishes.
- **Rules:** a works council (it represents the employees), a data protection check, an audit.

::: say
"It was 900 messages a week, so load was never the hard part. The hard part was that a wrong answer can leave a family without heating. At 100 times the size I would change two things. I would put a queue in front of the model, and I would let more easy cases pass without a check."
:::

## The most repeated questions

Each part has a strong answer, a weak answer and possible follow-ups.

### Tell me about yourself

*Reported: AWS (B) [S1]. Preparation sites list it too (C) [S9, S13].*

They want a short map of you, and a reason to ask more. It is not your CV read aloud. Sixty seconds are enough.

::: {.strong title="tell me about yourself"}
"I am a backend engineer. For eight years I have built software for property managers. Last year I led a system that reads repair messages and prepares the work order. It saves our first customer about 45 hours a week. The best part for me was not the model. I sat next to the clerks and found out why they did not use my first version. Before that, I connected our product to the customers' accounting systems, so I know old systems without documentation. I want to do this kind of work every day, with harder problems. That is why this job is interesting for me."
:::

**Weak:** a list of employers and tools since university, three minutes long. The interviewer cannot see what matters.

**Next:** "What was wrong with the first version?" Put one open door like this into your answer. Then you know the next question.

### Why this job and not normal software engineering?

*Reported: OpenAI (B, weak: anonymous blog) [S10]. Several sites list it (C) [S9, S12].*

They want to know if you understand the daily work and will stay. So name the good side, the price, and proof that you tried it.

::: {.strong title="why forward deployed engineering?"}
"I like to see the person who uses my code. In a product team I met customers twice a year. In the repair project I was at the customer one day a week for three months, and those were my best days. I also know the price. The code is sometimes only good enough, I will travel, and I will have fewer quiet weeks for deep work. I would miss that a little. But a clerk who can go home on time gives me more energy than a cleaner design."
:::

**Weak:** "I am a people person and I like to travel." There is no proof. It also sounds as if you want to write less code.

**Next:** "Which part of the job will you like least?" Have a true answer.

### Why this company?

*Reported: Palantir (B) [S16]. Anthropic asks it in writing in its US application form (A, relayed) [S17]. Many sites list it for other companies (C) [S12].*

I cannot write your answer, because it must be yours. Use three parts:

1. **Product.** You have used it for something real. Say what worked and where it failed.
2. **Real use.** One customer story or one text from the company that you have read. Say what exactly you liked about it.
3. **One honest concern.** A real question that you still have. Ask it at the end.

::: {.strong title="the method with an invented company"}
"I used Quorvane's API on two weekends to read delivery notes. The fixed output format saved me a day of work. It was weak on handwriting: 11 of 40 notes were wrong. Second, I read your report about the harbour project. You published the failure rate and not only the success. I would like to work in a place that does this. One thing I am not sure about. Your engineers write special code for each customer. Who takes care of it after one year?"
:::

**Weak:** "You are the leader in AI and I want to have impact." Change the company name and the sentence still works. That is the test: if another name fits, the answer is too general.

For a written answer, look at the form for the wanted length. Anthropic's form says that good answers often have 200 to 400 words (A, relayed) [S17]. It also asks you to write the first draft yourself. After that you may improve it with Claude [S18].

### Unclear or changing requirements

*Reported: AWS (B) [S1], OpenAI (B, weak) [S10]. Two sites list it too (C) [S13, S27].*

They want to see how you turn fog into a first step. The key moment is how you found the real need.

::: {.strong title="unclear requirements"}
"This was one year earlier, with another customer. They asked for a chatbot that answers tenants faster. Before I designed anything, I asked to sit with two clerks for half a day. I saw that writing the answer was not slow. The waiting was. In about 40% of messages the flat or the photo was missing. Then the clerk wrote back and waited a day. So I proposed a short form first, and no chatbot. The sponsor, the manager who paid for it, was not happy. He had promised a chatbot to his boss. I showed him ten real messages, and he gave me three weeks. The share of incomplete messages fell from 40% to 15%. In week five their lawyer asked for a log of every change. I moved the pilot by one week and told them on the same day. Since then I ask to see the work before I talk about a solution."
:::

**Weak:** "I wrote down all requirements and got a signature." That moves the risk to the customer. It does not find the need.

**Next:** "What if he had insisted on the chatbot?" "Which question gave you the most?"

### A failure

*Reported: Amazon (B) [S15], Palantir and OpenAI (C) [S4, S13].*

They want to see if you own a mistake and if something changed. The mistake must be yours and it must have hurt.

::: {.strong title="tell me about a failure"}
"My import lost 140 messages in three days. The customer had changed how emails were forwarded. My code could not read the sender any more. It skipped the message and wrote one line into a log that nobody read. Two of the messages were urgent. We only learned it because a tenant called.

I had many tests for the model and none for the import. That was my mistake. I called the customer at once and sent a list of all 140. Two clerks and I worked through it until the evening. Then I built one simple check. Every hour it compares the number of messages in the mailbox with the number in our system. It has found two more problems since then, both within an hour. Today I build this check in the first week of every project."
:::

**Weak:** "I am a perfectionist, so I worked too much." This is not a failure, and everybody knows this trick. Also weak: a real failure where another person made the mistake.

**Next:** "How did the customer react?" "Why did nobody see the log?"

### Bad news for a customer

*Reported by one site without a company name (C) [S12].*

You can continue the failure story from another side. The full method and a role-play are in Chapter 16.

::: {.strong title="giving bad news"}
"I called the head of the office half an hour after we knew it. I did not know the cause yet. I said: 'We have lost messages since Monday. I know of 140. Two are urgent, and your team is calling these tenants now. I will call you again at four with the cause.'

She was angry, and she stopped the rollout in the second office for two weeks. I think that was fair. At four I called with the cause and with the new check. She said later that the first call was the reason why she did not end the project."
:::

**Weak:** "I waited until we had a solution, so that they would not worry." Then they hear it from a tenant first. Now you have two problems.

### A disagreement

*Reported: AWS (B) [S1] and one general guide (C) [S12], both about a disagreement with a customer. OpenAI (C) [S9].*

They want to know if you can be right without winning, and wrong without breaking. So give the other person a good argument.

::: {.strong title="a disagreement"}
"Our product lead wanted to give the tool to all 14 customers at once. I wanted to start with two. He had a good reason, because sales had already promised a date. We talked twice and did not agree. So I proposed to stop arguing and to look at data. I took 20 messages from each customer, 280 in total. For nine customers at least 17 of 20 drafts were right. For the other five it was 11 or fewer, because they use their own codes. We started with the nine and brought in the five some weeks later. He was right about the speed, and I was right about the risk. The first week was hard for support, and I helped there, because it was now also my decision."
:::

The last sentence matters. After a decision you support it, also when it was not your idea. Amazon has a name for this: "Have Backbone; Disagree and Commit" [S21].

Prepare a second version with a customer. In the AWS report the interviewers asked for a customer, and a disagreement with the candidate's own manager did not count [S1]. Mara would tell the next story there.

**Weak:** "I explained it again until they understood that I was right."

**Next:** "Tell me about a time when you lost the argument."

### No to a customer or an executive

*Reported: Salesforce (B, relayed) [S14], OpenAI in a near form (B, weak) [S10], Palantir (C) [S4].*

They want three things: the exact words, a reason that the other side can accept, and another way to the goal.

::: {.strong title="saying no"}
"The managing director wanted work orders to go out without a check. He said: 'It is right in 92% of cases. That is better than my people.' I said: 'I do not know. Nobody has counted that. Give me three days.' Two clerks worked through the same 240 test messages. The clerks alone were wrong in 14. The tool alone was wrong in 19. A clerk with the draft was wrong in 6.

So without the check he would get about 49 more wrong orders a week. If only half of them send a team for nothing, at 80 euros, that is almost 2,000 euros. The check takes 37.5 hours, so about 1,100 euros at 30 euros an hour.

I said: 'I will not switch the check off for everything. I will switch it off where we can show that it is safe.' We chose one group: broken lights in stairwells. After four weeks 118 of 118 drafts were right. That still allows two or three mistakes in 100, but there a mistake costs only one trip. So this group now runs alone. It is only 3% of all messages, and we test the next group now. He was not happy in the meeting. But he used the calculation later with his own board."
:::

**Weak:** "I told him that this is against best practice, and he understood." There is no number and no other way to the goal. A second trap: you count the mistakes of the tool, but not the mistakes of the people.

**The 49:** 19 minus 6 is 13 more mistakes in 240, times 900.

**Next:** "What were your exact words?" "What if he had said: do it anyway?" Your answer needs a limit. Mara: "I would ask my lead to join the talk. If they still want it, I need the risk in writing. For gas and water I would not do it at all."

### A trade-off for a non-technical person

*Reported: AWS, about a business customer who then decides (B) [S1]. OpenAI (B, weak) [S10]. A site lists it too (C) [S9].*

They want to see that you translate, and that you let the other person decide. Give two options in the words of their work, your own advice, and then the choice.

::: {.strong title="explaining a trade-off"}
"The head of the office had to choose between two models. I did not use words like latency or accuracy. I said: 'With the fast one, the draft is there in 2 seconds, but 14 of 100 drafts are wrong. With the slow one it takes 20 seconds, and 8 of 100 are wrong. A wrong draft costs your clerk some minutes and trust. I would take the slow one. What do you think?'

She asked: 'Does anybody wait for it?' I had not thought about that. A message is usually in the list for an hour before a clerk opens it. So the 20 seconds do not matter, and the emergency rules run at once anyway. She chose the slow one. It was her decision. I wrote it down, with a date when we look at it again."
:::

**Weak:** "I explained that model B has a higher F1 score but more latency, and she agreed with me." She did not decide anything.

**Next:** "What if she had chosen the other one?" Mara: "Then we use it, and after two weeks I show her the wrong drafts."

### A decision you took back

*Reported by one site without a company name (C) [S12].*

Use the web page story from above. Three points must be in it: what you believed, which fact changed your mind, and what it cost.

**Weak:** "We changed the framework because the new one was better." Nobody was wrong, so nobody learned anything.

### A new field, very fast

*Practice question. One site suggests it for Palantir, but nobody reports it.*

They want your method for learning, not your talent.

::: {.strong title="learning a new field"}
"I had to understand what an emergency is in a building. I had no idea. First I read 100 old messages and marked every word I did not know. Then I spent one day with the dispatcher who sends the repair teams. After that I wrote one page with 40 terms in my own words, and I asked her to correct it. 11 of them were wrong. For example, I thought that a broken lift can wait. She asked: 'And if someone in a wheelchair lives on the fifth floor?' That page became the base for our rules and tests. I do the same now with each new customer. I write it down in my words and let an expert correct it."
:::

**Weak:** "I am a fast learner. I watched some courses."

**Next:** "What did you still not understand after two weeks?"

### More than your job

*Reported for OpenAI by one site (C) [S13], and by another without a company [S27].*

They want ownership without a hero story. The best ending is that somebody else owns it now.

::: {.strong title="a problem that was nobody's job"}
"Every month the export to accounting failed. Two colleagues repaired it by hand, one day each. So we lost 16 hours a month, and it was in no team's plan. I asked my lead for four days and told him that my own feature would be four days later. I found two causes, repaired them and wrote tests. Then came the important part. I agreed with the platform lead that his team owns the export from now on. It has run for nine months without a repair."
:::

**Weak:** "I often work on weekends to help the team." Long hours are not ownership.

### Leading people when you are not their boss

*Preparation sites list it for Google (C) [S29] and, as a general leadership question, for OpenAI (C) [S13].*

This is daily work for an FDE. The customer's team never reports to you. They want to see how you win people: with proof, help and credit, not with a title.

::: {.strong title="leading without a title"}
"Four teams in our company built features with language models. No team had tests for them, and I was nobody's lead. In the weekly meeting I showed one of my own failures that a test would have found. Then I offered one hour to each team. We wrote down 20 real cases together, and they kept them. After a month a developer from another team presented his results, not mine. That helped more than anything I said. After three months, three of the four teams ran these tests before each release. The fourth had no time. I could not force them, so I asked their lead what would have to change. They started one quarter later."
:::

**Weak:** "I convinced everybody with good arguments." Who was not convinced, and what did you do then?

### Hard feedback that you got, and that you gave

*Reported for Anthropic (C) [S8].*

Can you hear something painful and change? Can you say something painful with respect?

::: {.strong title="feedback I got"}
"My lead told me: 'In customer calls you answer before the customer has finished.' That hurt, because I thought I was helpful. I asked for an example, and he had two. In the next call I counted, and I interrupted her four times in 30 minutes. So he was right. Now I write the question down first and wait three seconds. After six weeks I asked him again. He said it was better with customers, but not yet with colleagues. I am still working on that."
:::

::: {.strong title="feedback I gave"}
"A colleague promised dates to customers without asking us. Twice we worked late because of it. I was angry, so I waited one day. Then I told him alone: 'On Tuesday you promised the export for Friday. Nobody had checked it, and two people worked until ten. Can you say next time that you will confirm the date tomorrow?' First he defended himself. He said that we are too slow with answers. That was true. So we agreed that he gets an estimate from me within one day."
:::

The form for giving feedback is simple: the situation, what the person did, the effect, a wish. Do not talk about the character ("you are careless").

**Weak:** "My manager said that I should delegate more, because I do everything myself." This is praise with a mask.

### Something against your values

*Reported for Anthropic (C) [S8, S19].*

They want a real moment, not a principle. A small true case is better than a big invented one.

::: {.strong title="asked to build something I did not believe in"}
"A customer wanted a score for 'difficult tenants', made from the tone of their messages. I felt uncomfortable at once. People who write about mould are often angry, and they have a reason. With a score they could get worse service because of that. On the same day I told my lead that I did not want to build it, and why. Then I asked the customer what they needed. They wanted to call people early, before a problem grows. So I proposed a mark 'please call today'. It uses the problem and the waiting time, not the person. They took it. My lead supported me, so it was not a hard test. I believe I would also have said no without his support, but I cannot prove that."
:::

**Weak:** "I would never build anything unethical." It costs nothing to say this, and it is not a story.

If you never had such a case, say so: "I have not been in a strong case like this. The closest was ..." Then tell the small one. Do not invent. The follow-up questions go to feelings and details, and there an invention breaks.

### If you failed here in six months, why?

*Reported: OpenAI, for the similar job AI Deployment Engineer (B, relayed) [S11].*

They want to see that you know your weak side and that you watch it. Name a risk that is really yours, the early sign, and what you do then. Chapter 2 has one example. Here is another one.

::: {.strong title="the reason for a failure"}
"I would have stayed too long inside the first technical problem. I like to dig. The early sign is a week without one talk with a user in my calendar. So I plan these talks before I plan the code. There is also a reason that I cannot control alone. Without access to the customer's data I could lose two months. How do your teams handle that in the first weeks?"
:::

**Weak:** "I do not think that I would fail." Or a risk so big that they should not hire you.

### Three customers, and everything is urgent

*Preparation sites list two near questions: several priorities at once (C) [S13], and what you give up under a tight deadline (C) [S12]. The case below was made for this book.*

Customer A's system writes wrong data now. Customer B has a demo for the board tomorrow. At customer C a vice president has a new wish.

::: {.strong title="how do you prioritise?"}
"I ask one question for each: what happens if I do nothing today? At A the damage grows every hour. So A is first. I call them at once, and I stop the function that writes wrong data. That is maybe 30 minutes. The full repair comes later. B has a date that cannot move. I run the demo once and cut it down to the part that works. C gets a call today with a date for an answer, but no work yet. Then I write to all three what they get and when. I also tell my lead. A conflict between customers is not only my decision. If I am wrong about A, I will know it in one hour, and I change the order."
:::

**Weak:** "I work on all three in parallel and make a long day." Nobody gets anything finished, and nobody was told.

**Next:** "The deadline is too close. What do you cut, and what do you never cut?" Cut features, nice screens and rare cases. Never cut the way back to the old version, access rules, the test of the most important path, and the truth about the date.

### Three short questions

*Preparation sites list them for LangChain (leaving) [S30], OpenAI (five years) [S13] and Google (outside your job) [S29], all C.*

Two or three sentences each are enough. The examples are Mara's.

**Why are you leaving?** Say what you go to, not what you run away from. Give one true reason, and no bad word about your employer. "I have built this product for eight years, and the team can run it without me. I want to be with the customer every week. My company has no such job."

**Where do you want to be in five years?** Name a direction and not a title. It must fit this job. "I want to be the person who gets the unclear projects. I would like to know one industry really well, and to help younger engineers."

**What do you build or learn outside your job?** Choose one thing. Say what it taught you for this job and how much time it takes. "On two evenings a month I build a small tool that reads old letters. It taught me how often a model invents a date." If your project is a business, say clearly how you will keep your focus.

### What do you criticise about us?

*Reported for Anthropic (C) [S8].*

They want to see if you think for yourself and if you can say it with respect. You need a real point, not a hidden compliment. I cannot give you the opinion. Here is the form:

1. What you understand about their reason. Say it so well that they would agree.
2. The point that you doubt, with one fact.
3. What would change your mind.
4. What you would do about it in this job.

An example with the invented company Quorvane: "I understand why you release every month. The customers want it. But I read your release notes. Two changes in the last half year broke running systems. I doubt that monthly releases fit hospitals. If you show me that hospitals can stay on one version for a year, I am fine. In this job I would collect such cases and bring them to the product team."

**Weak:** "You are too modest about your success."

## Amazon's Leadership Principles

Amazon calls its written work rules **Leadership Principles**. There are 16 [S21]. Both AWS reports had such a question in the phone interview. In one of them this part took 14 of 67 minutes [S1, S15]. The names below are official. The explanation is mine. The last column shows which of the eight stories can fit.

| Principle | In plain words | Story |
|---|---|---|
| Customer Obsession | Begin with what the customer needs | 2 |
| Ownership | Care about the long term, also outside your team | 7 |
| Invent and Simplify | Find new ways and remove parts | 2 |
| Are Right, A Lot | Good judgement, and you look for proof against yourself | 6 |
| Learn and Be Curious | You never stop learning | 7 |
| Hire and Develop the Best | You make other people better | 7 |
| Insist on the Highest Standards | A problem is repaired so that it stays repaired | 3 |
| Think Big | A bold direction, not only the next step | 1 |
| Bias for Action | Decide fast when you can still go back | 5, 6 |
| Frugality | Reach more with less | 2 |
| Earn Trust | Listen, be open, name your own mistakes | 3 |
| Dive Deep | Know the details, doubt a number that feels wrong | 4 |
| Have Backbone; Disagree and Commit | Say your doubt, then support the decision | 4, 5 |
| Deliver Results | It is finished, on time, with quality | 1 |
| Strive to be Earth's Best Employer | A safe and fair place to work | 8 |
| Success and Scale Bring Broad Responsibility | Think about the effect on society | 8 |

In one AWS report the interviewers wanted an example with a business customer, inside or outside the company. An end user did not count. A disagreement with the candidate's own manager did not count either [S1].

Eight stories are a thin base for 16 principles. For Amazon, prepare four or five more, so that you do not repeat one. This is my advice, not Amazon's rule.

## The values round

Some companies have a strong **mission**, a goal that is bigger than money. They ask if you understand it, and if you think about it honestly. Three preparation sites call Anthropic's values round the stage where the most candidates fail. None shows a number (C) [S8, S19, S20]. A Palantir candidate reports the question about what drives you (B) [S16]. A Palantir text says that they look in your past for problems that you felt you must solve [S26].

### Read what they say, then think

Read the original page, not a summary. The third column is only a start.

| Company | Read | A question for yourself |
|---|---|---|
| Anthropic | Core views on AI safety [S22] and its seven values [S23] | It calls the risk very serious and still builds strong models. Does its reason convince you? |
| OpenAI | Charter [S24] | It promises to help another careful project that gets close to AGI first. How could that work in practice? |
| Google | AI Principles [S25] | The benefit should be clearly larger than the risks that one can foresee. Who should decide that? |
| Palantir | "Mission mode" text [S26] | It builds software for the armed forces of the US and its allies [S28]. Which customers would you work for, and which not? |
| Amazon | Leadership Principles [S21] | Which principle do you find hard to live by? |

**AGI** (artificial general intelligence) means highly independent AI systems that are better than people at most work that earns money. This is OpenAI's own definition in short form [S24].

Know one change at Google too. Until February 2025 its page had a list of uses that Google would not build, for example weapons. This list was removed [S32]. Form your own view before somebody asks.

One legal fact is easy to get wrong. Anthropic is a **public benefit corporation** [S23]. This is a normal company with owners, and it also has a public goal in its legal form. It is not a charity. A separate trust can elect a part of its board [S31].

### Your worksheet

Do this on paper, 30 minutes for each company.

| Step | Write down |
|---|---|
| 1. Their view | What they say, in three sentences of your own |
| 2. I agree | One point, and what in your own life makes you agree |
| 3. I doubt | One point, and which fact would change your mind |
| 4. My work | One moment at work that fits this topic |
| 5. My limits | Something you would not build, and why |
| 6. I do not know | One question where you honestly have no answer |

You may find out that you do not share the mission. That is a useful result. Do not play a role for years. Apply to another company or another team.

### Why trained answers fail

Two sites warn about smooth, practised answers in this round (C) [S8, S20]. The reason is easy to understand. The interviewer asks "What did you feel?" or "Who disagreed?" A text that you learned by heart has no more details inside. A memory has.

So train in another way. Remember five points for each story, not the sentences. Tell it three times, each time with a different first sentence. Ask a friend to interrupt you. If you hear a sentence that sounds like an advertisement, delete it.

### Talk about AI risk in a balanced way

*A comment on Blind, an anonymous forum for employees (relayed), and a preparation site name this topic [S13, S17].*

Two answers are weak: "It is all hype" and "It will end badly for sure". Both stop thinking. A balanced answer has four parts:

1. A benefit that you have really seen.
2. A risk that you have seen in your own work.
3. A larger risk, with how sure or unsure you are.
4. What you do about it in your daily work.

Mara's version, as an example of the form: "I have seen clerks go home on time because of this technology. I have also seen people click 'confirm' without reading after two weeks. That is my near worry. About the large risks, like systems that follow a wrong goal, I am less sure. I cannot judge the timing. But I think it is right to test for it before we know. In my work I put known mistakes into the queue and measure if people still find them."

### Name the feeling

Sites list the question how you felt in a conflict (C) [S19]. One adds: "And how do you feel about it now?" (C) [S20]. Many engineers answer with a fact. Practise this form: "I felt ... because ... So I ..."

| Instead of | Say what it was |
|---|---|
| "It was challenging" | "I was afraid that I would lose the customer" |
| "There was some friction" | "I was angry, and I did not say it" |
| "It was a learning experience" | "I was ashamed, because I had promised it" |
| "It worked out fine" | "I was relieved. I am still a little proud of that day" |

One feeling per story is enough. Do not add drama.

## Language help

If English is not your first language, slow and clear is better than fast. Chapter 16 has phrases for customer talks. These are for interviews.

| Situation | Sentence |
|---|---|
| Buy time | "Let me think for a moment. I want to choose the right example." |
| Two possible stories | "I have two examples. One with a customer, one with a colleague. Which is more useful?" |
| Check the question | "Do you mean a conflict about technology or between people?" |
| Long question | "I heard two questions. I start with the first one." |
| Correct a fact | "Let me correct that. It was 19 of 22, not 20." |
| Correct yourself in the middle | "I started in the wrong place. The important part is this." |
| Missing word | "I do not know the English word. It is the person who checks the accounts." |
| Lost the thread | "Sorry, I lost my thread. Can you repeat the last part of your question?" |
| Check the length | "That is the short version. Do you want more detail?" |
| You do not know | "I have not done that. This is how I would start." |

## Fifteen questions for them

At the end they ask: "Do you have questions?" Always have three. Choose questions whose answer would change your decision. The practical questions for the recruiter are in Chapter 4.

1. **The work.** What did the last FDE project look like in week one and in week ten?
2. Which project did not work, and what did you change after it?
3. How much code from a customer project goes back into the product?
4. Who decides that a customer wish is too special to build?
5. **The team.** Who helps me when I am stuck at a customer at eight in the evening?
6. What do your best engineers in this team do differently?
7. Why did the last person leave the team?
8. What would I have to show after six months, so that you say it was a good choice?
9. **Quality and customers.** How do you decide that a system is good enough to go live?
10. Tell me about a time when you told a customer not to use AI.
11. Who takes care of the system when the project ends?
12. How do you handle it when a customer wants to go faster than you think is safe?
13. **The company.** What do people inside the company disagree about at the moment?
14. What is the hardest part of this job that the job post does not say?
15. Is there anything in my answers that worries you? I would like to answer it now.

## Check yourself

1. Which five parts does a good story have, and which one is the longest?
   *Situation, task, action, result, learning. The action.*
2. Your test found 31 of 31 emergencies. Can you say "it finds all of them"?
   *No. The real miss rate could still be up to about 9%.*
3. Your tool saves 52.5 hours if all use it, but 3 of 22 people do not. What do you say?
   *About 45 hours, and you explain the assumption.*
4. How do you test if your "Why this company?" is too general?
   *Put another company name into it. If it still fits, it is too general.*
5. You never had a values conflict at work. What do you say?
   *The truth, and then the closest small case.*
6. A director says: "The tool is better than my people." What do you do first?
   *Count the mistakes of the people, on the same cases.*
7. Three customers are urgent. What is your first question for each?
   *What happens if I do nothing today?*

## Remember

- Eight true stories, one map, no learned sentences.
- "I" for your part. A number. A decision with its price. A habit at the end.
- Know one project so well that 25 follow-ups are easy.
- Say what you compared the model with. No baseline, no reason for an LLM.
- Give the other person a good argument in every conflict story.
- "Why this company": your own use, one real case, one honest question.
- In the values round: your own opinion, one doubt, one thing you do not know.
- Never invent a story, a number or a feeling.

## Sources

S1. Amazon AWS Forward Deployed Engineer interview experience, Singapore, PracHub (anonymous candidate, November 2026). https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read 23 Dec 2026)

S2. Microsoft interview reports, FDE Prep (passes on a Reddit post, April 2026). https://fdeprep.dev/companies/microsoft (read 23 Dec 2026)

S3. OpenAI Forward Deployed Engineer, candidate write-ups, Aced. https://www.aced.io/guides/openai-forward-deployed-engineer-interview/experiences (read 23 Dec 2026)

S4. Palantir Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/palantir-forward-deployed-engineer-interview (read 23 Dec 2026)

S5. Anthropic Forward Deployed Engineer interview review, Glassdoor (candidate, posted March 2026). https://www.glassdoor.ca/Interview/Anthropic-Interview-E8109027-RVW103221295.htm (read 23 Dec 2026)

S6. Cohere interview reports, FDE Prep (passes on a Glassdoor report, May 2026). https://fdeprep.dev/companies/cohere (read 23 Dec 2026)

S7. Interview tips, Microsoft Careers. https://careers.microsoft.com/v2/global/en/hiring-tips/interview-tips.html (read 23 Dec 2026)

S8. Anthropic Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read 23 Dec 2026)

S9. OpenAI Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/openai-forward-deployed-engineer-interview (read 23 Dec 2026)

S10. OpenAI Forward Deployed Engineer interview process, Gaijineer (anonymous blog in the first person, March 2026). https://gaijineer.co/openai-forward-deployed-engineer-interview-process (read 23 Dec 2026)

S11. OpenAI interview reports, FDE Prep (passes on candidate reports). https://fdeprep.dev/companies/openai (read 23 Dec 2026)

S12. Forward Deployed Engineer Interview: The Definitive 2026 Guide, Aced. https://www.aced.io/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde (read 23 Dec 2026)

S13. OpenAI Forward Deployed Engineer Interview, IGotAnOffer (prep site). https://igotanoffer.com/en/advice/openai-forward-deployed-engineer-interview (read 23 Dec 2026)

S14. Salesforce interview reports, FDE Prep (passes on candidate reports). https://fdeprep.dev/companies/salesforce (read 23 Dec 2026)

S15. Amazon Forward Deployed Engineer interview experience, Singapore L5, PracHub (anonymous candidate, November 2026). https://prachub.com/interview-experiences/amazon-forward-deployed-engineer-interview-experience-singapore-l5-screen-and-refund-workflow (read 23 Dec 2026)

S16. Palantir Forward Deployed Engineer interview reviews, Glassdoor (candidates, December 2026). https://www.glassdoor.com.au/Interview/Palantir-Technologies-Forward-Deployed-Engineer-Interview-Questions-EI_IE236375.0,21_KO22,47.htm (read 23 Dec 2026)

S17. Anthropic interview reports, FDE Prep (passes on the application form, the careers page and Blind posts). https://fdeprep.dev/companies/anthropic (read 23 Dec 2026)

S18. Guidance on candidates' AI usage, Anthropic (updated July 2025). https://www.anthropic.com/candidate-ai-guidance (read 23 Dec 2026)

S19. Anthropic interview guide, The Forward Deployed (prep site). https://www.theforwarddeployed.io/interviews/anthropic (read 23 Dec 2026)

S20. Anthropic interview questions, interviewing.io (about software engineers, not FDEs). https://interviewing.io/anthropic-interview-questions (read 23 Dec 2026)

S21. Leadership Principles, Amazon. https://www.aboutamazon.com/about-us/leadership-principles (read 23 Dec 2026)

S22. Core views on AI safety, Anthropic, March 2023. https://www.anthropic.com/news/core-views-on-ai-safety (read 23 Dec 2026)

S23. Company, Anthropic. https://www.anthropic.com/company (read 23 Dec 2026)

S24. OpenAI Charter. https://openai.com/charter/ (read 23 Dec 2026)

S25. AI Principles, Google. https://ai.google/principles/ (read 23 Dec 2026)

S26. Beyond Founder Mode: Mission Mode, Palantir Blog, October 2025. https://blog.palantir.com/beyond-founder-mode-mission-mode-b81bfa5a8d82 (read 23 Dec 2026)

S27. Forward deployed engineer interview questions, A10X (prep site). https://a10x.dev/blog/forward-deployed-engineer-interview-questions (read 23 Dec 2026)

S28. Defense, Palantir. https://www.palantir.com/offerings/defense/ (read 23 Dec 2026)

S29. Google Forward Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/google-forward-deployed-engineer-interview (read 23 Dec 2026)

S30. LangChain Deployed Engineer Interview, Aced (prep site). https://www.aced.io/guides/langchain-deployed-engineer-interview (read 23 Dec 2026)

S31. The Long-Term Benefit Trust, Anthropic, September 2023, changed November 2026. https://www.anthropic.com/news/the-long-term-benefit-trust (read 23 Dec 2026)

S32. Google removes pledge to not use AI for weapons from website, TechCrunch, 4 February 2025. https://techcrunch.com/2025/02/04/google-removes-pledge-to-not-use-ai-for-weapons-from-website/ (read 23 Dec 2026)
