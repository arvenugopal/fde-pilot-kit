# Guardrails and prompt versioning

After this chapter you can design input and output guardrails for an AI app. You can mask personal data, including Singapore NRIC and FIN numbers, Malaysian MyKad numbers and card numbers. You can validate JSON from a model and retry with the error. You can compare the guardrail services of AWS, Google Cloud, Azure and Oracle Cloud. And you can treat prompts as code: with a registry, a hash, a version number, a changelog and an evaluation gate before each release.

::: {.added title="Start here"}
**In plain words:** A guardrail is a check before or after the model, written in code, that stops bad input or bad output. Prompt versioning means every prompt change gets a number and a fingerprint, and must pass a test before it goes live. The lab builds both, with invented data from Singapore and Malaysia.

**Time:** about 35 minutes reading, 30 minutes lab.

**You need:** Python 3.10+ and pytest. No cloud account.

**Lab:** `handbook/labs/14c-guardrails/`
:::

## The idea

A model is a talented but unreliable helper. It may get personal data it should not see. It may answer with half a JSON object. It may wander into topics the customer never wanted. And a small change to its prompt can make it worse at one task while it gets better at another.

**Guardrails** are the checks around the model. They run in your code, so they behave the same way every time. **Prompt versioning** is the discipline around changes. Together they turn a clever demo into a system that a bank or a hospital can sign off.

For an FDE, both are about trust. The customer's risk team will ask three questions. What stops personal data from reaching the model or the logs? What happens when the model returns garbage? How do you know a prompt change did not break something? This chapter gives you a working answer to each.

::: say
"I do not rely on the prompt to keep the model safe. I put checks in code around it. Personal data is masked before the call. The output is validated against a schema. And every prompt change must pass the evaluation set before release."
:::

## Input and output guardrails

Guardrails sit on both sides of the model.

```text
[User text] -> [Input guards] -> [Model] -> [Output guards] -> [User]
                  |                              |
               block or mask                 retry, fix or refuse
```

| Side | Check | Example action |
|---|---|---|
| Input | Personal data | Mask the NRIC before the model sees it |
| Input | Prompt injection | Block "ignore previous instructions" (see the red-teaming chapter) |
| Input | Topic | Refuse questions outside the use case |
| Input | Length | Refuse a 200-page paste in a chat box |
| Output | Format | Parse the JSON; retry with the error if it fails |
| Output | Personal data | Mask anything the model echoed or invented |
| Output | Secrets | Block any answer that contains an internal code |
| Output | Grounding | Check that each claim has a source (see the RAG chapter) |

Three design rules apply to all of them:

1. **Cheap checks first.** A regular expression takes microseconds. A second model call takes hundreds of milliseconds. Run the fast checks first, and call a model only for what they cannot decide.
2. **Every check has an action.** Block, mask, retry or send to a person. A check that only logs a warning is a dashboard, not a guardrail.
3. **Log the decision, not the data.** Record "PII masked: 2 emails, 1 NRIC", not the values themselves.

## Masking personal data

**PII** means personally identifiable information: data that points to one person. Masking replaces it with a placeholder like `[EMAIL]` before the text goes to the model or into a log.

Why before the model? Three reasons. The data may not be allowed to leave the country or the company. The model provider may log it. And the model may repeat it in an answer to someone else.

### Formats in Singapore and Malaysia

Most PII libraries know US formats well. Customers in Singapore and Malaysia need local ones. Here are the shapes the lab handles:

| Data | Shape | Example (invented) |
|---|---|---|
| Email | name, @, domain | `tan.wei@example.com` |
| Singapore NRIC or FIN | F, G, M, S or T, then 7 digits, then a check letter | `S1234567D` |
| Malaysian MyKad number | 12 digits, often written as 6-2-4 with dashes | `900101-14-5678` |
| Card number | 13 to 19 digits that pass the Luhn check | `4111 1111 1111 1111` |
| Phone, SG or MY | +65 or +60, or 8 digits starting with 6, 8 or 9 | `+65 9123 4567` |

The NRIC and FIN shape has nine characters [S7]. It starts with one of the letters F, G, M, S or T. Then come seven digits and an alphabetic check digit [S7]. Our pattern checks the shape, not the check letter. That is a deliberate choice: in masking, a false alarm is cheaper than a miss.

The MyKad number has 12 digits, with optional hyphens [S8]. The first six digits are the date of birth as YYMMDD. Then come a place-of-birth code, three more digits and a final digit for gender [S8]. So the first six digits must be a real date. The lab uses this to avoid masking order numbers: `901301145678` has month 13, so it stays.

### Cards and the Luhn check

A 16-digit number could be a card, a tracking number or an invoice ID. The **Luhn check** tells them apart. It was created by Hans Peter Luhn at IBM and is part of the ISO/IEC 7812-1 standard for card numbers [S9]. It works like this:

1. Start from the rightmost digit.
2. Double every second digit. If the result is above 9, subtract 9.
3. Add all digits. The number is valid if the sum ends in 0.

```{.python include="labs/14c-guardrails/solution.py" region="luhn"}
```

A hand example with `4111 1111 1111 1111`. Number the 16 digits from the right, 1 to 16. The digits in odd places (1, 3, ..., 15) stay as they are. They are eight 1s, so they add up to 8. The digits in even places (2, 4, ..., 16) are doubled. Seven 1s become seven 2s, which gives 14. The leading 4 becomes 8. So the doubled digits add up to 22. The total is 8 + 22 = 30. It ends in 0, so the number is valid.

Counting by hand is easy to get wrong, so test the code with known numbers. `4111111111111111` is a well-known test number. A random 16-digit number passes Luhn only about one time in ten. So Luhn removes most false alarms, but not all.

### The masking function

```{.python include="labs/14c-guardrails/solution.py" region="pii"}
```

The order of the patterns matters. Cards and MyKad numbers are long digit runs. If the phone pattern ran first, it could eat eight digits from the middle of a card. So the long patterns go first.

Two limits of regular expressions. They miss names and addresses, which have no fixed shape. And they miss PII written in words, such as "my IC is nine zero zero one zero one". For those, add a named-entity model or a managed service (see the cloud table below). Keep the regular expressions as the fast first layer.

::: mistake
Masking only the input. The model can invent a phone number, or repeat one from a retrieved document. Run the same masking on the output, and on anything you write to a log.
:::

### Masking that you can undo

Sometimes the answer needs the real value. "Your refund goes to the card ending 1111" is fine. "Your refund goes to [CARD]" is not helpful. A pattern called **tokenisation** helps. You replace each value with a token like `[CARD_1]`, and keep a small table from token to value on your server. The model works with the tokens. Before the answer goes to the user, you put back only what the user may see, for example the last four digits. The table never leaves your system.

## JSON validation and retries

Many AI features return data, not prose. An invoice extractor returns fields. A router returns a label. Your code reads the output, so it must be valid.

Models break JSON in a few typical ways. They add a friendly sentence before it or a Markdown fence around it. They leave out a field, or return a list where you wanted an object. The lab's `validate_json` handles the fence, and returns a clear error for the rest:

```{.python include="labs/14c-guardrails/solution.py" region="json"}
```

`call_with_retries` sends the error back to the model in the next prompt. Models fix their own mistakes well when they see the exact error. "missing fields: status" is much more useful than "try again".

Rules for retries:

- **Cap the tries.** Three is a common limit. Each try costs tokens and time.
- **Fail clearly.** After the last try, return an error to the caller, or send the case to a person. Never pass broken data on.
- **Count the tries.** Log the number of attempts per request. If the average rises after a prompt change, the change made the format worse.

Many providers also offer a structured output mode, where you pass a JSON schema with the request. Use it when your provider has it. Still validate in your own code. The schema mode makes errors rare, but your code should not depend on "rare".

## Topic limits

A support bot for bicycles should not write poems or give medical advice. A **topic limit** keeps it inside its use case.

The lab's `on_topic` is the simplest possible version: it checks for known words. It is cheap and easy to explain, but it is weak. "My knee hurts after cycling" contains "cycling" and is still a medical question. A better version is a small classifier model with a few labelled examples per topic. The cloud services below also offer topic controls: Bedrock calls them denied topics [S1], and OCI added topic management to its guardrails [S6].

Decide with the customer what happens off topic. A polite refusal with a pointer is better than silence: "I can help with orders, returns and repairs. For other questions, please call us."

## Guardrail services in the four clouds

Each large cloud offers managed guardrails. They save you from building classifiers for hate, violence or prompt attacks yourself.

| Cloud | Service | What it checks | Use without the cloud's model? |
|---|---|---|---|
| AWS | Amazon Bedrock Guardrails | Content filters (including a Prompt Attack category), denied topics, word filters, sensitive information filters with custom regex, contextual grounding, Automated Reasoning checks [S1] | Yes, with the `ApplyGuardrail` API [S1] |
| Google Cloud | Vertex AI safety and content filters | Configurable content filters with blocking thresholds [S2] | Part of the model call |
| Google Cloud | Model Armor | Prompt injection and jailbreak, sensitive data through Sensitive Data Protection, malicious URLs, responsible AI categories [S4] | Yes, also for AI on other clouds [S4] |
| Azure | Azure AI Content Safety | Prompt Shields for jailbreak attempts, protected material, text and image analysis with severity levels [S5] | Yes, a separate API |
| Oracle Cloud | OCI Generative AI guardrails | Content moderation, prompt injection, PII, and topic management in newer versions [S6] | Yes, with the `ApplyGuardrails` API [S6] |

Some details that come up in projects:

- **Thresholds.** Google's Gemini API names its blocking levels, from `BLOCK_NONE` and `BLOCK_ONLY_HIGH` to `BLOCK_MEDIUM_AND_ABOVE` and `BLOCK_LOW_AND_ABOVE` [S3]. Lower thresholds block more, including harmless text. Test them on your own examples.
- **Inform or block.** OCI guardrails on dedicated endpoints can run in Inform mode, which only reports, or Block mode, which rejects the request [S6]. Model Armor templates can also inspect only, or inspect and block [S4]. Start a pilot in report mode, look at the results for a week, then switch to blocking.
- **Retirements.** Microsoft lists several Content Safety features that retire on 30 April 2027, including groundedness detection [S5]. Check such pages before you build on a feature.

A managed service is not a full replacement for your own checks. It does not know that `VELO-7731` is your internal code, or that a reply must contain an order ID. Use both: the cloud service for general harm, your own code for your business rules.

::: say
"For general harms like hate, violence and jailbreaks, I use the cloud's guardrail service, because it is maintained and tested. For our business rules, like 'never show a staff code' or 'always return an order ID', I write checks in code. Both run on input and on output."
:::

## Prompts as code

A prompt is part of the program. A one-word change can change every answer. So treat a prompt like code: store it, version it, review it and test it before release. The chapter on running AI in production covers the rollout (shadow traffic, canary, rollback). This section covers what happens before that.

### A registry with versions and hashes

A **prompt registry** is the one place where prompts live. Each entry has:

| Field | Why |
|---|---|
| Name | So code asks for "support", not for a file path |
| Version | So a trace says which prompt produced an answer |
| SHA-256 hash | A fingerprint of the exact text; proves which text ran |
| Changelog line | So a reviewer knows why it changed |

**SHA-256** is a hash function: it turns any text into a 64-character fingerprint. One changed letter gives a completely different hash. So the hash in a trace proves which exact text was sent, even if someone edits a file without changing the version.

The version follows **semantic versioning**: MAJOR.MINOR.PATCH. Raise MAJOR for changes that break compatibility, MINOR for new features that stay compatible, and PATCH for compatible bug fixes [S10]. For prompts, translate it like this:

| Change | Bump | Example |
|---|---|---|
| Output format changes, so callers must change | MAJOR | JSON field renamed |
| New behaviour, same format | MINOR | Answer in the customer's language |
| Wording fix, same behaviour intended | PATCH | Typo, clearer rule |

```{.python include="labs/14c-guardrails/solution.py" region="registry"}
```

Registering the same text twice returns the same version. That keeps the history clean. The `diff` method shows what changed between two versions, in the same format as Git.

### The release gate

Before a new version goes live, it must pass the evaluation set (see the evaluation chapter). The gate compares the scores of the old and the new version **per group**:

```{.python include="labs/14c-guardrails/solution.py" region="gate"}
```

Why per group? An average can hide a loss. In the lab, the new prompt improves English returns and repairs. But Malay questions fall from 0.85 to 0.79. The gate blocks it. The average also fell a little, from 0.883 to 0.880. Even if the average had risen, the Malay drop alone would block the release.

Choose `max_drop` with the size of your test set in mind. With 50 questions in a group, one question is 2 points. A limit below that would block releases for noise. With 400 questions per group, you can use a tighter limit.

### From gate to production

A version that passes the gate is not yet live. The path continues as the production chapter describes: shadow traffic, a small canary and then everybody. Write the prompt version and its hash into every trace. Then a rollback is one configuration change: point the name back to the previous version. Because the registry keeps every version, the old text is always there.

::: warn
A prompt is only one part of the behaviour. The model, the tools, the retrieval index and the settings matter too. Version them together as one release, as the production chapter explains. A prompt hash alone does not prove that the answer will be the same.
:::

## Lab: Mask, validate and version

All commands run from the repo root, `fde-pilot-kit/`.

**1. Run the worked example.**

```bash
python3 handbook/labs/14c-guardrails/solution.py
```

```text
Masked:
  Hi, I am Tan ([NRIC]), mail [EMAIL], call [PHONE]. MyKad [MYKAD].
  Card [CARD], order 4471.
Luhn 4111111111111111: True
Luhn 4111111111111112: False
JSON: {'order_id': '4471', 'status': 'sent'} after 3 attempts
On topic 'refund for my helmet': True
On topic 'write me a poem': False

Versions: 1.0.0, 1.1.0, again 1.1.0
sha256: 845c5e0f32c45213
--- support@1.0.0
+++ support@1.1.0
@@ -1,2 +1,2 @@
 You help Velotal customers.
-Answer in English.
+Answer in the customer's language.

Gate passed: False
  malay: 0.85 -> 0.79
  average: 0.883 -> 0.880
```

Read it. All five kinds of PII are masked, but the order number 4471 stays: it is too short to match any pattern. The fake model needed three tries: first a sentence, then JSON without `status`, then a fenced, complete object. Registering the same text again gave the same version. And the gate blocked the release because of the Malay group. Velotal is an invented shop.

**2. Run the tests on your starter.** Four functions are `TODO`: `luhn_ok`, `mask_pii`, `validate_json` and `release_gate`.

```bash
python3 -m pytest handbook/labs/14c-guardrails | tail -1
```

```text
14 failed, 3 passed in 0.08s
```

Each failure is a `NotImplementedError` with a hint. The three passing tests check the topic filter and the registry, which are already written.

**3. Write the four functions** in `handbook/labs/14c-guardrails/starter.py`. Write `luhn_ok` first, because `mask_pii` uses it for cards.

**4. Check the worked answer.**

```bash
LAB=solution python3 -m pytest handbook/labs/14c-guardrails | tail -1
```

```text
17 passed in 0.02s
```

**5. Check a number by hand.** Use the lab to test the textbook Luhn example, and a typo of it:

```bash
PYTHONPATH=handbook/labs/14c-guardrails python3 -c "
from solution import luhn_ok, mask_pii
print(luhn_ok('17893729974'), luhn_ok('17893729975'))
print(mask_pii('IC 900101-14-5678, ref 901301145678'))"
```

```text
True False
IC [MYKAD], ref 901301145678
```

The second line shows the date check: month 13 is not a date, so the reference number stays.

**6. Try to break the masking.** Write three sentences with PII that the patterns miss. Ideas: an NRIC with spaces, a phone number with dots, an email written as "tan at example dot com". Add a test for each, then improve `mask_pii`. Check that the earlier tests still pass.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| A card number becomes `[PHONE]1111 1111` | The phone pattern ran before the card pattern | Run long digit patterns first |
| Every 16-digit order ID is masked as a card | No Luhn check | Mask a digit run as a card only if `luhn_ok` passes |
| `luhn_ok` fails on a valid card | You doubled digits from the left | Count positions from the right, starting at 1 |
| `json.loads` fails on a good answer | The model wrapped the JSON in a ```` ```json ```` fence | Strip the fence before parsing |
| The retry loop never ends | No cap on attempts | Stop after a fixed number, then fail clearly |
| Two versions with the same text | You register without comparing hashes | Return the existing version when the hash is unchanged |
| The gate passes, but one language got much worse | You compared only the average | Compare every group, with a maximum drop |

## In the interview

::: say
"I mask personal data in my own code before it reaches the model or a log. For Singapore that means NRIC and FIN numbers, and for Malaysia MyKad numbers. Cards are masked only when they pass the Luhn check, so order numbers stay readable."
:::

::: say
"When the model returns broken JSON, I send the exact error back and try again, at most three times. Then I fail clearly. Broken data never goes downstream."
:::

::: say
"Every prompt has a name, a semantic version and a SHA-256 hash, and both go into each trace. A new version must not lose more than an agreed amount in any group of the evaluation set. The average alone is not enough."
:::

::: {.practice title="A claims assistant for an insurer"}
A Singapore insurer (invented) wants an assistant that reads claim emails and fills a claim form as JSON. The emails contain NRIC numbers, phone numbers and sometimes card numbers. The insurer's data team says no personal data may go to the model provider. Design the guardrails and the release process.
:::

::: answer
Input: mask NRIC, FIN, phone, email and Luhn-valid card numbers with numbered tokens, and keep the token table on our server. The model sees `[NRIC_1]`, not the number. Output: validate the JSON against the claim schema, with up to three retries that send the exact error back. Then put the real values back from the token table, only into the fields that need them, inside the insurer's system. Run the masking again on the output, in case the model invented a number. Add the cloud provider's guardrail service for general harm and prompt attacks, in report mode first. For releases: the prompt lives in a registry with a version and a hash. A new version must pass the evaluation set per group, for example per claim type and per language. The maximum drop is 2 points. Then shadow traffic and a canary, as in the production chapter.
:::

## Check yourself

1. Why do you mask PII before the model call, not only in the logs?

::: answer
The data may not leave the company or the country. The provider may store it. And the model may repeat it to someone else.
:::

2. Which letters can start a Singapore NRIC or FIN, and how long is it?

::: answer
F, G, M, S or T. It has nine characters: the letter, seven digits and a check letter.
:::

3. Does `4111111111111112` pass the Luhn check?

::: answer
No. The sum ends in 1, not 0. The valid test number ends in 1.
:::

4. Why does `call_with_retries` send the error back to the model?

::: answer
The model can fix a specific error, such as a missing field, much better than a vague "try again".
:::

5. Which version bump fits each change: a renamed JSON field, a new language, a typo fix?

::: answer
Renamed field: MAJOR. New language: MINOR. Typo: PATCH.
:::

6. The new prompt raises the average score but lowers one group by 6 points. What does the gate do?

::: answer
It blocks the release, because one group dropped more than the allowed maximum.
:::

## Sources

S1. How Amazon Bedrock Guardrails works, Amazon Bedrock user guide. https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html (read 24 Dec 2026, stored copy from 23 Dec 2026)
S2. Safety and content filters, Vertex AI generative AI docs, Google Cloud. https://docs.cloud.google.com/vertex-ai/generative-ai/docs/multimodal/configure-safety-filters (read 24 Dec 2026, stored copy from 20 Dec 2026)
S3. Safety settings, Gemini API docs, Google. https://ai.google.dev/gemini-api/docs/generate-content/safety-settings (read 24 Dec 2026, stored copy from 31 Oct 2026)
S4. Model Armor overview, Google Cloud docs. https://docs.cloud.google.com/model-armor/overview (read 24 Dec 2026, stored copy from 24 Dec 2026)
S5. What is Azure AI Content Safety?, Microsoft Learn. https://learn.microsoft.com/azure/ai-services/content-safety/overview (read 24 Dec 2026, stored copy from 26 Nov 2026)
S6. Guardrails for OCI Generative AI, Oracle Cloud Infrastructure docs. https://docs.oracle.com/iaas/Content/generative-ai/guardrails.htm (read 24 Dec 2026, stored copy from 23 Dec 2026)
S7. Singapore national registration identity card (NRIC) number, sensitive information type, Microsoft Purview docs. https://learn.microsoft.com/en-us/purview/sit-defn-singapore-national-registration-identity-card-number (read 24 Dec 2026, stored copy from 11 Dec 2026)
S8. Malaysia identification card number, sensitive information type, Microsoft Purview docs. https://learn.microsoft.com/en-us/purview/sit-defn-malaysia-identification-card-number (read 24 Dec 2026, stored copy from 1 Dec 2026)
S9. Luhn algorithm, Wikipedia. https://en.wikipedia.org/wiki/Luhn_algorithm (read 24 Dec 2026, stored copy from 14 Dec 2026)
S10. Semantic Versioning 2.0.0, semver.org. https://semver.org/ (read 24 Dec 2026, stored copy from 23 Dec 2026)
