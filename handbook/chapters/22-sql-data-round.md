# SQL and data round

After this chapter you can work through a SQL or data interview in a calm order. You know 17 common problem types, from easy to hard, and one data analysis task. For each problem you know what to ask first and which mistake is usual.

::: {.added title="Start here"}
**In plain words:** This chapter trains the SQL and data round. You learn 17 common problem types, from easy to hard, and a calm order of work. Most AI projects stand on clean data.

**Time:** about 30 minutes to read and 40 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch22
python3 calc_ch22.py
```

**You should see:**

```text
ms: [44.519, 14.341, 0.029] speed-up: 3.1 1535
pages: [7353.0, 26.0] MB: 60.235776
planner guess before: 245.0 real rows: 139
```

The script checks the numbers in this chapter. There is no `out_*.txt` file for it. Then solve one easy SQL problem on paper before you read the answer.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. The `.sql` files and their tests need PostgreSQL and the psycopg library. That part is optional.

**Go further:** read "Set up your laptop for the labs" in this edition.
:::

## What to expect

The evidence for this round is thin. Our question bank has more than 300 items, and only nine are about SQL and data. This is what the sources say:

- **Salesforce:** a candidate reports basic SQL in the online test [S1].
- **Databricks:** our research recorded a candidate report (August 2026) of a recruiter call about ETL and Spark [S2]. When we opened the page again in December, the report was not visible.
- **Anthropic:** a second-hand account of a senior onsite names SQL questions and a dataset about cloud capacity [S3]. The writer was not the candidate.
- **Palantir:** a prep site lists SQL with joins and groups for a business question [S4].

The job posts are clearer. Of the 28 posts we read, 11 ask for SQL, data modelling or data pipelines (see Chapter 3). SQL can also appear inside another round.

## How to work in the round

Interviewers watch how you think. Use the same six steps each time.

1. **Say the grain of each table.** The grain is what one row means: one order, one order line, one click. Most wrong answers come from a wrong idea of the grain.
2. **Ask about the words.** What is "active"? What is "last quarter"? Which time zone?
3. **Say the grain of the result.** "One row per customer."
4. **Build in small steps.** Use one CTE per step. A CTE (common table expression) is a named part of a query that starts with `WITH`.
5. **Test with tiny data.** Take three to five rows that include a duplicate, a NULL and a customer with nothing.
6. **Say the limits.** Name what your query does not handle, and the cost on a large table.

::: say
"Before I write, let me check the grain. Orders has one row per order. Returns has one row per returned parcel, so one order can have many. If I join them directly, I count orders twice. So I first reduce returns to one flag per order."
:::

We ran every query in this chapter on PostgreSQL 16.16. The results you see are the real output. All data is invented. We show the sample rows, so you can run everything yourself. Ask which database the interviewer uses. The main differences are:

| Topic | PostgreSQL | In other engines |
|---|---|---|
| Filter a window result | Subquery or CTE | `QUALIFY` in Snowflake [S5], Databricks [S6] and DuckDB |
| First row per group | `DISTINCT ON` | `row_number()` works in all common engines |
| Count with a condition | `FILTER (WHERE ...)` | `sum(CASE ...)` works in all common engines |
| Type change | `x::numeric` | `CAST(x AS numeric)` |
| Integer division | `4 / 10` is 0 | Some engines return 0.4 |

## Easy problems

### Problem 1: users with more than one transaction

::: {.reported title="Repeat users"}
Find users with more than one transaction. This is a sample question on a prep site for Databricks [S7]. No candidate report confirms it.
:::

**Ask first:** Do failed payments and refunds count? What about purchases without a user?

```{.sql include="code/ch22/p01_repeat_buyers.sql" region="setup"}
```

```{.sql include="code/ch22/p01_repeat_buyers.sql" region="solution"}
```

```{.text include="code/ch22/out_p01_solution.txt"}
```

**Usual mistake:** grouping without a filter. Then user 8 is in the result because of a failed payment, and user 9 because of a refund. All guests form one big "user" NULL. `WHERE` filters rows before the grouping. `HAVING` filters groups after it.

### Problem 2: NULL traps

::: {.practice title="Four orders, three customers"}
One order has no status and one has no customer. How many orders are not cancelled? What is the average discount? Which customers never ordered?
:::

**Ask first:** What does a missing value mean here? "Unknown", "not yet" and "zero" need different answers.

```{.sql include="code/ch22/p02_nulls.sql" region="setup"}
```

NULL means "unknown". So `NULL <> 'cancelled'` is not true. It is unknown, and `WHERE` drops the row.

```{.sql include="code/ch22/p02_nulls.sql" region="solution"}
```

```{.text include="code/ch22/out_p02_solution.txt"}
```

`sum`, `avg`, `min`, `max` and `count(column)` skip NULL. `count(*)` counts rows. A `sum` over no rows gives NULL, not 0 [S8]. So the average discount is 10 for orders with a discount, but 5 for all orders. Both are correct answers to different questions.

**Usual mistake:** `NOT IN` with a subquery that contains a NULL. The result is never true, so you get no rows at all [S9]:

```{.sql include="code/ch22/p02_nulls.sql" region="trap"}
```

Use `NOT EXISTS`. It finds customer 12, which is correct:

```{.sql include="code/ch22/p02_nulls.sql" region="anti"}
```

### Problem 3: the latest row per group

::: {.practice title="Current shipment status"}
A table has one row per status change. Show the current status of each shipment.
:::

**Ask first:** Can two events have the same time? Which one wins? Can the time be missing?

```{.sql include="code/ch22/p03_latest.sql" region="setup"}
```

```{.sql include="code/ch22/p03_latest.sql" region="solution"}
```

```{.text include="code/ch22/out_p03_solution.txt"}
```

`event_id` breaks the tie, so the result is the same on every run. `NULLS LAST` is important. PostgreSQL puts NULL first in a descending sort. Without it, shipment S-3 gets the status "packed" from a row without a time. In PostgreSQL you can also write `DISTINCT ON`:

```{.sql include="code/ch22/p03_latest.sql" region="distinct_on"}
```

**Usual mistake:** `max(event_at)` per group, then a join back. S-2 has two events at the same time, so it appears twice.

### Problem 4: find and remove duplicates

::: {.practice title="Double contacts"}
The contacts table has the same person twice, with small differences in the e-mail. Find the duplicates. Keep the newest row.
:::

**Ask first:** What makes two rows "the same"? Which row wins? Do other tables point to the row that I delete?

```{.sql include="code/ch22/p04_duplicates.sql" region="setup"}
```

Always look before you delete:

```{.sql include="code/ch22/p04_duplicates.sql" region="find"}
```

```{.text include="code/ch22/out_p04_find.txt"}
```

```{.sql include="code/ch22/p04_duplicates.sql" region="delete"}
```

It deletes one row, contact 1. Then stop the problem from coming back:

```{.sql include="code/ch22/p04_duplicates.sql" region="prevent"}
```

**Usual mistake:** forgetting contacts without an e-mail. `PARTITION BY` puts all NULL values into one group, and all empty texts into another. Without the filter, the query deletes Chen and Emil, two real people. `IS NOT NULL` alone is not enough, because an empty text is not NULL. `trim(email) <> ''` leaves out both.

### Problem 5: running totals

::: {.practice title="Account balance"}
Show the balance after each booking, and the sum of the last three days.
:::

**Ask first:** Can a day have several bookings? In which order do they count? Are there days without bookings?

```{.sql include="code/ch22/p05_running_total.sql" region="setup"}
```

```{.sql include="code/ch22/p05_running_total.sql" region="solution"}
```

```{.text include="code/ch22/out_p05_solution.txt"}
```

**Usual mistake:** leaving out the frame. The frame is the set of rows that the window function uses. With only `ORDER BY day`, the default frame includes all rows with the same day. On 2 December it shows 120 twice, and the balance of 150 is lost.

For "last three days" use `RANGE` with an interval, not `ROWS 2 PRECEDING`. Some days have no bookings, so counting rows would include older days.

### Problem 6: top N per group, with ties

::: {.practice title="Best products"}
Show the top two products per region by revenue.
:::

**Ask first:** What do I do with equal revenue? Exactly two rows, or all products in the first two places?

```{.sql include="code/ch22/p06_top_n.sql" region="setup"}
```

```{.sql include="code/ch22/p06_top_n.sql" region="solution"}
```

```{.text include="code/ch22/out_p06_solution.txt"}
```

Saw and hammer both have 700. Choose by the answer to your question:

- **Exactly two rows:** `row_number`, with a second sort column. Without it, chance decides between saw and hammer.
- **The best two and everybody who ties with them:** `rank`. It leaves a gap after a tie.
- **The two highest revenue values:** `dense_rank`. With 900, 900 and 700, `rank <= 2` shows two products and `dense_rank <= 2` shows three.

In an engine with `QUALIFY` it is shorter. We ran this version in DuckDB:

```{.sql include="code/ch22/p06_top_n.sql" region="qualify"}
```

**Usual mistake:** `WHERE rank() OVER (...) <= 2`. A window function is not allowed in `WHERE`, because it runs later.

## Medium problems

### Problem 7: the join that counts double

::: {.practice title="Order value and payments"}
Orders have items and payments. Show the total value and the paid amount per order.
:::

**Ask first:** Can an order have several items? Several payments? None?

```{.sql include="code/ch22/p07_fan_out.sql" region="setup"}
```

Order 1 has two items (60 and 30), shipping of 10, and two payments of 50. The direct join looks fine:

```{.sql include="code/ch22/p07_fan_out.sql" region="trap"}
```

```{.text include="code/ch22/out_p07_trap.txt"}
```

It is wrong. Two items times two payments make four rows. This is called **fan-out**. The total shows 220 instead of 100. Reduce each table to one row per order first, then join:

```{.sql include="code/ch22/p07_fan_out.sql" region="solution"}
```

```{.text include="code/ch22/out_p07_solution.txt"}
```

**Usual mistake:** hiding the problem with `sum(DISTINCT price)`. It fails when two items have the same price. Compare the row count before and after each join.

### Problem 8: return rate over 30 percent

::: {.reported title="Return rate"}
You have two tables, orders and returns. Find customers whose return rate was over 30 percent in the last quarter. A prep guide lists this as a sample question, without a company and without a solution [S10].
:::

**Ask first:**

- Is the rate counted in orders, items or money?
- Does "last quarter" mean the last finished calendar quarter? In which time zone?
- Does the quarter apply to the order date or the return date?
- One order can come back in three parcels. Is that one return?
- Is a customer with one order and one return interesting?

We choose: orders placed in the last finished quarter, Berlin time, returned at any time later. An order counts as returned one time. Small customers stay in the result, but with a flag. We fix "today" at 23 December 2026, so that you get the same result. The quarter is July to September.

| Customer | Orders in the quarter | Orders that came back | Special case |
|---|---|---|---|
| 1 | 10 | 4 | None |
| 2 | 10 | 3 | Exactly 30 percent |
| 3 | 1 | 1 | Only one order |
| 4 | 6 | 1 | One return in three parcels |
| 5 | 5 | 2 | First and last hour of the quarter |
| 6 | 0 | 0 | Five orders, 10 minutes after the quarter |

```{.sql include="code/ch22/p08_return_rate.sql" region="solution"}
```

```{.text include="code/ch22/out_p08_solution.txt"}
```

Customer 2 has exactly 30 percent, not more, so the row is not there.

::: warn
In real use, write `now() AT TIME ZONE 'Europe/Berlin'` for "today". Plain `now()` or `current_date` gives wrong borders, without any error. We tested it: customer 6 then appears with 100 percent, and customer 5 is lost. Problem 13 explains why.
:::

Now look at the first version that many people write. Our session runs in UTC, like most servers. This query changes its result with the session time zone. The good one does not.

```{.sql include="code/ch22/p08_return_rate.sql" region="trap"}
```

It returns only customer 3, the one with a single order. Four mistakes:

1. **Integer division.** In PostgreSQL, 4 / 10 is 0. Only a rate of 100 percent survives.
2. **Fan-out.** Customer 4 has 6 orders. One came back in three parcels. The join makes 8 rows with 3 returns, which is 37.5 percent. The true rate is 1 of 6, or 16.7 percent.
3. **Lost last day.** `BETWEEN ... AND '2026-09-30'` ends at midnight, when 30 September *starts*. Use "from the start, before the next start".
4. **Wrong time zone.** An order at 00:30 on 1 July in Berlin is still 30 June in UTC.

If you repair only the division, you get customers 1, 3, 4 and 5. Customer 4 is wrong, and the rate of customer 5 is wrong too.

Mention one more limit: very new orders can still come back. Two days after the quarter ends, the rate is too low.

::: strong
"I show the number of orders next to the rate. One return out of one order is 100 percent, but it tells us nothing. I would agree on a minimum with the business team, for example five orders. I keep the small ones visible with a flag, so nobody thinks that they are missing."
:::

### Problem 9: streaks (gaps and islands)

::: {.practice title="Longest login streak"}
Find the longest run of days in a row with a login, for each user.
:::

**Ask first:** Do two logins on one day count once? Which time zone defines a day? If two runs have the same length, which one do I show?

```{.sql include="code/ch22/p09_streaks.sql" region="setup"}
```

An **island** is a group of days without a gap. The trick: number the days, then subtract the number from the date. Inside one island the result stays the same.

```{.text include="code/ch22/out_p09_steps.txt"}
```

The first three days have the same island value. After the gap it changes. So you group by it:

```{.sql include="code/ch22/p09_streaks.sql" region="solution"}
```

```{.text include="code/ch22/out_p09_solution.txt"}
```

**Usual mistake:** not removing two logins on the same day. The row number then moves faster than the date. On our data, the query without `DISTINCT` reports a streak from 1 to 5 December, across the gap.

### Problem 10: sessions

::: {.practice title="Sessions from clicks"}
Group clicks into sessions. A new session starts after more than 30 minutes without a click.
:::

**Ask first:** Is a gap of exactly 30 minutes still the same session? Does a session end at midnight?

```{.sql include="code/ch22/p10_sessions.sql" region="setup"}
```

Mark each first click with 1. Then a running sum of the marks gives the session number.

```{.sql include="code/ch22/p10_sessions.sql" region="solution"}
```

```{.text include="code/ch22/out_p10_solution.txt"}
```

**Usual mistake:** writing `ROWS UNBOUNDED PRECEDING` in the running sum. Two clicks can have the same time. With `ROWS`, the sum depends on which row comes first, and that order is not defined. The default frame treats equal times as one step. In DuckDB, the form with `ROWS` gave wrong sessions in our test.

The rule for this and for Problem 5: use `ROWS` only when the sort order has no ties. There, `booking_id` breaks the tie. Here we have no click ID.

### Problem 11: a funnel

::: {.practice title="Visit, cart, buy"}
How many users go from a visit to the cart to a purchase within seven days?
:::

**Ask first:** Must the steps happen in this order? When does the time limit start? Do we count users or visits?

```{.sql include="code/ch22/p11_funnel.sql" region="setup"}
```

```{.sql include="code/ch22/p11_funnel.sql" region="solution"}
```

```{.text include="code/ch22/out_p11_solution.txt"}
```

**Usual mistake:** counting users per event without looking at the order. That gives 5, 3 and 3. It counts user 4, who bought before the visit, and user 5, who bought 19 days later.

Say the limit: this query starts at the first visit only. If a user comes back a month later, you need one funnel per visit.

## Harder problems

### Problem 12: cohort retention

::: {.practice title="Do new users stay?"}
For each signup month, show the share of users who are active in the following months.
:::

A **cohort** is a group of users who started in the same month.

**Ask first:** What counts as active? Is the month still running?

```{.sql include="code/ch22/p12_retention.sql" region="setup"}
```

```{.sql include="code/ch22/p12_retention.sql" region="solution"}
```

```{.text include="code/ch22/out_p12_solution.txt"}
```

Two things matter here. The denominator is everybody who signed up, not only active users. And a month that is not finished shows NULL, not 0. A zero would look like all users left.

**Usual mistake:** building the result only from the activity table. Months without activity then disappear.

### Problem 13: dates and time zones

::: {.practice title="Orders per day in Berlin"}
Count the orders per Berlin day around 25 October 2026. The times are stored with a time zone.
:::

**Ask first:** Whose day is it: the customer's, the shop's or UTC? What does the finance report use?

```{.sql include="code/ch22/p13_time_zones.sql" region="setup"}
```

In PostgreSQL, `timestamptz` stores a point in time as UTC. It does not keep the original zone [S11]. You choose the zone when you read.

`AT TIME ZONE` has **two directions**, so check the type of your input first:

| Input | Question it answers | Result |
|---|---|---|
| `timestamptz` | What does the clock in Berlin show at this moment? | `timestamp`, without a zone |
| `timestamp` | Which moment is this clock time in Berlin? | `timestamptz` |

Problem 8 needs the second direction: a clock time in Berlin goes in, a moment comes out. With plain `now()` the input is already a `timestamptz`. So you silently get the first direction, and the borders move.

```{.sql include="code/ch22/p13_time_zones.sql" region="solution"}
```

```{.text include="code/ch22/out_p13_solution.txt"}
```

With `ordered_at::date` in a UTC session you get 2 orders on 24 October and 3 on 25 October. The Berlin result is 1, 3 and 1. To filter one day, compute both borders in the local zone:

```{.sql include="code/ch22/p13_time_zones.sql" region="range"}
```

**Usual mistake:** adding 24 hours to get the next day. On 25 October 2026 the clocks go back in Berlin, so this day has 25 hours. We checked it with the query. Also use the full name `Europe/Berlin`. An abbreviation has a fixed offset [S11]. In July, `AT TIME ZONE 'CET'` is one hour behind the real time in Berlin. But `CET` is also a full zone name, and `SET TIME ZONE 'CET'` follows summer time. We ran both.

### Problem 14: percentiles

::: {.practice title="Slow requests"}
Show the average, the median and the 95th percentile of the response time per server and in total. The server "busy" has 100 requests: 101 to 195 ms, and five of 2,000 ms. The server "quiet" has two: 90 and 4,000 ms.
:::

**Ask first:** Over which period? Do failed requests count? Do you need the total from raw values or per server?

The 95th percentile (**p95**) is the value that 95 percent of the requests stay below or reach. It shows the slow requests that an average hides.

```{.sql include="code/ch22/p14_percentiles.sql" region="solution"}
```

```{.text include="code/ch22/out_p14_solution.txt"}
```

`percentile_cont` calculates a value between two neighbours. `percentile_disc` returns a value that really exists [S8]. For the busy server the 95th value is 195 and the 96th is 2,000. So one function says 285.25 and the other says 195. 

**Usual mistake:** taking the average of percentiles. The average of 285.25 and 3,804.50 is 2,044.88. The true p95 of all requests is 1,909.75. The same number of requests per server does not help. If one server always needs 10 ms and the other 1,000 ms, the average is 505, but the true p95 is 1,000. Use the raw values, or a summary that can be merged.

### Problem 15: pivot

::: {.practice title="Tickets per month and status"}
Show one row per month and one column per status.
:::

**Ask first:** Is the list of statuses fixed? What do I do with a new one?

```{.sql include="code/ch22/p15_pivot.sql" region="setup"}
```

```{.sql include="code/ch22/p15_pivot.sql" region="solution"}
```

```{.text include="code/ch22/out_p15_solution.txt"}
```

This form works in all common engines:

```{.sql include="code/ch22/p15_pivot.sql" region="portable"}
```

**Usual mistake:** no column for the rest. When somebody adds the status "waiting", these tickets vanish. With `other` and `total`, everybody can check the sum.

### Problem 16: a slow query

::: {.reported title="Slow query"}
Find out why this SQL query is slow, and fix it. A prep guide lists it as a sample question. It expects you to talk about query plans, indexes and partitions [S10].
:::

Our table has 1,000,000 orders. This script makes it:

```{.sql include="code/ch22/p16_slow_query.sql" region="setup"}
```

The query looks for open orders of one day:

```{.sql include="code/ch22/p16_slow_query.sql" region="slow"}
```

**Ask first:** Was it always slow, or since a date? Is it slow for all inputs? How often does it run, and how fast must it be?

Then look at the plan. `EXPLAIN` shows what the database wants to do. `EXPLAIN ANALYZE` really runs the query and shows the measured times. So it also really deletes. To measure a `DELETE`, wrap it: `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` [S12]. We used `EXPLAIN (ANALYZE, BUFFERS)`.

```{.text include="code/ch22/out_p16_1_before.txt"}
```

We only added line breaks, and we turned off parallel work to keep the plan short. How to read it:

- **Seq Scan** means the database reads the whole table.
- **rows=** in the first bracket is the guess. In the second bracket it is the real number. `cost` has no unit. `actual time` is in milliseconds [S12].
- **Rows Removed by Filter** is the waste: 999,861 rows read for 139 results.
- **Buffers** counts pages of 8 kB. Here it is 7,353 pages, about 60 MB, for one small answer.

So we add an index. The column with `=` comes first, then the column with a range:

```{.sql include="code/ch22/p16_slow_query.sql" region="index"}
```

The query did not change. The new plan:

```{.text include="code/ch22/out_p16_2_index_only.txt"}
```

This is only three times faster. The index is used for `status`, but not for the date. The reason is `date(created_at)`. The index holds `created_at`, not the result of a function. So write the condition as a range on the plain column:

```{.sql include="code/ch22/p16_slow_query.sql" region="fast"}
```

```{.text include="code/ch22/out_p16_3_index_and_range.txt"}
```

Now both conditions are in `Index Cond`. The time went from 44.5 ms to 0.03 ms, and from 7,353 pages to 26. Both queries return the same 139 rows. Your times will differ.

A common next question: "What if you cannot change the query?" Then index the expression:

```{.sql include="code/ch22/p16_slow_query.sql" region="expression"}
```

We tested it: the old query uses this index for both conditions. It works because `created_at` is a plain `timestamp`. For `timestamptz`, PostgreSQL refuses the index, because the day depends on the time zone.

An index is not free. It needs space, and each write has more work. On a live PostgreSQL system use `CREATE INDEX CONCURRENTLY`, so writes can continue. For a tiny table, the full scan is often the right plan [S12].

| You see in the plan | Likely reason | Try |
|---|---|---|
| Seq Scan, many rows removed | No fitting index, or a function on the column | Index; write a range |
| Guess and real rows are far apart | Old statistics | Run `ANALYZE` |
| Nested Loop with very many loops | Bad guess, or no index on the join column | Index the join column |
| Sort with "external merge Disk" | Not enough memory for the sort | Filter earlier; fitting index |
| Plan is fast, page is slow | The app sends 1,000 small queries | One query with a join |

In a data warehouse the method is the same, but the tools differ. You usually do not add an index. You read less data: filter on the partition column and select only the columns you need.

### Problem 17: a small data model

::: {.practice title="Orders, customers, returns"}
Design tables for reports on orders and returns. A customer moves from Mannheim to Dresden. Old reports must not change.
:::

**Ask first:** Which reports do you need? What is one row? Must history stay as it was, or follow the current address?

Use a **star schema**. **Fact tables** hold events with numbers, such as order lines. **Dimension tables** describe them, such as customers. Say the grain of each fact table first.

```mermaid {caption="A small star schema. The product table is not in the code below."}
flowchart LR
  C["Customer<br/>(versions)"] --> L["Order line<br/>(fact)"]
  P["Product"] --> L
  L --> R["Return<br/>(fact)"]
```

```{.sql include="code/ch22/p17_model.sql" region="setup"}
```

The customer gets a new row for each change, with a start date and an end date. This is called a **slowly changing dimension, type 2**. The fact row points to the version that was valid on the order day:

```{.sql include="code/ch22/p17_model.sql" region="rows"}
```

```{.sql include="code/ch22/p17_model.sql" region="solution"}
```

```{.text include="code/ch22/out_p17_solution.txt"}
```

The order from 31 October stays in Mannheim. The order from 1 November counts for Dresden.

**Usual mistake:** `BETWEEN valid_from AND valid_to` when the end of one version is the start of the next. On the day of the move, both versions match. In a report join, the order counts twice. In our load, the primary key stops it with an error, which is better. Use `>=` and `<`. Nothing in these tables stops two versions that overlap, so the load must check this.

## A data analysis task in Python

::: {.reported title="Cloud capacity dataset"}
Analyse a dataset about cloud capacity and explain what you see. The only source is a second-hand account of a senior onsite at Anthropic from June 2026 [S3]. The person who wrote it was not the candidate. Treat it as a hint, not as a fact.
:::

We made our own version. The data is invented: 28 days, one row per hour, three regions, with `used` and `capacity`. The question is: "Which region needs more capacity first, and when?"

Start with the data, not with a chart. Count the problems and report them:

```{.python include="code/ch22/capacity.py" region="clean"}
```

Now choose the right number. Capacity fails at the peak, not at the average. So take the highest hour of each day. Fit a straight line through these peaks, and ask when the line reaches 90 percent. The 90 percent is an assumption, so say it.

```{.python include="code/ch22/capacity.py" region="analyse"}
```

```{.text include="code/ch22/out_capacity.txt"}
```

Now tell the story. The average points to us-1, with 82.5 percent. That is the wrong region: it is full but flat. The region ap-1 looks relaxed, with an average of 44.9 percent. But it passes the limit every night at 2 and 3 o'clock. And eu-1 grows by 0.58 points a day, so it reaches the limit in about 23 days. Count from 28 November, the last day of the data.

::: strong
"Three findings. First, ap-1 is already over 90 percent, but only for two hours each night. That looks like a batch job, so I would move the job before I buy anything. Second, eu-1 needs capacity in about three weeks. If new machines take longer, we must order now. Third, us-1 is high but stable, so I would only watch it. I am less sure about the date for eu-1. It is a straight line from 28 days, and I do not know your season or planned launches."
:::

**Usual mistake:** cleaning the data in silence. We found 24 duplicate rows and 2 empty readings, and 6 hours are not in the file. So 8 hours have no usable value. Ask why. A file that was sent twice will be sent twice again.

## If the company uses Spark

The report about Databricks names Spark versions, RDDs and DataFrames [S2]. Know the short answer.

An **RDD** is Spark's older, basic interface: a distributed collection of objects. Spark cannot see inside your functions. A **DataFrame** is a distributed table with named columns. Spark knows the structure of the data and of the calculation, so it can optimise the plan [S13]. Use DataFrames or SQL by default. Use an RDD only for unusual low-level control.

For versions, know one important change. Spark 4.0 turned on ANSI SQL mode by default [S14]. In this mode, a bad cast raises an error. Without it, you get NULL and nobody notices [S15].

## When you are stuck

::: script
"I do not remember the exact function name, so I write down what it must do."

"My result has more rows than customers. So one of my joins makes copies. I will check the returns table first."
:::

## Check yourself

1. **Why can `NOT IN` return nothing?** The list contains a NULL, so the comparison is never true. Use `NOT EXISTS`.
2. **What is fan-out?** A join that copies rows, so sums and counts are too high. Group first, then join.
3. **How do you write "last quarter" safely?** Time at or after the start, and before the start of the next quarter, in the agreed time zone.
4. **When do you use `rank` and not `row_number`?** When equal values must all stay in the result.
5. **An index on `created_at` exists, but `date(created_at) = ...` is slow. Why?** The index does not hold the function result. Write a range on the column.
6. **Why not average the p95 of ten servers?** A percentile is a position in the sorted list. You cannot average positions, even with the same number of requests per server. Use all raw values.
7. **Which number shows a capacity problem?** The peak and its trend, not the average.

## Remember

- Say the grain first. It prevents most wrong answers.
- Ask what the words mean: active, returned, quarter, day.
- Check NULL, ties, duplicates and empty groups in every solution.
- Reduce each table to the right grain before you join.
- Use half-open time ranges and full time zone names. Know the two directions of `AT TIME ZONE`.
- Show the number of rows next to each rate.
- For a slow query: read the plan, change one thing, measure again, and check that the result is the same.
- End a data task with a decision, how sure you are, and the next step.

## Sources

S1. Salesforce interview reports for forward deployed engineers, fdeprep.dev (relays a candidate post from August 2026). https://fdeprep.dev/companies/salesforce (read 23 Dec 2026)
S2. Databricks forward deployed engineer interview questions, Glassdoor. Candidate report of 12 August 2026 as recorded in our research, not visible on the page on 23 Dec 2026. https://www.glassdoor.ca/Interview/Databricks-Forward-Deployed-Engineer-Interview-Questions-EI_IE954734.0,10_KO11,36.htm (read 23 Dec 2026)
S3. Anthropic interview reports for forward deployed engineers, fdeprep.dev. https://fdeprep.dev/companies/anthropic (read 23 Dec 2026)
S4. Palantir forward deployed engineer interview, Aced (prep site). https://www.aced.io/guides/palantir-forward-deployed-engineer-interview (read 23 Dec 2026)
S5. QUALIFY, Snowflake documentation. https://docs.snowflake.com/en/sql-reference/constructs/qualify (read 23 Dec 2026)
S6. QUALIFY clause, Databricks documentation. https://docs.databricks.com/gcp/en/sql/language-manual/sql-ref-syntax-qry-select-qualify.md (read 23 Dec 2026)
S7. Databricks forward deployed engineer interview, Aced (prep site). https://www.aced.io/guides/databricks-forward-deployed-engineer-interview (read 23 Dec 2026)
S8. Aggregate functions, PostgreSQL 16 documentation. https://www.postgresql.org/docs/16/functions-aggregate.html (read 23 Dec 2026)
S9. Subquery expressions, PostgreSQL 16 documentation. https://www.postgresql.org/docs/16/functions-subquery.html (read 23 Dec 2026)
S10. Forward Deployed Engineer interview: the definitive 2026 guide, copy at Harvard FAS career services (text of a prep site). https://careerservices.fas.harvard.edu/blog/2026/08/01/forward-deployed-engineer-interview-the-definitive-2026-guide-fde/ (read 23 Dec 2026)
S11. Date/time types, PostgreSQL 16 documentation. https://www.postgresql.org/docs/16/datatype-datetime.html (read 23 Dec 2026)
S12. Using EXPLAIN, PostgreSQL 16 documentation. https://www.postgresql.org/docs/16/using-explain.html (read 23 Dec 2026)
S13. Spark SQL, DataFrames and Datasets guide, Apache Spark. https://spark.apache.org/docs/latest/sql-programming-guide.html (read 23 Dec 2026)
S14. Spark release 4.0.0, Apache Spark. https://spark.apache.org/releases/spark-release-4-0-0.html (read 23 Dec 2026)
S15. ANSI compliance, Apache Spark SQL documentation. https://spark.apache.org/docs/latest/sql-ref-ansi-compliance.html (read 23 Dec 2026)
