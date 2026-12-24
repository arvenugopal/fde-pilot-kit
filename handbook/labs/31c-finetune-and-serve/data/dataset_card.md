# Dataset card: bank-tickets-v1

**What it is.** Invented bank customer messages with a JSON
ticket each. No real customer wrote any of them.

**How it was made.** `pipeline/data.py`, seed 31. 252 rows made, 39 duplicates removed, 213 kept.

**Personal data.** Masked before the split: ACCOUNT 15, CARD 21, EMAIL 14, PHONE 15.

**Split.** By a hash of the normalised text. Leaks between splits: 0.

| Split | Rows | sha256 (first 12) |
|---|---|---|
| train | 147 | 4684a660ae39 |
| val | 31 | 4af59ec060e4 |
| test | 35 | 577b1c2e5912 |

**Limits.** English only, Singapore dollars only,
six categories. Real messages are longer and messier.
Do not use this data to judge a real model.
