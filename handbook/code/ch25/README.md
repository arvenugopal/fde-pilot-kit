# Event permits: a decision draft in minutes

A tool for the events office of the city of Auenbruck (invented, like all
rules and data). It reads one application, checks the event rules, and
prepares a page and a draft letter for the officer. **The officer decides.**

> This is a sample project from a book. The book has no API key, so all
> results below come from fake models. **A real submission needs real runs:
> all cases with the real model, its name, the date and the cost.**

## Try it (one minute, no key)

    pip install -r requirements.txt       # Python 3.11 or newer
    python3 -m council run E-2027-008     # one case: page and letter
    python3 -m council run E-2027-005     # a case with a hidden order
    python3 -m council eval               # all 18 cases against labels
    python3 -m pytest -q                  # the tests

With a key and the vendor's SDK:

    python3 -m council eval --model claude     # or openai, or gemini

For a task from one company, keep only the client of this company.

## The problem

An officer reads 3 to 5 documents, compares them with 12 rule sections,
finds gaps and writes a letter. I assume that most of the weeks are waiting:
a missing paper is found late. So the first goal is to find every gap on the
day of arrival. I would check this with 20 closed cases.

## How it works

    documents -> clean and mask -> model reads each document
    -> code asks for proof (the whole line) -> code checks the rules
    -> model uses 4 read-only tools and writes the draft
    -> code checks the draft -> officer page (and letter)

The model reads and writes. Code compares numbers and dates. The rules decide
how careful the next step must be. The model can only make it more careful.

## What happens when something is wrong

| Problem | What the program does |
|---|---|
| Document or value missing | Letter to the applicant with exact questions |
| Two documents disagree | No value is chosen, the officer sees both lines |
| The line does not prove it | Value not used, the officer sees why |
| Paper with a wrong or unknown type | The officer must read it |
| File that is not read (PDF, too long) | Named on the page, no letter |
| Text that gives orders to an AI | Shown to the officer, no letter |
| Contact data | Replaced by labels before the model reads it |
| Bad draft (false quote, number, link) | Refused, then a plain draft |
| Model down, or a bug in its client | Page without AI, nothing is lost |

## Results (fake models, not a real one)

18 invented cases, labelled by hand. The careless fake makes 20 false
statements on purpose, for example "no fire" for a line that says yes.

| | Careful fake | Careless fake |
|---|---|---|
| Next step right | 15 of 18 | 11 of 18 |
| Too loose (dangerous) | 0 | 0 |
| Too loose if the model decided alone | 0 | 13 |
| False values accepted | 0 | 0 |

Read "zero" as: zero for the mistakes that we thought of. In a first version
the same careless model got 4 wrong approvals. An independent check found
these holes, not my tests.

The rule search finds the right section in the top 3 for 9 of 12 questions.

## Known limits

- Code proves the words of a line, not their meaning. "Last year we had 9
  stewards" would pass. The officer sees the whole line.
- If the model leaves out a wish or a fact, we may not see it. Only the
  number of visitors has a second check.
- One false alarm costs an officer some minutes. The second check, the list
  of trap words and unknown papers (a cover letter) all cause them.
- Contact data that still reaches the model: other people in free text, a
  first name alone, dates of birth, health words.
- The trap list knows only some English wordings. Safety does not depend on
  it.
- Input is text with clear labels. Scans need OCR and messy layouts will
  give many doubts. Measure this first with real cases.
- 0 dangerous mistakes in 18 cases still allows a true rate of up to 15%.

## What I left out, and what I would do next

1. Real cases: label 50 closed ones with two officers, then run each model.
2. Search by meaning in addition to words (3 of 12 questions fail today).
3. OCR, login, a screen, and a link to the city's case system.
4. A shadow phase: officers work as before, and we compare.

## How I worked

Example text, write your own: "9 hours in two days. I used an AI coding tool
for the tests and the first version of the regular expressions. I read every
line. One expression was wrong: it read across a line break."

Every decision with its reason is in DECISIONS.md. Start reading the code in
council/pipeline.py.
