"""Module 08 exercise: a stricter SQL guard for the analyst app."""

from __future__ import annotations

from fdekit.apps.analyst import SQLRejected, guard_sql  # noqa: F401  (start from these)


def strict_guard(sql: str, tables: set[str], pii_columns: dict[str, set[str]], limit: int) -> str:
    raise NotImplementedError("module 08: implement strict_guard()")


def scoped_connection(csv_path, region: str):
    """Challenge: read-only connection where `sales` holds only one region's rows."""
    raise NotImplementedError("module 08 challenge: implement scoped_connection()")
