import sqlite3

import pytest
from conftest import scripted

from fdekit.apps import build_app
from fdekit.apps.analyst import SQLRejected, guard_sql

T = {"sales"}


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT 1; DROP TABLE sales",
        "DROP TABLE sales",
        "PRAGMA table_info(sales)",
        "SELECT * FROM users",
        "UPDATE sales SET units = 0",
        "SELECT * FROM sales JOIN secrets ON 1=1",
        "ATTACH DATABASE 'x.db' AS x",
    ],
)
def test_guard_rejects(sql):
    with pytest.raises(SQLRejected):
        guard_sql(sql, T, 100)


def test_guard_adds_limit_and_allows_cte():
    assert guard_sql("select region from sales", T, 50).endswith("LIMIT 50")
    assert guard_sql("```sql\nSELECT region FROM sales LIMIT 5;\n```", T, 50).endswith("LIMIT 5")
    sql = "WITH r AS (SELECT region, SUM(revenue) s FROM sales GROUP BY region) SELECT * FROM r"
    assert guard_sql(sql, T, 10).startswith("WITH")


def test_database_is_read_only(make_pilot):
    app = build_app(make_pilot("analyst"), audit_target="")
    with pytest.raises(sqlite3.OperationalError):
        app.db.execute("DELETE FROM sales")


def test_baseline_patterns_pass_template_eval(make_pilot):
    from fdekit.evals.runner import run_eval

    assert run_eval(make_pilot("analyst")).metrics["pass_rate"] == 1.0


def test_model_sql_is_guarded(make_pilot):
    p = make_pilot("analyst")
    bad = build_app(p, llm=scripted(["DELETE FROM sales"]), audit_target="").run("wipe it")
    assert bad.guard["sql_rejected"] and "couldn't run" in bad.output["answer"]
    good = build_app(p, llm=scripted(["SELECT COUNT(*) AS n FROM sales"]), audit_target="").run(
        "how many rows"
    )
    assert good.output["rows"] == [[240]] and good.output["sql"].endswith("LIMIT 200")


def test_schema_description_includes_samples(make_pilot):
    d = build_app(make_pilot("analyst"), audit_target="").describe()
    assert "sales(order_id TEXT" in d and "revenue REAL" in d
