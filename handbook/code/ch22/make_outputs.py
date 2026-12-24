"""Run every problem on PostgreSQL and save the printed results."""
import sys
import textwrap

import psycopg

from pgtools import HERE, as_table, fresh, query, region, server

JOBS = {
    "p01_repeat_buyers.sql": ["solution", "trap"],
    "p02_nulls.sql": ["solution", "trap", "anti"],
    "p03_latest.sql": ["solution", "distinct_on", "trap"],
    "p04_duplicates.sql": ["find", "delete"],
    "p05_running_total.sql": ["solution"],
    "p06_top_n.sql": ["solution"],
    "p07_fan_out.sql": ["trap", "solution"],
    "p08_return_rate.sql": ["trap", "trap2", "solution"],
    "p09_streaks.sql": ["steps", "solution"],
    "p10_sessions.sql": ["solution"],
    "p11_funnel.sql": ["trap", "solution"],
    "p12_retention.sql": ["solution"],
    "p13_time_zones.sql": ["trap", "solution", "range", "length"],
    "p14_percentiles.sql": ["solution"],
    "p15_pivot.sql": ["solution", "portable"],
}


def results(conn) -> dict[str, str]:
    """File name -> printed table, for all normal problems."""
    found = {}
    for file, names in JOBS.items():
        fresh(conn, file)
        for name in names:
            out = f"out_{file[:3]}_{name}.txt"
            found[out] = as_table(*query(conn, file, name))
    fresh(conn, "p17_model.sql")
    conn.execute(region("p17_model.sql", "rows"))
    found["out_p17_solution.txt"] = as_table(
        *query(conn, "p17_model.sql", "solution"))
    return found


def explain(conn, name: str) -> str:
    """Real EXPLAIN text. Long lines are broken for the page."""
    sql = region("p16_slow_query.sql", name)
    for _ in range(3):        # the third run reads from memory
        rows = conn.execute("EXPLAIN (ANALYZE, BUFFERS) " + sql)
        lines = [r[0] for r in rows.fetchall()]
    text = []
    for line in lines:
        indent = " " * (len(line) - len(line.lstrip()) + 6)
        line = line.replace(" (actual", "\n" + indent + "(actual")
        for part in line.split("\n"):
            text += textwrap.wrap(part, 76, initial_indent="",
                                  subsequent_indent=indent,
                                  drop_whitespace=True,
                                  replace_whitespace=False)
    return "\n".join(text) + "\n"


def slow_query_plans(conn) -> dict[str, str]:
    fresh(conn, "p16_slow_query.sql")
    plans = {"out_p16_1_before.txt": explain(conn, "slow")}
    conn.execute(region("p16_slow_query.sql", "index"))
    plans["out_p16_2_index_only.txt"] = explain(conn, "slow")
    plans["out_p16_3_index_and_range.txt"] = explain(conn, "fast")
    return plans


if __name__ == "__main__":
    # Plans change a little on each run, so they need a flag: --plans
    with server() as dsn, psycopg.connect(dsn, autocommit=True) as conn:
        print(conn.execute("SELECT version()").fetchone()[0])
        jobs = slow_query_plans if "--plans" in sys.argv else results
        for name, text in jobs(conn).items():
            (HERE / name).write_text(text)
            print(f"\n== {name}\n{text}", end="")
