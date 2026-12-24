"""Small data quality checks: each check counts the bad rows."""
import sqlite3
from typing import NamedTuple


# [region checks]
class Check(NamedTuple):
    name: str
    sql: str            # returns one number: how many rows are bad
    max_bad: int = 0
    stop: bool = True   # True: block the load. False: only warn.


CHECKS = [
    Check("order without customer",
          "SELECT count(*) FROM sap_order WHERE sap_customer = ''"),
    Check("customer not in the key table",
          "SELECT count(*) FROM sap_order o WHERE NOT EXISTS ("
          " SELECT 1 FROM customer_xref x WHERE x.system = 'sap'"
          " AND x.system_key = o.sap_customer)", stop=False),
    Check("shipment without order",
          "SELECT count(*) FROM wh_shipment s WHERE NOT EXISTS ("
          " SELECT 1 FROM sap_order o WHERE o.order_no = s.order_no)"),
    Check("negative order value",
          "SELECT count(*) FROM sap_order WHERE net_cents < 0"),
    Check("table is empty (did the load run?)",
          "SELECT count(*) = 0 FROM sap_order"),
]


def run_checks(db: sqlite3.Connection,
               checks: list[Check]) -> tuple[bool, list[str]]:
    """Return (may the load go live?, report lines)."""
    ok, lines = True, []
    for c in checks:
        bad = db.execute(c.sql).fetchone()[0]
        state = "ok" if bad <= c.max_bad else "STOP" if c.stop else "warn"
        ok = ok and state != "STOP"
        lines.append(f"{state:<5}{bad:>4}  {c.name}")
    return ok, lines
# [end checks]


if __name__ == "__main__":
    from order_view import demo_db
    may_go_live, report = run_checks(demo_db(0), CHECKS)
    print("\n".join(report))
    print("load may go live:", may_go_live)
