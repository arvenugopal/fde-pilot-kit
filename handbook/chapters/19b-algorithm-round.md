# Algorithm round

After this chapter you can solve one closed algorithm problem in 45 to 60 minutes. You can hear a business story and find the pattern behind it. You get 15 patterns and 19 problems with tested solutions. You also know the "learning round" that Palantir candidates report.

::: {.added title="Start here"}
**In plain words:** This chapter trains the algorithm round: one closed puzzle in 45 to 60 minutes. You learn to hear a business story and find the pattern behind it. It is a skill you build with practice.

**Time:** about 50 minutes to read and 45 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch19b
python3 -m pytest -q test_alg_median.py
python3 -m pytest -q
```

**You should see:** a row of dots that ends in `[100%]`, twice, with no `F`. The second command runs the tests for all 21 problems. Then pick one problem, hide the solution, and solve it with a 45-minute timer.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. If you see "no tests ran", you are not in the `ch19b` folder.

**Go further:** read "Set up your laptop for the labs" in this edition.
:::

You can code. What is probably missing is practice with small puzzles under time pressure. That is a trained skill, like a language. The last part of this chapter is a plan for ten days.

## What this round looks like

An **algorithm** is a series of steps that solves a task. In this round you get one small closed task: input, output, exact rules, one right answer. Chapter 19 covers the other type, where a system grows in stages.

| Company | What is reported | How sure |
|---|---|---|
| Google Cloud | One problem in 60 minutes, in Python, no AI tools. One candidate got it as a real scenario [S1] | High: 11 candidate reports in our research, 5 of them counted by [S1] |
| Palantir | One hour on graph search. A hash map problem. Others got practical features [S2] | Medium: several reports |
| AWS | Online test: the hard bit problem that you find as Problem 5 [S3, S10]. Phone screen: an easy one, hash maps and binary search were enough [S3] | Two posts |
| Microsoft | Three interviews, each with an easy or medium problem [S4] | One report |
| OpenAI | A prep guide lists classic problems [S5]. A recruiter for a related role said: hard, but not in LeetCode style [S6] | Weak, sources disagree |

LeetCode is a website with practice problems. People use its levels easy, medium and hard as a scale. Google candidates report easy-medium to medium-hard, and one with an offer got no LeetCode-style problem at all [S1]. No Google candidate shared the exact problem, so learn the patterns.

Three details from Google reports matter for you. One candidate says that the preparation material describes a page that does not run code. So you must be able to test by hand. Others say that it asks for 30 to 50 lines of Python about classes and basic system design [S1]. So prepare Chapter 19 too, because the task can be a small class. And a candidate in Zurich got a follow-up about very large data [S7].

## A method for 45 to 60 minutes

| Step | 45 min | 60 min | What exists after it |
|---|---|---|---|
| Read, retell, ask | 5 | 5 | Input, output and rules in one comment |
| Slow solution, in words | 4 | 5 | "Try all pairs. That is n squared" |
| Find the pattern, agree on a plan | 6 | 8 | One sentence, and a yes from the interviewer |
| Write the code | 15 | 20 | One function, or two or three small ones |
| Dry run and edge cases | 8 | 10 | A small table with the real values |
| Cost and follow-ups | 7 | 12 | A good last impression |

A **dry run** means: you play the computer. You take a small input and write down each variable after each step. The minutes are our suggestion.

**Always say the slow solution first.** It proves that you understood the task, and it is a safe result. Then ask what it does twice. The faster solution is usually "remember it instead of doing it again".

If you are stuck, go through these questions aloud:

1. What does the slow solution calculate again and again?
2. Does sorting the input make it easier?
3. Which one thing do I need to look up fast? By which key?
4. Can I draw it as points and lines?
5. If I know the answer for a smaller input, can I get the next one?
6. Can I check a guess quickly? Then I can search for the best guess.

::: {.say title="Before you write code"}
"My simple version compares all pairs. That is n squared, too slow for a million rows. I only need to know which totals I have already seen, so I keep them in a dictionary. Then one pass is enough. Does that sound right to you?"
:::


## From the story to the pattern

Remove the story in two steps. First say the data type: a list of numbers, a list of pairs, a grid, a graph, a stream. Then say the question: longest, fewest, is it possible, in which order, the top ten. These two lead you to the pattern.

::: {style="break-inside:avoid"}
| Words in the story | Pattern | Data structure | No. |
|---|---|---|---|
| "how often", "in common", "same letters" | Counting | dict, set | 1 |
| "longest or shortest run with ..." | Sliding window | two indexes | 2 |
| "bookings", "overlap", "free time" | Sort, then sweep | sorted list | 3 |
| "accept as many as possible" | Greedy: sort by end | sorted list | 3 |
| "lowest limit that still works" | Binary search | two numbers | 4 |
| "bits", "AND", "OR" | Bit by bit | numbers | 5 |
| "next higher", "nested", "matching" | Stack | list | 6 |
| "fewest steps", "reachable", "area" | BFS or DFS | queue, stack | 7 |
| "cheapest way", "at most n changes" | Cheapest path | heap, dict | 9 |
| "must run before", "depends on" | Topological order | counters | 10 |
| "top ten", "k-th largest", "median" | One or two heaps | heapq | 11, 12 |
| "belongs together", "same person" | Union-find | parent dict | 13 |
| "deepest", "yes-no tree", "last common" | Recursion on a tree | node objects | 14 |
| "all ways", "every combination" | Backtracking | list with undo | 15 |
| "fewest pieces", "how similar" | Dynamic programming | list or table | 16, 17 |
| "in a row, sums to x" (negatives allowed) | Prefix sums | dict of sums | 18 |
| "starts with", "while typing" | Trie, or sorted list | tree of letters | 19 |
:::

The last column is the number of the problem below.

An example. "A client pays several invoices with one transfer. Which invoices were paid?" Data type: a list of numbers. Question: is there a part in a row with sum x? Pattern: prefix sums.

## Cost: a short refresher

**Big-O** says how the work grows when the input grows. O(n) means: double the input, double the work. O(n log n) is a little more than that, and it is the cost of sorting. O(n²) means: double the input, four times the work. O(log n) means that each step halves the rest, so a billion items need only 30 steps. Constant factors do not count: O(3n) is O(n).

Ask for the size of the input. It tells you which cost you can accept.

::: {style="break-inside:avoid"}
| Input size n | Cost that is fine | Steps | Typical tool |
|---|---|---|---|
| up to 20 | O(2ⁿ) | 1 million | Try all subsets |
| up to 200 | O(n³) | 8 million | Three loops |
| up to 3,000 | O(n²) | 9 million | Two loops, a table |
| up to 1 million | O(n log n) | 20 million | Sort, heap |
| up to 100 million | O(n) | 100 million | One pass, as a stream |
| too much for one machine | O(n), shared | shared | Split by key (Problem 11) |
| sorted, or a range of answers | O(log n) | 30 for a billion | Binary search |
:::

If you must read every row, you cannot be faster than O(n). O(log n) works only when the data is already sorted, or when you search among possible answers.

Plan with about 10 million steps per second in plain Python. So 100 million steps need 10 seconds or more. Our test machine did 25 to 40 million of the very simplest steps per second.

Four Python lines hide a loop, so interviewers look for them. The costs of lists and sets are in the Python documentation [S8].

| Line | Cost | Better |
|---|---|---|
| `x in some_list` | O(n) | A set: O(1) on average |
| `some_list.pop(0)` | O(n) | `deque.popleft()`: O(1) |
| `items[a:b]` | O(b - a), a copy | Keep two indexes |
| `sorted(...)` in a loop | O(n log n) each time | Sort once, or use a heap |

A `deque` (from `collections`) is a list that is fast at both ends. On our machine, 20,000 look-ups in a list of 20,000 names took one to two seconds. With a set they took about a thousandth of a second. This one change solves many "make it faster" questions. Memory counts too, so always say both costs.

## Pattern 1: count with a hash map

A **hash map** is Python's `dict`. It finds a value by its key in constant time on average. The whole trick is to choose the right key. In this template, two words belong together if they have the same letters. So the sorted letters are the key.

```{.python include="code/ch19b/alg_templates.py" region="count" caption="Template"}
```

### Problem 1: people you should meet

::: {.reported title="Same interests, not met yet (Palantir)"}
Find people who share my interests but whom I have not met. One Palantir candidate reports it from March 2025: first design the app in a decomposition round, then write this search function. Another got a similar app in August 2025, with 20 minutes of design and 20 of coding [S2]. The sort order is our choice.
:::

**Ask:** Is "met" true for both people? (Yes.) Which order? (Most shared interests first, then by name.) Can a person have no interests? (Yes.)

**Pattern.** The slow way compares me with every person. That is fine for one question. For many questions, build an **inverted index** first: from each topic to its people. Search engines work like this.

```{.python include="code/ch19b/alg_interests.py" region="solution"}
```

A `frozenset` is a set that can be a key. The pair Ana and Ben is the same as Ben and Ana, so you store it only once.

**Dry run.** Ana likes chess, jazz and ml. She already met Ben. The arrow shows the index.

```{.text include="code/ch19b/out_alg_interests.txt"}
```

**Test:** a person without interests, an unknown person, two people with the same count.

**Cost.** The index needs O(all interests) once. A question needs O(people in my topics), plus sorting the result.

**Follow-up: "One topic has a million people."** Then each question about it is slow. But a topic that everybody has tells you little. Skip very common topics, or give rare topics a higher weight.

## Pattern 2: two pointers and sliding window

Two indexes walk over the list, and neither goes back. So the work is O(n), although there are two of them.

In a **sorted** list they start at both ends. Example: find two numbers with sum 11. Is the sum too small? Move the left index to a larger number. Too big? Move the right index to a smaller one.

In a **sliding window** both start on the left. The right index adds an item. The left index removes items until the rule is true again. The solution of Problem 2 is the template.

### Problem 2: the longest stable run

::: {.practice title="Longest run with few failures"}
A client says: "Your API was never stable." You have the status codes of all calls in order. Codes of 500 and above are failures. Find the longest run of calls with at most `allowed` failures.
:::

**Ask:** Does 404 count as a failure? (No.) Which run, if two are equally long? (The first.) Can the log be empty? (Yes.)

**Pattern.** "Longest run with a rule" is a window. It works because a smaller window never has more failures.

```{.python include="code/ch19b/alg_stable_calls.py" region="solution"}
```

**Dry run** with `allowed = 1`. At position 3 a second failure comes in. The left side moves behind the first one.

```{.text include="code/ch19b/out_alg_stable_calls.txt"}
```

**Test:** an empty log, only failures, `allowed` larger than all failures.

**Cost.** O(n) time. `start` only moves forward, so the inner loop makes at most n steps in total. Memory is O(1).

**How we test.** Next to the fast solution we wrote a slow one that is easy to believe. Then random inputs go through both:

```{.python include="code/ch19b/test_alg_stable_calls.py" region="slow" caption=""}
```

All 19 solutions passed such a comparison with at least 400 random inputs. For the other problems we name only the edge cases to test. If your interview tool runs code, write such a loop yourself.

**Follow-up: "The log is a stream. You cannot go back to `codes[start]`."** Remember only the positions of the last `allowed + 1` failures, in a `deque`. The window starts one after the oldest of them, or at 0 while there are fewer. Memory is then O(allowed).

## Pattern 3: sort, then sweep

An **interval** is a pair of start and end. Sort by start, and then each interval can touch only the last one you kept. So one pass is enough. Always fix whether the end is included. We use "not included": 9:00 to 10:00 and 10:00 to 11:00 do not overlap.

### Problem 3: a maintenance window

::: {.reported title="Time when nobody has a meeting (Scale AI, prep guide only)"}
A prep guide lists this for Scale AI: find the gaps in which no person has a meeting [S9]. Our story: you must switch off a system for 90 minutes between 8:00 and 18:00. Several teams booked it. When is nobody using it?
:::

**Ask:** Are the bookings sorted? (No.) Can they overlap, or go past 18:00? (Yes, both.) Is the end included? (No.)

The function `merge` is the template.

```{.python include="code/ch19b/alg_free_time.py" region="solution"}
```

People forget the `max` in `merge`. A long booking can contain a short one: 9 to 17, then 10 to 11. Without `max`, the end would jump back to 11.

**Dry run.** Bookings: 13:00 to 14:00, 9:00 to 10:00, 9:30 to 11:00 and 16:00 to 19:00.

```{.text include="code/ch19b/out_alg_free.txt"}
```

The first gap is too short and the last is negative. The answer is 11:00 to 13:00 and 14:00 to 16:00.

**Test:** no bookings, one booking for the whole day, two that touch, one inside another.

**Cost.** O(n log n) for sorting, then O(n). Memory is O(n).

**Follow-up: "Each job needs its own server while it runs. How many servers do we need?"** This is the famous "meeting rooms" problem. Each job gives two events: plus one at the start, minus one at the end. The answer is the highest sum on the way.

```{.python include="code/ch19b/alg_free_time.py" region="servers"}
```

Sorting puts `-1` before `1` at the same time. So a job from 0 to 10 and one from 10 to 20 share one server.

**Second follow-up: "There is one room. Accept as many requests as possible."** Now sort by the **end**. Take each request that starts after the last accepted one has ended.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_free_time.py" region="greedy"}
```
:::

This is a **greedy** method: take the best next step and never go back. It is right here, because the request that ends first leaves the most time for the others. Sorting by start is wrong: a request from 9 to 17 would block three short ones. Always give such a reason, because greedy methods are often wrong (see Problem 16).

## Pattern 4: binary search, also on the answer

Binary search in a sorted list is `bisect` in Python. The version you need in interviews is more general. You have a yes-or-no question. For small numbers the answer is no, and from some point on it is always yes. Find the first yes.

```{.python include="code/ch19b/alg_templates.py" region="search" caption="Template"}
```

Use only this version, and you will not mix up the borders.

### Problem 4: the lowest rate for a nightly import

::: {.practice title="Lowest rate that still works"}
Every night you import documents of several clients. In one minute you work for one client only. The rate is the number of documents per minute, and a higher rate costs more. All clients must be done in `minutes`. Find the lowest rate.
:::

**Ask:** Can a client have no documents? (Yes, then it needs no time.) What if it cannot work at all? (Return `None`.)

**Pattern.** "The lowest limit that still works" means: search the answer, not the data. The check is easy. A client with 30 documents needs two minutes at rate 15 and three at rate 14. Add up the minutes and compare.

```{.python include="code/ch19b/alg_import_rate.py" region="solution"}
```

`(count + rate - 1) // rate` divides and rounds up, with whole numbers only.

**Dry run** with documents 30, 11, 23, 4, 20 and 8 minutes:

```{.text include="code/ch19b/out_alg_rate.txt"}
```

**Test:** too little time, much more time than needed, a client without documents, a trillion documents.

**Cost.** O(n log m) for n clients and at most m documents per client. For a trillion documents that is only 40 checks.

**Follow-up: "How do you know that binary search is allowed?"** If a rate works, each higher rate works too. You must be able to say such a sentence. In the next problem it is not true.

### Problem 5: when binary search fails

::: {.reported title="Largest bitwise AND with a budget (AWS)"}
You have n numbers. Each upgrade adds 1 to one number, and you have a budget of upgrades. Then choose exactly k numbers. Make their bitwise AND as large as possible. Two posts from Singapore, November 2026, report it as an online test. One describes the task [S10]. The other gives only the LeetCode number, 3806 [S3], which is this task [S16].
:::

The **bitwise AND** of numbers keeps the bits that are 1 in all of them. 11 is 1011 in binary and 10 is 1010. So their AND is 1010, which is 10.

**Ask:** How large are the numbers? (Up to a billion, so 30 bits.) How many? (Up to 100,000.) Must I use the whole budget? (No.)

**Pattern.** The obvious idea is binary search on the answer. The check would be: can k numbers get all 1 bits of x within the budget? But a yes for 8 (1000) says nothing about 7 (0111), because 7 needs three other bits. So you cannot halve the range.

Build the answer **bit by bit**, from the highest bit down. Keep a bit if the check still passes. This greedy step is right, because one high bit is worth more than all lower bits together. The check is easy: calculate the cost for each number and take the k cheapest.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_common_bits.py" region="solution"}
```
:::

For the cost, look at the highest bit that is missing. Count up until this bit turns to 1. At that moment all lower bits are 0. Then add only the lower bits that the mask needs.

**Dry run** with 2, 3, 5, 11, a budget of 5 and k = 2:

```{.text include="code/ch19b/out_alg_bits.txt"}
```

The 5 becomes 10 for five upgrades. 11 already has both bits. And the trap is real: 8 costs 3, but 7 would cost 6.

**Test:** budget 0, k equal to n, only one number, a number that is 0.

**Cost.** O(bits × n log n). With the upgrades a number can reach two billion, so there are at most 31 bits. Memory is O(n).

LeetCode rates this problem as hard [S16]. One candidate failed it in the test and was asked about it again in the phone screen [S10]. So after an online test, solve what you missed.

## Pattern 5: stack

A **stack** gives back the last thing you put in. In Python it is a list with `append` and `pop`. Use it when the newest open thing must be closed first. The classic example is checking brackets. Put each opening bracket on the stack. Each closing one must match the last one on it. At the end the stack must be empty.

### Problem 6: when was it more expensive?

::: {.practice title="Days until a higher price"}
You have the copper price for each day. For each day: how many days later was the price higher for the first time? If it never was, return `None`.
:::

**Ask:** Does an equal price count? (No, only higher.)

**Pattern.** The slow way looks forward from each day, which is O(n²). Turn it around: keep the days that still wait for an answer. A new high price closes the newest waiting days first. That is a stack. From bottom to top, its prices never go up.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_price_wait.py" region="solution"}
```
:::

**Dry run** with prices 7, 4, 5, 3, 9:

```{.text include="code/ch19b/out_alg_prices.txt"}
```

**Test:** no prices, equal prices, prices that only fall.

**Cost.** O(n) time. There is a loop inside a loop, but each day goes on the stack once and leaves it at most once. This sentence is what the interviewer waits for. Memory is O(n), for example when the price falls every day.

**Follow-up: "The prices come live, one per day."** Nothing changes. The stack is all you must remember.

## Pattern 6: search in graphs and grids

A **graph** is a set of points (nodes) with lines between them (edges). A grid is a graph too: each cell is a node, with edges to its free neighbours.

**BFS** (breadth-first search) visits all nodes one step away, then two steps, and so on. It uses a queue. So the first time it reaches a node, it found a shortest way in number of steps.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_templates.py" region="bfs" caption="Template"}
```
:::

**DFS** (depth-first search) follows one way to its end and then goes back. It uses a stack: take the template and write `pop()` in place of `popleft()`. That is enough to find everything that is connected. But the step numbers mean nothing then, because DFS does not find the shortest way. A prep guide lists such a problem for OpenAI: count the islands in a grid [S5]. Go through all land cells. If a cell was not seen yet, count one island, and mark the whole island with a search.

DFS can also be a function that calls itself. But by default Python stops at about 1,000 nested calls, so use your own stack for large inputs.

### Problem 7: a robot in the warehouse

::: {.practice title="Shortest way in a grid"}
A robot drives in a warehouse. `#` is a shelf, `.` is floor. It moves up, down, left and right. Return the shortest way from start to goal as a list of cells, or `None`.
:::

A Palantir candidate reports one hour on BFS and DFS [S2]. The task itself is not public.

**Ask:** Are diagonal moves allowed? (No.) Are start and goal inside the grid? (Yes.) Do you want the way or only its length? (The way.)

**Pattern.** Fewest steps, and each step costs the same: BFS. For each new cell, remember where you came from. At the end, walk back from the goal.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_robot.py" region="solution"}
```
:::

**Dry run.** BFS gives these step numbers. The start is top left, the goal is top right.

```{.text include="code/ch19b/out_alg_robot.txt"}
```

**Test:** start is the goal, no way at all, start or goal on a shelf.

**Cost.** Each cell enters the queue at most once and has four neighbours. So it is O(rows × columns) in time and memory.

**Follow-up: "The robot may drive under at most k shelves."** This makes a medium problem hard. The cell alone is not enough now. It matters how many passes are left. So the **state** is the cell and the passes. Search over states:

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_robot.py" region="passes"}
```
:::

In our small grid, one pass makes the way shorter, from 7 steps to 3. The cost grows to O(rows × columns × (k + 1)). In hard search problems, always ask: "What do I have to know at this point?" The answer is your state.

If some floor cells cost more time than others, BFS is wrong. Then use Dijkstra from Pattern 7.

::: {.mistake title="Graph search"}
Marking a node when it leaves the queue, not when it enters. Then it enters many times. Also: DFS for a shortest way, or `list.pop(0)` as a queue.
:::

### Problem 8: who can open this file?

::: {.reported title="Folder rights with inheritance (ElevenLabs)"}
Files are in a folder tree. Rights come from the folder above, but each level can change them. Can this user open this file at this time? A prep guide lists it [S11]. A candidate in Madrid reports it from 2025 [S12]. The detailed rules below are ours.
:::

**Ask** a lot here, because the rules are the problem. Which rule wins? (The nearest one on the way up.) Allow and deny at the same level? (Deny wins.) No rule at all? (Closed.) Is the end of a time limit included? (No.)

**Pattern.** You do not need a search. Each item has one parent, so walk up until a level gives an answer.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_folder_rights.py" region="solution"}
```
:::

**Dry run.** `pay.xlsx` is in the folder `hr`, and `hr` is in `root`. The file has an allow rule that starts at time 100. The folder has a deny. At time 99 the file gives no answer, so go up. `hr` says no, and the root is never asked. At time 100 the file itself says yes.

**Cost.** O(depth of the tree), plus the rules of this user on that way.

**Follow-up: "Show all files that this user can open."** Do not walk up from each file. Go down from the root and carry the inherited answer with you. That is DFS, and it visits each item once.

## Pattern 7: the cheapest way

When edges have different costs, "fewest steps" and "lowest cost" are not the same. Choose the tool like this:

| Question | Tool |
|---|---|
| Every step costs the same | BFS |
| Different costs, none is negative | Dijkstra |
| Different costs, and a limit on the number of steps | Round by round (Problem 9) |

**Dijkstra** is BFS with a heap in place of the queue. It always continues at the node with the lowest cost so far. Its cost is O(edges × log edges).

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_templates.py" region="dijkstra" caption="Template"}
```
:::

### Problem 9: the cheapest route with few changes

::: {.practice title="At most n changes"}
A logistics company has a list of legs: from, to, price. Each change of truck can cause damage. Find the lowest price from A to B with at most `max_changes` changes.
:::

**Ask:** Do legs work in both directions? (No.) What if there is no way? (`None`.) How do I count? (Two legs are one change.)

**Pattern.** Work in rounds. After round 1 you know the best price with one leg, after round 2 with at most two legs, and so on.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_cheapest_route.py" region="solution"}
```
:::

Read from `best`, write to `longer`. With one dict for both, one round can add two legs, and the limit is broken. This is the classic bug.

**Dry run** from Dresden to Oslo. More legs give a lower price:

```{.text include="code/ch19b/out_alg_route.txt"}
```

Berlin costs 40, then Hamburg 50, then Oslo 60: that is 150 with two changes. Berlin to Oslo directly costs 190, and Dresden to Oslo 300.

**Test:** start is the goal, no way, zero changes, a circle of legs.

**Cost.** O(rounds × legs) time, O(places) memory.

**Follow-up: "Why not Dijkstra?"** Dijkstra keeps only the cheapest way to each place. With a limit, a more expensive way with fewer legs can be the one you need later. It works if the state is the place and the legs used so far, as in Problem 7.

## Pattern 8: topological order

"A must run before B" is an edge in a graph. A **topological order** is a list where every item comes after all items that it needs. It exists only if there is no **cycle**, which means a circle of needs.

Count for each item how many needs are still open. Start with those that have none. Each finished item lowers the count of its users. The first half of the solution below is the template.

### Problem 10: deploy in waves

::: {.reported title="Order tasks with dependencies, find cycles"}
Some tasks depend on others. Give a valid order, and report a cycle. A prep guide lists this for OpenAI [S5]. Another uses it as its own example for Google Cloud [S13]. No candidate report confirms it. Our story: services start after the services they need, as many as possible at the same time.
:::

**Ask:** Can a service appear only as a need, without its own entry? (Yes.) What do you want for a cycle? (An error that names it.) Does the order inside a wave matter? (By name, so that results are stable.)

```mermaid {caption="An arrow means: must run before"}
flowchart LR
  cache --> api
  db --> api
  db --> auth
  api --> web
  auth --> web
```

A sixth service, `docs`, needs nothing, and nobody needs it.

**Pattern.** Work level by level, like BFS. If services are left at the end, there is a cycle. Each of them needs another one that is left. So follow the needs until a name comes twice.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_deploy_waves.py" region="solution"}
```
:::

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_deploy_waves.py" region="cycle"}
```
:::

**Dry run.** Each line shows the counts after the wave has finished:

```{.text include="code/ch19b/out_alg_waves.txt"}
```

**Test:** a service that needs itself, a need listed twice, no services at all.

**Cost.** O(services + needs), plus the sorting inside the waves. Python has this built in as `graphlib.TopologicalSorter`. Say that you know it, and ask if you may use it. Our tests compare both on 1,000 random graphs.

**Follow-up: "Each start takes some minutes. When is everything up?"** Go through the waves. For each service, take the latest end of its needs and add its own minutes. The largest number is the answer. The way that leads to it is the **critical path**. Only a faster service on this way can make the whole start faster.

## Pattern 9: heap

A **heap** is a list that always gives you its smallest item at once. Adding or removing an item costs O(log n). For the k largest items, keep a heap with only k items. The smallest of them is on top. A new item must beat only this one.

```{.python include="code/ch19b/alg_templates.py" region="heap" caption="Template"}
```

It looks wrong at first: the smallest on top, to find the largest? Yes. The top is the weakest of the best, and it is the one to throw out. For a heap with the largest on top, store negative numbers. Since Python 3.14 there are also functions such as `heappush_max` [S14].

For only the k-th largest number, take the top of this heap: O(n log k). **Quickselect** is O(n) on average. It splits the list around a random number and continues only in the part that holds the answer. Name it, but write the heap.

### Problem 11: the top customers

::: {.practice title="Top k from a stream"}
Orders come in as a stream of customer and amount. Return the k customers with the highest total. Refunds are negative amounts.
:::

**Ask:** How many different customers are there? (They fit in memory.) What about equal totals? (By name.)

**Pattern.** Two steps: count with a dict, then choose with a heap. Do not mix them. While the stream runs, totals still change. A customer whom you threw out early could come back.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_top_customers.py" region="solution"}
```
:::

`nsmallest` keeps a small heap inside. The minus sign turns "largest first" into "smallest first", and names still sort from A to Z. For large k, simply sort everything [S14].

**Dry run.** Orders: Kern 500, Adler 900, Kern 600, Blume 900, Adler -100. The totals are Kern 1100, Adler 800, Blume 900. The keys are (-1100, Kern), (-900, Blume), (-800, Adler). For k = 2 the smallest keys are Kern and Blume.

**Test:** no orders, k = 0, k larger than the number of customers, equal totals.

**Cost.** O(n + c log k) for n orders and c customers. Memory is O(c).

**Follow-up: "The orders are 10 TB on 100 machines."** This is the type of question that the candidate in Zurich reports [S7]. It is wrong to let each machine send its own top k. Take k = 1. Machine 1 has X with 10 and Y with 9. Machine 2 has Z with 10 and Y with 9. Y is the best with 18, but no machine sends it.

The right way has three steps. Each machine adds up its own customers. Then it sends each sum to a machine chosen by the hash of the customer name. So each customer ends on one machine. Now each machine sends its top k, and you merge them.

**Second follow-up: "Merge the sorted logs of k servers into one."** Put the next event of each log into a heap. Take the smallest, and refill from the same log. That is O(n log k) time and only O(k) memory. `heapq.merge` does exactly this. You can also sort a file that is larger than memory like this: sort parts, save them, merge them.

### Problem 12: the median of a stream

::: {.practice title="Median after every value"}
Response times come in one by one. After each one, a dashboard shows the **median**: half of the values are below it, half above.
:::

**Ask:** What is the median of an even number of values? (The average of the two in the middle.)

**Pattern.** Sorting again after each value is slow. You need only the middle. So keep two heaps. One holds the smaller half with its largest value on top. The other holds the larger half with its smallest value on top.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_median.py" region="solution"}
```
:::

`add` sends each value through the lower heap into the upper one. So the order between the halves is always right. Then it moves one value back if the upper half is too large.

**Dry run:**

```{.text include="code/ch19b/out_alg_median.txt"}
```

**Test:** one value, equal values, values that only rise.

**Cost.** O(log n) for each new value, O(1) for the median. Memory is O(n).

**Follow-up: "Only the last hour counts."** Then old values must leave, and a heap cannot remove from the middle. Keep the values in a sorted list with `bisect`, which costs O(n) per change. Or count them in fixed time ranges, such as 0 to 10 ms. The ranges are not exact, but their memory stays small.

## Pattern 10: union-find

**Union-find** answers "do these two belong to the same group?" while groups grow. Each group has a leader. `join` puts one group under the leader of the other. `find` walks up to the leader and shortens the way for the next time.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_accounts.py" region="find"}
```
:::

### Problem 13: one person, many accounts

::: {.practice title="Group duplicate accounts"}
Two accounts belong together if they share an email address or a phone number. This goes on in a chain: if A matches B and B matches C, all three are one person. Return the groups.
:::

**Ask:** Are the contacts already clean, for example lower case? (Yes.) Can an account have no contacts? (Yes, then it stays alone.)

**Pattern.** "Belongs together", in chains. A graph with DFS works too, but union-find can also take new accounts later. Do not compare accounts with each other. For each contact, remember the first account that had it.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_accounts.py" region="solution"}
```
:::

**Dry run.** A1 has an email and the number 111. A2 has the address of Kern. A3 has both 111 and the address of Kern. So it connects two groups:

```{.text include="code/ch19b/out_alg_accounts.txt"}
```

**Test:** an account without contacts, the same contact twice, a long chain.

**Cost.** Almost O(all contacts). Because `find` shortens the ways, one call costs O(log n) on average over many calls. In practice it is close to constant. The final sorting costs O(n log n). If they ask for more: also put the smaller group under the larger one.

**Follow-up: "Suddenly 400 people are one person. Why?"** They share the phone number of a hotel or an office. One weak link joins whole groups. Ignore contacts with too many owners, ask for two matches, and let a human check large groups. Also save why two accounts were joined. Union-find cannot split a group, so you must build it again without the bad link.

## Pattern 11: recursion on trees

A **binary tree** is made of node objects. Each node has at most two children. Almost every tree problem has the same form. The question is: "If both children give me their answer, can I calculate mine?" Then write two things. First the answer for the empty tree, then how to combine.

```{.python include="code/ch19b/alg_tree.py" region="template" caption="Template"}
```

You trust the two calls and look at only one node. Learn what each call returns:

| Problem | Empty tree | Node |
|---|---|---|
| Depth | 0 | 1 + the larger one of both |
| Count nodes that meet a condition | 0 | Own 0 or 1 + both |
| Are two trees the same? | Both empty | Same text, and both sides the same |

A prep guide lists the second one for OpenAI [S5]. Another names tree and graph traversal for Google Cloud [S17]. To visit a tree **level by level**, do not use recursion. Use BFS with a queue.

### Problem 14: where did the two ways split?

::: {.practice title="Lowest common parent"}
A support bot follows a tree of yes-no questions. Two customers ended at two different answers. What was the last question that both of them saw?
:::

**Ask:** Are both nodes in the tree? (Yes.) Can one be above the other? (Yes, then the upper one is the result.) Do I get the node objects or only the texts? (The objects.)

**Pattern.** Each call answers: "What did you find below you?" Did each side find one of the two nodes? Then the ways split here.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_tree.py" region="solution"}
```
:::

**Dry run** for "Change the battery" and "Update the app":

```{.text include="code/ch19b/out_alg_tree.txt"}
```

**Test:** both nodes are the same, one is above the other, both are on one side.

**Cost.** O(n) time, because each node is visited once. Memory is O(depth) for the open calls.

**Follow-up: "The tree has a million nodes."** If it is balanced, its depth is only about 20. If it is one long chain, Python stops at about 1,000 nested calls. Then store the parent of each node, and walk up from both nodes.

## Pattern 12: backtracking

**Backtracking** tries all ways, but step by step. It has three moves: **choose** one thing, **go deeper**, **undo** the choice. It stops early when a way cannot work any more. Use it for "all subsets", "all orders", or "find the word in this grid of letters".

### Problem 15: which invoices, in any order?

::: {.practice title="All combinations with a given sum"}
A client pays several open invoices with one transfer and gives no numbers. The invoices are not in a row. Show all sets of invoices that add up exactly to the payment.
:::

**Ask:** Are all amounts above zero? (Yes.) How many open invoices? (At most 20.) Can two invoices have the same amount? (Yes. They are different invoices, so show both sets.)

**Pattern.** "Show all" with 20 items means: 2²⁰ subsets, about a million. That is fine. Go from left to right, and take an invoice only if it still fits.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_invoice_sets.py" region="solution"}
```
:::

`start` makes sure that you find each set only once. The `copy` is the line that people forget. Without it, all results are the same list, and it is empty at the end.

**Dry run** with 200, 300, 500, 100 and a payment of 600. Deeper lines are deeper calls:

```{.text include="code/ch19b/out_alg_sets.txt"}
```

**Test:** no invoices, no solution, equal amounts, one invoice that fits alone.

**Cost.** O(2ⁿ) steps in the worst case, plus the copies. Memory is O(n) without the results.

**Follow-up: "There are 200 open invoices."** Then you cannot list everything, and a human does not want a million answers. Ask for a filter, such as invoices from the last 90 days. If one solution is enough, use dynamic programming over the sums, as in the next problem, with each invoice used only once.

## Pattern 13: dynamic programming

**Dynamic programming** (DP) means: solve small versions first, write down the answers, and build the large answer from them. It is always the same four decisions:

1. **State.** What does one cell of my table mean? Say it as a full sentence.
2. **Step.** How do I get a cell from earlier cells?
3. **Start.** Which cells do I know without any work?
4. **Order.** In which order do I fill the table, and where is the answer?

These four are the template. The code is then a loop over the table.

### Problem 16: the fewest packs

::: {.practice title="Exact quantity (one list)"}
Screws come in packs of fixed sizes. A client orders an exact quantity. Which packs do you send so that the number of packs is as low as possible?
:::

**Ask:** Do we have enough of every size? (Yes.) What if it is not possible? (`None`.) How large is a quantity? (Up to about 100,000.)

**Pattern.** First try the greedy idea: always take the largest pack that fits. With packs of 1, 10 and 25 and an order of 30, it takes 25 and then five single packs. That is six packs. Three packs of 10 are better. So greedy is wrong, and we need DP.

- State: `best[q]` is the fewest packs for exactly q screws.
- Step: the last pack has some size s. Then `best[q]` is `best[q - s] + 1`. Try all sizes.
- Start: `best[0]` is 0. Order: from small to large.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_packs.py" region="solution"}
```
:::

**Dry run.** Some cells of the table:

```{.text include="code/ch19b/out_alg_packs.txt"}
```

Read it back: 30 has last pack 10, so go to 20. Then 10, then 0. That is three packs of 10.

**Test:** quantity 0, an impossible quantity, only one pack size.

**Cost.** O(quantity × sizes) time, O(quantity) memory. It grows with the number itself, so a quantity of a billion needs another way.

**Follow-up: "The client also accepts a little more."** Fill the table a bit further and take the first possible total. You never need more than `min(sizes) - 1` extra. Packs of the smallest size alone always get that close.

### Problem 17: how similar are two names?

::: {.practice title="Edit distance (a table)"}
Two systems have the same customers with typing mistakes. How many single changes turn one name into the other? A change is to insert, delete or replace one letter.
:::

A prep guide lists a hard grid or dynamic programming problem for Google Cloud. Its own example is this one [S13]. No candidate report confirms it.

**Ask:** Do upper and lower case count as different? (Yes.) Is swapping two neighbours one change? (No, it counts as two.)


- State: `table[i][j]` is the number of changes from the first i letters of `a` to the first j letters of `b`.
- Step: look only at the last letter. Delete it (cell above), insert one (cell to the left), or keep or replace it (diagonal cell). Take the lowest.
- Start: from an empty text to j letters you need j inserts.

Each row needs only the row above. So we keep two rows and not the whole table.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_typos.py" region="solution"}
```
:::

**Dry run** from "schmit" to "smith". The answer is the last number, 3: delete c, delete h, add h at the end.

```{.text include="code/ch19b/out_alg_typos.txt"}
```

**Test:** one empty text, equal texts, letters such as "ü".

**Cost.** O(length of a × length of b) time, O(length of b) memory.

**Follow-up: "Compare one million names with each other."** That is 500 billion pairs. So first make groups that could match, for example by postcode, and compare only inside a group. This is called **blocking**. You lose pairs with a wrong postcode, so run it again with another key. Also bring all text into one Unicode form first. An "ü" can be stored as one character or as two.

## Pattern 14: prefix sums

A **prefix sum** is the sum of everything before a position. If you know all of them, the sum of any part is one subtraction:

```{.python include="code/ch19b/alg_templates.py" region="prefix" caption="Template"}
```

### Problem 18: which invoices were paid?

::: {.practice title="A part in a row with a given sum"}
A client has a list of invoices in order. Some are negative, because they are credit notes. One bank transfer arrives. Which invoices in a row does it pay exactly?
:::

**Ask:** Only invoices in a row? (Yes.) Several answers? (The one that ends first. If two end at the same place, the longer one.) Whole cents? (Yes. Never use float for money.)

**Pattern.** A sliding window is wrong here. With negative amounts, a longer window can have a smaller sum, so you do not know which side to move. Use prefix sums and Pattern 1. The part from start to end has the sum `before[end] - before[start]`. At each end, ask: "Did I see the sum `total - payment` before?"

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_payment_run.py" region="solution"}
```
:::

The entry `{0: 0}` is easy to forget. It means: before the first invoice, the sum was 0. Without it, you miss runs that start at the beginning.

**Dry run** with a payment of 300:

```{.text include="code/ch19b/out_alg_payment.txt"}
```

The run is 80 - 30 + 250.

**Test:** no invoices, a run that starts at the first one, a payment of 0.

**Cost.** O(n) time and memory. The slow way with all pairs is O(n²).

**Follow-up: "How many such runs are there?"** Now count how often each sum appeared, with a `Counter`. At each end, add `seen[total - payment]` to the result, and then count the new sum. A prep guide uses this version as its own example for Google Cloud [S13]. If there is more than one run, a human must decide. Tell the customer this.

## Pattern 15: trie

A **trie** is a tree of letters. Words with the same beginning share the same way from the root. So finding a prefix depends on its length and not on the number of words.

### Problem 19: search while typing

::: {.practice title="Suggestions for product names"}
A shop shows products while the user types. The typed letters can be the start of any word in the name. Return at most `limit` names, best sellers first.
:::

**Pattern.** Each node stores its best names. The input list is sorted, best sellers first. So the first names that arrive at a node are the right ones.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_suggest.py" region="solution"}
```
:::

`casefold` is a stronger `lower`: it also turns "ß" into "ss". A key press costs O(letters typed). Building costs O(all letters × limit).

**Follow-up: "Do you really need a trie?"** Often not. Sort all words. With `bisect`, find the first one that is not smaller than the prefix. All words with this prefix stand together from there. That needs much less memory. In a real project, use the search engine that the customer already has.

## The learning round

Palantir candidates report a round that tests how fast you learn. You get something new, with documentation, and work with it at once.

| Report | Source |
|---|---|
| Write a package installer that loads from several repositories with threads. The candidate finished 3 of 5 tasks and was rejected later (October 2022 on this page, another source says 2025) | Candidate [S2] |
| A database schema with documentation. Write functions for it. 15 minutes of behavioural questions, 45 technical (2025) | Candidate [S2] |
| The hardest part was SQL, which the candidate had never used (2025) | Candidate [S2] |
| Four stages of 5 to 7 minutes: read an app, name its limits, write fixes (2022) | Candidate for a software engineer role, not FDE [S2] |
| 60 minutes, often next to the decomposition round. Python, Java or TypeScript | Prep guide [S15] |

We found no published rules for how this round is scored. The prep guide says that your reasoning counts more than exact syntax. It also warns that many small questions can look like a need for help [S15].

**A way to read new documentation.** Do it in this order, aloud:

1. What goes in, and what comes out? Say it in one sentence.
2. In which order must I call the methods?
3. What happens on an error: an exception, `None`, or nothing?
4. Write the smallest example that runs. Only then start the task.

**How to train.** Take a module that you never used. Good ones from Python itself are `graphlib`, `sched`, `sqlite3` and `selectors`. Read for five minutes. Build something small for 40 minutes, with no search engine and no AI. Then explain it in two minutes.

### Exercise: a package installer

::: {.practice title="Installer in three stages, 45 minutes"}
Stage 1: fetch one package, and try the repositories in order. Stage 2: find all dependencies. Stage 3: download in a valid order, in parallel. If one package fails, skip only the packages that need it. The story follows the Palantir report. The stages and the interface are ours.
:::

This is all the documentation you get. Read it first, and try before you look at the solution.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_installer.py" region="repo" caption="The repository interface"}
```
:::

| Call | What it does |
|---|---|
| `TopologicalSorter(graph)` | The graph maps each name to the names it needs |
| `.prepare()` | Call it once before the next three. Raises `CycleError` |
| `.get_ready()` | Names with no open needs. Gives each name only once |
| `.done(name)` | Tells it that a name is finished. This can make others ready |
| `.is_active()` | True while there is still work |
| `pool.submit(f, x)` | Runs `f(x)` in a thread. Returns a future at once |
| `wait(futures, return_when=FIRST_COMPLETED)` | Waits until one is finished. Returns two sets: finished, not finished |
| `future.exception()` | The error of the job, or `None` |

**Stage 1.** One helper for both questions, "what does it need?" and "give me the package":

```{.python include="code/ch19b/alg_installer.py" region="stage1"}
```

**Stage 2.** Collect the graph. The interviewer will ask: "What if you cannot read the needs of a package?" Then do not install it. Otherwise it says "ok", but something it needs is missing. So we remember these names in `unknown`:

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_installer.py" region="stage2"}
```
:::

**Stage 3.** The main thread decides and the workers only download. So `report` and `running` need no lock.

::: {style="break-inside:avoid"}
```{.python include="code/ch19b/alg_installer.py" region="stage3"}
```
:::

We call `done` also for failed and skipped packages. Otherwise their users never become ready, and the loop never ends. That is the trap here. Our tests use a fake repository in memory. No package starts before its needs. With 3 workers, never more than 3 downloads run. A package with unknown needs is not installed.

::: {.say title="In the learning round"}
"I have not used this library. Let me read two minutes and tell you my understanding. You register the graph, you ask what is ready, and you report what is done. Is that right? Then I write the smallest example first."
:::

## Ten days of practice

Plan 90 minutes a day. Try each problem alone first, for up to 30 minutes, aloud, in an editor without completion. Then compare. Write down in one sentence what you missed.

::: {style="break-inside:avoid"}
| Day | Read | Solve without help |
|---|---|---|
| 1 | Method, cost, Pattern 1 | Problem 1, type 1 |
| 2 | Patterns 2 and 3 | Problems 2 and 3, type 5 |
| 3 | Pattern 4 | Problems 4 and 5, type 7 |
| 4 | Patterns 5 and 6 | Problems 6 and 7, type 10 |
| 5 | Patterns 7 and 8 | Problems 8, 9 and 10 |
| 6 | Pattern 9 | Problems 11 and 12, type 15 |
| 7 | Patterns 10 and 11 | Problems 13 and 14, type 18 |
| 8 | Patterns 12 and 13 | Problems 15, 16 and 17 |
| 9 | Patterns 14 and 15, learning round | Problem 18, the installer |
| 10 | "Remember" below | Two full mocks of 60 minutes with a person |
:::

If you have only three days, do Patterns 1, 2, 3, 6, 9 and 11. For at least three problems, write the code in a plain text page and never run it. Do the dry run by hand, then paste it into Python and count your mistakes.

### 25 problem types to practise

These are general names. You find versions of each on any practice site.

| Pattern | Problem types |
|---|---|
| Hash map | 1. Two numbers with a given sum. 2. Group words with the same letters |
| Window | 3. Longest part without repeats. 4. Shortest part that contains all needed letters |
| Intervals | 5. Insert an interval into a sorted list. 6. Most non-overlapping meetings |
| Binary search | 7. First and last position of a value |
| Stack | 8. Valid brackets. 9. Evaluate a simple formula |
| Grid, graph | 10. Count islands. 11. Shortest way out of a maze. 12. Copy a graph |
| Topological order | 13. Can all courses be finished? 14. Letter order of an unknown alphabet |
| Heap | 15. k most frequent words. 16. Merge k sorted lists |
| Tree | 17. Visit a tree level by level. 18. Is this a valid search tree? |
| Backtracking | 19. All subsets. 20. All orders. 21. Find a word in a grid of letters |
| Dynamic programming | 22. Split text into known words. 23. Longest common subsequence |
| Prefix sums | 24. Product of all other numbers |
| Linked list | 25. Reverse a list, and find its middle |

A **search tree** keeps smaller values on the left and larger ones on the right. In a **linked list**, each node knows only the next one. To reverse it, walk once and turn each arrow around. To find the middle, one pointer goes two steps while the other goes one.

## Check yourself

1. The input has 200,000 rows. Is O(n²) acceptable in Python?
2. Why is the sliding window O(n), although it has a loop inside a loop?
3. When does a sliding window fail for "a part with sum x"?
4. Which sentence must be true before you use binary search on the answer?
5. BFS gives the fewest steps. When is this not the cheapest way?
6. Every machine sends its own top 10. Why can the merged top 10 be wrong?
7. "Show all combinations." Which pattern is it, and what are its three moves?
8. Your code cannot run in the interview tool. What do you do?

::: answer
1. No. That is 40 billion steps, so more than an hour. Look for O(n log n) or O(n).
2. The left index only moves forward. Over the whole run it makes at most n steps.
3. When numbers can be negative. Then use prefix sums with a dict.
4. "If x works, everything above x works too", or the same in the other direction.
5. When steps have different costs. Then use Dijkstra, or rounds if the number of steps is limited.
6. A customer can be number 11 on every machine and still have the highest total.
7. Backtracking: choose, go deeper, undo.
8. A dry run with a small input, line by line, with all variables written down. Then the edge cases: empty, one item, equal items.
:::

## Remember

- Say the slow solution and its cost first. Then ask what it does twice.
- Remove the story: which data type, and which question?
- Ask for the input size. It tells you the cost you can accept.
- Fix the borders in words: is the end included, and what happens with ties?
- If the simple state is not enough, add what you need to know to the state.
- For a tree, ask what each call must return.
- Test by hand with a small input. Then empty, one, equal, negative.
- Have an answer ready for "and if the data does not fit on one machine?"

## Sources

S1. Google Forward Deployed Engineer: collected candidate reports, fdeprep. https://fdeprep.dev/companies/google (read 23 Dec 2026, first part of the page)
S2. Palantir Forward Deployed Engineer: collected candidate reports, fdeprep. https://fdeprep.dev/companies/palantir (read 23 Dec 2026, first part of the page)
S3. Amazon Forward Deployed Engineer interview experience, Singapore L5, PracHub. https://prachub.com/interview-experiences/amazon-forward-deployed-engineer-interview-experience-singapore-l5-screen-and-refund-workflow (read 23 Dec 2026)
S4. Microsoft Forward Deployed Engineer: collected candidate reports, fdeprep. https://fdeprep.dev/companies/microsoft (read for the research files of this book, Dec 2026)
S5. OpenAI Forward Deployed Engineer interview, IGotAnOffer. https://igotanoffer.com/en/advice/openai-forward-deployed-engineer-interview (read for the research files of this book, Dec 2026)
S6. OpenAI Forward Deployed Engineer: collected candidate reports, fdeprep. https://fdeprep.dev/companies/openai (read for the research files of this book, Dec 2026)
S7. Google interview reviews, Forward Deployed Engineer in Zurich, October 2026, Glassdoor. https://www.glassdoor.ca/Interview/Google-Interview-E9079-RVW104361318.htm (read for the research files of this book, Dec 2026)
S8. Time complexity of built-in types, Python documentation. https://docs.python.org/3/builtins/time-complexity.html (read 23 Dec 2026)
S9. Scale AI Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/scale-ai-forward-deployed-engineer-interview (read for the research files of this book, Dec 2026)
S10. Amazon AWS Forward Deployed Engineer interview experience, phone screen, PracHub. https://prachub.com/interview-experiences/amazon-aws-forward-deployed-engineer-interview-experience-phone-screen-circled-back-to-the-oa-problem-i-failed (read 23 Dec 2026)
S11. ElevenLabs Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/elevenlabs-forward-deployed-engineer-interview (read for the research files of this book, Dec 2026)
S12. ElevenLabs interview reviews, Forward Deployed Engineer in Madrid, Glassdoor. https://www.glassdoor.co.uk/Interview/ElevenLabs-Interview-E9081894-RVW103475357.htm (read for the research files of this book, Dec 2026)
S13. Google Forward Deployed Engineer interview questions, Scaler. https://www.scaler.com/topics/google-forward-deployed-engineer-interview-questions/ (read 23 Dec 2026)
S14. heapq: heap queue algorithm, Python documentation. https://docs.python.org/3/library/heapq.html (read 23 Dec 2026)
S15. Palantir Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/palantir-forward-deployed-engineer-interview (read 23 Dec 2026)
S16. 3806. Maximum Bitwise AND After Increment Operations, doocs LeetCode wiki. https://leetcode.doocs.org/en/lc/3806/ (read 23 Dec 2026)
S17. Google Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/google-forward-deployed-engineer-interview (read 23 Dec 2026)
