# Coding round: build in stages

After this chapter you can solve a coding round where the task grows. You know how to start small, test fast and extend your own code. You also have full solutions for seven problems. All of them are based on questions that sources report for FDE interviews. (FDE means forward deployed engineer.)

::: {.added title="Start here"}
**In plain words:** This chapter trains the coding round where the task grows in stages. You start small, test fast, and extend your own code. The worked example is a cache that forgets old items.

**Time:** about 40 minutes to read and 40 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch19
python3 ch19_quick_check.py
python3 -m pytest -q test_ch19_lru.py
```

**You should see:**

```text
ok   normal
ok   empty
ok   500 random cases
```

The full expected output is in `out_ch19_quick.txt`. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Set up your laptop for the labs" in this edition.
:::

## What this round looks like

In an algorithm round you solve one closed puzzle (see Chapter 19b). In this round you build a small system. When your first version works, the interviewer adds a rule. Then another one.

One prep guide describes the OpenAI version. It is a 60-minute build, sometimes split into parts, and new requirements come after the first version works [S1]. The same site describes the Anthropic version as a practical exercise with several stages. Each stage forces you to change your earlier code [S2].

Both pages come from a prep site that collects reports. The companies do not publish these tasks. So learn the pattern, not only the seven problems.

They look at more than the result. You show edge cases before they ask. You write small functions with clear names. You say the time and memory cost without being asked. And you react well to hints.

Some rounds allow AI tools and some forbid them. The prep material from your recruiter should say which [S1]. If it does not, ask. Chapter 21 covers rounds with AI tools. Train for this round without them.

## The method

Use the same loop for every stage.

```mermaid {caption="The loop that you repeat for every stage"}
flowchart LR
  A["Read and ask"] --> B["Write the<br/>simplest version"]
  B --> C["Test it"]
  C --> D["Say time and<br/>memory cost"]
  D --> E["Take the<br/>next rule"]
  E --> A
```

### Read and ask

Read the whole task once and say it back in one sentence. Then ask three to five questions. Good questions change the code. These seven areas almost always matter:

- **Limits.** How many items, users or calls? Does it fit in memory?
- **Bad input.** What do I do with an empty input or a negative number?
- **Borders.** Is the end time included or not?
- **Ties.** What happens when two things have the same time or priority?
- **Time.** Do calls come in time order? Who gives me the current time?
- **Failure.** Do I return `False`, return `None` or raise an error?
- **Threads.** Can two callers use it at the same moment?

If the interviewer says "you decide", decide at once. Write your choice as a comment and go on.

### Make stage 1 easy to change

You know that more rules will come, but not which ones. So do not build for guesses. Build stage 1 so that changes are cheap. Five habits do most of the work:

1. **Hide the data behind methods.** The caller uses `get` and `put`. Then you can change the inside.
2. **Pass the clock in.** Many later stages add time. A clock parameter makes them easy to write and to test.
3. **Do each change in one place.** For example, only one function removes an item. Later you add counting there, and nowhere else.
4. **Ask positive questions in conditions.** Write `== HEALTHY`, not `!= EMPTY`. A new cell type then does no harm.
5. **Keep facts and answers apart.** Store the raw events. Calculate the balance from them. Late or corrected events are then easy.

::: {.mistake title="Building too much too early"}
Do not write a base class with one child or five unused parameters in stage 1. It costs minutes, and the guess is often wrong. Make the change easy. Do not make the change before they ask.
:::

### Use the clock

This is a plan for 60 minutes and three stages. The numbers are our suggestion, not a company rule.

| Minutes | What you do | What exists after it |
|---|---|---|
| 0 to 5 | Read, say it back, ask | Rules written as comments |
| 5 to 8 | Say your plan, name the data structure | Empty functions with types |
| 8 to 20 | Write stage 1 | Code that runs |
| 20 to 25 | Test stage 1 | Passing tests |
| 25 to 27 | Say time and memory cost | A clear end of stage 1 |
| 27 to 40 | Stage 2, with its tests | Old and new tests pass |
| 40 to 53 | Stage 3, with its tests | Old and new tests pass |
| 53 to 57 | Run all tests, clean up names | Code you can show |
| 57 to 60 | Sum up: what works, what is missing | A good last impression |

Two rules protect this plan. First, if stage 1 does not run at minute 20, make it smaller. Second, never start a new stage while a test is red.

### Talk while you code

One prep guide calls silence the biggest problem in coding rounds, because it looks like being stuck [S3]. You do not have to talk all the time. Say what you will do, write for a minute, then say what you did.

| Moment | A sentence you can use |
|---|---|
| Start | "Let me say the task in my own words, and you correct me." |
| Choice | "I see two ways. The simple one is enough for this size, so I start there." |
| Writing | "I need a minute to write this function. Then I will explain it." |
| Border | "I treat the end time as not included. Is that right for you?" |
| Bug | "I expected 5 and got 4. I will check the remove function first." |
| Cost | "Each call is constant time. Memory grows with the number of items." |
| New rule | "This changes two places: the entry and the remove function." |
| Stuck | "I am not sure about this part. Let me try a small example by hand." |

### Test fast without a framework

Your interview editor may not have pytest, the usual Python test tool. A tiny helper is enough:

```{.python include="code/ch19/ch19_quick_check.py" region="helper"}
```

Random tests find the bugs that nobody thought of. Write a second version that is slow, but so simple that you can trust it. We call it the **reference**. Give both versions the same random input and compare the results. Start each case with a fixed seed, so you can repeat a failure. Problem 1 shows the full pattern in about 30 lines.

For time, use a clock that you control:

```{.python include="code/ch19/test_ch19_lru.py" region="clock"}
```

With it, a test of a 24-hour limit takes a millisecond. You set `clock.now` and call the method.

All seven solutions below are tested in this way. Each one is also compared with a slow reference on hundreds of random cases. We print the most useful tests here. The code folder of this chapter has all of them, 111 for the seven problems. In the tests, names such as `s2`, `final` or `module` stand for the file of that stage. We do not print the `import` lines, because all tools come from the section below or from the standard library.

## Python tools to know by heart

Practise until you can write these without looking them up.

Some of the comments use O-notation. It says how the work grows with the number of items n. O(1) is constant. O(n) grows with n. O(log n) grows very slowly: a million items need about 20 steps. Reading or writing one key of a dict is O(1) on average.

```{.python include="code/ch19/test_ch19_tools.py" region="dict" caption="dict: a map from key to value"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="ordered" caption="OrderedDict: a dict that can move a key to the end and remove the first one"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="default" caption="defaultdict and Counter: they create the first value for you"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="deque" caption="deque: a queue that is fast at both ends"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="heap" caption="heapq: keeps the smallest item of a list at position 0, O(log n) per change"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="bisect" caption="bisect: finds a place in a sorted list in O(log n) steps"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="dataclass" caption="dataclass: a small class for data; you choose which fields are compared"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="generator" caption="Generator: yield gives one result at a time, so large data does not fill the memory"}
```

```{.python include="code/ch19/test_ch19_tools.py" region="lock" caption="threading.Lock: only one thread at a time can be inside the 'with lock' block"}
```

Three more tools are useful, but the problems here do not need them. `itertools` has ready-made loops, such as `islice` in the example above. `contextmanager` builds your own `with` block. `asyncio` runs many waiting tasks in one thread (see Chapter 20).

The task texts in quote marks below are our own short wording, not the words of a source.

## Problem 1: LRU cache

::: {.reported title="LRU cache with new rules (Anthropic)"}
"Build a cache with `get` and `put`. It holds at most N items. When it is full, drop the one that nobody used for the longest time."

A prep guide lists an LRU cache that grows in stages for the Anthropic FDE coding round [S2]. It does not list the later rules. Stages 2 to 5 here are our choice of likely ones.
:::

LRU means "least recently used". A cache keeps copies of data that is slow to get.

| You ask | Answer we assume |
|---|---|
| Does `get` count as use? | Yes, and `put` too |
| What does `get` return for a missing key? | A default, normally `None` |
| Does an update of an old key drop anything? | No |
| Can the capacity be 0? | No, raise an error |

### Stage 1: the simple version

You need two things: find a key fast, and know the order of use. A dict gives the first. A linked list gives the second. `OrderedDict` has both.

```{.python include="code/ch19/ch19_lru_stage1.py" region="stage1"}
```

```{.python include="code/ch19/test_ch19_lru.py" region="test1"}
```

`cls` is the class under test, because we test two versions of the cache. Now the random test. The reference is a plain list, oldest item first:

```{.python include="code/ch19/test_ch19_lru.py" region="slow"}
```

```{.python include="code/ch19/test_ch19_lru.py" region="random"}
```

**Cost:** `get` and `put` are O(1). Memory is O(capacity).

**If they forbid OrderedDict**, build the list yourself. Each node knows its neighbours, so you can take it out without a search. One special node marks the end. It removes all the `if` cases for an empty list.

```mermaid {caption="A dict finds the node. The linked list keeps the order of use."}
flowchart LR
  D["dict:<br/>key to node"] -.-> B
  E["end node"] --> A["oldest"]
  A <--> B["any node"]
  B <--> C["newest"]
  C --> E2["end node<br/>(the same)"]
```

```{.python include="code/ch19/ch19_lru_stage1.py" region="linked"}
```

### Stage 2: time to live

"Now a value can have a TTL." TTL means time to live: after this time the value is no longer valid.

First fix the rules. The TTL starts at `put`. Reading does not make it longer. A value is expired when `now >= expires_at`. A new `put` replaces the old TTL.

One more question: what if the cache is full and holds an expired item? Then the expired item should go first, not a good one. To find it fast, keep a heap of pairs `(expires_at, key)`.

Each dict value is now a small dataclass `Entry` with `value` and `expires_at`. `math.inf` means "never". `get` calls `_drop_expired` before it looks. The rest of the change is here:

```{.python include="code/ch19/ch19_lru_stage2.py" region="stage2"}
```

The heap can hold old news. Suppose "a" got a TTL of 5 and then a new value without a TTL. The old heap item is still there. So the code checks the real entry in the dict before it deletes.

```{.python include="code/ch19/test_ch19_lru.py" region="test2"}
```

We use `time.monotonic` because this clock never goes back. The normal `time.time` can go back when somebody corrects the system clock [S11].

**Cost:** each `put` adds at most one heap item, and each heap item leaves once. So over many calls the average cost is O(log n), where n is the size of the heap.

### Stage 3: a limit in bytes

"Count bytes, not items." Ask what counts as size. We count the value plus the key in UTF-8, the usual way to store text as bytes.

The entry now stores its size, and `_used` holds the sum. One `put` may drop several items. All removals go through `_remove`.

```{.python include="code/ch19/ch19_lru_stage3.py" region="put"}
```

Look at the order in `put`. First check the input, then remove the old value, then make space. If the new value can never fit, the old one is still removed. If you kept it, the next `get` would return old data as if it were current.

### Stages 4 and 5: threads and statistics

"Many threads use it. And we want to see how good the cache is."

One lock around each public method is the right first answer. `get` needs it too, because `get` moves items and drops expired ones.

```{.python include="code/ch19/ch19_lru_final.py" region="stats"}
```

```{.python include="code/ch19/ch19_lru_final.py" region="get"}
```

`put` keeps its code from stage 3, but the body moves into `with self._lock`. `_stats.used_bytes` takes the place of `_used`. The loop that makes space adds one to `evictions`, and `_drop_expired` adds one to `expirations`. Each kind of removal already has its own place, so this needs only a few new lines.

One more fix belongs here. Many writes to one key with a long TTL fill the heap with old news. That is a memory leak. So `put` ends with this clean-up:

```{.python include="code/ch19/ch19_lru_final.py" region="shrink"}
```

Read the clock inside the lock, so that times go up in the order of the calls. Methods with an underscore never take the lock. A normal `Lock` would block for ever if the same thread took it twice. The method `stats` takes the lock and returns a copy, so the caller cannot change our numbers.

Now a thread test. `run_threads` is a small helper that starts the threads and collects errors.

```{.python include="code/ch19/test_ch19_lru.py" region="threads"}
```

Does this test really find a missing lock? We took the lock away and ran it 160 times on Python 3.13. The code was now broken, but 76 of the 160 runs passed. The number changes with the load of the machine. So one green run proves little. Run a thread test many times, and check that it fails without the lock.

::: {.say title="Why the lock is needed"}
"One simple operation on a dict is safe between threads. But I read, then decide, then write. Another thread can run between these steps. So the whole step needs one lock."
:::

The Python documentation also recommends a lock instead of trusting the inner locks of built-in types [S12].

### Follow-up questions

**The single lock is too slow. What now?** First measure. Then split the cache into, for example, 16 small caches, each with its own lock. The hash of the key picks the small cache. The order of use is then exact only inside each part.

**100 threads miss the same key at once. What happens?** All 100 load it from the slow source. Fix: the first thread loads, the others wait for its result. You keep one lock or future per key that is loading.

**Is `used_bytes` the real memory?** No. Python objects, the dict and the heap need extra space. Set the limit lower than the free memory.

::: {.mistake title="LRU cache"}
Forgetting that `get` changes the order. Dropping an item on an update of an existing key. Leaving an old value in place when the new one is too big. Changing the byte counter in three places. Testing `if value:` when an empty value is a valid value.
:::

## Problem 2: rate limiter

::: {.reported title="Rate limiter per user and global (Anthropic)"}
"Write a rate limiter with a limit per user and a global limit."

One prep guide marks it as an Anthropic favourite and tells you to expect deep questions about many servers [S3]. It names no candidate, so treat the company name as weak evidence. The problem is useful for every company.
:::

A rate limiter decides if a request may pass. For example: at most 100 requests per user per minute.

| You ask | Answer we assume |
|---|---|
| Does a refused request count? | No |
| Can a limit be 0? | No, raise an error |
| Reject or wait? | Reject, and say when to try again |
| Are short bursts fine? | Ask; it decides the algorithm |
| One process or many servers? | One first, many later |

All times are whole nanoseconds, so there are no rounding errors from float numbers. `SECOND` is 1,000,000,000, and the clock is `time.monotonic_ns`.

### Stage 1: fixed window

Cut time into windows of equal length. Count the requests in the current window.

```{.python include="code/ch19/ch19_rate_limiter.py" region="fixed"}
```

It needs only two numbers per user. But it has a weak point at the border between two windows:

```{.python include="code/ch19/test_ch19_rate_limiter.py" region="test1"}
```

### Stage 2: sliding window log

Keep the time of each allowed request. Count only those in the last `window_s` seconds.

```{.python include="code/ch19/ch19_rate_limiter.py" region="sliding"}
```

This is exact. In no period of `window_s` seconds can more than `limit` requests pass. The price is memory: up to `limit` times per user. With one million users and a limit of 100, the raw numbers alone need 800 MB.

### Stage 3: token bucket

Think of a bucket with tokens. Each request takes one. New tokens come at a steady rate, until the bucket is full. So the size of the bucket is the largest burst.

```{.python include="code/ch19/ch19_rate_limiter.py" region="bucket"}
```

Why the small units? Take `Limit(20, 10)`: a bucket of 20 tokens and 10 new tokens per second. One token is 1,000,000,000 units, so the full bucket has 20,000,000,000 units. Each nanosecond brings exactly 10 units. All numbers stay whole, so the result is exact. In an interview you can also keep the tokens as a float. Then say that you never compare floats with `==`.

Now the largest burst with the same limit. In any one second at most 20 + 10 = 30 requests can pass. In any 60 seconds it is at most 20 + 600 = 620. So the long-term rate is right, and short bursts are possible.

No background job adds tokens. We calculate the new ones when somebody asks. So a million idle users cost no work.

| Algorithm | Memory per user | Weak point |
|---|---|---|
| Fixed window | 2 numbers | Double load at the border |
| Sliding log | Up to `limit` numbers | Memory for large limits |
| Token bucket | 2 numbers | Allows bursts, you must want them |

### Stage 4: two limits together

Now a request must pass the user limit and the global limit. The common bug is to take a user token first and then see that the global limit says no. The user has paid and got nothing.

The fix has two steps: ask both, then take from both. One lock covers both steps.

```{.python include="code/ch19/ch19_rate_limiter.py" region="both"}
```

```{.python include="code/ch19/test_ch19_rate_limiter.py" region="test4"}
```

A random test compares this code with exact fractions. In a thread test, six threads fight for 120 tokens, and exactly 120 requests must pass.

The dict of users still grows for ever. But a full bucket behaves like a new one, so a clean-up can delete all full buckets (see `forget_idle_users` in the code folder).

### Stage 5: many servers

With several servers, the counts must live in one shared place. Redis is a common choice. It is a fast in-memory database. But a shared place is not enough:

```mermaid {caption="Two servers read before one writes. Both say yes, although only one place is free."}
sequenceDiagram
  participant A as Server A
  participant R as Redis
  participant B as Server B
  A->>R: read: 9 of 10
  B->>R: read: 9 of 10
  A->>R: write 10
  B->>R: write 10
```

The fix is the same as in stage 4: check and change in one step. In Redis you get this with a small script in the language Lua. While a script runs, Redis runs nothing else. So no other client can see a half-done state [S9]. But Redis does not undo a script that fails in the middle. So our script does all checks first and writes only at the end. It is the token bucket for any number of limits:

```{.lua include="code/ch19/ch19_take_tokens.lua" region="lua"}
```

We tested this script on a real Redis 7.0 server with eight clients at the same time. Nobody expects it from memory. You should be able to explain these points:

- **One script checks both limits.** Keep it short, because it blocks all other Redis work while it runs [S9].
- **The script checks its input.** Without this check, a negative cost would add tokens. A cost above the capacity would wait for ever.
- **Redis gives the time.** The clocks of your servers are never exactly the same.
- **Keys delete themselves.** `PEXPIRE` removes a bucket shortly after it would be full again.
- **Redis Cluster splits keys over many machines.** An operation on several keys needs them in the same slot. A part of the name in braces, such as `{limits}`, forces this [S10]. But then all buckets sit on one machine.
- **The global key is hot.** Every request touches it. At very high load, each server can take tokens in blocks, for example 50 at a time. The long-term rate stays right. A short burst can be larger by the tokens that servers still hold.
- **Lua numbers are floats.** They are exact up to about 9,000,000,000,000,000. So keep `capacity` times `period` (in seconds) below 9 billion. Above that, the units are no longer exact.
- **Redis can fail.** Then you let everything pass ("fail open") or nothing ("fail closed"). Ask the customer. For a public API, open is often better. For an expensive model, closed can be better.

### Follow-up questions

**What does the client see?** For a web API: status code 429 and a `Retry-After` header with the seconds to wait. Our `retry_after_ns` gives this number. Round it up.

**How do you limit tokens of a language model, not requests?** Use the `cost` parameter. You do not know the output length before the call. So reserve an estimate first, and correct it after the call.

**What if somebody changes a limit?** In the Redis version the stored units depend on the period. Put a version number of the limit into the key name. Then the change starts with fresh buckets.

::: {.mistake title="Rate limiter"}
Taking from one limit before you check the other. Using float seconds and then comparing for equality. Reading the clock before you wait for the lock. Reading and writing Redis in two calls. Never deleting old users.
:::

## Problem 3: key-value store with save and load

::: {.reported title="Store and restore state as bytes (OpenAI)"}
"Here are key-value pairs and helpers that turn a string into bytes. Save the state and load it again."

A prep guide lists it for OpenAI FDE interviews [S1]. A community page also has it for OpenAI and adds a follow-up: files may have only a fixed small size [S8]. A second guide lists a store that returns a value from the past [S4]. No candidate report is known to us.
:::

| You ask | Answer we assume |
|---|---|
| Which characters can keys have? | All: empty, new lines, emoji |
| Can I use JSON or pickle? | No, build the format yourself |
| What if the file is damaged? | Raise an error, keep the old state |
| Does it fit in memory? | Yes |

### Stage 1: length prefix

The first idea of many people is `key:value` with a new line at the end. It breaks when a key contains `:`. Do not look for a "safe" separator. Write the length first, then the data. The reader then knows exactly how many bytes to take.

| Part | Bytes for key "k" and value "ü" |
|---|---|
| File type and version | `KV1` and a new line |
| Key: length, then data | `0 0 0 1`, then `k` |
| Value: length, then data | `0 0 0 2`, then `C3 BC` |
| Checksum of all bytes above | 4 bytes |

The length counts **bytes, not characters**. "Köln" has 4 characters but 5 bytes. The Arabic letter "س" is one character and 2 bytes. A simple emoji is one character and 4 bytes. This is the most common bug in this problem.

```{.python include="code/ch19/ch19_kv_stage1.py" region="format"}
```

```{.python include="code/ch19/ch19_kv_stage1.py" region="store"}
```

`struct.pack(">I", n)` writes a number as exactly 4 bytes. The `>` fixes the byte order, so the file works on every machine. The checksum (CRC32) finds accidental damage. It does not stop an attacker, who can calculate a new one.

The test cuts the data at each place and changes each single byte. Each time, `loads` must raise `CorruptData`, and the old state must survive.

```{.python include="code/ch19/test_ch19_kv.py" region="damage"}
```

To write a file safely, write a new file first and then swap the names. After a crash you find the old file or the new one, never a half one. For full safety after a power cut, also call `os.fsync` on the folder.

```{.python include="code/ch19/ch19_kv_stage1.py" region="file"}
```

**Cost:** `dumps` and `loads` are O(total bytes) in time and memory. We join a list of parts at the end. Adding to one long bytes value again and again would be O(n squared).

**Follow-up: each file may have at most 1 KB.** Cut the finished bytes into parts of 1,024 bytes, not the entries. The order of the steps is important:

1. Give the parts of each save new names with a save number: `s7-part-0`, `s7-part-1`. Never write over the parts of the last save.
2. Write one small index file last. It holds the save number and the number of parts.
3. Then delete the old parts.

If you crash before step 2, the old index and the old parts are still complete. To load, join all parts before you decode, because a character can be cut in two. We tested a crash after each single part.

If the data does not fit in memory, write entry by entry into a buffer. Each time it has 1,024 bytes, write a part. `zlib.crc32(part, crc)` updates the checksum part by part.

### Stage 2: keys that expire

In Problem 1 we used the monotonic clock. Here it is wrong. Its start point is not defined, so a saved value means nothing after a restart [S11]. Save the wall clock time at which the key ends. Do not save "500 ms left", or the key would live longer after each restart.

The file format changes, so it gets a new version, `KV2`. Old files must still load. The clock is now `time.time_ns() // 1_000_000`, the wall clock in milliseconds.

```{.python include="code/ch19/ch19_kv_stage2.py" region="format"}
```

```{.python include="code/ch19/ch19_kv_stage2.py" region="access"}
```

`dumps` adds 8 bytes with the end time to each entry and leaves out dead keys. `loads` accepts both versions. Only its inner loop changes:

```{.python include="code/ch19/ch19_kv_stage2.py" region="loop"}
```

The test saves a key that has 1 ms left and loads it in a new store. The key must die after 1 ms, not after a full new TTL.

### Stage 3: transactions

"Add `begin`, `commit` and `rollback`. They can be nested." A transaction is a group of changes that you keep or throw away together.

Do not copy all data at `begin`. Put a new empty dict on top. Writes go to the top dict. Reads look from the top down. A delete needs a marker, because a lower dict can still have the key. `set` is the same as before, but it ends with `self._write(key, Entry(value, end))`.

```{.python include="code/ch19/ch19_kv_stage3.py" region="stage3"}
```

The hard case is a key that expired in the top layer. It must not show the old value from the layer below:

```{.python include="code/ch19/test_ch19_kv.py" region="test3"}
```

`dumps` saves only the committed data, the lowest dict.

**Cost:** `begin` and `rollback` are O(1). `commit` is O(changes). `get` is O(open levels). The random test compares this with the slow way: a full copy of the data at each `begin`.

### Stage 4: read the past

"What was the value at 10:15?" Keep all writes of a key, sorted by time. Then `bisect` finds the last write at or before that time.

```{.python include="code/ch19/ch19_kv_history.py" region="history"}
```

A read costs O(log n) for n writes of this key. A write at the end is cheap. A late write costs O(n), because the list must move items.

### Follow-up questions

**How do you save without stopping all writes?** Take a snapshot: copy the dict, which is fast because it copies only references. Then write the copy to disk in the background. This is safe because an `Entry` never changes: a new `set` makes a new one.

**The state is big. Must you write it all after each change?** No. Add each change to the end of a log file. After a crash, load the last full save and run the log again. Databases call this a write-ahead log.

**What about memory?** Dead keys that nobody writes again stay in the dict until the next save. A real store removes them in the background, for example with the heap from Problem 1.

**Are "ü" and "u" plus two dots the same key?** For Python they are different strings. If users type the keys, normalise them first with `unicodedata.normalize("NFC", key)`.

::: {.mistake title="Save and load"}
Counting characters and not bytes. Trusting a length from a damaged file. Changing the live state while the load can still fail. Using `pickle` for data from outside: loading a bad pickle can run code. Changing the format without a version number.
:::

## Problem 4: credits that expire

::: {.reported title="Credit system (OpenAI)"}
"Build a credit system. Credits have different expiry dates and rules for their use."

A prep guide lists it for OpenAI FDE interviews [S1]. No candidate report is known to us. A question site has a close version for OpenAI software engineers. There you add credits, subtract them and ask for the balance. Calls can arrive out of time order [S5]. That page leaves the border cases open, so you must ask.
:::

This problem is about exact rules, not about hard code. Write your rules down before you code:

- **Rule 1.** A grant (one block of credits) is valid from its start time. At `expires_at` it is no longer valid.
- **Rule 2.** A spend takes the credits that expire first. If two grants end together, the older one pays first.
- **Rule 3.** A spend is all or nothing. If the credits are not enough, it is refused and takes nothing.
- **Rule 4.** Amounts are whole numbers above zero. A grant must end after it starts.

### Stage 1: calls in time order

A heap keeps the grant that expires first on top. We also keep the sum, so `balance` does not add up all grants.

```{.python include="code/ch19/ch19_credits.py" region="stage1"}
```

```{.python include="code/ch19/test_ch19_credits.py" region="test1"}
```

**Why is "expires first" a good order?** Suppose a plan uses a long credit now, although a shorter one is also valid now. If the plan uses the short one later, swap the two. The long one is still valid at that later time, because it lives longer. If the plan never uses the short one, use it now and keep the long one. In both cases the plan is not worse.

So if any split can pay for all spends, this rule can too. We checked this against all possible splits in 1,500 small random cases. If the credits are too few for everything, there is no such promise. Paying an early request can leave less for a bigger one later.

**Cost:** `add` is O(log n). `spend` and `balance` can remove many grants in one call. But each grant is removed only once, so the average is O(log n) too.

### Stage 2: events out of order

"Events come over a network. An event from 10:00 can arrive after one from 11:00."

Now an answer from the past can change. The safe design is to keep all events, sorted by the time when they happened. To answer a question, run them again from the start. Stage 1 becomes the engine. We need three more rules:

- **Rule 5.** At the same time, grants come before spends. After that, the event id decides. So the arrival order never matters.
- **Rule 6.** The same event id twice is one event. Networks often deliver twice.
- **Rule 7.** You know which spends are refused only after the replay. A late event can change it.

```{.python include="code/ch19/ch19_credits.py" region="stage2"}
```

```{.python include="code/ch19/test_ch19_credits.py" region="test2"}
```

The strongest test follows from the design. Shuffle the events, and the answers must stay the same as in the slow reference that gets them in order.

Rule 3 is a business choice. Say the other options and let the interviewer pick:

| If credits are not enough | Good for |
|---|---|
| Refuse the whole spend | A check before the work starts |
| Take what is there, record the rest | Usage that already happened |
| Allow a negative balance | Customers who pay by invoice |

**Cost:** `balance` is O(n log n) for n events, because it replays. A new event costs at most O(n), because the sorted list must move items. This is fine for a stage. If they ask for speed, save the state after, for example, each 1,000 events. A late event makes only the saves after its time invalid.

### Stage 3: scopes

"Some credits pay only for images. Others pay for everything." A scope says what a credit can pay for. We use `"*"` for "everything". The code calls it `ANY`.

One heap is no longer enough. The top grant may have the wrong scope. So keep one heap per scope. A request looks at two heaps, its own scope and `"*"`, and compares the two top grants.

`add` puts the grant into the heap of its scope. `_move_to` drops expired grants from all heaps. The new part is this:

```{.python include="code/ch19/ch19_credits.py" region="stage3"}
```

If both expire at the same time, we use the narrow credit first. It is good for less, so the general one is worth more later.

**Cost:** `balance` and `spend` are O(n) here, because we add up the two heaps. Keep one running sum per scope if they ask for speed.

But now "expires first" is not always the best rule. This test shows it:

```{.python include="code/ch19/test_ch19_credits.py" region="test3"}
```

With the image credit first, both requests would have been paid. So with scopes the order is a policy, not a fact of mathematics. Say this aloud, and ask which policy the customer wants. In the code folder, the class `ScopedLedger` joins stages 2 and 3.

### Follow-up questions

**Two requests spend at the same time. What can go wrong?** Both see enough credits and both take them. In one process, use a lock. In a database, lock the account row or use one atomic update.

**How do you explain a balance to an angry customer?** Store for each spend which grants paid for it. Then you can show every step. This is a good reason to keep all events.

**How late can an event be?** Agree on a limit, for example 48 hours. After that you can close the period and delete old events. Later events become a correction in the next period.

::: {.mistake title="Credits"}
Starting to code before you know if the end time is included. Taking part of a spend before you see that it is not enough. Letting the arrival order change the result. Adding the balances of two scopes: the general credits would count twice.
:::

## Problem 5: infection on a grid

::: {.reported title="Infection spread in stages (OpenAI)"}
"Simulate an infection on a 2D grid. Pass the tests of each stage before the next one."

A prep guide lists it for OpenAI FDE interviews [S1]. No candidate report is known to us. A question site has a close version for an OpenAI machine learning role. It has immune, recovered and empty cells, and you return the grid after some days [S7]. The pages do not give exact rules. The rules here are ours.
:::

The letters: `H` healthy, `X` infected, `M` immune, `R` recovered, `.` empty place.

| You ask | Answer we assume |
|---|---|
| Which cells are neighbours? | Up, down, left, right |
| Do changes happen at the same time? | Yes, once per day |
| What if some people are never reached? | Return `None` |
| Can there be several first cases? | Yes, or none |

### Stage 1: how many days until all are infected

Use breadth-first search (BFS). It visits cells in the order of their distance. The first day that reaches a cell is its infection day. Put all first cases into the queue at the start.

```{.python include="code/ch19/ch19_infection.py" region="stage1"}
```

```{.python include="code/ch19/test_ch19_infection.py" region="test1"}
```

**Cost:** each cell enters the queue at most once and looks at four neighbours. So time and memory are O(rows x columns). A grid of 500 x 500 has 250,000 cells.

### Stage 2: immune people

Immune people never get sick and never pass it on. How many lines change? None. The code asks `== HEALTHY`, so an immune cell already blocks the way. It is also not in the count of people who must be infected. Say why it works, and prove it with tests:

```{.python include="code/ch19/test_ch19_infection.py" region="test2"}
```

### Stage 3: recovery

"A person is sick for D days, then recovers and stays immune. Return the grid after K days."

Fix the timing with one example, D = 2. On day 0 a person is `X`. She can infect others on day 1 and on day 2. On day 2 she becomes `R`. All changes of one day look only at the state of the day before.

```{.python include="code/ch19/ch19_infection.py" region="stage3"}
```

```{.python include="code/ch19/test_ch19_infection.py" region="test3"}
```

There is a shortcut. A sick person infects all healthy neighbours on the first possible day. So recovery does not change who gets sick, or when. The BFS from stage 1 already knows it all. A person with infection day d is `X` from day d to day d + D - 1, and `R` after that.

```{.python include="code/ch19/ch19_infection.py" region="formula"}
```

A random test checks that the simulation, this shortcut and a slow full scan give the same grid. The shortcut fails when the rules change. Examples: immunity ends after some days, or a person needs two sick neighbours. Then you need the simulation.

### Follow-up questions

**There are several strains, and two reach a person on the same day. Who wins?** Ask for the rule, for example "the earlier letter". Do not let the order of your loop decide. First collect all claims of the day, then choose, then write.

**Some cells have doors that open on a given day.** The arrival day is then `max(day + 1, opening day)`. Steps no longer all have the same length, so a simple queue is wrong. Use a heap and always take the earliest day. This is Dijkstra's algorithm. The code folder has a tested version, `infection_day_with_doors`. It works for people who stay sick. With recovery, a person can recover before the door opens.

**The grid is very large, but few people are sick.** Keep only the people in a dict, not the empty cells. Then the work per day depends on the sick people, not on the size of the map.

**Why not depth-first search?** It follows one path to the end first. It can reach a cell by a long way before the short one, so the days would be wrong.

::: {.mistake title="Grid simulation"}
Changing the grid while you still read it, so an infection jumps two cells in one day. Running one BFS per first case. Using `[[0] * cols] * rows`, which repeats the same row. Forgetting the grid with no infected cell.
:::

## Problem 6: pay for deliveries

::: {.reported title="Delivery rate in several steps (OpenAI)"}
A candidate report from May 2026 and a prep guide name a "delivery rate" calculation with several steps for an OpenAI FDE screen. After it came questions about time and memory [S1, S13]. The candidate says that the screen was AI-enabled (see Chapter 21) and the task was easy [S13]. The exact task is not public. We designed a likely version, and our stages 2 and 3 are harder.
:::

"Drivers are paid per minute. Calculate the pay for each driver." The company in this problem is invented.

| You ask | Answer we assume |
|---|---|
| Which unit for time? | Whole minutes since day 0, 00:00 |
| Is the end minute paid? | No |
| Which unit for money? | Whole cents |
| When do we round? | Once, at the end, half a cent goes up |

### Stage 1: pay per delivery

Never use float for money. In Python, `0.1 + 0.2 == 0.3` is `False`. Count whole cents.

```{.python include="code/ch19/ch19_delivery_pay.py" region="stage1"}
```

### Stage 2: overlapping deliveries

"A driver can carry two orders at once. We pay the driver's time, not the orders." So each minute counts once. Sort the time spans by start. Join a span with the last one if they overlap.

```{.python include="code/ch19/ch19_delivery_pay.py" region="stage2"}
```

```{.python include="code/ch19/test_ch19_delivery_pay.py" region="test12"}
```

Omar's two trips are 60 minutes in stage 1, so 1,800 cents. But he worked only from 11:30 to 12:20. That is 50 minutes, so 1,500 cents.

**Cost:** O(n log n) time because of the sort, O(n) memory.

### Stage 3: peak hours

"From 12:00 to 13:00 we pay 150 percent." You could look at each minute of each trip. That is correct but slow for long periods. A better way is a table of running sums for one day. `sums[m]` is the total percent of the first `m` minutes. Then the value of any time span is one subtraction.

```{.python include="code/ch19/ch19_delivery_pay.py" region="stage3"}
```

```{.python include="code/ch19/test_ch19_delivery_pay.py" region="test3"}
```

In the last case, rounding each minute gives 150 cents, rounding once gives 149. One cent per trip is 10,000 euros for a million trips. So always ask when to round.

**Cost:** the table needs 1,441 numbers, once. After the sort, each span costs O(1).

### Follow-up questions

**What about the change to summer time?** Measure the length of a trip in UTC, the world standard time. Use the local time only to decide if a minute is in the peak. Our day table assumes days of 1,440 minutes, so it needs a change for the two special days.

**A trip is corrected after we paid. What now?** Give each message about a trip a version number, and let the highest version win. Never change an old payment. Calculate the right total again, subtract what was paid, and pay the difference. The difference can be negative. Then ask the customer what to do, because that is a legal question too.

**10 million trips per night?** Each driver is independent, so split the work by driver over many machines.

::: {.mistake title="Money and time spans"}
Using float for money. Rounding inside the loop. Forgetting `max` when a short trip lies inside a long one. Forgetting trips over midnight.
:::

## Problem 7: from stack samples to events

::: {.reported title="Sampled call stacks (Anthropic)"}
"A profiler looks at the program every few milliseconds and saves the call stack. Turn these samples into start and end events."

A prep guide lists it for the Anthropic FDE coding round [S2]. No candidate report is known to us. A question site has it for Anthropic software engineers. There the hard part is a filter: a function counts only after n samples in a row [S6].
:::

A call stack is the list of functions that are running now, from the outside to the inside. A profiler is a tool that shows where a program spends its time.

| You ask | Answer we assume |
|---|---|
| Order of names in a stack? | Outermost first |
| Are the times sorted? | Yes, each one larger than the last |
| What is open after the last sample? | End it at the last time |
| Can a function call itself? | Yes |

### Stage 1: compare neighbours

Take two samples that follow each other. The frames at the start that are equal are still running. A frame is one place in the stack. All other old frames have ended, the innermost first. All other new frames have started, the outermost first.

```{.python include="code/ch19/ch19_stack_trace.py" region="stage1"}
```

```{.python include="code/ch19/test_ch19_stack_trace.py" region="test1"}
```

Many people compare the two samples as sets of names. That fails for recursion, when a function calls itself. The set of `["f", "f"]` is the same as the set of `["f"]`. Position matters. And once one frame differs, everything inside it is a new call, even with the same name:

```{.python include="code/ch19/test_ch19_stack_trace.py" region="recursion"}
```

**Cost:** O(total length of all stacks) time. Memory is O(depth), because we keep only one stack. The function is a generator, so it also works on a stream that never ends.

::: {.say title="A limit of the data"}
"Two equal samples can hide something. The function may have ended and started again between them. The samples cannot show it. So my events are an estimate, and the error is at most about one sampling step."
:::

### Stage 2: remove noise

"One wrong sample should not create an event." The rule has two halves. A frame starts only after it was in N samples in a row. An active frame ends only after it was missing in N samples in a row. So one wrong sample does not cut a long call into two.

You know both facts late, after N samples. But the event must carry the time of the **first** sample of this run.

A frame is the same one only if its depth, its name and all its callers are the same [S6]. This is why the code compares the starts of the stacks. We keep two lists of counters:

- `present`: for each frame of the last sample, in how many samples in a row it was there.
- `absent`: for each frame that we reported, in how many samples in a row it was missing.

Follow one example by hand, with N = 2:

| Sample | Counters after it | Events written |
|---|---|---|
| 10: A, B | A there 1, B there 1 | none |
| 20: A, C | A there 2, C there 1 | start A at 10 |
| 30: A, C | A there 3, C there 2 | start C at 20 |
| 40: empty | A missing 1, C missing 1 | none |
| 50: empty | A missing 2, C missing 2 | end C at 40, end A at 40 |

B was there only once, so it never appears. Look at the times: each event is written one sample late, but with the time of the sample before. In general, all that you confirm now began N - 1 samples ago. A deque with `maxlen=n` keeps the last N times, so this time is always `times[0]`.

```{.python include="code/ch19/ch19_stack_trace.py" region="stage2"}
```

```{.python include="code/ch19/test_ch19_stack_trace.py" region="test2"}
```

Why can the first `while` look only at the last active frame? If an outer frame is missing, its inner frames are missing too. So the counter of the innermost frame is never smaller than the others.

We tested this on 3,000 random inputs. The reference looks at each full path, such as `("main", "work")`, and follows the rule word by word. With N = 1, the filter gives the same events as stage 1.

Say two border cases aloud. A frame that is seen in fewer than N samples in a row is never reported, also at the end of the input. And a reported frame that is missing in the last samples, but fewer than N, ends at the last time [S6].

### Follow-up questions

**How do you find the slowest function?** Add up end minus start per name. For the time inside the function itself, subtract the time of its direct children. With recursion, count only the outermost frame of a name. If you count all, the same time counts twice.

**Several threads?** Keep one state per thread id. The function stays the same.

::: {.mistake title="Stack samples"}
Comparing sets of names. Ending the outer function before the inner one. Forgetting to close what is still open. Giving the late time to a start event in the filter. Putting all samples in a list when the interviewer said "stream".
:::

## How to train with these problems

Take one problem per day. Hide the solution, set a timer for 60 minutes and speak aloud. After each stage, run the tests of this book against your code. Do it again after a week, with one new rule that you invent, for example "a user can have two plans". Do not learn the answers by heart. Learn to change your own code calmly.

## Check yourself

1. Why does `get` in an LRU cache need the lock?
2. Your cache is full. One item is expired, but it was used a second ago. Which item goes?
3. A fixed window allows 5 requests per 10 seconds. What is the most that can pass in one second?
4. Why is `len(text)` wrong as a length prefix?
5. Why does the cache use the monotonic clock, but the saved store the wall clock?
6. When is "spend the credit that expires first" not the best rule?
7. Two stack samples are `["a", "b", "c"]` and `["a", "x", "c"]`. Which events do you write?

::: answer
1. It changes the order of use and drops expired items. So it writes, too.
2. The expired one, because it is worth nothing. The least recently used item goes only if nothing is expired.
3. Ten: five at the end of one window and five at the start of the next.
4. It counts characters. The file has bytes, and one character can need up to four bytes in UTF-8.
5. The cache lives in one process and needs a clock that never goes back. A saved time must still mean something after a restart.
6. When some credits can pay only for some things. Then a general credit can be worth more than one that lives longer.
7. End c, end b, start x, start c. The new c has another caller, so it is a new call.
:::

## Remember

- Say the task back, ask three to five questions, and write the rules down.
- Stage 1 is small, correct and tested. Then say the cost. Never go on while a test is red.
- Pass the clock in. Do each kind of change in one place only.
- Check everything first, then change everything: limits, loads and spends.
- Test against a slow and simple version with random input and a fixed seed.
- Ask about borders, ties, late events and duplicates before the interviewer does.
- Use whole numbers for money and time.

## Sources

S1. OpenAI Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/openai-forward-deployed-engineer-interview (read 23 Dec 2026)
S2. Anthropic Forward Deployed Engineer interview guide, Aced. https://www.aced.io/guides/anthropic-forward-deployed-engineer-interview (read 23 Dec 2026)
S3. Forward Deployed Engineer interview guide 2026, copy of a prep-site guide, Harvard FAS career services. https://careerservices.fas.harvard.edu/blog/2026/08/01/forward-deployed-engineer-interview-the-definitive-2026-guide-fde/ (read 23 Dec 2026)
S4. OpenAI Forward Deployed Engineer interview, IGotAnOffer. https://igotanoffer.com/en/advice/openai-forward-deployed-engineer-interview (read for the research files of this book, Dec 2026)
S5. Implement a GPU credit ledger with expiring grants and out-of-order operations, PracHub. https://prachub.com/interview-questions/implement-a-gpu-credit-ledger-with-expiring-grants-and-out-of-order-operations (read 23 Dec 2026)
S6. Generate function profiling events from stack samples, PracHub. https://prachub.com/coding-questions/generate-function-profiling-events-from-stack-samples (read 23 Dec 2026)
S7. Simulate infection spread with immunity and recovery, PracHub. https://prachub.com/interview-questions/simulate-infection-spread-with-immunity-and-recovery (read 23 Dec 2026)
S8. KV store serialize and deserialize, Hello Interview community question. https://www.hellointerview.com/community/questions/kv-serialize-deserialize/cm6xw6unw00003b6qz67bpfaj (read 23 Dec 2026)
S9. Scripting with Lua, Redis documentation. https://redis.io/docs/latest/develop/programmability/eval-intro/ (read 23 Dec 2026)
S10. Redis cluster specification, Redis documentation. https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/ (read 23 Dec 2026)
S11. time: time access and conversions, Python documentation. https://docs.python.org/3/library/time.html (read 23 Dec 2026)
S12. Python support for free threading, Python documentation. https://docs.python.org/3/howto/free-threading-python.html (read 23 Dec 2026)
S13. OpenAI Forward Deployed Engineer interview experiences, Aced. https://www.aced.io/guides/openai-forward-deployed-engineer-interview/experiences (read 23 Dec 2026)
