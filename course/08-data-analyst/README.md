# 08. Data analyst

## Reading

"Ask your data in plain English" is the pilot every manager wants and every data owner fears. Both are right. The
pattern that works: the model writes SQL, code decides whether it runs, and the SQL is shown with every answer so
an analyst can check it.

What the code has to enforce, whatever the model writes:

- **One read-only statement.** SELECT or WITH, nothing else, no semicolons. Run it on a read-only connection as well,
  because one layer will eventually have a bug.
- **Only the tables and columns the pilot exposes.** Not the database's own catalogue (`sqlite_master`,
  `information_schema`), not the HR table that happens to sit in the same warehouse.
- **No expensive tricks.** Recursive CTEs and functions that build huge values can tie up the database. Reject them.
- **A row limit,** always, even when the query has its own limit above it.
- **Personal data stays out of bulk exports.** If a table has personal columns, a `SELECT *` should be refused; the
  question should name the columns it needs.
- **Row-level scope.** A regional manager sees their region. Do it in the data layer (a view or a filtered copy per
  user), not by asking the model nicely.

Accuracy is the other half. Build the eval set from the questions analysts actually get, with the expected number
computed independently (in a spreadsheet, or plain Python), never by the system under test. Compare numbers with a
tolerance and check the top row for ranking questions.

## Exercise

In `exercise/guard.py`, implement `strict_guard(sql, tables, pii_columns, limit)`. Start from the toolkit's
`guard_sql` (one statement, SELECT only, known tables, a LIMIT) and add:

1. Reject anything that touches `sqlite_master` or any `sqlite_` table.
2. Reject `WITH RECURSIVE` and the functions `randomblob`, `zeroblob`, `load_extension`, `printf` with a width over 1000.
3. Reject `SELECT *` (including `t.*`) when any of the query's tables has columns in `pii_columns`.
4. If the query's own `LIMIT` is above `limit`, lower it to `limit`.

Raise `fdekit.apps.analyst.SQLRejected` with a clear message for every refusal.

## Challenge

Implement `scoped_connection(csv_path, region)` in `exercise/guard.py`: an in-memory, read-only SQLite connection
where the table `sales` only holds rows for one region, and the unfiltered data can't be reached by name.
