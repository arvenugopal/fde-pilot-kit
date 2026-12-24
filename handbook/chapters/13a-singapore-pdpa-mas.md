# Singapore and Malaysia rules for AI projects: PDPA, MAS and more

After this chapter you can name the Singapore and Malaysia rules that shape an AI build, at a bank or elsewhere. You can turn each rule into something you build or write down. You can check and mask an NRIC number in code. You can find records past their retention date, and show an auditor which evidence is missing. The Security, privacy and law chapter covers GDPR and the EU AI Act. This chapter does the same job for South East Asia.

::: {.added title="Start here"}
**In plain words:** Laws and regulators decide what an AI project may do with personal data and how a bank must control its technology. You do not need to be a lawyer. You need to know which rule asks for which control, and to keep the proof.

**Time:** about 40 minutes reading, 30 minutes lab.

**You need:** Python 3.10+, pyyaml, pytest.

**Lab:** `handbook/labs/13a-pdpa-mas/`
:::

::: {.warn title="Not legal advice"}
This chapter explains rules so that an engineer can plan the work. It is not legal advice. Laws and guidelines change, and each project has its own facts. Read the official text in the sources, and let the customer's legal, compliance and data protection team decide. Every date below was checked on 24 December 2026.
:::

## The idea

A **regulation** is a rule that a government or regulator can enforce. A **guideline** says how the regulator expects you to meet it. In Singapore, the main data law is the **Personal Data Protection Act 2012 (PDPA)**. The **Personal Data Protection Commission (PDPC)** enforces it. Banks and insurers have a second regulator: the **Monetary Authority of Singapore (MAS)**. MAS writes guidelines on technology risk, outsourcing and, since October 2026, AI risk.

Malaysia has its own **Personal Data Protection Act 2010**, changed in 2024. Malaysian banks also follow **Bank Negara Malaysia (BNM)**, the central bank.

Why does this matter to a forward deployed engineer (FDE)? Because the customer will not go live until their risk team signs off. The risk team asks questions like these:

- Which personal data goes into the prompt, and why may you use it?
- Where is the data processed? Does it leave Singapore?
- How long do you keep the chat logs?
- What happens if data leaks? Who tells the regulator, and by when?
- Is this AI use in our inventory? Who owns the risk?

If you can answer with a document and a test, the project moves. If you say "the cloud vendor handles that", it stops for weeks.

::: say
"I don't decide what the law means. I make each rule visible in the design: one control, one owner, one piece of evidence. Then your legal team can review a list instead of a mystery."
:::

## Singapore PDPA: ten obligations, ten design choices

The PDPC lists ten main obligations [S1]. Each one changes something in an AI build. The table gives the short version.

| Obligation | What it asks | What it changes in an AI build |
|---|---|---|
| Consent | Get consent, or use an exception, before you collect, use or disclose personal data | Each use of data (training, testing, answering) needs a named basis |
| Purpose limitation | Use data only for purposes a reasonable person would accept | You cannot reuse support chats to train a sales model without a new basis |
| Notification | Tell people the purpose | An AI notice in the app, not only the general privacy policy |
| Access and correction | People can ask what you hold and fix it | You must find a person's data in logs, indexes and test sets |
| Accuracy | Make a reasonable effort to keep data correct | Stale documents in the index give wrong answers about people |
| Protection | Make "reasonable security arrangements" [S1] | Encryption, access control, prompt injection defences, log protection |
| Retention limitation | Stop keeping data when the purpose is over [S1] | A retention period for logs, caches and vector indexes, and a delete job |
| Transfer limitation | Data sent abroad keeps a "standard comparable" to the PDPA [S1] | Know the region of every model call and backup |
| Data breach notification | Assess a breach fast; notify when it is serious | A breach runbook with two clocks |
| Accountability | Have policies, a data protection officer, and be able to show it | The evidence folder in this lab |

A **data protection officer (DPO)** is the person in the company who is responsible for these duties. You will meet them early. Bring them the data flow map.

### Personal data in AI systems: the PDPC guidelines

The PDPC published **Advisory Guidelines on Use of Personal Data in AI Recommendation and Decision Systems** on 1 March 2024 [S2]. They are advice on how the PDPA applies, not a new law. They cover three stages: development and testing, deployment to consumers, and buying a system from a service provider [S2].

Four points matter most on a project:

1. **Development can use exceptions.** The **business improvement exception** lets a company use data it already holds, without new consent, to improve products. The condition: the purpose cannot reasonably be met without identifiable data, and a reasonable person would find it appropriate [S2]. The **research exception** is narrower. Results must not be used to make decisions about individuals [S2].
2. **Deployment usually needs consent and a notice.** The notice can be layered: a short pop-up, then a longer page, then a model card [S2].
3. **Write down your choices.** If you use personal data instead of anonymised data, record why [S2].
4. **A vendor that builds the AI system is a data intermediary.** A **data intermediary** processes personal data for another company. It still has to protect the data and not keep it too long [S2].

On 20 July 2026 the PDPC added **Advisory Guidelines on Use of Personal Data in Generative AI** [S3]. They are also advisory. Points an FDE can act on directly:

- For large-scale training or fine-tuning, a general notification is not enough. Give a specific AI notice that says what data is used and how to opt out [S3].
- For prompts, define the purpose and tell users which personal data not to type. Scan prompts for common identifiers, and limit who can read prompt logs [S3].
- Treat model outputs as new data that needs tracking and safeguards [S3].
- Do not keep personal data once the purpose is served [S3].

That second point is exactly the masking step in the lab.

### Breach notification: two clocks

A **data breach** is unauthorised access to, or loss of, personal data. Under the PDPA, you report a breach to the PDPC in two cases. It is likely to cause **significant harm**, or it affects **500 or more people** [S4]. Two clocks run:

| Clock | Limit | Starts |
|---|---|---|
| Assess whether the breach is notifiable | 30 calendar days | When you have credible grounds to believe a breach happened [S4] |
| Notify the PDPC | 3 calendar days | The day after you decide it is notifiable [S4] |

Affected people are told as soon as practicable, at the same time as or after the PDPC [S4].

What does this mean for an AI system? A prompt log that holds customer data is in scope. So is a vector index built from customer files. Your runbook must say who decides, who writes the notice, and how you find which people were affected. If your logs are masked, the breach may be smaller. That is one more reason to mask early.

### NRIC numbers

The **NRIC** (National Registration Identity Card) number identifies Singapore citizens and permanent residents. The **FIN** (Foreign Identification Number) identifies foreigners with long-term passes. Both have nine characters: a prefix letter, seven digits and a check letter.

The PDPC's **Advisory Guidelines for NRIC and other national identification numbers** say [S5]:

- In general, organisations should not collect full NRIC numbers. Two exceptions: the law requires it, or you must establish identity "to a high degree of fidelity".
- A **partial NRIC** has up to four characters: the last three digits and the check letter, like "567A". Collecting it does not count as collecting the full number. It is still personal data if it identifies someone.
- Do not let people use NRIC numbers as passwords.

The PDPC page now adds that these guidelines are being updated after a government statement on 13 December 2024. It also advises against using NRIC numbers to check identity or to set default passwords [S5].

For an AI assistant this gives three rules. Do not ask for an NRIC in a chat flow unless the business really needs it. Mask NRIC numbers before a prompt leaves your system and before anything is logged. Never build a "verify by NRIC" step into an agent.

### Sending data out of Singapore

The **transfer limitation obligation** says data sent overseas must be protected to a standard comparable to the PDPA [S1]. The common tools are contracts and certifications. The PDPC points to the **ASEAN Model Contractual Clauses** as a contract template when both sides are in ASEAN. It also points to APEC CBPR or PRP certification of the receiver [S6].

For AI this is the quiet risk. A model API can process a request in another country even when your app runs in Singapore. The System design on four clouds chapter shows how each cloud routes requests and how to check it.

## MAS rules for banks and insurers

MAS writes for **financial institutions (FIs)**: banks, insurers, payment firms and others. Most MAS guidelines are not law in the strict sense. But MAS checks them in its supervision, and a bank treats them as rules.

### Technology Risk Management Guidelines

The **MAS Technology Risk Management (TRM) Guidelines** were published on 18 January 2021 [S7]. They cover governance, projects and security by design, software development, and IT service management. They also cover resilience, access control, cryptography, data security, cyber operations, online services and IT audit [S7].

Five lines from TRM appear in almost every AI project review:

| TRM topic | What it says | What you build |
|---|---|---|
| Privileged access (9.2) | Grant privileged accounts only on a "need-to-use basis" [S7] | Short-lived admin roles, no shared admin keys |
| Access review (9.1.6) | Owners run periodic user access reviews [S7] | A quarterly review of who can read the index and the logs |
| Cryptography (10.2, 11.1.3) | A key management policy; confidential data "should be encrypted" [S7] | Customer managed keys for storage and the vector index |
| Logs (12.2.2) | A process to "collect, process, review and retain system logs" [S7] | Audit log per request, kept and reviewed |
| Resilience (8.2) | Set a recovery time objective (RTO) and recovery point objective (RPO) [S7] | A fallback when the model API fails |

The **RTO** is how fast the system must be back after a failure. The **RPO** is how much data you may lose, counted in time.

### Outsourcing and cloud

MAS **Guidelines on Outsourcing (Banks)** were published on 11 December 2023 and took effect on 11 December 2024 [S8]. They sit next to **MAS Notice 658**, which sets binding duties for banks on outsourced services.

The key sentence for cloud: "MAS considers CS operated by service providers as a form of outsourcing" (CS means cloud services) [S9]. So a bank that uses a cloud AI service runs an outsourcing review. The guidelines expect:

- **Due diligence** before you sign, written down and repeated from time to time [S9].
- **Need-to-know** sharing of customer data with the provider [S9].
- **Audit rights** that let MAS, or an auditor MAS appoints, audit the provider and even its sub-contractors [S9].
- **Exit plans** and a stated minimum period to end the contract [S9].
- **Care with data abroad**, because data "could be moved to primary or backup sites located in foreign countries" [S9].

As an FDE you will not write the contract. You will fill in the technical parts of the due diligence. These are regions, encryption, logs, who at the vendor can see data, and how the bank gets its data back.

### FEAT and Veritas

In late 2018 MAS and the industry wrote the **FEAT principles** [S10]. FEAT stands for Fairness, Ethics, Accountability and Transparency in AI and data analytics. **Veritas** is the project that turned FEAT into assessment methods. It ran in three phases. Phase 3 ended on 26 June 2023 and released Veritas Toolkit version 2 [S10].

In practice FEAT asks four questions of any AI decision about customers. Is the outcome fair across groups? Is the use ethical? Who is accountable? Can you explain it to the customer? For an internal policy assistant the fairness question is small. For a credit or fraud model it is the main question.

### The MAS Guidelines on AI Risk Management

This is the newest and most important rule for AI at a bank. The timeline:

| Date | Step |
|---|---|
| 13 Nov 2025 | Consultation paper P017-2025 on proposed guidelines [S12] |
| 31 Jan 2026 | Consultation closed [S12] |
| Jan 2026 | MindForge consortium handbook, written for the proposed guidelines [S14] |
| 7 Oct 2026 | Final Guidelines on AI Risk Management issued, with a response to feedback [S11] [S13] |
| 7 Oct 2027 | Guidelines take effect; sections 3 and 4 apply [S11] |
| 7 Oct 2028 | Sections 5 and 6 apply [S11] |

So as of December 2026 the guidelines are final, but not yet in effect. Banks are preparing now. MAS also says it plans to consult on guidance for agentic AI in 2027 [S11].

What the guidelines expect, in plain words [S11] [S13]:

1. **Oversight.** The board and senior management oversee AI risk. A bank can use existing committees. A new dedicated AI committee is not required.
2. **Inventory.** The bank keeps a list of where it uses AI, including AI inside services from important third parties.
3. **Risk materiality.** Each use gets a rating on three dimensions: **impact**, **complexity** and **reliance**. "Materiality" means how much harm a failure could do.
4. **Life cycle controls in proportion.** Data management, fairness, transparency, human oversight, third-party risk, evaluation and testing, monitoring and change management. Low-risk uses, like drafting emails, need only basic policies.
5. **Third parties.** The bank stays accountable for vendor AI. Independent certifications help. A vendor's own claims, without support, are generally not enough [S13].
6. **Generative AI and agents.** The response mentions controls against data leakage, for example through prompt injection, and logging of prompts. For agents, how much access an agent has to tools and systems can raise the materiality. A multi-agent system may record agent identifiers and their tools in the inventory [S13].

The **MindForge AI Risk Management Operationalisation Handbook** (January 2026) is a companion written by a bank consortium. It gives templates such as an AI card, guardrail libraries and a checklist [S14]. It uses advisory language and is not binding [S14].

::: say
"The MAS AI risk guidelines are final since October 2026 and apply from October 2027. So I'd build the evidence now: an inventory entry for this assistant, a materiality rating, eval results and a monitoring plan. Then the bank doesn't redo the work in a year."
:::

## Singapore's national AI frameworks

These apply to any company, not only banks. They are voluntary guidance.

**Model AI Governance Framework for Generative AI.** IMDA and the AI Verify Foundation released it on 30 May 2024 [S15]. It has nine dimensions [S15]. They are Accountability, Data, Trusted Development and Deployment, Incident Reporting, and Testing and Assurance. The others are Security, Content Provenance, Safety and Alignment R&D, and AI for Public Good.

**Model AI Governance Framework for Agentic AI.** IMDA launched it in January 2026 and updated it on 20 May 2026 [S17]. Its four dimensions are: assess and bound the risks upfront, make humans meaningfully accountable, implement technical controls and processes, and enable end-user responsibility [S16]. "Bound the risks" means limit what the agent can do: fewer tools, less data, less autonomy.

**AI Verify** is a testing framework from the AI Verify Foundation. It checks an AI system against 11 governance principles, such as transparency, fairness, security and human oversight [S18]. It uses **process checks**: steps you prove with documents, answered yes, no or not applicable [S18]. Technical tests come from separate tools: the AI Verify Testing Toolkit for traditional AI, and Project Moonshot for generative AI [S18]. It is not presented as a certificate [S18].

Use these frameworks as a checklist when the customer has none. A bank will map them to its own policies.

## Malaysia: PDPA 2010 after the 2024 changes

Malaysia changed its PDPA with the **Personal Data Protection (Amendment) Act 2024**. One visible change: the term "data user" became **data controller** [S19]. The Commissioner then issued guidelines in 2025. Their pages on the official site show these items.

**Data protection officer.** The DPO guideline was published on 13 August 2025 [S20]. A data controller must appoint a DPO in three cases [S20]. It processes personal data of more than 20,000 people. Or it processes sensitive personal data, including financial data, of more than 10,000 people. Or it does regular and systematic monitoring. It must register the DPO within 21 days of appointment [S20]. The DPO must live in Malaysia for at least 180 days a year, or be easy to contact. The DPO must also be proficient in Bahasa Melayu and English [S20].

**Data breach notification.** The official guideline page exists [S21], but we could not open its PDF on 24 December 2026. A law firm summary of the guideline gives these clocks [S22]. Notify the Commissioner within 72 hours. Where there is significant harm, notify affected people within 7 days after that. Keep a register of all breaches for at least 2 years. The duty applies from 1 June 2025. Check the official PDF before you put these numbers in a runbook.

**Cross-border transfer.** A transfer abroad is allowed when the place has a law "substantially similar" to the Act [S23]. It is also allowed when the place ensures protection at least equal to it. A **transfer impact assessment (TIA)** is an optional way to show this. Its findings are valid for no longer than three years [S23]. There are exceptions, such as consent after a clear notice, or a transfer that is necessary for a contract with the person [S23].

**Data portability.** The right to move your data to another provider is part of the 2024 changes. On the official page we found only a 2024 public consultation paper on it, not a final guideline [S19]. Treat it as coming.

### Bank Negara Malaysia: RMiT

BNM's **Risk Management in Technology (RMiT)** policy document is the Malaysian partner of MAS TRM. The latest version on the BNM site says "issued on 25 September 2026" [S25]. The BNM notice page says the revision takes effect on 28 November 2025 [S24]. These dates do not line up, so confirm with the bank which version applies.

The paragraph that matters for cloud AI: a bank must consult BNM before its first use of public cloud for **critical systems**. It must show the risks are addressed, with a risk assessment that follows Appendix 10 [S25]. Later adoptions need only a notification if earlier conditions were met [S25]. So a Malaysian bank's first cloud AI system on a critical path can take months of review. Plan for it in the timeline.

::: mistake
"Singapore and Malaysia are close, so one design fits both." The data laws, the breach clocks and the bank regulators differ. A shared regional platform needs a control list for each country, and a data flow map that shows which country's data goes where.
:::

## From rule to build: the FDE table

This is the table you bring to the first risk meeting. It is also the base of `controls.yaml` in the lab.

| Rule | What you build | What you document |
|---|---|---|
| PDPA consent and purpose | Purpose register; AI notice in the app | Basis for each use of data (consent or exception) |
| PDPC AI guidelines: notification | Banner "You are using an AI assistant"; source citations | System card in plain words |
| PDPC GenAI guidelines: prompts | Masking of NRIC, phone, email before the model call | Masking test results with recall on real samples |
| PDPA protection | Encryption, private network, access by role, prompt injection tests | Threat model and access review |
| PDPA retention limitation | Delete job for logs, caches and index entries | Retention schedule with a period for each store |
| PDPA transfer limitation | Region pinning; no global or cross-region routing unless approved | Data flow map with every region, including backups |
| PDPA breach notification | Alerts on unusual access; ability to list affected people | Breach runbook with the 30-day and 3-day clocks |
| PDPC NRIC guidelines | No NRIC as identity check or password; partial NRIC where needed | Note on why any full NRIC is collected |
| MAS TRM | Short-lived admin roles; audit log per request; fallback path | RTO and RPO; log review process |
| MAS outsourcing | Customer managed keys; exportable data | Vendor due diligence (technical part); exit plan |
| MAS AI risk guidelines | Eval gate; monitoring; kill switch; human review path | Inventory entry; materiality rating; test report |
| MAS FEAT | Outcome checks by customer group where AI affects customers | Fairness and accountability sheet |
| MGF Agentic AI | Least tools, least data; approval before actions | List of tools and limits per agent |
| Malaysia PDPA 2024 | Same masking and deletion for Malaysian data | DPO named; Malaysian breach clocks in the runbook |
| BNM RMiT | Same controls; cloud risk assessment input | Appendix 10 risk assessment support; BNM consultation plan |

Two habits make this table work. First, give each control **one owner** by job title. Second, keep the **evidence** as files in one folder, with dates. An auditor asks "show me", not "tell me".

## Lab: Rules as code

You will write four small functions that an FDE uses on regulated projects. Then you will run an evidence check over a folder. The bank, the records and every id in the lab are made up for this book (invented).

The NRIC check letter first. The government does not publish the method: one public reference says the algorithm "is not publicly available" [S28]. The tables below come from open community write-ups that reverse-engineered it [S26]. Each of the seven digits is multiplied by a weight: 2, 7, 6, 5, 4, 3, 2. You add the products. Prefixes T and G add 4, because they started in the year 2000. You take the remainder after dividing by 11 and look up the letter. The M prefix for FINs started on 1 January 2022 [S27]. Its table in the lab is the one open-source validators commonly use. We could not confirm it from a source we could open. Test it on real FINs from your client's own test data before you rely on it.

A worked example with the invented number S1234567: 1×2 + 2×7 + 3×6 + 4×5 + 5×4 + 6×3 + 7×2 = 106. 106 divided by 11 leaves 7. Letter 7 in "JZIHGFEDCBA", counting from 0, is D. So S1234567D passes.

```{.python include="labs/13a-pdpa-mas/solution.py" region="nric"}
```

Masking works on the **shape**, not on the check letter. An NRIC with a typo is still somebody's NRIC.

```{.python include="labs/13a-pdpa-mas/solution.py" region="mask"}
```

1. Look at the lab folder. Run from the repo root `fde-pilot-kit/`.

```bash
ls handbook/labs/13a-pdpa-mas
```

```text
controls.yaml
evidence
expected_output.txt
solution.py
starter.py
test_13a_pdpa_mas.py
```

2. Run the tests on the starter. They fail, because the functions are not written yet.

```bash
python3 -m pytest handbook/labs/13a-pdpa-mas 2>&1 | tail -1
```

```text
12 failed, 1 passed in 0.07s
```

The one test that passes checks `controls.yaml`: 14 controls, each with a rule, source, build step, evidence and owner. Each failure shows a hint, for example `NotImplementedError: TODO: SHAPE, then check_letter`.

3. Open `starter.py` and write `check_letter` and `nric_valid`. Run only the first test:

```bash
python3 -m pytest handbook/labs/13a-pdpa-mas -k valid_ids 2>&1 | tail -1
```

```text
1 failed, 12 deselected in 0.03s
```

When your code is right, this line says `1 passed`.

4. Write `mask_nric`, `retention_due` and `evidence_gaps`. A record is due when its creation date plus the retention days is today or earlier, unless it has a legal hold. A **legal hold** stops deletion because of a dispute or investigation.

5. Check the worked answer, so you see what "done" looks like:

```bash
LAB=solution python3 -m pytest handbook/labs/13a-pdpa-mas 2>&1 | tail -1
```

```text
13 passed in 0.04s
```

6. Run the solution as a small report:

```bash
python3 handbook/labs/13a-pdpa-mas/solution.py
```

```text
1. NRIC/FIN check (invented numbers)
   S1234567D  valid=True
   S1234567A  valid=False
   T0123456G  valid=True
   G7654321L  valid=True
   M2468024P  valid=True
   X1234567A  valid=False
2. Masking
   Customer *****567D called about card ending 4421.
3. Retention: chat logs kept 30 days
   due: ['log-001', 'log-002', 'log-004']
4. Evidence gaps
   14 controls, 3 missing files
   C07  evidence/nric-masking-test.txt
   C11  evidence/exit-plan.md
   C13  evidence/my-dpo-appointment.md
```

Read the result like an auditor. `log-004` was created on 24 November and is due today, on day 30. `log-003` is older but on legal hold. Three controls have no evidence: the masking test, the cloud exit plan and the Malaysian DPO appointment. In a real project, these three lines become three tickets with owners.

7. Make the gaps go away. Create the missing files and run the report again:

```bash
touch handbook/labs/13a-pdpa-mas/evidence/exit-plan.md
python3 handbook/labs/13a-pdpa-mas/solution.py | tail -3
```

```text
   14 controls, 2 missing files
   C07  evidence/nric-masking-test.txt
   C13  evidence/my-dpo-appointment.md
```

An empty file closes the gap in the check, but not in reality. That is why each file in a real evidence folder needs a date, an owner and a signature. Delete it again so the tests still match:

```bash
rm handbook/labs/13a-pdpa-mas/evidence/exit-plan.md
```

8. Extend it. Add a control C15 for the agentic AI framework: "each agent has a written list of tools and limits". Add its evidence path. Run the report and see the new gap. The test `test_lab_folder_has_three_known_gaps` will now fail. That is expected: update it, or add the file.

## What went wrong?

| What you see | Why | Fix |
|---|---|---|
| `S1234567D valid=False` with your code | You counted the letter table from 1, not from 0 | The remainder is a list index: `letters[total % 11]` |
| All T numbers fail | You forgot the offset of 4 for T and G | Add the offset before the remainder |
| `nric_valid(None)` crashes | You call `.strip()` on something that is not a string | Return `False` first when the input is not a `str` |
| A typed id with a wrong letter is not masked | You masked only valid ids | Mask by the pattern; validate only when you need to trust the id |
| `retention_due` misses the record on day 30 | You used `<` instead of `<=` | Due means "on or before today" |
| A record on legal hold was deleted | The hold check came after the delete decision | Check the hold first, and log every skip |
| `evidence_gaps` reports files that exist | The listing has `./evidence/...` and the control has `evidence/...` | Normalise both sides, as the solution does with `lstrip("./")` |
| `yaml.scanner.ScannerError` | A colon inside a value in `controls.yaml` | Put the value in quotes |

## In the interview

::: say
"For a Singapore bank I'd start with three sets of documents. The PDPC guidelines, MAS TRM and outsourcing, and the MAS AI risk guidelines that apply from October 2027. I turn them into one control list. Each control has an owner and an evidence file."
:::

::: say
"Data residency is a question I ask in the first hour. Not only where the database is, but where each model call is processed, and where backups go. Many model APIs route across a region group by default."
:::

::: say
"I mask NRIC numbers before the prompt leaves our boundary and before anything is logged. PDPC treats a partial NRIC as personal data too, so masking lowers the risk but doesn't remove the duty."
:::

::: {.practice title="The bank's compliance head asks: 'Is this assistant a material AI use under the MAS guidelines?'"}
How do you answer, as the engineer?

::: answer
I don't make the call. The bank's risk function rates it. I bring the inputs for the three dimensions. Impact: it answers staff questions about policies. A wrong answer could lead to a wrong fee or a missed escalation, but a person acts on it. Complexity: retrieval plus a language model, with an eval set and citations. Reliance: staff can check the cited policy, and the old intranet search remains. Then I say what would raise it: customer-facing use, agent actions, or removing the citation. I also note that the guidelines apply from 7 October 2027, so the rating and evidence should be ready before then.
:::
:::

::: {.practice title="A breach: a misconfigured bucket exposed 2,000 chat logs for six hours"}
What do you do in the first day?

::: answer
Close the access and keep evidence of what happened. Tell the bank's DPO and incident lead at once; they own the decision. Help them assess: which logs, were they masked, how many people, which data. 2,000 people is above the 500 threshold, so if personal data of that many people was affected, the breach is likely notifiable. The assessment must be fast. Once the bank decides it is notifiable, the PDPC must hear within 3 calendar days. If Malaysian staff or customers are in the logs, the Malaysian 72-hour clock may apply too. Then fix the cause, add a test for public buckets, and update the runbook.
:::
:::

## Check yourself

1. Which two clocks run after a suspected PDPA breach in Singapore?

::: answer
Up to 30 calendar days to assess whether it is notifiable, then 3 calendar days to notify the PDPC once you decide it is.
:::

2. How many characters of an NRIC does the PDPC treat as a partial NRIC?

::: answer
Up to four: the last three digits and the check letter, like 567A. It is still personal data when it identifies someone.
:::

3. Are the MAS Guidelines on AI Risk Management in force in December 2026?

::: answer
They are final (issued 7 October 2026) but take effect on 7 October 2027. Sections 5 and 6 apply by 7 October 2028.
:::

4. Why is a cloud AI service an outsourcing question for a Singapore bank?

::: answer
MAS considers cloud services run by providers a form of outsourcing. So the bank needs due diligence, audit rights, data protection and an exit plan.
:::

5. When must a Malaysian company appoint a DPO?

::: answer
When it processes personal data of more than 20,000 people, sensitive personal data of more than 10,000, or does regular and systematic monitoring. It registers the DPO within 21 days.
:::

6. Why mask NRIC numbers by pattern and not by check letter?

::: answer
Because an id with a typo still points to a person. You want to catch it even when the check letter is wrong.
:::

## Sources

S1. Advisory Guidelines on Key Concepts in the PDPA (revised 1 October 2021), Personal Data Protection Commission. https://www.pdpc.gov.sg/-/media/Files/PDPC/PDF-Files/Advisory-Guidelines/AG-on-Key-Concepts/Advisory-Guidelines-on-Key-Concepts-in-the-PDPA-1-Oct-2021.pdf (read 24 Dec 2026)

S2. Advisory Guidelines on Use of Personal Data in AI Recommendation and Decision Systems (1 March 2024), PDPC. https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/advisory-guidelines/advisory-guidelines-on-the-use-of-personal-data-in-ai-recommendation-and-decision-systems.pdf (read 24 Dec 2026)

S3. Advisory Guidelines on Use of Personal Data in Generative AI (issued 20 July 2026), PDPC. https://www.pdpc.gov.sg/assets/143cb9d4-532e-4cca-9a77-bcc0415ca294 (read 24 Dec 2026)

S4. Guide on Managing and Notifying Data Breaches under the PDPA (15 March 2021), PDPC. https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/other-guides/guide-on-managing-and-notifying-data-breaches-under-the-pdpa-15-mar-2021.pdf (read 24 Dec 2026)

S5. Advisory Guidelines for NRIC and other National Identification Numbers (31 August 2018, with update note), PDPC. https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/advisory-guidelines/advisory-guidelines-for-nric-numbers---310818.pdf (read 24 Dec 2026)

S6. Guide to Cross Border Data Transfers, PDPC. https://www.pdpc.gov.sg/organisations/resources/guidance-by-topic/guide-to-cross-border-data-transfers (read 24 Dec 2026)

S7. Technology Risk Management Guidelines (18 January 2021), Monetary Authority of Singapore. https://www.mas.gov.sg/-/media/MAS/Regulations-and-Financial-Stability/Regulatory-and-Supervisory-Framework/Risk-Management/TRM-Guidelines-18-January-2021.pdf (read 24 Dec 2026)

S8. Guidelines on Outsourcing (Banks), page with dates, MAS. https://www.mas.gov.sg/regulation/guidelines/guidelines-on-outsourcing-banks (read 24 Dec 2026)

S9. Guidelines on Outsourcing (Banks), full text, MAS. https://www.mas.gov.sg/-/media/mas-media-library/regulation/guidelines/bd/guidelines-on-outsourcing/guidelines-on-outsourcing-banks.pdf (read 24 Dec 2026)

S10. Veritas Initiative, MAS. https://www.mas.gov.sg/schemes-and-initiatives/veritas (read 24 Dec 2026)

S11. MAS Sets Out Supervisory Expectations on Responsible AI Adoption by Financial Institutions, media release, 7 October 2026, MAS. https://www.mas.gov.sg/news/media-releases/2026/mas-sets-out-supervisory-expectations-on-responsible-ai-adoption-by-financial-institutions (read 24 Dec 2026)

S12. Consultation Paper on Proposed Guidelines on Artificial Intelligence Risk Management for Financial Institutions (P017-2025), MAS. https://www.mas.gov.sg/publications/consultations/2025/consultation-paper-on-guidelines-on-artificial-intelligence-risk-management (read 24 Dec 2026)

S13. Response to Feedback Received on Guidelines on Artificial Intelligence Risk Management (7 October 2026), MAS. https://www.mas.gov.sg/-/media/mas-media-library/publications/consultations/bd/2025/response-to-feedback-received-on-guidelines-on-artificial-intelligence-risk-management.pdf (read 24 Dec 2026)

S14. AI Risk Management: Operationalisation Handbook (January 2026), MindForge Consortium, hosted by MAS. https://www.mas.gov.sg/-/media/mas-media-library/schemes-and-initiatives/ftig/project-mindforge/mindforge-ai-risk-management-operationalisation-handbook.pdf (read 24 Dec 2026)

S15. Model AI Governance Framework for Generative AI, AI Verify Foundation. https://aiverifyfoundation.sg/resources/mgf-gen-ai/ (read 24 Dec 2026)

S16. Factsheet: Model AI Governance Framework for Agentic AI (January 2026), IMDA. https://www.imda.gov.sg/-/media/imda/files/news-and-events/media-room/media-releases/2026/01/factsheet-model-ai-governance-framework-for-agentic-ai.pdf (read 24 Dec 2026)

S17. Updated Model AI Governance Framework for Agentic AI, press release, 20 May 2026, IMDA. https://www.imda.gov.sg/resources/press-releases-factsheets-and-speeches/updated-model-ai-governance-framework-for-agentic-ai (read 24 Dec 2026)

S18. What is AI Verify Testing Framework, AI Verify Foundation. https://aiverifyfoundation.sg/what-is-ai-verify/ (read 24 Dec 2026)

S19. Personal Data Protection (Amendment) Act 2024, Personal Data Protection Department Malaysia. https://www.pdp.gov.my/en/akta/personal-data-protection-amendment-act-2024/ (read 24 Dec 2026)

S20. Personal Data Protection Guideline on the Appointment of Data Protection Officer, PDP Malaysia. https://www.pdp.gov.my/wp-content/uploads/2025/08/GP_DPO_ENG.pdf (read 24 Dec 2026)

S21. Personal Data Protection Guidelines on Data Breach Notification (page; the PDF could not be opened), PDP Malaysia. https://www.pdp.gov.my/en/akta/personal-data-protection-guidelines-on-data-breach-notification-dbn/ (read 24 Dec 2026)

S22. New Guidelines on Mandatory Breach Notifications under Malaysia's Personal Data Protection Act 2010, CMS (law firm summary). https://cms.law/en/sgp/legal-updates/new-guidelines-on-mandatory-breach-notifications-under-malaysia-s-personal-data-protection-act-2010 (read 24 Dec 2026)

S23. Guideline on Cross Border Personal Data Transfer, PDP Malaysia. https://www.pdp.gov.my/wp-content/uploads/2025/08/BUKU-GARIS-PANDUAN-PEMINDAHAN-DATA-PERIBADI-RENTAS-SEMPADAN-CBPDT-BI.pdf (read 24 Dec 2026)

S24. Revised Policy Document on Risk Management in Technology (RMiT), notice, Bank Negara Malaysia. https://www.bnm.gov.my/-/pd-rmit-nov25 (read 24 Dec 2026)

S25. Risk Management in Technology (RMiT) policy document (issued 25 September 2026), Bank Negara Malaysia. https://www.bnm.gov.my/documents/20124/938039/pd-rmit-sep26.pdf (read 24 Dec 2026)

S26. Community write-ups of the NRIC check letter: Ngiam Shih Tung, "Fun with numbers" (https://www.ngiam.net/NRIC/), and an NRIC validation gist (https://gist.github.com/eddiemoore/7131781) (read 24 Dec 2026)

S27. New M FIN Series To Be Introduced From 1 January 2022, Immigration and Checkpoints Authority. https://ica.gov.sg/news-and-publications/newsroom/media-release/new-m-fin-series-to-be-introduced-from-1-january-2022 (read 24 Dec 2026)

S28. National Registration Identity Card, Wikipedia. https://en.wikipedia.org/wiki/NRIC_number (read 24 Dec 2026)
