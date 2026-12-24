"""Small helpers for the tests."""
from pathlib import Path

from council.pipeline import load_calendar
from council.rules import RuleBook

DATA = Path(__file__).resolve().parent.parent / "data"
RULES = RuleBook.load(DATA / "rules" / "event_rules.md")
CALENDAR = load_calendar(DATA / "calendar.json")


def write_case(folder: Path, received: str = "2027-01-10",
               **docs: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "case.json").write_text(
        f'{{"case_id": "E-2027-900", "received": "{received}"}}', "utf-8")
    for name, text in docs.items():
        (folder / f"{name}.txt").write_text(text, "utf-8")
    return folder


FORM = """APPLICATION FOR AN EVENT PERMIT
Applicant: Ada Lohmann
Address: Weg 1, 90001 Auenbruck
Phone: 0911 555 0101
Email: ada@example.org

Event: Test Day
Place: Castle Yard
First day: 5 June 2027
Last day: 5 June 2027
Expected visitors: 100
Amplified sound: no
Open fire: no
"""
PLAN = "SITE PLAN\nOne table.\n"
INSURANCE = """PROOF OF INSURANCE
Insured person: Ada Lohmann
Cover: 1,000,000 euros.
Valid from 1 June 2027 to 30 June 2027.
"""
GOOD = {"form": FORM, "plan": PLAN, "insurance": INSURANCE}
