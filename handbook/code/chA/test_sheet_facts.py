"""Each fact on a sheet must still stand in the chapter it comes from.

If a chapter is corrected later, this test shows which sheet must change."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FACTS = [
    ("04", "In a normal week, how many hours does this person write code?"),
    ("04", "If nobody told you that AI is allowed, it is not allowed."),
    ("05", "2.58 seconds"), ("05", "0.6 + 399 × 0.02 = 8.58"),
    ("05", "need 84 GB"), ("05", "70 GB"),
    ("06", "Structured output promises the shape"),
    ("07", "30.7 GB"), ("07", "153.6 GB"), ("07", "1 / (60 + rank)"),
    ("08", "only 60% of runs"), ("08", "it is 36%"),
    ("08", "up to 24 connections"), ("08", "That is 10 parts"),
    ("08", "2026-07-28"),
    ("09", "16 of 20 = 80%"), ("09", "16 of 22 = 73%"),
    ("09", "74 of 80 = 92.5%"), ("09", "= 0.70"), ("09", "= 59%"),
    ("09", "3 divided by n"), ("09", "299 cases"),
    ("09", "| 100 | 83% and 94% | 3% | 10 points |"),
    ("09", "| 200 | 85% and 93% | 1.5% | 7 points |"),
    ("09", "| 1,000 | 88% and 92% | 0.3% | 3 points |"),
    ("09", "not even 12 points"), ("09", "plan 200 or more"),
    ("10", "= 57,000 input tokens"), ("10", "Only 5,800 of them are new"),
    ("10", "3.47 runs per second"), ("10", "108 runs are active"),
    ("10", "about five times as much as input"),
    ("10", "at least 95% of the requests hit it"),
    ("10", "read on 23 December 2026"),
    ("12", "AWS PrivateLink"),
    ("13", "| 2 Feb 2025 |"), ("13", "| 2 Aug 2025 |"),
    ("13", "| 2 Aug 2026 |"), ("13", "| 2 Dec 2026 |"),
    ("13", "| 2 Dec 2027 |"), ("13", "| 2 Aug 2028 |"),
    ("13", "within 72 hours"), ("13", "17 January 2025"),
    ("13", "early warning in 24 hours"), ("13", "one month to answer"),
    ("13", "03 Excessive Agency"), ("13", "01 Prompt Injection"),
    ("16", "The new date is 22 February"),
    ("16", "3% wrong is 30 of 1,000"),
    ("19", "| 40 to 53 |"), ("19", "if stage 1 does not run at minute 20"),
    ("19b", "Everything above x works too"),
    ("20", "status, safe repeat, jitter, `Retry-After`, deadline"),
    ("21", "`max_tokens`"),
    ("23", "About 130 hours a month"), ("23", "13,333 hours"),
    ("23", "2 to 4 weeks"),
    ("24", "11.6 per second"), ("24", "43 minutes down in 30 days"),
    ("24", "about 93 are open"), ("24", "about 30 seconds"),
    ("24", "700 to 900 tokens"),
    ("13", "authority within 72 hours after it learns of the breach"),
    ("13", "A processor must tell the controller without delay"),
    ("13", "Regulation (EU) 2026/1744"), ("13", "no. 6 of the Works"),
    ("13", "Ban on AI for sexual images without consent"),
    ("19b", "| up to 100 million | O(n) |"),
    ("19b", "100 million steps need 10 seconds or more"),
    ("19b", "| up to 3,000 | O(n²) |"), ("19b", "O(bits × n log n)"),
    ("19b", "O(log n) for each new value"), ("19b", "O(2ⁿ) steps"),
    ("10", "check five things"), ("10", "Batch is half the price"),
    ("09", "in 80 of 100 tries"),
    ("22", "NULL <> 'cancelled'"), ("22", "`NOT EXISTS`"),
    ("22", "gives NULL, not 0"), ("22", "`4 / 10` is 0"),
    ("22", "`HAVING` filters groups after it"),
    ("22", "A window function is not allowed in `WHERE`"),
    ("22", "taking the average of percentiles"),
    ("22", "comes first, then the column with a range"),
    ("22", "Use one CTE per step"), ("22", "half-open time ranges"),
    ("26", "situation, task, action, result"),
]


@pytest.mark.parametrize("chapter, fact", FACTS)
def test_fact_is_in_the_chapter(chapter, fact):
    path, = (ROOT / "chapters").glob(f"{chapter}-*.md")
    text = re.sub(r"\s?\[S\d+(?:, ?S\d+)*\]|\*\*", "", path.read_text())
    assert fact.lower() in text.lower()
