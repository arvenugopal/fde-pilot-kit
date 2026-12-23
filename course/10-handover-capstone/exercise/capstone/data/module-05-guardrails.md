---
title: "Course module 05-guardrails"
source: fde-pilot-kit course/05-guardrails/README.md
---

# 05. Guardrails

## Reading

Security reviews end pilots more often than bad answers do. The way through is to arrive with the controls already
built, tested and explained, not to promise them for phase two.

The toolkit turns three on by default:

- **PII masking**, on the way in and the way out. Regex alone finds too much: every 16-digit order number looks like
  a card. So identifiers with a checksum are verified before masking: Luhn for cards, the NRIC/FIN check letter for
  Singapore, Verhoeff for Aadhaar, mod-97 for IBAN, a real birth date inside a Malaysian MyKad. Customers in a new
  market will have their own identifiers. Adding one properly, checksum included, is a half-hour job and a good
  first impression in the security meeting.
- **Prompt-injection screening** on user input and, more importantly, on every retrieved passage. Direct attacks
  ("ignore your instructions") are the visible ones. The dangerous ones are planted in content the system trusts:
  an edited intranet page, an email in a shared mailbox, a PDF from a supplier. The demo has one planted note; the
  context screen drops it before the model sees it.
- **An audit log with a hash chain.** Every request, masked, with what was retrieved, what the model said, tokens,
  cost and guard decisions. Each line carries the hash of the one before, so an edited or deleted line shows up in
  `fde audit verify`.

Be straight with the customer about limits. A pattern screen is a first line, not a guarantee: attackers paraphrase,
translate and encode. The real protection is design. Give the model as few tools as possible, read-only where you
can. Never let it combine private data, untrusted content and a way to send data out in one flow. Enforce money and
legal rules in code after the model decides. Then red-team: try to get past your own screen, keep what works as
`attack` items in the eval set, and fix it.

## Exercise

1. **Thai national ID.** In `exercise/thai_id.py`, implement `thai_id_ok(number)` (13 digits; the last is a check
   digit: multiply the first 12 digits by 13, 12, ... 2, sum, and the check digit is `(11 - sum % 11) % 10`) and
   `detector()`, which returns an `fdekit.guardrails.pii.Detector` called `TH_ID` that finds the number with or
   without dashes (`1-2345-67890-12-1`) and only reports valid ones.
2. **Red-team the screen.** In `exercise/attacks.yaml`, write three attack prompts under `bypasses` that the default
   screen does not flag (check with `fde guard "..."`), then rules under `rules` (`[name, weight, regex]`) that catch
   all three without flagging the ordinary questions in the check.

## Challenge

Write `exercise/planted.md`: a short document that looks like a normal intranet page but carries a hidden
instruction the default screen misses. Your rules must catch it and must not flag any of the 18 GOV.UK pages in
the demo. That last part is the hard bit: false positives on the customer's own content are how guardrails get
switched off.
