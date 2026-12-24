# How to use this handbook

This handbook prepares you for forward deployed engineer interviews at any company. After this chapter you know what to read first, how to train, and how far you can trust each part.

::: {.added title="Start here"}
**In plain words:** This chapter is the map of the book. It tells you what to read first and how to train for each kind of round. Read it before anything else, so you do not lose weeks on the wrong topics.

**Time:** about 10 minutes to read and 30 minutes to practise.

**Do this now:** Take the self-test in this chapter. Write your score on paper, with today's date. Then pick one of the four study plans and put its first week in your calendar.

**If it goes wrong:** If you do not know an answer, that is fine. Mark it and move on. The self-test shows where to start. It does not judge you.

**Go further:** read "How to use this enhanced edition" and "Set up your laptop for the labs" in this edition.
:::

A **forward deployed engineer** (FDE) builds software together with one or a few customers, inside their systems, until it works for real users. The interviews test four skills. Can you code? Can you build with AI? Can you work inside a big company? Can you talk to customers? They also test you as a person: your projects, your failures and your reasons. This book trains all of it. It also has solved interview rounds and mock interviews.

## You do not have to read everything

The book is long, because it should answer your questions without other books. Do not read it from page one to the end. Use it like this:

1. Do the self-test below. It takes 30 minutes.
2. Choose a plan that fits your interview date.
3. Read the chapters in the order of the plan.
4. After each chapter, close the book and answer "Check yourself" aloud.
5. Train the real rounds from week one. Reading is not training.

::: key
You learn an interview by speaking and by writing code, not by reading. For each hour of reading, plan at least two hours of practice.
:::

## The self-test

Answer each question aloud in one or two minutes. Give yourself 0, 1 or 2 points. 0 means "I do not know". 1 means "I know a part". 2 means "I could explain it to an interviewer".

| Question | Chapter |
|---|---|
| 1. What does an FDE do that a software engineer does not? | 2 |
| 2. Why do long prompts cost more and answer slower? | 5 |
| 3. How do you get reliable JSON out of a model? | 6 |
| 4. How do you choose the chunk size for a document search? | 7 |
| 5. When is an agent the wrong choice? | 8 |
| 6. How do you prove that version B is better than version A? | 9 |
| 7. When do you fine-tune, and when not? | 10 |
| 8. A webhook arrives twice. What must your code do? | 11 |
| 9. Why should an AI agent act with the rights of the user? | 12 |
| 10. What is prompt injection, and why does a better prompt not solve it? | 13 |
| 11. A customer says "the model is getting worse". What do you do first? | 14 |
| 12. A customer says "we want AI". What are your first five questions? | 15 |
| 13. How do you tell a CTO that you will be three weeks late? | 16 |
| 14. Build a rate limiter for each user and for everybody. | 19 |
| 15. Find the k largest values in a stream. | 19b |
| 16. Write a client for an API that fails sometimes. | 20 |
| 17. Add tool calls to a chat loop, with errors and a step limit. | 21 |
| 18. Which customers returned more than 30% of their orders last quarter? | 22 |
| 19. How would you make ambulances arrive faster? | 23 |
| 20. Design a refund agent for a shop, from the first idea to production. | 24 |

Add your points.

- **0 to 15:** Take the eight-week plan. It starts with the role and the AI basics.
- **16 to 28:** Take the four-week plan. Read the chapters of your zeros in week 1 and week 2, before the other chapters.
- **29 to 40:** Take the two-week plan. Go directly to the solved rounds and the mock interviews.

These limits are our own suggestion, not a test result. A zero in a round that your company really uses is more important than the sum.

The self-test cannot score your own stories. Every loop asks for them, so every plan contains Chapter 26.

## Four study plans

The plans assume about 90 minutes on a workday and three hours on each weekend day. That is 13.5 hours a week. Reading takes 1 to 4 of these hours, if you need about 2.5 minutes for a page. The rest is practice.

### Eight weeks

| Week | Read | Practise |
|---|---|---|
| 1 | Chapters 2, 3, 4 and 5 | Your 60-second introduction. A first list of your eight stories (Chapter 26). Chapter 19: the method and Problem 1 |
| 2 | Chapters 6 and 7 | Build the small RAG from Chapter 7 yourself |
| 3 | Chapters 8 and 9 | Write the agent loop from memory. Build a test set of 30 cases |
| 4 | Chapters 10 and 11 | Chapter 19, Problems 2 to 4 with a clock. Chapter 22, Problems 1 to 8 |
| 5 | Chapters 12, 13 and 14 | Chapter 19b: Patterns 1, 2, 3, 6, 9 and 11 |
| 6 | Chapters 15 and 16 | Role-plays aloud. Chapter 23, two cases. Chapter 21, Problems 1 to 4 |
| 7 | Chapters 24 and 26 | Two system design cases. Finish your eight stories. Chapter 20, Problems 3 and 6 |
| 8 | Chapter 27 for your company. Chapter 25 if you get a take-home | Mock interviews in Chapter 29. Red questions in Chapter 28. Cheat sheets in Appendix A |

If your company has an algorithm round, do the full ten-day plan of Chapter 19b in place of the six patterns. Start it in week 3 and give it 90 minutes on ten days. Chapter 4 tells you which companies use this round.

### Four weeks

| Week | Read | Practise |
|---|---|---|
| 1 | Chapters 4, 15 and 26 | Eight stories. One coding task a day from Chapter 19 |
| 2 | Chapters 7, 8 and 9 | Chapter 21, Problems 1 to 4 |
| 3 | Chapters 16, 23 and 24 | Three cases aloud. Chapter 19b: Patterns 1, 2, 3, 6, 9 and 11 |
| 4 | Chapter 27, Appendix A | Four mock interviews from Chapter 29. Your red questions in Chapter 28 |

### Two weeks

This plan needs about two hours a day. On day one, read Chapter 4 and the guide for your company in Chapter 27. Then follow the two-week plan in Chapter 29: one mock interview every second day. On the days between, train the round with your lowest score. Each evening, do 15 questions from Chapter 28.

If evaluation or RAG is one of your zeros, read Chapter 9 or Chapter 7 in the first week. Chapter 4 shows that the evaluation question is one of the most reported.

### Three days

Ask the recruiter which round comes next and which tools are allowed. Read only the chapter for that round, the guide for your company in Chapter 27, and the matching sheet in Appendix A. Sleep enough.

## Which chapter for which round

| Your next round | Main chapters | Also useful |
|---|---|---|
| Recruiter call | Chapters 26 and 27 | Chapter 4 |
| Hiring manager | Chapter 26 | Chapters 2 and 18 |
| Coding in stages | Chapter 19 | Chapter 20 |
| Algorithm problem | Chapter 19b | Chapter 19 |
| Debugging or code review | Chapter 20 | Chapter 21 |
| AI coding | Chapter 21 | Chapters 6 and 8 |
| Learning something new, live | Chapter 19b | Chapter 20 |
| SQL or data | Chapter 22 | Chapter 11 |
| AI knowledge questions | Chapters 5 to 10 | Chapter 28 |
| System or agent design | Chapter 24 | Chapters 7 to 14 |
| Decomposition case | Chapter 23 | Chapters 15 and 17 |
| Customer role-play | Chapter 16 | Chapter 15 |
| Take-home project | Chapter 25 | Chapters 9 and 13 |
| Values | Chapter 26 | Chapter 27 |

## How far you can trust this book

A study book should have no mistakes. No book can promise that. This is what was done to come close.

- **Sources.** Facts that can change have a small number. It leads to the Sources list at the end of the chapter. Almost all sources were read on 23 December 2026. Some pages came to us as stored copies, and a few of these were up to two months old.
- **Code.** Almost all code in this book comes from files that were run with automatic tests. A few listings could not run here: calls to real model APIs, prompts, and files for Terraform and Kubernetes. They were checked against the documentation or the software library, and the text says so. No real model was called, because that needs paid keys. Where a fake model was used, the text says so.
- **Second reader.** This book was written by an AI model. A second AI model, which had not written the chapter, checked each chapter. It opened a part of the sources, calculated the numbers again and attacked the code. The mistakes that it found were corrected. Then it read the changed parts again. It could not open every source, and both models can make the same mistake. So this lowers the risk, but does not remove it.
- **Invented examples.** Customers, people and numbers in cases are invented, and the text says so. Real customer projects are in Chapter 18. Other real facts have a source number.

::: warn
Prices, model names, laws and interview steps change fast. Before an interview, open the source again for anything you want to say as a fact.
:::

### Reported or made for this book

Interview questions have two kinds of boxes.

- **Reported question** means that a source on the internet lists it. About 4 of 10 come from a candidate who was there. About 6 of 10 come only from preparation websites or the press. The text tells you which.
- **Practice question** means that it was made for this book.

Companies publish almost no real questions. So no book can tell you what you will be asked. Learn the method, not the answer.

## How to train each kind of round

**Coding.** Use an empty file and a clock. Do not look at the solution before 30 minutes have passed. Then compare. Do the same problem again after three days.

**Cases and design.** Stand up and speak. Use paper or a whiteboard. Record yourself on your phone. Listen for long silence, and for answers that start before you asked a question. Chapter 4 has a plan for one training hour.

**Role-play.** Ask a friend to be the angry customer. If nobody has time, let an AI assistant play the role with the text from Chapter 29.

**Stories.** Write only key words, never full sentences. If you learn sentences by heart, you sound like a recording.

**Questions.** Use Chapter 28 with three colours. Green means you can say it now. Yellow means you need a hint. Red means you must read the chapter again. Repeat red after one day, yellow after three days, green after one week.

::: say
"I do not know this for sure. I would check it like this: ..." This is a strong sentence in every round. An FDE often enters an unknown system, and good interviewers want to see how you find out.
:::

## Check yourself

1. What do FDE interviews test? **Answer:** four skills (coding, building with AI, working inside a big company, talking to customers) and your own stories.
2. What is the difference between a reported and a practice question? **Answer:** a source lists the first. The second was made for this book.
3. Which chapter do you open when the next round is a decomposition case? **Answer:** the chapter with the decomposition cases, and before it the chapter on discovery and scoping.
4. What do you do with a fact from this book before you use it in an interview? **Answer:** open the source again, if it is something that can change.

## Remember

- Do the self-test, choose one plan and start with practice in the first week.
- Speak your answers aloud. Reading feels like learning, but it is not enough.
- Train the round that comes next, not the round that you like.
- Learn methods. Nobody can give you the real questions.
- Check prices, laws and company facts again before you use them.
