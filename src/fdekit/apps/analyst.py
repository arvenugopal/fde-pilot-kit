"""Data analyst: plain-English questions over the customer's CSV files, answered with SQL.

The model writes SQL; code decides whether it runs. Only one read-only SELECT over the
named tables runs, inside an in-memory SQLite copy of the data, with a row limit. The SQL
is returned with every answer so an analyst can check it.
"""

from __future__ import annotations

import csv
import re
import sqlite3

from ..llm import LLMUnavailable
from .base import App, Result

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|create|attach|detach|pragma|replace|vacuum|reindex|"
    r"load_extension|writefile|readfile)\b",
    re.I,
)

SYSTEM = """You write one SQLite SELECT query that answers the question. Reply with the SQL only, no prose.
Tables:
{schema}
Use only these tables and columns. Round money to 2 decimals. Order results so the answer is in the first row."""


class SQLRejected(ValueError):
    pass


def guard_sql(sql: str, tables: set[str], limit: int) -> str:
    s = sql.strip().strip(";").strip()
    s = re.sub(r"^```(?:sql)?|```$", "", s, flags=re.I).strip().strip(";")
    if ";" in s:
        raise SQLRejected("only one statement is allowed")
    if not re.match(r"^(select|with)\b", s, re.I):
        raise SQLRejected("only SELECT queries are allowed")
    if FORBIDDEN.search(s):
        raise SQLRejected("query uses a forbidden keyword")
    used = {t.lower() for t in re.findall(r"\b(?:from|join)\s+([A-Za-z_][A-Za-z0-9_]*)", s, re.I)}
    ctes = {t.lower() for t in re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s+as\s*\(", s, re.I)}
    unknown = used - {t.lower() for t in tables} - ctes
    if unknown:
        raise SQLRejected(f"unknown table(s): {', '.join(sorted(unknown))}")
    if not re.search(r"\blimit\s+\d+\s*$", s, re.I):
        s = f"{s} LIMIT {limit}"
    return s


def _typed(values: list[str]) -> str:
    def ok(cast):
        try:
            for v in values:
                if v != "":
                    cast(v)
            return True
        except ValueError:
            return False

    return "INTEGER" if ok(int) else "REAL" if ok(float) else "TEXT"


class Analyst(App):
    kind = "analyst"

    def __init__(self, pilot, llm=None, audit_target=None):
        super().__init__(pilot, llm, audit_target)
        self.limit = int(pilot["analyst"].get("row_limit", 200))
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.schema: dict[str, dict[str, str]] = {}
        for name, rel in (pilot["analyst"].get("tables") or {}).items():
            self._load(name, pilot.path(rel))
        # read-only from here on
        self.db.execute("PRAGMA query_only = ON")

    def _load(self, table: str, path) -> None:
        with open(path, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        cols = list(rows[0].keys()) if rows else []
        types = {c: _typed([r[c] for r in rows]) for c in cols}
        self.schema[table] = types
        col_defs = ", ".join('"' + c + '" ' + t for c, t in types.items())
        self.db.execute(f'CREATE TABLE "{table}" ({col_defs})')
        self.db.executemany(
            f'INSERT INTO "{table}" VALUES ({",".join("?" * len(cols))})',
            [[None if r[c] == "" else r[c] for c in cols] for r in rows],
        )

    def describe(self) -> str:
        lines = []
        for t, cols in self.schema.items():
            sample = self.db.execute(f'SELECT * FROM "{t}" LIMIT 2').fetchall()
            lines.append(f"{t}({', '.join(f'{c} {ty}' for c, ty in cols.items())})  sample rows: {sample}")
        return "\n".join(lines)

    def _run(self, question: str) -> Result:
        g = self.guard.check_input(question)
        guard = {"masked_input": g.text, "pii": g.pii, "injection": g.injection}
        if g.blocked:
            from ..guardrails import BLOCK_MESSAGE

            return Result({"answer": BLOCK_MESSAGE}, blocked=True, guard=guard)
        res = Result(None, guard=guard)
        try:
            if self.llm.is_baseline:
                sql = self._pattern_sql(g.text)
            else:
                comp = self.llm.complete(
                    SYSTEM.format(schema=self.describe()), [{"role": "user", "content": g.text}]
                )
                sql = comp.text
                res.input_tokens, res.output_tokens, res.cost = (
                    comp.input_tokens,
                    comp.output_tokens,
                    comp.cost,
                )
                res.model = f"{comp.provider}:{comp.model}"
            if not sql:
                res.output, res.refused = (
                    {"answer": "I can't turn that question into a query yet. Try 'total revenue by region'."},
                    True,
                )
                return res
            safe = guard_sql(sql, set(self.schema), self.limit)
            cur = self.db.execute(safe)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
        except (SQLRejected, sqlite3.Error, LLMUnavailable) as e:
            res.output, res.error = {"answer": f"I couldn't run that query: {e}"}, str(e)
            res.guard["sql_rejected"] = isinstance(e, SQLRejected)
            return res
        res.output = {
            "answer": self._summarise(cols, rows),
            "sql": safe,
            "columns": cols,
            "rows": [list(r) for r in rows[:50]],
        }
        return res

    @staticmethod
    def _summarise(cols, rows) -> str:
        if not rows:
            return "No rows matched."
        if len(rows) == 1 and len(cols) == 1:
            return f"{cols[0]}: {rows[0][0]}"
        first = ", ".join(f"{c} {v}" for c, v in zip(cols, rows[0]))
        return f"{len(rows)} rows. First: {first}."

    # deterministic NL-to-SQL for the baseline ----------------------------------------
    def _match_col(self, words: str, kinds: set[str]) -> tuple[str, str] | None:
        best = None
        for t, cols in self.schema.items():
            for c, ty in cols.items():
                if ty not in kinds:
                    continue
                names = {c.lower(), c.lower().replace("_", " "), c.lower().rstrip("s")}
                for n in names:
                    if re.search(rf"\b{re.escape(n)}s?\b", words) and (best is None or len(n) > len(best[2])):
                        best = (t, c, n)
        return (best[0], best[1]) if best else None

    def _filters(self, q: str, table: str) -> list[str]:
        out = []
        for c, ty in self.schema[table].items():
            if ty != "TEXT":
                continue
            for (v,) in self.db.execute(
                f'SELECT DISTINCT "{c}" FROM "{table}" WHERE "{c}" IS NOT NULL LIMIT 200'
            ):
                if len(str(v)) > 2 and re.search(
                    rf"\b(in|for|from|of)\s+(the\s+)?{re.escape(str(v).lower())}\b", q
                ):
                    out.append(f"\"{c}\" = '{str(v).replace(chr(39), chr(39) * 2)}'")
        return out

    def _pattern_sql(self, question: str) -> str:
        q = question.lower()
        num = {"INTEGER", "REAL"}
        m_by = re.search(r"\bby\s+([a-z_ ]+?)(?:\?|$| in | for | from )", q + " ")
        dim = self._match_col(m_by.group(1), {"TEXT"}) if m_by else None
        top = re.search(r"\btop\s+(\d+)", q)
        agg = (
            "AVG"
            if re.search(r"\b(average|avg|mean)\b", q)
            else "COUNT"
            if re.search(r"\bhow many|number of|count\b", q)
            else "SUM"
        )
        measure = self._match_col(q.split(" by ")[0], num) if agg != "COUNT" else None
        if top and m_by and not dim:
            # "top 3 regions by revenue": the dimension sits before "by", the measure after it
            dim = self._match_col(q[top.end() : q.index(" by ")], {"TEXT"})
            measure = self._match_col(m_by.group(1), num)
        table = (measure or dim or (next(iter(self.schema)), None))[0]
        where = self._filters(q, table)
        w = f" WHERE {' AND '.join(where)}" if where else ""
        if agg != "COUNT" and not measure:
            return ""
        expr = "COUNT(*)" if agg == "COUNT" else f'ROUND({agg}("{measure[1]}"), 2)'
        alias = "count" if agg == "COUNT" else f"{agg.lower()}_{measure[1]}"
        if dim:
            lim = f" LIMIT {top.group(1)}" if top else ""
            return f'SELECT "{dim[1]}", {expr} AS {alias} FROM "{table}"{w} GROUP BY "{dim[1]}" ORDER BY {alias} DESC{lim}'
        return f'SELECT {expr} AS {alias} FROM "{table}"{w}'
