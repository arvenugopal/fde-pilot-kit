"""Eleven functions with a bug. Do not copy code from this file."""
import asyncio
import time
from datetime import date, datetime


# [region default]
def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags
# [end default]


# [region closure]
def make_buttons(names):
    return [lambda: f"open {name}" for name in names]
# [end closure]


# [region copy]
BASE = {"model": "small", "tools": ["search"]}

def config_for(customer_tools):
    config = BASE.copy()
    config["tools"].extend(customer_tools)
    return config
# [end copy]


# [region chunks]
def chunks(text, size, overlap):
    step = size - overlap
    return [text[start:start + size]
            for start in range(0, len(text) - size, step)]
# [end chunks]


# [region money]
def split_bill(total, people):
    share = round(total / people, 2)
    return [share] * people
# [end money]


# [region zone]
def orders_on(day: date, times_utc: list[datetime]) -> int:
    return sum(moment.date() == day for moment in times_utc)
# [end zone]


# [region blocking]
def slow_library_call(text):
    time.sleep(0.05)                 # stands for a slow network call
    return text.upper()

async def handle_all(texts):
    async def one(text):
        return slow_library_call(text)
    return await asyncio.gather(*(one(text) for text in texts))
# [end blocking]


# [region race]
class Shop:
    def __init__(self, stock):
        self.stock = stock

    async def buy(self):
        if self.stock == 0:
            return False
        await asyncio.sleep(0.01)    # stands for the payment call
        self.stock -= 1
        return True
# [end race]


# [region join]
def revenue_by_region(orders, customers):
    both = orders.merge(customers, on="customer_id")
    return both.groupby("region")["amount"].sum().to_dict()
# [end join]


# [region silent]
def average_score(records):
    scores = []
    for record in records:
        try:
            scores.append(float(record["score"]))
        except Exception:
            pass
    return sum(scores) / len(scores)
# [end silent]


# [region iterator]
def share_of_errors(lines):
    errors = sum(1 for line in lines if "ERROR" in line)
    total = sum(1 for line in lines)
    return errors / total if total else 0.0
# [end iterator]
