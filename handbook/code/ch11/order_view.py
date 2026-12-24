"""One order view over three systems, and the tool the agent calls."""
import json
import sqlite3

from entity_resolution import clean_name

# [region schema]
SCHEMA = """
-- Which key does this customer have in each system?
CREATE TABLE customer_xref (
  customer_id TEXT NOT NULL,          -- our own neutral key
  system      TEXT NOT NULL,          -- 'sap', 'crm'
  system_key  TEXT NOT NULL,
  PRIMARY KEY (system, system_key));

CREATE TABLE sap_order (              -- copy of SAP sales orders
  order_no TEXT PRIMARY KEY, sap_customer TEXT NOT NULL,
  net_cents INTEGER NOT NULL, currency TEXT NOT NULL,
  requested_date TEXT, block_reason TEXT);

CREATE TABLE wh_shipment (            -- copy of the Postgres database
  shipment_id TEXT PRIMARY KEY, order_no TEXT NOT NULL,
  status TEXT NOT NULL, eta TEXT);

CREATE TABLE crm_case (               -- copy of Salesforce cases
  case_id TEXT PRIMARY KEY, account_id TEXT NOT NULL,
  order_no TEXT, subject TEXT NOT NULL, is_open INTEGER NOT NULL);

CREATE TABLE sync_run (               -- how fresh is each copy?
  system TEXT PRIMARY KEY, last_ok INTEGER NOT NULL);
"""
# [end schema]

# [region tool]
MAX_AGE_MIN = {"sap": 30, "postgres": 5, "crm": 30}


def sap_key(text: str) -> str | None:
    """'4500123' -> '0004500123' (SAP keeps leading zeros)."""
    text = text.strip()
    if not (text.isascii() and text.isdigit() and len(text) <= 10):
        return None
    return text.zfill(10)


def get_order(db: sqlite3.Connection, order_no: str,
              allowed: set[str], now: int) -> dict:
    """Read-only tool. `allowed` comes from the login, not the model."""
    key = sap_key(order_no)
    row = key and db.execute(
        "SELECT o.net_cents, o.currency, o.requested_date,"
        " o.block_reason, x.customer_id FROM sap_order o"
        " LEFT JOIN customer_xref x"
        " ON x.system = 'sap' AND x.system_key = o.sap_customer"
        " WHERE o.order_no = ?", (key,)).fetchone()
    if not row or row[4] is None or row[4] not in allowed:
        # Same answer for "no such order" and "not your order".
        return {"found": False, "message": "No order that you may see."}
    ages = {s: (now - t) // 60 for s, t in
            db.execute("SELECT system, last_ok FROM sync_run")}
    warnings = []
    for system, limit in MAX_AGE_MIN.items():
        if not 0 <= ages.get(system, -1) <= limit:
            age = f"{ages[system]} min" if system in ages else "unknown"
            warnings.append(f"{system} data is old (age: {age})")
    shipments = db.execute(
        "SELECT shipment_id, status, eta FROM wh_shipment"
        " WHERE order_no = ? ORDER BY shipment_id", (key,)).fetchall()
    cases = db.execute(
        "SELECT case_id, subject FROM crm_case"
        " WHERE order_no = ? AND is_open = 1 ORDER BY case_id",
        (key,)).fetchall()
    return {
        "found": True, "order_no": key, "customer_id": row[4],
        "net_value": f"{row[0] / 100:.2f} {row[1]}",
        "requested_date": row[2], "block_reason": row[3],
        "shipments": [dict(zip(("id", "status", "eta"), s))
                      for s in shipments],
        "open_cases": [dict(zip(("id", "subject"), c)) for c in cases],
        "age_minutes": ages, "warnings": warnings}
# [end tool]


# [region search]
def find_customer(names: dict[str, str], allowed: set[str],
                  text: str) -> dict:
    """Never guess: with several hits, give them back as choices."""
    needle = clean_name(text)       # the same cleaning as for matching
    hits = sorted((cid, n) for cid, n in names.items()
                  if cid in allowed and needle
                  and needle in clean_name(n))
    status = {0: "none", 1: "one"}.get(len(hits), "ask_user")
    return {"status": status, "candidates": hits[:5],
            "not_shown": max(0, len(hits) - 5)}
# [end search]


def demo_db(now: int) -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO customer_xref VALUES (?, ?, ?)", [
        ("C-1", "sap", "0000104711"), ("C-1", "sap", "0000104799"),
        ("C-1", "crm", "ACC-1"), ("C-2", "sap", "0000104800")])
    db.executemany("INSERT INTO sap_order VALUES (?, ?, ?, ?, ?, ?)", [
        ("0004500123", "0000104711", 1250000, "EUR", "2026-12-18", None),
        ("0004500124", "0000104800", 9900, "EUR", None, "credit limit"),
        ("0004500125", "0000109999", 100, "EUR", None, None)])
    db.executemany("INSERT INTO wh_shipment VALUES (?, ?, ?, ?)", [
        ("S-1", "0004500123", "delivered", None),
        ("S-2", "0004500123", "in_transit", "2026-12-24")])
    db.execute("INSERT INTO crm_case VALUES"
               " ('CS-9', 'ACC-1', '0004500123', 'Second box missing', 1)")
    db.executemany("INSERT INTO sync_run VALUES (?, ?)", [
        ("sap", now - 12 * 60), ("postgres", now - 60),
        ("crm", now - 95 * 60)])
    return db


if __name__ == "__main__":
    NOW = 1_800_000_000
    answer = get_order(demo_db(NOW), "4500123", {"C-1"}, NOW)
    for name, value in answer.items():
        if isinstance(value, list) and value:
            print(f"{name}:")
            for item in value:
                print("   ", json.dumps(item))
        else:
            print(f"{name}: {json.dumps(value)}")
