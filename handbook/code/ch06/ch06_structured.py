"""Extract an invoice, check it in code, and repair or hand over."""
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

# [region schema]
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Invoice(BaseModel):
    model_config = ConfigDict(extra="forbid")

    invoice_number: str | None = Field(
        description="Copied from the page. Not the customer number.")
    invoice_date: str | None = Field(
        description="Copied from the page, for example 03.04.2026.")
    net: str | None = Field(description="Net total, copied.")
    vat: str | None = Field(description="VAT amount (MwSt), copied.")
    gross: str | None = Field(description="Total to pay, copied.")
# [end schema]


# [region convert]
def german_amount(text: str) -> Decimal:
    """'1.357,79' -> Decimal('1357.79')"""
    number = r"-?([0-9]{1,3}(\.[0-9]{3})+|[0-9]+),[0-9]{2}"
    if not re.fullmatch(number, text):
        raise ValueError(f"not a German amount: {text!r}")
    return Decimal(text.replace(".", "").replace(",", "."))


def squeeze(text: str) -> str:
    return " ".join(text.split())


def copy_problems(inv: Invoice, page: str) -> list[str]:
    """Mistakes of the model. It can repair them."""
    clean, problems = squeeze(page), []
    for name, value in inv.model_dump().items():
        if value is None:
            continue
        exact = rf"(?<![\w.,-]){re.escape(squeeze(value))}(?![\w-])"
        if not value.strip() or not re.search(exact, clean):
            problems.append(f"{name}: {value!r} is not on the page")
    return problems


def page_problems(inv: Invoice) -> list[str]:
    """Problems of the document. The model must not 'fix' them."""
    problems = [f"{name} is missing"
                for name, value in inv.model_dump().items()
                if value is None]
    amounts = []
    for text in filter(None, (inv.net, inv.vat, inv.gross)):
        try:
            amounts.append(german_amount(text))
        except ValueError as error:
            problems.append(str(error))
    if len(amounts) == 3 and amounts[0] + amounts[1] != amounts[2]:
        net, vat, gross = amounts
        problems.append(f"{net} + {vat} is not {gross}")
    if inv.invoice_date:
        try:
            datetime.strptime(inv.invoice_date, "%d.%m.%Y")
        except ValueError:
            problems.append(f"date not valid: {inv.invoice_date}")
    return problems
# [end convert]


# [region loop]
Ask = Callable[[list[dict[str, str]]], str]


@dataclass
class Result:
    status: str                      # "ok" or "needs_human"
    invoice: Invoice | None
    tries: int
    problems: list[str] = field(default_factory=list)


def extract(ask: Ask, prompt: str, page: str, max_tries: int = 3
            ) -> Result:
    messages = [{"role": "user", "content": prompt}]
    problems: list[str] = []
    last: Invoice | None = None          # for the person who checks
    for attempt in range(1, max_tries + 1):
        raw = ask(messages)
        try:
            invoice = last = Invoice.model_validate_json(raw)
            problems = copy_problems(invoice, page)
        except ValidationError as error:
            invoice = None
            problems = [f"{'.'.join(map(str, e['loc'])) or 'JSON'}: "
                        f"{e['msg']}" for e in error.errors()]
        if invoice and not problems:
            open_points = page_problems(invoice)
            status = "needs_human" if open_points else "ok"
            return Result(status, invoice, attempt, open_points)
        messages += [
            {"role": "assistant", "content": raw},
            {"role": "user", "content":
             "Your JSON has these problems:\n- " + "\n- ".join(problems)
             + "\nSend the full corrected JSON. If the page does not"
             " show a value, use null. Never invent a value."}]
    return Result("needs_human", last, max_tries, problems)
# [end loop]
