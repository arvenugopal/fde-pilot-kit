"""The same eleven functions without the bug."""
import asyncio
import copy
import logging
import time
from collections.abc import Iterable
from datetime import date, datetime
from decimal import Decimal
from functools import partial
from zoneinfo import ZoneInfo


# [region default]
def add_tag(tag, tags=None):
    tags = [] if tags is None else list(tags)
    tags.append(tag)
    return tags
# [end default]


# [region closure]
def open_page(name):
    return f"open {name}"

def make_buttons(names):
    return [partial(open_page, name) for name in names]
# [end closure]


# [region copy]
BASE = {"model": "small", "tools": ["search"]}

def config_for(customer_tools):
    config = copy.deepcopy(BASE)
    config["tools"].extend(customer_tools)
    return config
# [end copy]


# [region chunks]
def chunks(text, size, overlap):
    if not 0 <= overlap < size:
        raise ValueError("overlap must be smaller than size")
    if not text:
        return []
    last_start = max(len(text) - overlap, 1)
    return [text[start:start + size]
            for start in range(0, last_start, size - overlap)]
# [end chunks]


# [region money]
def split_bill(total: Decimal, people: int) -> list[Decimal]:
    cents = int(total * 100)
    if cents != total * 100:
        raise ValueError("the total has a part of a cent")
    share, rest = divmod(cents, people)
    return [Decimal(share + (n < rest)) / 100 for n in range(people)]
# [end money]


# [region zone]
BERLIN = ZoneInfo("Europe/Berlin")

def orders_on(day: date, times_utc: list[datetime]) -> int:
    if any(moment.tzinfo is None for moment in times_utc):
        raise ValueError("time without a time zone")
    return sum(moment.astimezone(BERLIN).date() == day
               for moment in times_utc)
# [end zone]


def slow_library_call(text):
    time.sleep(0.05)
    return text.upper()


# [region blocking]
async def handle_all(texts):
    async def one(text):
        return await asyncio.to_thread(slow_library_call, text)
    return await asyncio.gather(*(one(text) for text in texts))
# [end blocking]


# [region race]
class Shop:
    def __init__(self, stock):
        self.stock = stock

    async def buy(self):
        if self.stock == 0:
            return False
        self.stock -= 1              # reserve before the first await
        try:
            await self.pay()
        except BaseException:        # also when the task is cancelled
            self.stock += 1          # give it back
            raise
        return True

    async def pay(self):
        await asyncio.sleep(0.01)
# [end race]


# [region join]
def revenue_by_region(orders, customers):
    customers = customers.drop_duplicates()
    both = orders.merge(customers, on="customer_id", how="left",
                        validate="many_to_one")
    both["region"] = both["region"].fillna("unknown")
    return both.groupby("region")["amount"].sum().to_dict()
# [end join]


# [region silent]
def average_score(records):
    scores, bad, total = [], 0, 0
    for record in records:
        total += 1
        try:
            scores.append(float(record["score"]))
        except (KeyError, TypeError, ValueError) as error:
            bad += 1
            logging.warning("bad score: %r in %r", error, record)
    if bad > 0.05 * total:
        raise ValueError(f"{bad} of {total} records are bad")
    return sum(scores) / len(scores) if scores else None
# [end silent]


# [region iterator]
def share_of_errors(lines: Iterable[str]) -> float:
    errors = total = 0
    for line in lines:
        total += 1
        errors += "ERROR" in line
    return errors / total if total else 0.0
# [end iterator]
