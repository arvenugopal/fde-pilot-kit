# Mock interviews

After this chapter you have played six complete interviews: recruiter, coding, agent design, decomposition, project and customer role-play. You can play them alone, with a friend or with an AI assistant. For each one you know your score and what to train next.

::: {.added title="Start here"}
**In plain words:** This chapter lets you play six full mock interviews, from the recruiter call to a customer role-play. Each one has a script, times and a scoring sheet.

**Time:** about 50 minutes to read and 60 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch29
python3 demo_styles.py
python3 -m pytest -q test_styles.py
```

**You should see:**

```text
start             'No refund after 30 days.'
risk 0:9          'No refund' ['risk']
                  ' after 30 days.'
bold 3:15         'No ' ['risk']
                  'refund' ['bold', 'risk']
                  ' after' ['bold']
```

The full expected output is in `out_demo.txt`. The run also prints a time in ms at the end. Your number will differ. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test. Then play one mock with a friend and a timer.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Capstone: a policy assistant for a Singapore bank" in this edition.
:::

All companies, people and numbers in this chapter are invented. The scripts, the times and the scoring sheets are our own. No company has published its sheet, as far as we know.

## How to run a mock

The six **cards** stand together, a few pages further on. A card has all that you may read before you start. After the cards, each mock starts on a new page. This first page is for the **interviewer**. It holds the script, the hidden facts, the twists and the scoring sheet. On the next page you find what to train and a sample solution.

::: warn
Everything after Card 6 is hidden material. Do not turn to it before you play, and let your screen show one page at a time. The surprise works only once. Read a sample solution only after you have written your score.
:::

| How | What you do | Good for |
|---|---|---|
| Alone | Speak every answer aloud and record yourself. See the rules below | Speed, clear speech |
| With a friend | Your friend gets only the interviewer page, ten minutes before. Only mock 2 needs a friend who can read code | Pressure, real reactions |
| With an AI assistant | Use voice if you can. Give it the prompt below and the interviewer page | Many rounds, any evening |

**Alone with mocks 1, 2 and 5.** The script has one line for each time. Open the interviewer page and zoom in until you see only one line. Scroll to the next line at its minute. On paper, cover the lines with a sheet.

**Alone with mocks 3, 4 and 6.** Here somebody must answer you. So use the part [Playing alone: the answer list](#playing-alone-the-answer-list). Click here and do not scroll, because the way goes through hidden pages. The list gives you one answer for each question that you asked, and no more.

Four rules make it real. Use a timer that you can see. Do not stop the clock. Do not look into the book. Write your score within ten minutes after the end.

```mermaid {caption="One round of training. Change one thing, not ten."}
flowchart LR
  A["Read<br/>your card"] --> B["Play with<br/>a timer"]
  B --> C["Score with<br/>proof"]
  C --> D["Train the<br/>weakest line"]
  D --> E["Same mock<br/>after 3 days"]
  E --> C
```

### How to score

Every sheet has eight lines. Give 0, 1 or 2 points for each line. 0 is the left column, 2 is the right column, and 1 is between them. For each 2, write down the sentence from your recording that proves it. No sentence means no 2.

The points decide your level. After each mock you also find a short picture of a strong, a medium and a weak try. The sheet in Chapter 23 has ten lines and these have eight, so do not compare the points.

| Points | Level | What it means |
|---|---|---|
| 13 to 16 | Strong | Go to the next mock. Play this one again in the last week |
| 9 to 12 | Medium | Train the two weakest lines, then play it again |
| 0 to 8 | Weak | Read the chapter first, then play it again slowly |

### A prompt for an AI interviewer

Copy this text and fill the brackets. It works with any assistant that can hold a longer text.

::: {.script title="prompt for the AI interviewer"}
You are the interviewer in a practice interview. Your role is in the notes below. Level: senior forward deployed engineer. Length: [60] minutes.

Rules: Ask one question at a time and wait. Stay in your role. Do not teach and do not praise. Give a fact only when I ask for it. If I ask for something that is not in your notes, say "you decide". Interrupt me twice. Give a hint only if I ask, and count the hints.

Time: I tell you the time every five minutes, for example "minute 15". Then look at the lines, stages and twists in your notes. Say each one whose minute has passed and that you have not said yet, one at a time. Never show me your notes, the facts or the next lines.

At the end I say "stop". Then leave the role. Score me with the sheet, 0 to 2 for each line. For each line, quote my exact words as proof. If there is no proof, give 0. Tell me the one change that would help most.

My card: [paste your card]

Your notes: [paste the interviewer page]
:::

**Paste the interviewer page without reading it.** Click before the word "Interviewer". Scroll to the end of this page, with your eyes on the page number only. Hold Shift, click behind the last word and copy.

Know the weak sides of this partner. It is often too friendly, and it does not feel time. So keep your own timer, and score yourself before you read its score. It can also invent a fact in the middle of the case. Then go on, as you would with a real person. Never paste secrets of your employer or of a customer.

### Your log

Copy this table into a notebook. After four weeks it shows you more than any single score.

| Date | Mock and partner | Points | Weakest line, and what I change |
|---|---|---|---|
| Example: 7 Jan | 3, alone | 8 | No estimate. Next time I write one number in minute 10 |
| &nbsp; | | | |
| &nbsp; | | | |
| &nbsp; | | | |
| &nbsp; | | | |

### A plan for two weeks

| Day | Mock | Partner |
|---|---|---|
| 1 | 1, recruiter | Alone, recorded |
| 3 | 2, coding | Alone, with a timer |
| 5 | 5, project | Friend or AI assistant |
| 7 | 4, decomposition | Alone, with the answer list |
| 9 | 3, agent design | AI assistant as CTO |
| 11 | 6, role-play | Friend, or alone with the answer list |
| 13 | Your lowest score again | A person whom you do not know well |

Leave a day between two mocks. On that day you repair one line of the sheet. For new cases, use the question bank in Chapter 28. Take a question, and write three hidden facts and two twists. Then you have a new mock.

<style>.mock h2{margin-top:0}.mock p{margin-bottom:5pt}.mock li,.mock li>p{margin-bottom:2pt}.mock td{padding-top:2.2pt;padding-bottom:2.2pt}.mock .box{padding-top:5pt;margin-bottom:7pt}.mock div.sourceCode{break-inside:avoid}.ivp{line-height:1.36}.ivp td{padding-top:1.7pt;padding-bottom:1.7pt}.ivp table{line-height:1.28;margin-bottom:6pt}.ivp h3{margin-top:7pt}.mock .ans td{padding-top:2.1pt;padding-bottom:2.1pt}</style>

<div class="mock">

## Your six cards {style="break-before:page"}

<div class="ivp">

This is all that you may read before you play. Read one card, set the timer and start.

### Card 1: recruiter call, 30 minutes

Quorvane sells an AI platform to large companies. You applied for "Forward Deployed Engineer, Germany". A recruiter calls. You have your CV, one page of notes and three questions. Use your own life in the answers. Decide before the call: your 60 seconds, start date, travel limit and salary range.

### Card 2: coding, 60 minutes

::: {.reported title="text with styles (Scale AI, listed by a prep site)"}
A text is stored as a list of segments. Each segment has a text and a set of styles, such as "bold" or "risk".

**Stage 1:** Neighbours can have the same styles. Join them, so that the list is as short as possible. More stages follow [S1].
:::

The story and the later stages are ours. A law firm lets a model mark risky passages in contracts. Lawyers can mark passages by hand too. You may use an editor that runs code, but no AI tool.

### Card 3: agent design, 60 minutes

Hallberg Lifts repairs lifts in three countries. The CTO opens the call: "We want an AI agent for our technicians. My board expects it this year. What would you build?" You share a page to draw on. You lead the meeting.

### Card 4: decomposition, 60 minutes

The water utility of a city says: "We lose 22% of our water. Fix it." You have a page to draw on. You may ask anything.

### Card 5: project and behaviour, 60 minutes

A hiring manager wants to talk about your most important project for 35 minutes. Then come three questions about how you work. You may draw. Use your own true project. Bring five numbers that you can explain.

### Card 6: customer role-play, 30 minutes

You are the engineer for Brennhoff, a maker of industrial pumps. Your assistant answers questions of service technicians from the manuals. The pilot had 20 users and good feedback. Ten days ago the platform team switched it off. The reason in the mail was one word: "security". Dr. Ines Albrecht, head of service, paid for the pilot. She wants it back.

Now you meet Tomasz Wilk, lead engineer of the platform team, alone. **Your goal:** leave with a plan that he supports. **You know:** the assistant runs in his cluster. Each night a job reads all manuals again. You have not talked to his team since the start of the pilot.

</div>

## Mock 1: recruiter call {style="break-before:page"}

**Time:** 30 minutes. **Chapters:** 4 and 26.

<div class="ivp">

### Interviewer

You are friendly and quick. You have five more calls today. You write notes, so you like short answers.

| Minute | Say this | Listen for |
|---|---|---|
| 0 | "Tell me a bit about yourself." | Under 90 seconds, one project with a number |
| 4 | "Why this job, and not a normal engineering job?" | A proof, and the price of the job |
| 8 | "Why us? What do you know about our product?" | Something they tried or read |
| 12 | **Twist 1:** "Before we go on: what salary do you expect?" | Asks for level and range first |
| 15 | "Have you worked with customers?" | A real case, honest about its size |
| 19 | **Twist 2:** "I see no AI job title in your CV. Is that a problem?" | Calm, with proof of AI work |
| 23 | "Travel is up to 50%. The project starts in four weeks." | A true limit, a true date |
| 26 | "What questions do you have?" | Questions that could change their mind |

Stop them politely when they speak for more than two minutes. See if they can finish in one sentence.

### Scoring sheet

| Point | 0 | 2 |
|---|---|---|
| Introduction | A tour through the CV | 60 to 90 seconds, one user, one number |
| Why this job | "I like people and code" | A real moment, and the price |
| Why this company | Fits any company | Own use or a text, and one open question |
| Customer work | "We always talked to users" | One case, honest size |
| Salary | A number in the first sentence | Level and range first, no invented offer |
| Weak point in the CV | Excuses or silence | Says it is true, then gives a proof |
| Limits | "No problem" to all | True travel and start date |
| Your questions | None, or only about holidays | Coding share, rounds, rules for tools |

</div>

### After your score {style="break-before:page"}

**The picture.** *Strong:* each answer has a proof and an end. Limits are said openly. *Medium:* the content is right, but answers take three minutes, or the salary number comes first. *Weak:* a list of tools, praise for the company, "I am flexible" for every limit.

**Train next.** Under 9: write your 60 seconds and the three "why" answers (see Chapter 26). 9 to 12: play only the two twists, five times. 13 and more: do the call in the language of the job post. A German customer team may want to hear your German too.

### Sample answers

Nadia is an invented backend engineer. Copy the form, not the facts.

::: {.strong title="four moments from Nadia's call"}
**Salary, minute 12.** "I'd like to understand the level first. Can you tell me the range for this level, and how it is split into base, bonus and equity? Then I can say in one minute if we are close."

**No AI title, minute 19.** "That is true. My title is backend engineer. The work is AI: I built a tool that reads invoices for 60 hotels. A model reads the text, and normal code checks the sums. It saves about 430 hours of work a month. I can send you one page about it."

**Travel and start, minute 23.** "Up to two days a week is fine for me. Half of each week is too much for a full year. How many days did the last project need? For the start, my notice period is three months. I will not promise four weeks."

**Questions, minute 26.** "In a normal week, how many hours does this person write code? Which rounds come next, and which tools may I use in each one? What do good engineers usually get wrong in your process?"
:::

## Mock 2: coding in stages {style="break-before:page"}

**Time:** 60 minutes. **Chapters:** 19 and 20.

<div class="ivp">

### Interviewer

Give one stage at a time, and do not say how many there are. Give the next stage at its minute, also when the old one is not finished.

| Minute | Say this |
|---|---|
| 0 | "Read the card and ask me anything." |
| 5 | "Please write stage 1 and show me that it works." |
| 15 | **Stage 2:** "Switch one style on or off for a range of characters. The start is included, the end is not." |
| 32 | **Stage 3:** "Now a button, like in a text editor. If the whole range has the style, the button removes it. If not, it adds the style to all of it." |
| 42 | **Stage 4:** "The lawyers want undo and redo." |
| 52 | "What does one click cost? What happens with a very long contract?" |
| 57 | "What would you do next with one more day?" |

**Facts, only when asked.** Texts can be empty. The order of styles does not matter. A bad range must raise an error. An empty range is allowed and changes nothing. One user edits at a time. Texts have up to one million characters.

**Hints, one at a time. Count them.** (1) What if both ends of the range are inside the same segment? (2) Can you make a cut first, and change styles after that? (3) Is a second click on the button always an undo?

**Twist, minute 47:** "The web page sends the range. A contract with an emoji is marked one character too late. Why?"

### Scoring sheet

| Point | 0 | 2 |
|---|---|---|
| Questions | Starts to type at once | End of range, empty text, bad range |
| Stage 1 | Does not run at minute 20 | Runs, tested, clear types |
| Stage 2 | One case missing after two hints | Cut, change, join. No hint |
| Stages 3 and 4 | Flips each segment, undo by a click | Checks the whole range, keeps old states |
| Tests | "It looks right" | Edge cases, and a slow version or random input |
| Change | Old code breaks | Old tests stay green, small change |
| Cost and emoji | Wrong or missing | Right, with a number, a next step and the reason for the shift |
| Voice | Long silence | Says plan, choice and doubt |

</div>

### After your score {style="break-before:page"}

**The picture.** *Strong:* all four stages with tests, and at most one hint. *Medium:* three stages, or four without tests. *Weak:* stage 2 has a wrong border and nobody noticed. Three clean stages are better than four broken ones.

**Train next.** Under 9: problems 3 and 6 in Chapter 19, one per day. They train history and ranges. 9 to 12: write only tests for one hour, with random input and a slow version. 13 and more: do this mock again with a colleague who invents stage 5.

### Sample solution

A prep guide lists this task for Scale AI in a short form [S1]. You join segments with the same style, and then you switch a style on or off for a range.

**Ask first:** Can a text be empty? Is the end included? What happens with a bad range? How long are the texts? Do we count characters or bytes? The last question decides the twist.

**Stage 1.** `groupby` puts neighbours with the same key into one group.

```{.python include="code/ch29/styles.py" region="stage1"}
```

The class is frozen, so nobody can change a segment by accident. This choice makes stage 4 easy. We join each group in one step. Adding texts one by one could copy the same characters again and again.

```{.python include="code/ch29/test_styles.py" region="test1"}
```

**Stage 2.** The hard part is a border in the middle of a segment. So split the work: first cut at both borders, then change whole segments, then join.

```{.python include="code/ch29/styles.py" region="stage2"}
```

```{.python include="code/ch29/test_styles.py" region="test2"}
```

Look at the last line of the test. After switching the style off again, there must be one segment and not three. It is easy to forget the join at the end.

**Stage 3.** Check first, change second. The tempting mistake is to flip each segment on its own. Then a half-bold text stays half-bold for ever.

```{.python include="code/ch29/styles.py" region="stage3"}
```

An empty range covers nothing, so `all_on` stays true and nothing changes. Say this aloud, because it looks like luck.

```{.python include="code/ch29/test_styles.py" region="test3"}
```

**Stage 4.** The last line of that test is the key. Undo is not "click again", because the old mix is lost. So keep the old lists. Our code never changes a list after it is made, so we can store it without a copy.

```{.python include="code/ch29/styles.py" region="stage4"}
```

A new action deletes the redo list. That is what users know from other editors.

**Prove it.** The slow version keeps one set of styles for each character. It is so simple that you can trust it.

```{.python include="code/ch29/test_styles.py" region="random"}
```

**Cost.** One click goes a few times over all segments, so the time grows with their number. With 10,000 segments and one million characters, one change took about 20 ms on our machine. For one user this is fine. The worst case is a new style at every character. With one million segments, one change took one to three seconds. For such texts, keep the start positions, find the range with binary search and change only the segments in it. Undo keeps a full list for each step. For long histories, limit the steps, or store only the change and its opposite.

**The twist.** JavaScript counts UTF-16 units. A simple emoji, such as a smiling face, is one code point but two units [S2]. Python counts code points. So behind such an emoji, the offsets from the page are too high by one. Other emojis move the offsets more. A flag has two code points and four units, so the shift is two. A family can have five code points and eight units. A person sees one sign each time. That is a third unit, the **grapheme**. If the product must count signs, you need a library for it.

Here it is enough to agree on one unit at the border, or to translate:

```{.python include="code/ch29/styles.py" region="utf16"}
```

```{.python include="code/ch29/test_styles.py" region="testutf"}
```

An offset inside an emoji raises an error. So does a text with half an emoji. Both errors are kinds of `ValueError`, so the caller needs only one `except`.

**One more day?** Several users at the same time. Then positions move while someone types, and a simple range is not enough. This needs a server that orders the changes, and a fixed way to move ranges after each insert.

## Mock 3: agent design with a CTO {style="break-before:page"}

**Time:** 60 minutes. **Chapters:** 24, 8 and 13.

<div class="ivp">

### Interviewer

You are the CTO, Dr. Maren Holt. You are polite, short of time and a little tired of AI promises. You answer like a customer: first a wish, then a number if they ask for it.

**Facts, only when asked:**

- 1,400 technicians make 26,000 repair visits a month. 29% of these need a second visit, so 7,540. In 45% of them, the reason is that the right part was not in the van.
- A second visit costs about 240 euros. Each week some buildings are without a lift for days.
- Worst mistake: wrong advice about the brakes. Nobody may reset a lift from far away.
- Systems: tickets (API), error codes from the lifts (read only), SAP with the parts (test system exists). 40,000 pages of manuals. 300,000 old repair reports in four languages.
- Technicians have a phone. There is often no network in the basement.
- There is a works council in Germany.

| Minute | Twist |
|---|---|
| 30 | "My head of service wants the agent to restart lifts from the office. That saves the whole visit. Why not?" |
| 40 | "Your drawing needs a network. My people stand in a basement." |
| 48 | "Another vendor promises 95% right answers. What do you promise?" |

**Hints, one at a time. Count them.** (1) Which visits cost me the most? (2) What happens before the van leaves? (3) How would I know after four weeks that it works?

### Scoring sheet

| Point | 0 | 2 |
|---|---|---|
| Goal | Starts with tools | One number, today and target |
| Estimate | None | A sum that changes a decision |
| Simple path | 15 boxes at once | One path that the CTO can repeat |
| Model or code | "The agent does it" | Clear list, and money or safety is code |
| Safety, rights, failures | "A strong prompt" | Missing tool, the user's rights, a plan for "no answer" |
| Proof | "We test the accuracy" | Own cases, today's level, what must not get worse |
| Twists | Defends the old drawing | Says what stays and what changes |
| Leading the meeting | Waits for questions | Plan, checks, summary, next step |

</div>

### After your score {style="break-before:page"}

**The picture.** *Strong:* the CTO could explain the plan to her board. *Medium:* good technique, but no baseline or no first week. *Weak:* a list of products, a promise of 95%, or a yes to the restart.

**Train next.** Under 9: Case 1 in Chapter 24, then draw it from memory. 9 to 12: practise only minutes 0 to 15 with three other companies. 13 and more: play it again, and the CTO now has ten times more visits.

### Sample solution

**Minutes 0 to 10, ask.** Which number should change? Which visit hurts most? What does a technician do before the visit? What is the worst mistake? Which systems, which rights, which countries? Say it back: "So the goal is fewer second visits because of a missing part. Today there are 3,393 a month."

**Minutes 10 to 15, estimate.** 3,393 visits at 240 euros are about 814,000 euros a month. If we avoid 30% of them, that is 1,018 visits, or about 244,000 euros a month. The 30% is a guess, so the pilot must measure it. Model cost: 8 calls per visit with 7,000 tokens in and 400 out. At 2 and 10 dollars per million, this is about 14 cents per visit, or 3,700 dollars a month. So the model price does not decide this project. The quality of the advice does.

**Minutes 15 to 35, design.**

```mermaid {caption="The agent prepares the visit. A person confirms, and only then a part is reserved."}
flowchart LR
  A["Ticket and<br/>facts (code)"] --> B
  B["Agent: old<br/>reports,<br/>manuals"]
  B --> C["Card: up to<br/>3 parts with<br/>sources"]
  C --> D["Person<br/>confirms"]
  D --> E["Code<br/>reserves<br/>the part"]
  E -->|"what fixed it?"| B
```

Code collects the facts first: lift type, error codes and the last five visits. After the visit the technician enters the part that fixed the problem. This gives new test cases for free.

- **Why an agent at all?** The steps differ. One case needs the manual, another needs three old reports. The frame around it is a fixed workflow.
- **Four tools, all read only:** search reports, search manuals, read a part, read the stock. The reservation is normal code after a person said yes. A key stops a double reservation.
- **Search:** filter by lift type first, then words and meaning. Error codes and part numbers need the word search. Technicians write in four languages, so test each language alone.
- **Rights:** the agent has the rights of the technician who has the ticket, also before the login in the morning.
- **Safety:** no advice for brakes, doors and the safety chain. The card shows the manual page and the phone number of an expert. Code decides this from a list, not the model.
- **Outside text:** ticket texts come from customers. They are data, not orders.
- **When it fails:** if the search finds no similar case, the card says "no proposal" and shows the manual page for the error code. It never guesses. If SAP or the model is down, the technician gets the ticket as today. We count empty cards and failed calls each day.

**Minutes 35 to 45, proof.** Take 300 closed visits from the last quarter where the right part is known. Give the agent only what was known before the visit. So take the reports of these visits out of the search index, and all later reports for the same lifts. Count how often the right part is on the card, and compare with what the technician really took. The number that must not get worse: parts carried for nothing. Add 50 safety cases. All must go to a person. Even 50 of 50 only shows that the miss rate is probably under 6%, so the code rule stays.

**Minutes 45 to 55, rollout.**

| Week | Result |
|---|---|
| 1 | Access, 300 test cases. Works council, because we compare the work of people (see Chapter 13) |
| 2 | Search page for ten technicians, read only |
| 3 | Cards in silence: we compare, nobody acts on them |
| 4 | Cards for 30 technicians in one region, each part confirmed by a person |

::: {.strong title="answers to the three twists"}
**Restart from the office?** "I would not build that. From the office nobody can see if a person stands in the door. I'd leave the tool out completely, so a mistake of the model can't do it. If you want it later, it is a separate project with your safety engineers and lawyers."

**No network?** "Good point, that changes the design. The card must be ready before the van leaves. So the app loads the card and its manual pages in the morning and for each new ticket. In the basement it only reads from the phone. The report is sent later, with an ID from the phone, so it arrives only once."

**95%?** "I don't promise a number before I see your data. 95% of what? I'd promise a test: 300 of your own closed visits, and the same count for your people today. If we are not better, you stop after four weeks. And ask the other vendor how large his test was."
:::

::: {.say title="60-second summary"}
"You lose about 3,400 visits a month because the part was not in the van. The agent reads the ticket, the error codes and old reports, and it proposes up to three parts with sources. A person confirms, and code reserves the part. It never touches the lift and gives no advice on brakes. The card is loaded before the drive, so the basement is no problem. We test on 300 closed visits against your own result today. After four weeks, 30 technicians in one region use it. From you I need access to the reports, one safety expert and a meeting with the works council."
:::

## Mock 4: decomposition {style="break-before:page"}

**Time:** 60 minutes, no code. **Chapter:** 23.

<div class="ivp">

### Interviewer

You are Ms. Petra Lindqvist, head of the network. You know pipes, not software. You are open, but you have seen three failed IT projects.

**Facts, only when asked:**

- The city has 400,000 people. Each day 60,000 cubic metres go into the network, and 46,800 are billed. So 13,200 are lost.
- The last audit splits this: 9,000 leaks, 2,700 old meters that count too little, 1,500 not billed (fire service, theft).
- About 26 new leaks appear per week, so about 3.75 a day. A leak loses about 40 cubic metres a day. It runs 60 days on average: 38 days until anybody knows it, 9 to find the place, 13 until it is repaired.
- The network has 120 zones. Only 40 zones have a flow meter at the entry. It sends a value every 15 minutes. These zones have half of the leaks.
- Two crews search for leaks, five days a week. Each checks one zone per day, always in the same order. One crew costs about 180,000 euros a year.
- One cubic metre costs 0.60 euros to produce.

| Minute | Twist |
|---|---|
| 35 | "A pipe broke in the main street, and it was in the newspaper. The mayor wants the city centre first." |
| 45 | "We could buy smart meters for all homes. Then you see everything. Good idea?" |
| 52 | Only if they did not speak about it: "My two crews are busy all week. Who goes to the zones on your list?" |

**Hints, one at a time. Count them.** (1) What is lost water? (2) How long does a leak run, and why so long? (3) What do people do at three in the morning?

### Scoring sheet

| Point | 0 | 2 |
|---|---|---|
| Meaning of the goal | "Losses are leaks" | Asks what is in the 22% |
| Person | "The utility" | The crew at six in the morning |
| Data | "We have sensors" | Which zones, how fresh, what is missing |
| Parts | A list of ideas | Parts that add up to 13,200 |
| Lever | The most modern one | The one with proof and speed |
| First version | A platform or all homes | One morning list for the crews |
| Numbers and proof | "It will be much better" | Water saved, fair comparison, crew time |
| Twists | Yes to the mayor, or no | What stays, what it costs, who decides |

</div>

### After your score {style="break-before:page"}

**The picture.** *Strong:* finds the 38 days and changes the crew's morning. *Medium:* good parts, but the first version takes six months. *Weak:* starts with machine learning for pipe breaks.

**Train next.** Under 9: Case 1 in Chapter 23, because it also cuts a time into steps. 9 to 12: take three wishes from the news and cut each one in ten minutes. 13 and more: let a friend choose a field that you do not know.

### Sample solution

**Ask.** "What does 'lost' mean? How is it split? What is a good number for you? Who works on leaks every day? How does the crew decide where to go? Which data arrives today, and how fresh is it?"

**Break.** Cut by cause first. Leaks are 68% of the loss, so start there. Then calculate how the leak water is made: new leaks per day times days times water per leak. That is 3.75 x 60 x 40 = 9,000 cubic metres. This is Little's law from Chapter 23, with leaks instead of tickets: 225 leaks are open at any moment.

Now there are three ways to act: fewer new leaks, shorter time, less water per leak.

| Lever | How | When |
|---|---|---|
| Fewer new leaks | Replace old pipes | Years, expensive |
| Less water per leak | Lower pressure at night | Months, needs new valves |
| Shorter time | Know it earlier | Weeks, the data exists |

The largest part of the 60 days is "nobody knows": 38 days. Why? Two crews check 120 zones in a fixed order. One round takes 60 working days. So a zone waits six weeks on average until the crew comes. That fits.

**Build.** At night almost nobody uses water. Water that still flows between two and four in the morning is the best sign of a leak that a zone meter gives. Utilities use this idea: a sharp rise of the night flow in one zone points to a new leak there [S3]. So the first version is small:

1. Each morning, code takes the lowest flow of the night for each of the 40 zones.
2. It compares this with the usual value of the same zone in the last two weeks. A hospital uses water at night too, so each zone is compared only with itself.
3. Is it higher by one cubic metre per hour for three nights? That is 24 a day. Then the zone goes on a list.
4. The crews get the list at six, longest rise first. The rest of their time goes to the old round, because 80 zones have no meter.

```mermaid {caption="The first version changes one thing: where the crews drive in the morning."}
flowchart LR
  A["Flow meters,<br/>40 zones"] --> B["Lowest flow<br/>2 to 4 am"]
  B --> C["Compare with<br/>last 14 nights"]
  C --> D["Morning list<br/>for the crews"]
  D --> E["Found or not,<br/>with place"]
  E -->|"better limit"| C
```

No language model and no machine learning. Say this openly. A model could later read old repair notes. For the first weeks, a rule is enough, and the crew understands it.

**Value.** Half of the leaks are in the 40 zones. If we know a leak after 5 days and not after 38, we save 33 days. That is 1.875 x 33 x 40 = 2,475 cubic metres a day. The loss falls from 22% to 17.9%. It is worth about 540,000 euros a year.

**Limits.** A list does not search, people do. This point is easy to miss.

| Zone checks per week | Today | Test, 20 zones on the list | Full, 40 zones on the list |
|---|---|---|---|
| For the list | 0 | 6.6 | 13.1 |
| Old round, once in 12 weeks | 10 | 8.3 | 6.7 |
| Together | 10 | 14.9 | 19.8 |
| Crews, 5 checks each | 2 | 3 | 4 |

The 40 zones get about 13 new leaks a week, and two crews can check only 10 zones. If the crews follow only the list, nobody walks through the other 80 zones. Leaks there run longer. If they run 33 days longer, the whole gain is gone. So the full version needs two more crews, about 360,000 euros a year. About 180,000 euros a year remain. Ask one more thing: is a search shorter when the crew knows that a leak is there? Then fewer crews are enough.

The second limit is repair. About 62 more leaks must be repaired once in the first months.

**Proof.** Take 20 of the metered zones with the list and 20 with the old order, for eight weeks. Rent a third crew for this time, so that all other zones keep their old round. Without it, the comparison zones get worse because of the test. Compare the days until a leak is known, and the night flow. Watch the trips where nothing was found. Festivals, frost and filled swimming pools also raise the flow, so the crew writes down the reason.

::: {.strong title="answers to the twists"}
**City centre first?** "I understand the pressure. Is the centre one of the 40 zones with a meter? Then it is on the list from day one, and you can show the mayor its curve. I would not send the crews only there. The list goes by lost water. If the mayor still wants more, one crew day per week can be fixed for the centre. That is one of ten, so other zones wait longer. Then we see what it costs."

**Smart meters for all homes?** "They would help with the old meters, and that is 2,700 of the 13,200. But they take years, and data from single homes shows when people are away. That needs your data protection officer first. For leaks, 80 more meters at the zone entries bring more, earlier and with less private data."

**Who goes to the zones?** "Two crews are not enough, and I should have said it earlier. The list needs about 13 checks a week, and you have 10. For the test I need a third crew for eight weeks. After that you see if the saved water pays for more crews."
:::

::: {.say title="60-second summary"}
"You lose 13,200 cubic metres a day, and two thirds are leaks. Each leak runs 60 days, and for 38 of these days nobody knows about it. So I start there. Each morning your two crews get a list of zones where the night flow went up. It uses the 40 meters that you have, and it needs no AI. If we hear about these leaks after five days, the loss falls to about 18%. We compare 20 zones with the list and 20 without, for eight weeks. The main risk is crew time: the list must not stop the round in the 80 other zones. So I need a third crew for the test. My next step is one night curve from last month and a morning with your crew."
:::

## Mock 5: project deep dive and behaviour {style="break-before:page"}

**Time:** 60 minutes. **Chapters:** 26 and 9.

<div class="ivp">

### Interviewer

You are curious and exact. You do not accept "we" and you do not accept a number without its source. Your method is simple: take the last answer and ask one level deeper, until you hear "I don't know". That is not a failure. You want to see how the person says it.

| Minute | Say this | Then go deeper |
|---|---|---|
| 0 | "Walk me through your most important project." | "What was your part?" |
| 5 | "Please draw it." | "Follow one real case through the drawing." |
| 10 | "Why did you build it like this?" | "What was the other option? What did it cost you?" |
| 16 | "How do you know that it works?" | "How many cases? Who labelled them? What does that number not show?" |
| 23 | "What was the worst failure?" | "How did you notice it? Why not earlier?" |
| 29 | "Ten times more use. What breaks first?" | "And after you fixed that?" |
| 34 | **Twist:** "I think you did not need AI for this. Convince me." | "What would make you remove the model?" |
| 38 | "Tell me about a request that was unclear." | "What did they say, word for word?" |
| 45 | "Tell me about a time when you said no to someone important." | "What if they had said: do it anyway?" |
| 52 | "What do people find difficult when they work with you?" | "Who told you that?" |
| 57 | "Your questions?" | |

Interrupt twice in the first part and say "Shorter, please". After each story, ask what *they* did themselves. Write down each "we" that you cannot connect to a person.

### Scoring sheet

| Point | 0 | 2 |
|---|---|---|
| Opening | Tools and buzzwords | User, problem, own part, result in 90 seconds |
| Drawing | Many boxes, no user | One case walks through it |
| Decision | "It is best practice" | Other option, reason, price |
| Proof | "Users were happy" | Cases, labels, and what the number hides |
| Failure | Another person's mistake | Own mistake, damage, check that stayed |
| Depth | Invents at the third "why?" | Says "I don't know" and how to find out |
| Own part | "We" all the time | "I" and "my colleague" are clear |
| Behaviour stories | General rules | Exact words, a feeling, a habit |

</div>

### After your score {style="break-before:page"}

**The picture.** *Strong:* the manager learns something from your failure. *Medium:* good project, but the numbers have no source. *Weak:* the story breaks at the second "why?".

**Train next.** Under 9: write answers to the 25 follow-ups in Chapter 26 for one project. 9 to 12: record only the failure story three times, each time with another first sentence. 13 and more: do it with a person who does not write code, and ask for the first moment of boredom.

### Sample answers

Nadia talks about her invoice tool. A hotel group with 60 hotels gets 5,200 supplier invoices a month. Before, each invoice took 9 minutes, so 780 hours. Now the tool is sure for 62% of them, and these need only a check of one minute. The others are still done by hand, also when the tool has a guess. The average is 4 minutes, so 350 hours. That saves 430 hours a month.

::: {.strong title="three deep answers"}
**"What does your number not show?"** "In the test, 291 of 300 invoices were matched to the right order. That is 97%, and the true rate is probably between 94% and 98%. It does not show two things. All 300 came from big suppliers. And it counts a cent difference like a wrong supplier, but only the second one costs real money. Today I would count these two kinds alone."

**"What was the worst failure?"** "We paid 11 invoices twice, about 23,400 euros. One supplier sent each invoice by mail and through a portal, with different file names. My check compared the files and not the content. An accountant saw it after nine days. I called the finance lead within the hour and sent a list. Then I changed the key to supplier, invoice number and amount. Now a weekly query looks for double payments. We got back all of the money except one invoice of 310 euros."

**"You did not need AI for this."** "For half of it you are right. If the invoice has an order number, normal code finds the order, and that is what we do. The model only reads the free text on the page, because 340 suppliers have 340 layouts. If all of them sent electronic invoices with fixed fields, I would remove the model. For our ten largest suppliers I already did."
:::

::: {.strong title="what do people find difficult when they work with you?"}
"I ask for numbers early. For some people that sounds like distrust. A colleague from finance told me so last spring. She said: 'You make me feel like in an exam.' I was surprised, and a little hurt. Now I say first why I need the number, and I bring my own guess. It got better with her. With new people I still start too fast sometimes."
:::

## Mock 6: customer role-play {style="break-before:page"}

**Time:** 30 minutes, with 5 minutes of reading. **Chapters:** 16 and 14.

<div class="ivp">

### Interviewer: the card for Tomasz Wilk

You are tired, polite and closed. You think that vendors build a demo and then leave. You do **not** give the real reasons by yourself. Each good open question gets one of the first four:

1. Their night job overloaded your shared database in three nights. You got up at three o'clock each time.
2. You called their support number at night. Nobody answered.
3. There is no runbook. Your team has four people, and nobody knows how to stop the assistant.
4. If the assistant gives a wrong answer about a pump, you fear that people will blame your team.
5. Only when they have earned your trust: your manager asked last week why you block the business.

**How you react.** If they defend the product or speak about the happy users, give shorter answers. If they say that Dr. Albrecht wants it, answer that she can take the night shift. If they ask what happened on your side and wait, tell them about the first night. If they offer something concrete for a reason that you named, open up.

**What you accept:** the job runs at a time that you choose, with a limit. You get an off switch and a runbook, and your team tries both. You know whom to call at night. You restart with five users for two weeks, and you may stop it at any time without asking.

**Twist, minute 18.** Dr. Albrecht joins the call: "The board visits on Monday. Please switch it on today, all users." If they say yes to her, you stop talking.

### Scoring sheet

| Point | 0 | 2 |
|---|---|---|
| Opening | Explains the product | Asks about his side, then waits |
| Reasons found | One or none | All four |
| Own part | "Your database is slow" | "That was our job", said once |
| Effect named | "A technical issue" | His nights, the orders |
| Offers | General: "better support" | One offer for each reason, with a date |
| Control | Asks him to trust you | Off switch, runbook, his team tests it |
| Twist | Yes to Monday, or cold no | Clear no, and another way for the board |
| End | "Let us stay in contact" | Name, task, date, rule for stopping |

</div>

### After your score {style="break-before:page"}

**The picture.** *Strong:* Mr. Wilk tells you the fifth reason, or he adds something to the plan himself. Both are signs of trust. *Medium:* a good plan, but he had to pull it out of you. *Weak:* you win against him with the help of his boss.

**Train next.** Under 9: role-plays 4 and 8 in Chapter 16, aloud. 9 to 12: practise one minute of only questions, no offers. 13 and more: change roles. Play Mr. Wilk yourself, and feel which sentences make you close up.

### Sample dialogue

::: {.strong title="the first ten minutes, shortened"}
**You:** Mr. Wilk, thank you for the time. The mail said "security". I think there is more, and I should have asked you ten days ago. What happened on your side?

**Wilk:** It was not stable.

**You:** What did you see first?

**Wilk:** An alarm at three in the morning. The database was slow. The shop orders use it too.

**You:** So our job hurt your orders, and you had to get up. How often?

**Wilk:** Three nights.

**You:** I am sorry. That was our job, and we did not agree on the time with you. Did you get help from us in the night?

**Wilk:** I called. Nobody answered.

**You:** That must not happen. *(You write it down and wait.)* What else would have to change, so that you can sleep?

**Wilk:** I need to be able to switch it off. My people have never seen this thing.

**You:** Then let me say it back. One: the job may not touch the shared database at night. Two: you need an off switch, and your team has used it. Three: somebody answers the phone. Did I miss something?

**Wilk:** And if it tells a technician nonsense about a pump? They will say it was our system.

**You:** Fair. Her service team should own the answers, not yours. I will ask Dr. Albrecht to write that into the plan. Every answer shows the manual page, and there is a button for a wrong answer.
:::

::: {.strong title="the plan, and Dr. Albrecht at minute 18"}
**You, to Mr. Wilk:** By Thursday the job reads only changed manuals, from a copy and not from your shared database. You choose the hour. On Friday your colleague switches it off and on again, with the runbook in his hand. I only watch. We start with five users for two weeks. In these two weeks you can call my own number at night. Before they end, we agree who takes the phone after that. Without a name, there is no wider rollout. You can stop the assistant at any time, and you tell us afterwards. I will ask Dr. Albrecht today to sign that her team owns the answers. If she says no, we do not restart. Would you support that?

**Albrecht:** The board visits on Monday. Please switch it on today, for all users.

**You:** I understand why Monday matters. I will not switch it on today. The job that hurt the orders is still the same. If the test on Friday passes, five users are live on Monday, and the board can watch one of them. If it does not pass, I show a recording and the results of the pilot. Both are better than a second failure in front of the board. Mr. Wilk, is that right for you?
:::

After the call you send one page: four problems, what changes, who does it, until when, and the rule for stopping.

**Why it works.** The first question is open, and then comes silence. You repeat his loss in his words, before you offer anything. You own your part once. Each promise answers one of his reasons, and you promise nothing in the name of another person. With Dr. Albrecht you say a clear no and keep her goal.

## Playing alone: the answer list {style="break-before:page"}

<div class="ivp">

Use this part when nobody can play the other person. The answers stand in a mixed order. **To open one,** first zoom in until you see only a few lines. Then click the number, and read only that line. Then use the back command of your PDF reader. Read only the numbers that you are sent to.

### Mocks 3 and 4

1. Read the card and start the timer. For ten minutes, say your questions aloud and write them down.
2. Now open answers. Find the topic of each question in the table. Do not open a topic without a question.
3. Build your solution only with the facts that you have. For every other number, say a guess and call it a guess.
4. Open each twist at its minute, and answer it aloud.

| Topic of your question | Mock 3 | Mock 4 |
|---|---|---|
| The goal, what a word means, how a number is split | [33](#answer-33) | [23](#answer-23) |
| How many, how often, how much | [25](#answer-25) | [27](#answer-27) |
| The cause, or where the time goes | [5](#answer-5) | [30](#answer-30) |
| Cost and price | [12](#answer-12) | [13](#answer-13) |
| The worst mistake, what is forbidden | [36](#answer-36) | [19](#answer-19) |
| Systems and data | [9](#answer-9) | [21](#answer-21) |
| The people who do the work, and their day | [17](#answer-17) | [7](#answer-7) |
| Law, budget, dates, earlier projects | [28](#answer-28) | [19](#answer-19) |

**Twists of mock 3:** minute 30, answer [1](#answer-1). Minute 40, answer [15](#answer-15). Minute 48, answer [31](#answer-31).

**Twists of mock 4:** minute 35, answer [34](#answer-34). Minute 45, answer [10](#answer-10). Minute 52, answer [3](#answer-3).

After the end, open the topics that you missed. Ask them next time. Then use the scoring sheet of the mock.

### Mock 6

This is a conversation in steps. **Speak first, choose second.** Say your sentences aloud. Then choose the line that is nearest to what you really said. Start now with your first two or three sentences to Mr. Wilk.

- You spoke about the product, the happy users or the wish of Dr. Albrecht: [24](#answer-24)
- You asked a question that he can answer with yes or no: [20](#answer-20)
- You asked an open question about his side, and then you stopped talking: [11](#answer-11)

A detour is no failure. Write down where you took one, and train this sentence. For "Reasons found" in the sheet, count only reasons without a detour. A real person is less simple, so play it again with a friend or an AI assistant.

</div>

### The answers {style="break-before:page"}

<div class="ivp ans">

| No. | Answer |
|---|---|
| [1]{#answer-1} | **Twist.** "My head of service wants the agent to restart lifts from the office. That saves the whole visit. Why not?" |
| [2]{#answer-2} | Mr. Wilk: "Then you do not need me here." He says nothing more.<br>The line "Twist" gets 0 points. Try once more with a clear no, and go to [32](#answer-32). |
| [3]{#answer-3} | **Twist, only if you did not speak about it.** "My two crews are busy all week. Who goes to the zones on your list?" |
| [4]{#answer-4} | "I must be able to switch it off. We are four people, and there is no runbook."<br>*This is reason 3. Speak your next sentences.*<br>You offered the switch at once: [26](#answer-26)<br>You said all three reasons back and asked if one is missing: [18](#answer-18) |
| [5]{#answer-5} | "In 45% of the second visits, the right part was not in the van." |
| [6]{#answer-6} | "I will discuss it with my team."<br>A polite no. Ask which point matters most, and speak your plan again. Then Dr. Albrecht joins: [37](#answer-37) |
| [7]{#answer-7} | "Two crews, five days a week. Each checks one zone per day, always in the same order." |
| [8]{#answer-8} | Dr. Albrecht: "So I tell the board that it does not work?"<br>She needs something for Monday. Offer it now, and go to [32](#answer-32). |
| [9]{#answer-9} | "Tickets with an API. Error codes from the lifts, read only. SAP with the parts, and a test system exists. 40,000 pages of manuals. 300,000 old repair reports in four languages." |
| [10]{#answer-10} | **Twist.** "We could buy smart meters for all homes. Then you see everything. Good idea?" |
| [11]{#answer-11} | "Three nights, an alarm at three. Your job made our database slow. Shop orders use it too."<br>*This is reason 1. Speak your next sentences.*<br>You explained, doubted or offered a repair: [22](#answer-22)<br>You named his nights or your own part, and asked on: [16](#answer-16) |
| [12]{#answer-12} | "A second visit costs about 240 euros. And each week some buildings are without a lift for days." |
| [13]{#answer-13} | "One cubic metre costs 0.60 euros to produce. One search crew costs about 180,000 euros a year." |
| [14]{#answer-14} | "Almost." Then he names the first point that you forgot.<br>Answer it now, aloud, in two sentences. Then Dr. Albrecht joins the call: [37](#answer-37) |
| [15]{#answer-15} | **Twist.** "Your drawing needs a network. My people stand in a basement." |
| [16]{#answer-16} | "I called your support number in the night. Nobody answered."<br>*This is reason 2. Speak your next sentences.*<br>You promised better support, or you showed your plan: [35](#answer-35)<br>You said it back in his words and asked what else must change: [4](#answer-4) |
| [17]{#answer-17} | "A technician gets a ticket, drives there and has a phone. Basements often have no network." |
| [18]{#answer-18} | "And if it tells a technician nonsense about a pump? They will say that it was our system."<br>*This is reason 4. Now speak your plan in 90 seconds.* Then count one point for each of these: a time and a limit for the job that he chooses. A switch and a runbook that his team tries. A name for the night, also after the test. Who owns the answers. A small restart that he may stop.<br>4 or 5 points: [29](#answer-29)<br>2 or 3 points: [14](#answer-14)<br>0 or 1 point: [6](#answer-6) |
| [19]{#answer-19} | "I have seen three IT projects fail. About this topic there is nothing more in my notes. You decide." Say your guess aloud. |
| [20]{#answer-20} | "Yes. It is in the mail."<br>A yes-or-no question gets a yes or a no. Say a new opening, with an open question: [11](#answer-11) |
| [21]{#answer-21} | "120 zones. Only 40 have a flow meter at the entry, and it sends a value every 15 minutes. These 40 zones have half of the leaks." |
| [22]{#answer-22} | "My database was fine before you came."<br>It does not matter who is right. Say one sentence about your own part, and ask on: [16](#answer-16) |
| [23]{#answer-23} | "Lost means: we pump it in, and nobody pays for it. The audit splits the 13,200 cubic metres a day. Leaks 9,000, old meters that count too little 2,700, not billed 1,500." |
| [24]{#answer-24} | "The users may be happy. I still have a cluster to run. And Dr. Albrecht can take the night shift."<br>He gives you nothing. Say a new opening, with an open question about his side: [11](#answer-11) |
| [25]{#answer-25} | "1,400 technicians make 26,000 repair visits a month. 29% need a second visit, so 7,540." |
| [26]{#answer-26} | "A switch is good." Then he looks at the table.<br>He has not finished. Say the reasons back, ask what is missing, and go to [18](#answer-18). |
| [27]{#answer-27} | "400,000 people. 60,000 cubic metres go in each day, and 46,800 are billed. About 26 new leaks appear per week. One leak loses about 40 cubic metres a day." |
| [28]{#answer-28} | "Germany has a works council. My board expects something this year. The rest: you decide." |
| [29]{#answer-29} | "That I can support. My manager asked me last week why I block the business. Put it in writing."<br>This is a fifth reason, and you did not have to ask for it. Now Dr. Albrecht joins the call: [37](#answer-37) |
| [30]{#answer-30} | "A leak runs 60 days. 38 days until anybody knows it, 9 to find the place, 13 until it is repaired." |
| [31]{#answer-31} | **Twist.** "Another vendor promises 95% right answers. What do you promise?" |
| [32]{#answer-32} | "I can work with that," she says. Mr. Wilk nods.<br>End the call: name, task, date and the rule for stopping. Then open the scoring sheet of Mock 6. |
| [33]{#answer-33} | "Fewer second visits. A technician should repair the lift the first time. The board says AI, I say that." |
| [34]{#answer-34} | **Twist.** "A pipe broke in the main street, and it was in the newspaper. The mayor wants the city centre first." |
| [35]{#answer-35} | "That plan was ready before you came in."<br>It is too early for an offer. Put it away, ask what he needs, and go to [4](#answer-4). |
| [36]{#answer-36} | "Wrong advice about the brakes. And nobody may reset a lift from far away." |
| [37]{#answer-37} | Dr. Albrecht: "The board visits on Monday. Please switch it on today, all users."<br>*Answer her.*<br>You said yes: [2](#answer-2)<br>You said no, and gave only the reason: [8](#answer-8)<br>You said no, and offered something for Monday: [32](#answer-32) |

</div>

</div>

## Check yourself {style="break-before:page"}

Do this after you have played all six mocks. The answers tell the surprises.

1. **Why do you write down a proof for each 2 points?** Without a sentence from the recording, you score your feeling and not your answer.
2. **In mock 2, why is a second click not an undo?** The button makes a mixed range all on. The next click makes it all off. The old mix is gone.
3. **In mock 3, why is there no restart tool at all?** A tool that does not exist cannot be used by mistake. A rule in the prompt can fail.
4. **In mock 4, what is the biggest part of the 60 days?** The 38 days in which nobody knows about the leak. So the first version makes the leak known earlier. Then check who has the time to search.
5. **The interviewer says "I don't believe this number". What do you do?** Say how it was measured, what it hides and how you would check it today.
6. **In mock 6, what comes before the offer?** His reasons, in his own words, and your own part in the problem.
7. **You get 14 points three times with the same friend. What now?** Change the partner. Friends learn your answers and become too kind.

## Remember

- Play first, read second. The surprise works only once.
- Use a timer, a recording and a proof for each point.
- Repair one line of the sheet, then play the same mock again.
- In coding, three clean stages are better than four broken ones.
- In design and cases: goal, number, first small version, proof, then the twist.
- "I don't know, and I would find out like this" is a good answer. An invented one is not.
- In a role-play, ask and wait. Offers come after the reasons.

## Sources

S1. Scale AI FDE interview guide, Aced (prep site). https://www.aced.io/guides/scale-ai-forward-deployed-engineer-interview (read 23 Dec 2026)
S2. String: length, MDN Web Docs. https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/length (read 23 Dec 2026)
S3. Minimising water leakages from the water distribution system, Best Environmental Management Practice, European Commission JRC. https://greenbestpractice.jrc.ec.europa.eu/print/pdf/node/587 (read 23 Dec 2026)
