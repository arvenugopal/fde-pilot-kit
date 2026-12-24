"""Read a messy order export. Keep good rows, report bad rows."""
import csv
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path


# [region values]
GERMAN = re.compile(r"[1-9][0-9]{0,2}(\.[0-9]{3})+(,[0-9]+)?"
                    r"|[0-9]+(,[0-9]+)?")
ENGLISH = re.compile(r"[1-9][0-9]{0,2}(,[0-9]{3})+(\.[0-9]+)?"
                     r"|[0-9]+(\.[0-9]+)?")

def number_readings(text: str) -> dict[str, Decimal]:
    """All legal readings: '1.234' is 1234 in German, 1.234 in English."""
    text = text.strip().removesuffix("€").removesuffix("EUR").strip()
    sign = 1
    if text.startswith("-"):
        sign, text = -1, text[1:]
    elif text.endswith("-"):                       # SAP style: 12,50-
        sign, text = -1, text[:-1]
    found = {}
    if GERMAN.fullmatch(text):
        plain = text.replace(".", "").replace(",", ".")
        found["german"] = sign * Decimal(plain)
    if ENGLISH.fullmatch(text):
        found["english"] = sign * Decimal(text.replace(",", ""))
    return found

def parse_amount(text: str, style: str | None) -> Decimal:
    readings = number_readings(text)
    if not readings:
        raise ValueError("not a number")
    if len(set(readings.values())) == 1:           # both agree, or only one
        amount = next(iter(readings.values()))
    elif style in readings:
        amount = readings[style]
    else:
        raise ValueError("ambiguous number")
    if -int(amount.as_tuple().exponent) > 2:       # also for '12.500'
        raise ValueError("more than 2 decimals for money")
    return amount

def parse_date(text: str, formats: tuple[str, ...]) -> date:
    days = set()
    for fmt in formats:
        try:
            days.add(datetime.strptime(text.strip(), fmt).date())
        except ValueError:
            pass
    if len(days) != 1:
        raise ValueError("ambiguous date" if days else "not a date")
    return days.pop()
# [end values]


# [region lines]
def decode_file(data: bytes) -> list[str]:
    """Return physical lines. Every line may have its own encoding."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        data = data.decode("utf-16").encode("utf-8")
    data = data.removeprefix(b"\xef\xbb\xbf")      # UTF-8 byte order mark
    lines = []
    for raw in data.splitlines():                  # bytes: only \n, \r, \r\n
        try:
            lines.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            lines.append(raw.decode("cp1252", errors="replace"))
    return lines

# [end lines]


def find_delimiter(header: str, columns: list[str]) -> str:
    for delimiter in ";,\t|":
        names = next(csv.reader([header], delimiter=delimiter), [])
        if [name.strip().lower() for name in names] == columns:
            return delimiter
    raise ValueError(f"header does not match {columns}: {header!r}")


# [region records]
def literal(line: str, delimiter: str) -> list[str]:
    """Split without quote rules, then remove the outer quotes."""
    def cut(cell: str) -> str:
        if len(cell) > 1 and cell[0] == cell[-1] == '"':
            return cell[1:-1]
        return cell[1:] if cell.count('"') == 1 else cell
    return [cut(cell) for cell in line.split(delimiter)]

def read_record(lines: list[str], start: int, width: int,
                delimiter: str) -> tuple[list[str], int, bool]:
    """Return cells, number of lines used, and 'was it repaired?'."""
    def strict(count: int) -> list[str] | None:
        text = [line + "\n" for line in lines[start:start + count]]
        try:
            rows = list(csv.reader(text, delimiter=delimiter, strict=True,
                                   skipinitialspace=True))
        except csv.Error:
            return None
        return rows[0] if len(rows) == 1 else None

    cells = strict(1)
    if cells is not None:
        return cells, 1, False
    plain = literal(lines[start], delimiter)
    after = lines[start + 1:start + 2]
    next_is_row = not after or len(literal(after[0], delimiter)) == width
    if len(plain) == width and next_is_row:        # a stray quote
        return plain, 1, True
    for count in range(2, 6):                      # a real line break?
        cells = strict(count) if start + count <= len(lines) else None
        if cells is not None and len(cells) == width:
            return cells, count, False
    return plain, 1, True
# [end records]


# [region orders]
COLUMNS = ["order_id", "date", "customer", "amount"]
DATES = ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%m/%d/%Y")

@dataclass
class Result:
    rows: list[dict] = field(default_factory=list)
    errors: list[dict] = field(default_factory=list)
    repaired_lines: list[int] = field(default_factory=list)

def parse_orders(data: bytes, number_style: str | None = None) -> Result:
    lines, result = decode_file(data), Result()
    if not lines:
        raise ValueError("the file is empty")
    delimiter = find_delimiter(lines[0], COLUMNS)
    records, position = [], 1
    while position < len(lines):
        cells, used, repaired = read_record(
            lines, position, len(COLUMNS), delimiter)
        if any(cell.strip() for cell in cells):    # skip empty lines
            records.append((position + 1, cells, repaired))
        position += used

    style = number_style or learn_style(records)
    first_line: dict[str, int] = {}
    for line, cells, repaired in records:
        try:
            row = parse_row(cells, style)
            number = row["order_id"]
            if number in first_line:
                raise ValueError(f"order_id already on line "
                                 f"{first_line[number]}")
            first_line[number] = line
            result.rows.append(row)
            if repaired:
                result.repaired_lines.append(line)
        except ValueError as error:
            result.errors.append(
                {"line": line, "reason": str(error), "cells": cells})
    return result
# [end orders]


# [region row]
def learn_style(records: list[tuple]) -> str | None:
    """Look only at numbers with one possible reading, like '12,50'."""
    seen = set()
    for _, cells, _ in records:
        if len(cells) == len(COLUMNS):
            readings = number_readings(cells[3])
            if len(readings) == 1:
                seen.update(readings)
    return seen.pop() if len(seen) == 1 else None      # mixed: do not guess

def parse_row(cells: list[str], style: str | None) -> dict:
    if len(cells) != len(COLUMNS):
        raise ValueError(f"{len(cells)} columns, expected {len(COLUMNS)}")
    number, day, customer, amount = (cell.strip() for cell in cells)
    if not number:
        raise ValueError("order_id: empty")
    if any("\ufffd" in cell for cell in cells):
        raise ValueError("broken characters")
    row: dict = {"order_id": number, "customer": customer}
    for name, value, parse in (
            ("date", day, lambda text: parse_date(text, DATES)),
            ("amount", amount, lambda text: parse_amount(text, style))):
        try:
            row[name] = parse(value)
        except ValueError as error:
            raise ValueError(f"{name}: {error}: {value!r}") from None
    return row
# [end row]


# [region report]
def print_report(result: Result) -> None:
    total = len(result.rows) + len(result.errors)
    print(f"{len(result.rows)} of {total} rows are good, "
          f"{len(result.errors)} need a person")
    print(f"quotes repaired on lines: {result.repaired_lines}")
    for error in result.errors:
        print(f"line {error['line']:>3}: {error['reason']}")
# [end report]


if __name__ == "__main__":
    import sys
    known_style = sys.argv[2] if len(sys.argv) > 2 else None
    print_report(parse_orders(Path(sys.argv[1]).read_bytes(), known_style))
