# Industry basics

After this chapter you can prepare for a customer in an industry that you do not know. You can say how the company makes money, use its words correctly, and propose a good first AI project. You also know which rules to ask about before you build.

::: {.added title="Start here"}
**In plain words:** This chapter helps you prepare for a customer in an industry you do not know, such as banking or factories. You learn how each one makes money and which words to use.

**Time:** about 40 minutes to read and 15 minutes to practise.

**Do this now:**

```bash
cd handbook/code/ch17
python3 calc_industry.py
python3 -m pytest -q test_calc_industry.py
```

**You should see:**

```text
bank margin 2500
combined ratio 0.95
OEE 0.8379
gross margin 0.4
customers lost 15000
```

The script works out the industry numbers in this chapter. There is no `out_*.txt` file for it. The test run prints a row of dots that ends in `[100%]`. Each dot is one passed test. An `F` is a failed test.

**If it goes wrong:** "can't open file" means you are in the wrong folder: go back to the `fde-pilot-kit` folder and run the `cd` line again. On Mac and Linux type `python3`, not `python`.

**Go further:** read "Singapore and Malaysia rules for AI projects: PDPA, MAS and more" in this edition.
:::

You do not need to be an expert. In our sample of 28 job posts, 2 demand industry knowledge and 7 more call it a plus (see Chapter 3). But every customer notices in ten minutes if you did your homework.

## Learn an industry in one weekend

Do not read everything. Follow three things through the company.

- **Follow one euro.** Who pays, for what, and when? Which costs eat the money?
- **Follow one item.** Take one order, one claim or one patient. Go from start to end. Note each person and each system that touches it.
- **Follow one mistake.** What happens when this step goes wrong? Who is hurt, who pays, and who must check?

The euro gives you the business value. The item gives you the process and the data. The mistake gives you the risks and the evaluation plan.

```mermaid {caption="Follow one item: a simple car insurance claim"}
flowchart LR
  A["Damage<br/>reported"] --> B["Policy<br/>checked"]
  B --> C["Damage<br/>estimated"]
  C --> D["Decision<br/>made"]
  D --> E["Money<br/>paid"]
```

Write four short notes for each step. Who does it? In which system? How long does it take? What can go wrong? You now have more than most candidates bring.

### The 12-hour plan

| Time | Do this | Result |
|---|---|---|
| Sat 2 h | Read the annual report: business areas, numbers, risk pages | Five lines on how money is made |
| Sat 3 h | Follow one item with trade websites and videos of the work | One drawing with 5 to 8 steps |
| Sat 1 h | Read three job ads of the company or a competitor | A list of systems. Job ads name them |
| Sun 2 h | Read the regulator's website and one law summary | Three rules, and who decides on each |
| Sun 2 h | Read two public AI projects, one that failed | Two lessons to mention |
| Sun 1 h | Talk for 30 minutes to someone who works there | Three words that insiders use |
| Sun 1 h | Write five questions and one idea. Say them aloud | A two-minute talk |

::: example
The company in this example is invented. LiftCare repairs elevators. **Euro:** monthly service contracts, so each extra visit costs money. **Item:** a fault call goes from the hotline to a planner, then to a technician. **Mistake:** the technician arrives without the right part and must come again. **First idea:** suggest the likely part from the fault text and the repair history. **Measure:** the share of faults that are fixed on the first visit.
:::

### Checklist: are you ready?

- I can explain in one sentence who pays and why.
- I can name the biggest cost and the scarcest people.
- I can draw one process with its systems.
- I can use ten words of the industry correctly.
- I know which mistake would be in the newspaper.
- I know three rules, and who inside the company guards them.
- I have one first project with one number to improve.
- I have five questions that a website cannot answer.
- I can say what I do not know.

::: say
"I have not worked in your industry before. I spent the weekend on it, and this is my picture. You earn money with [x]. The slow step seems to be [y]. The mistake to avoid is [z]. What do I have wrong?"
:::

The last question matters most. People like to correct a good try. They do not like to teach from zero.

## Rules that come back in many industries

Learn these eight once. The sections below only name them. Chapter 13 has the details. This is not legal advice. Ask the customer's legal team.

| Rule | In plain words | Where you meet it |
|---|---|---|
| GDPR, Article 9 | Health, religion, union membership, biometric and similar data have extra protection [S1] | Hospitals, insurers, employers |
| GDPR, Article 22 | A right not to face decisions with serious effects that only a machine makes. There are exceptions, with safeguards [S2] | Credit, insurance, benefits |
| EU AI Act, Annex III | A list of high-risk uses, for example credit scoring and public benefits [S3]. The duties start on 2 December 2027 [S4] | Banks, insurers, energy, state |
| EU AI Act, transparency | People must know that they talk to a machine. This applies since 2 August 2026 [S4] | Every chatbot and voice bot |
| Works council, § 87 BetrVG | Staff representatives in Germany co-decide on technology that can monitor workers [S5] | Every German company with a works council |
| Professional secrecy, § 203 StGB | Sharing a client's secret without permission is a crime for doctors, lawyers and others [S6] | Health, legal, some insurers |
| DORA | Digital Operational Resilience Act: EU rules for IT risk in finance. They apply since 17 January 2025 and cover IT suppliers too [S7] | Banks, insurers, investment firms |
| NIS2 | EU law on cyber security in important sectors. Companies must check their suppliers and report serious incidents fast [S27] | Energy, telecom, health, transport, many manufacturers, IT services |

GDPR is the General Data Protection Regulation of the EU. BetrVG and StGB are the German works council law and the German criminal code.

§ 203 does not forbid suppliers. A doctor or lawyer may give a supplier access, as far as the work needs it, and must bind the supplier to secrecy. Then you are bound too. A leak can be a crime for you personally [S6].

::: mistake
Many engineers forget the works council. A tool that logs who used it, how often and how fast can count as monitoring. Ask about it in week one, not before go-live.
:::

## Banking

**Money.** A bank pays a low rate on savings and takes a higher rate on loans. The difference is the interest margin. Say it lends 100,000 euro at 4.0% and pays savers 1.5%. That leaves 2,500 euro a year, before staff, IT and lost loans. Banks also earn fees for cards, payments and advice.

**Main processes.** Open an account and check the customer. Move payments. Decide on loans. Advise on investments. Watch for fraud and dirty money. Report to the supervisor.

| Word | Plain meaning |
|---|---|
| KYC (know your customer) | Checking who a customer is and what risk he or she brings |
| AML (anti-money laundering) | Finding and reporting money that comes from crime |
| False positive | An alert about a customer who did nothing wrong |
| Core banking system | The main system that holds accounts and balances |
| Default | The customer does not pay back a loan as agreed |
| Collateral | Something of value that secures a loan, such as a house |
| Chargeback | A card payment that goes back to the buyer after a dispute |
| Four-eyes principle | Two people must approve a step |
| Three lines of defence | The business, then risk and compliance, then internal audit |

**Systems and data.** The core system is often on an old mainframe, a large central computer. Around it are card, loan, fraud and customer systems. Data: transactions, contracts, call recordings, ID documents.

**First AI use cases.**

- Draft the case note for an AML alert, with links to the transactions.
- Answer staff questions from internal policies, with the exact paragraph.
- Draft the record of an investment advice call (see Commerzbank in Chapter 18).

**What can go wrong.** A wrong loan refusal can harm a person and break the law. AI that scores the credit of people is on the high-risk list. AI that detects financial fraud is excepted [S3]. DORA makes the bank look hard at its suppliers. So expect questions about outages, subcontractors, and how the bank could leave you.

**Ask this.**

1. Which step has the longest queue today, and how long is it?
2. How many alerts does one investigator close per day? How many are false?
3. Who approves a new model: risk, compliance or both? What must they see?
4. Which supplier check must we pass before we touch real data?
5. Which data may never leave your own cloud or region?

**Germany and Europe.** Germany has private banks, public savings banks and cooperative banks. Local savings and cooperative banks often use a shared IT provider. So the local bank may not decide alone. If someone mentions BAIT, the older German IT rules for banks, answer with DORA. BAIT no longer applies to banks under DORA. It ends completely on 31 December 2026 [S8].

## Insurance

**Money.** An insurer takes a small payment from many people and pays the damage of a few. The key number is the combined ratio: claims plus costs, divided by premiums. With 100 million euro in premiums, 70 million in claims and 25 million in costs, it is 95%. Below 100%, the insurance business itself earns money. Insurers also earn from investing the money until they pay it out.

**Main processes.** Judge the risk and set the price. Sell and manage the policy. Handle claims. Detect fraud.

| Word | Plain meaning |
|---|---|
| Premium | What the customer pays for the insurance |
| Claim | A request for payment after damage |
| FNOL (first notice of loss) | The first message that something happened |
| Underwriting | Deciding if and at what price to insure a risk |
| Deductible | The part of the damage that the customer pays |
| Reserve | Money kept aside for claims that are not paid yet |
| Loss adjuster | An expert who checks the damage |
| Recourse | Getting money back from the person who caused the damage |
| Reinsurance | Insurance for insurance companies |
| Leakage | Money paid out by mistake |

**Systems and data.** A policy system, a claims system, a system for incoming documents, and portals for brokers. Data: forms, photos, repair estimates, letters, medical reports.

**First AI use cases.**

- Read the first message, pull out the facts, and ask for missing documents.
- Summarise a long claim file, with page links.
- Compare a repair invoice with the policy terms and mark differences.

**What can go wrong.** A machine refuses a claim, and a person in trouble gets no money. Let AI prepare cases and speed up clear approvals. Let a person decide on refusals. Risk assessment and pricing of people in life and health insurance is on the high-risk list [S3]. DORA covers insurers too [S7].

**Ask this.**

1. Which type of claim comes often and has a low value?
2. What share of claims is closed today without human work?
3. What is the most common reason that a file waits?
4. Who may refuse a claim, and which reasons must the letter give?
5. How do you measure leakage today?

**Germany and Europe.** Statutory health insurance is a separate world with public bodies and its own law. Staff of private health, accident and life insurers fall under § 203, the secrecy rule [S6]. Many policies are sold by agents and brokers. So customer data can sit outside the insurer.

## Healthcare and hospitals

**Money.** The patient is usually not the main payer. A public or private insurer pays, or the state. In Germany hospital care is paid mainly per case, with a fixed amount for each group of similar cases. A reform changes this step by step. Later, about 60% of the budget shall not depend on the number of cases [S31]. Ask what this means for your customer.

**Main processes.** Referral, admission, diagnosis, treatment, documentation, discharge, billing.

| Word | Plain meaning |
|---|---|
| EHR or EPR | Electronic health record, or electronic patient record |
| HIS (German: KIS) | Hospital information system, the main system of a hospital |
| PACS | Picture archiving and communication system. It stores X-rays and other images |
| HL7 and FHIR | Health Level Seven, and Fast Healthcare Interoperability Resources (say "fire"). Standards for health data. FHIR is the modern web API |
| ICD-10 | International Classification of Diseases, a list of codes for diagnoses |
| DRG | Diagnosis-related group: similar cases with a set payment |
| Triage | Sorting patients by how urgent they are |
| Discharge letter | The report to the next doctor when a patient leaves |
| Length of stay | Days from admission to discharge |

**Systems and data.** The hospital system in the centre, with systems for the laboratory and images around it. Much of the value is in free text that doctors write quickly, with many short forms.

**First AI use cases.**

- Draft the discharge letter from the record. A doctor corrects and signs it.
- Suggest billing codes and show the sentence that supports each code.
- Sort incoming referrals and list missing documents.

**What can go wrong.** A small text error can become a wrong dose. In EU law, software can be a medical device if its maker intends it for a medical purpose [S9]. That is a different project, with its own conformity check and CE mark. AI that sorts emergency patients is on the high-risk list [S3]. In the USA, a cloud provider that stores patient data needs a special contract, the business associate agreement (BAA). This is true even if the data is encrypted and the provider has no key [S10].

**Ask this.**

1. Which document takes most of the doctors' time each day?
2. Which system is the source of truth, and does it offer FHIR?
3. Who is responsible when a draft is wrong and nobody saw it?
4. Which boards must approve a pilot, and how long does that take?
5. What does the night shift do when the system is down?

**Germany and Europe.** Doctors, hospitals and statutory health insurers may put health data in the cloud only under conditions. The cloud needs a current C5 report. C5 is a security catalogue of the German cyber security office. Since July 2025 it must normally be a type 2 report, which tests controls over a period. The data must stay in Germany, the EU or a country that the law accepts. And the company that processes it needs a branch in Germany [S11]. Every person with statutory insurance gets an electronic patient record (ePA), unless he or she objects. Since 1 October 2025, doctors and hospitals must use it [S12].

## Pharma and life sciences

**Money.** A few successful medicines pay for many failed ones. A patent protects a new medicine for a limited time. So each month saved before approval can mean one more month of protected sales.

**Main processes.** Find a substance. Test it in the laboratory. Test it in people in three phases. Get approval. Produce it. Watch its safety for years.

| Word | Plain meaning |
|---|---|
| Phase 1, 2, 3 | Tests in people: first safety, then effect, then large proof |
| GxP | "Good practice" rules, for example GMP: good manufacturing practice |
| CSR | Clinical study report, the long report about one study |
| CRO | Contract research organisation. It runs studies for pharma companies |
| Batch record | The full history of one production batch |
| Deviation | Something did not go as the written procedure says |
| CAPA | Corrective and preventive action: fix a problem and stop it from coming back |
| Validation | Written proof that a system does what it should |
| Annex 11, Part 11 | EU rules for computer systems in medicine production [S29], and US rules for electronic records and signatures [S30] |
| Audit trail | A log of who changed what, when and why |
| Adverse event | A health problem after taking a medicine |

**Systems and data.** Laboratory systems, clinical data systems, production and quality systems, and strict document management. Data: study tables, protocols, images, quality reports.

**First AI use cases.**

- First drafts of regulated documents from approved data (see Novo Nordisk in Chapter 18).
- Find similar past deviations and what solved them.
- Screen scientific papers against written criteria.

**What can go wrong.** You update the model, and the validated system is no longer the one that was tested. So pin the model version and plan the re-test. The EU is writing special rules for AI in medicine production (GMP Annex 22). The draft leaves generative AI out of its scope and says not to use it for critical tasks there [S13]. On 19 December 2026 the Commission's page still showed only the draft [S29]. Check the status before your interview.

**Ask this.**

1. Is this process under GxP, and who decides that?
2. What must the validation documents contain?
3. Who signs the final document?
4. How do you handle a new version of a model?
5. Where are the approved numbers stored, so that the text can link to them?

**Germany and Europe.** For many new medicines, the European Medicines Agency (EMA) assesses the application for the whole EU. The European Commission then grants the approval [S28]. Other medicines go through national authorities. Study texts often exist in several languages, so test your system in each of them.

## Manufacturing and automotive

**Money.** A factory has high fixed costs. It earns money when the lines run without stops and few parts are bad. The key number is OEE (overall equipment effectiveness): availability times speed times quality. With 90%, 95% and 98%, OEE is about 84%. Service and spare parts are often a second business.

**Main processes.** Design, buy material, plan, produce, check quality, deliver, repair.

| Word | Plain meaning |
|---|---|
| OEM | Original equipment manufacturer: makes the final product, such as a car |
| Tier 1 | A supplier that delivers directly to the OEM |
| BOM | Bill of materials, the list of all parts of a product |
| ERP | Enterprise resource planning: the system for orders, stock and money, often SAP |
| MES | Manufacturing execution system. It controls and records production |
| PLC | Programmable logic controller: a small, robust computer that controls a machine |
| OT | Operational technology: machines and their networks, not office IT |
| Scrap | Parts that must be thrown away |
| FMEA | Failure mode and effects analysis: a list of what can fail and how bad it is |
| 8D report | A standard report in eight steps about a quality problem |

**Systems and data.** ERP, MES, design systems and sensor data. The best data for language models is often the maintenance notes. They are short, messy and in several languages.

**First AI use cases.**

- Help maintenance staff with answers from manuals and old repair notes.
- Draft the 8D report from the facts of the case.
- Check supplier documents against the specification.

For defects on camera images, a small vision model is often better than a language model. Say this in an interview. It shows judgement.

**What can go wrong.** A wrong instruction can hurt a person or break a machine. So quote the manual page, and never let the model write to a machine control. Factory networks are often cut off from the internet. Plan for that early.

**Ask this.**

1. What does one hour of downtime cost on this line?
2. Which fault comes back most often?
3. Who writes the notes, in which language, and how good are they?
4. How does data leave the factory network today?
5. What did the works council ask for the last time?

**Germany and Europe.** Many machine builders are family companies with a small IT team. So your solution must be easy to run without you. Since 12 September 2025 the EU Data Act gives users of connected products access to the data that their devices create [S14]. This can open data for your project, but the contracts must be clear.

## Retail and e-commerce

**Money.** A retailer buys at one price and sells at a higher one. It sells a jacket for 50 euro without tax and paid 30 euro for it. The gross margin is 40%. Shops, staff, delivery and ads must be paid from the 20 euro. So small changes in returns or stock decide about profit.

**Main processes.** Choose products, buy, set prices, bring in customers, sell, deliver, handle returns and service.

| Word | Plain meaning |
|---|---|
| SKU | Stock keeping unit: one exact product version, for example blue, size M |
| Conversion rate | Share of visits that end with an order |
| Basket size | Average value of one order |
| Stock-out | The customer wants it, but it is not there |
| Sell-through | Share of the bought stock that is already sold |
| Return rate | Share of sold items that come back |
| PIM | Product information management: the system for texts, sizes, pictures |
| POS | Point of sale, the cash desk system |
| Omnichannel | Shop, web and app work as one for the customer |

**Systems and data.** Shop platform, PIM, ERP, warehouse system, POS, search, analytics. Data is rich but uneven: suppliers send product data in many formats.

**First AI use cases.**

- Fill missing product attributes from supplier texts and pictures, with a check.
- Improve search for questions in normal language.
- Answer "Where is my order?" and return questions with real order data.

**What can go wrong.** The bot invents a discount or a return rule, and the company must pay (see Air Canada in Chapter 18). Traffic can jump on sale days. Many shops then allow no releases for weeks.

**Ask this.**

1. How much product data arrives incomplete?
2. What are your ten most common contact reasons, with numbers?
3. What is the margin after returns, not before?
4. When is your peak, and when do you freeze releases?
5. How do you test a change today? Do you run A/B tests?

**Germany and Europe.** A person who buys online in the EU can normally cancel within 14 days without a reason. There are exceptions, such as custom-made goods [S15]. So a service bot needs the exact rule for each product type. Many retailers sell in several countries, with different languages and taxes.

## Logistics

**Money.** Logistics sells movement, storage and reliability. A carrier owns the trucks, ships or planes. A freight forwarder organises the transport and buys space from carriers. Say it sells a trip for 900 euro and buys it for 800. The 100 euro must pay for all work on this order. One hour of emails can eat the profit.

**Main processes.** Offer a price, take the order, plan, pick up, move, clear customs, deliver, prove delivery, send the invoice.

| Word | Plain meaning |
|---|---|
| Shipment | Goods that travel together from one sender to one receiver |
| Carrier | The company that moves the goods |
| Bill of lading | The key transport document, mainly in sea freight |
| ETA | Estimated time of arrival |
| POD | Proof of delivery, for example a signature or photo |
| Last mile | The final part of the trip to the customer's door |
| TMS and WMS | Transport management system and warehouse management system |
| EDI | Electronic data interchange: fixed message formats for orders and invoices between companies. Old but very common |
| Incoterms | Standard trade terms. They say who pays for transport and customs, and where the risk passes to the buyer |
| Demurrage | A fee when a container stays too long at the port |

**Systems and data.** TMS, WMS, vehicle positions, customs software, EDI and a lot of email. The same place or company often has five different spellings.

**First AI use cases.**

- Turn orders from emails and PDFs into clean records. Flag low confidence.
- Read transport and customs papers and find conflicts between them.
- Explain a delay and suggest options. A planner approves.

**What can go wrong.** A clever plan can be illegal. EU rules limit a truck driver to 9 hours of driving a day, or 10 hours twice a week. After four and a half hours at the latest, a break of 45 minutes is needed [S16]. Put such limits in code. Do not put them only in the prompt.

**Ask this.**

1. How many orders come by email, by EDI and by portal?
2. Which problem costs most: delay, damage, wrong address or customs?
3. Who may approve extra costs, and up to which amount?
4. How old is a vehicle position when you see it?
5. What does the contract promise, and what is the penalty?

**Germany and Europe.** One trip can cross several countries and languages. Much of the work is done by small subcontractors with little IT. A design that needs a perfect app for every driver will fail.

## Telecom

**Money.** Customers pay every month. The network is very expensive and mostly fixed. So keeping customers is the key. Take 1 million customers who pay 20 euro a month. If 1.5% leave each month, that is 15,000 people. They take 300,000 euro of monthly income with them.

**Main processes.** Sell, activate, run the network, fix faults, answer questions, send bills, keep customers.

| Word | Plain meaning |
|---|---|
| ARPU | Average revenue per user, usually per month |
| Churn | Customers who leave |
| BSS | Business support systems: orders, customers, billing |
| OSS | Operations support systems. They run and watch the network |
| Provisioning | Setting up a line or service for a customer |
| CDR | Call detail record: who called whom, when, how long |
| NOC | Network operations centre: it watches the network day and night |
| Truck roll | Sending a technician to a customer |
| First contact resolution | The problem is solved in the first call or chat |

**Systems and data.** Old billing systems, network alarms, call recordings, and a large knowledge base with many outdated pages.

**First AI use cases.**

- Service for bills and outages, first in chat, then by voice.
- Group network alarms and suggest the likely cause.
- Help technicians with the history and the next test.

**What can go wrong.** A caller tricks the bot into moving a phone number to a new SIM card. Then the thief gets the victim's login codes. So put a strong identity check before each risky action. NIS2 covers telecom networks too [S27]. Voice adds accents, noise and time pressure (see the telecom project in Chapter 18).

**Ask this.**

1. What are the top five reasons for calls, and how long does each take?
2. Which of them can be solved without a technician?
3. How does a customer prove who he or she is on the phone?
4. Which system can change a contract, and does it have an API?
5. How do you hand a call to a person without starting again?

**Germany and Europe.** German law protects the secrecy of telecommunications. It covers the content, and also the fact that someone took part in a call [S17]. So a call record is not a normal log line. Ask before you copy it into a test system.

## Energy

**Money.** This is really four businesses: producing energy, trading it, running the grid, and selling to customers. Producers and traders live from prices. The income of a grid operator is regulated, because there is only one grid in each place. Know which of the four your customer is.

**Main processes.** Plan demand, buy and sell, keep the grid stable, connect new plants, repair, read meters, send bills.

| Word | Plain meaning |
|---|---|
| kW and kWh | Power, and energy over time. 10 kW for 3 hours is 30 kWh |
| TSO | Transmission system operator. It runs the long-distance grid |
| DSO | Distribution system operator. It runs the local grid |
| Load forecast | An estimate of how much power people will need |
| Balancing | Keeping production and use equal in each moment |
| Redispatch | Changing power plant output to protect the grid |
| Smart meter | A digital meter that sends its values |
| PPA | Power purchase agreement: a long contract to buy power, often wind or solar |
| Unbundling | Keeping the grid business apart from the other businesses |
| Work order | The task sheet for a field team |

**Systems and data.** Grid control systems, maps, SAP, meter data, maintenance documents. Time series are large. Documents are spread over many places.

**First AI use cases.**

- A safety briefing for field teams, with sources (see Bayernwerk in Chapter 18).
- Check requests for new solar connections and ask for missing papers.
- Explain bills to customers.

**What can go wrong.** A mistake can hurt a worker or switch off a town. AI as a safety part in the supply of electricity, gas, heat or water is on the high-risk list [S3]. Start with reading, not with control. NIS2 probably applies, so expect a security review of you as a supplier [S27].

**Ask this.**

1. Are we working for the grid, for sales or for both?
2. Which safety document do field teams search most often?
3. How many connection requests wait, and what is usually missing?
4. Which network is separated, and who may open a path to it?
5. What must still work during a power cut?

**Germany and Europe.** A grid operator must keep sensitive business information secret, also from the sales part of its own group [S18]. So one shared chatbot for the whole group can be a legal problem. Germany has many local utilities (Stadtwerke). The smart meter rollout is late. The target was 20% of required meters by the end of 2025. In March 2026 the regulator opened 77 cases against companies that had not started [S19].

## Public sector

**Money.** There is no profit. A public body has a budget, a legal task and voters. Success means: correct, equal for all, on time and easy to explain. Budgets are often yearly.

**Main processes.** Receive an application, check that it is complete, check the rules, decide, send a letter, handle an objection.

| Word | Plain meaning |
|---|---|
| Tender | A formal, open competition for a contract |
| Threshold | The contract value from which EU tender rules apply |
| Framework contract | A contract that many offices can use to order |
| Specialist system (Fachverfahren) | Software for one type of public task |
| E-file (E-Akte) | The official electronic file |
| Administrative act (Verwaltungsakt) | An official decision for one person or company |
| Discretion (Ermessen) | The official may weigh different options |
| Objection (Widerspruch) | The person asks to check the decision again |
| Digital sovereignty | Staying in control of data, systems and suppliers |

**Systems and data.** E-file, specialist systems, scanned letters, laws and internal guidelines. Interfaces are often missing or old.

**First AI use cases.**

- Check if an application is complete, and draft the letter for what is missing.
- Find the right rule for staff, with the exact paragraph.
- Translate official language into simple language.

**What can go wrong.** An unfair error is repeated 10,000 times. The office must explain each decision. AI that decides about public benefits is on the high-risk list [S3]. In Germany, a fully automatic decision needs a law that allows it. It is not possible where the official has discretion [S20].

**Ask this.**

1. Which law gives you this task, and where does it leave room to decide?
2. What do people wait for today, and how long?
3. Which contract can we use to buy this, and until when?
4. Who checks a draft before it leaves the office?
5. How will you explain the system to citizens and to the press?

**Germany and Europe.** For 2026 and 2027, EU tender rules start at 140,000 euro for supplies and services of the top federal authorities, such as ministries. For most other public bodies it is 216,000 euro. For utilities, such as a city's energy company, it is 432,000 euro. All are without VAT [S21]. The federal state, the 16 states and the cities each buy and decide for themselves. One success does not spread by itself.

::: {.reported title="A council and slow applications"}
A candidate reports a take-home for a role at the OpenAI Deployment Company in London. It was planned for three hours. The task: an agent pipeline that helps a council bring application drafts from weeks of work to about 15 minutes. The candidate was rejected. The reason given, says the candidate: not enough safeguards and tool use [S22]. In the public sector, sources, checks and human approval are the main part of the solution.
:::

## Legal and professional services

**Money.** Law firms, tax advisers, auditors and consultants sell the time of experts, by the hour or for a fixed fee. If a person works 2,000 hours a year and 1,500 go to clients, utilisation is 75%.

Here is a trap. If a firm bills by the hour, saving hours can lower its income. So look first at fixed-fee work, or at work that the firm cannot bill.

**Main processes.** Win the client, check for conflicts, research, draft, review, advise, bill.

| Word | Plain meaning |
|---|---|
| Matter | One case or project for a client |
| Billable hour | An hour that the client pays for |
| Realisation | Share of the worked value that is really paid |
| Conflict check | Making sure the firm does not work for both sides |
| Privilege | Some talks with a lawyer stay secret, also in court |
| Due diligence | A deep check of a company before buying it |
| Redline | A document that shows the changes |
| Playbook | The firm's own rules for a type of contract |
| DMS | Document management system, the heart of a law firm |

**Systems and data.** DMS, email, time recording, legal databases. Access is limited per matter, and this is serious.

**First AI use cases.**

- Compare a contract with the playbook and explain each difference.
- Find the same ten clauses in 500 contracts for a due diligence.
- Search the firm's own past work, with the access rights of each user.

**What can go wrong.** The model invents a court decision. A public database lists 2,470 court decisions worldwide on AI-made content in legal papers. Most are about false citations [S23]. So check every citation against a real legal database, in code. A second danger is that one client's secret appears in another client's answer.

**Ask this.**

1. Which work has a fixed fee, and which is paid by the hour?
2. Which contract type do you see most often, and do you have a playbook?
3. How are access rights set for each matter?
4. What do your clients allow you to do with AI?
5. How does a junior learn if the first draft comes from a machine?

**Germany and Europe.** A German lawyer who uses a service provider needs a contract in text form. It must bind the provider to secrecy and limit the access to what is needed. If the provider is abroad, secrets must be protected about as well as in Germany. A service for one single matter also needs that client's consent [S24]. Expect this contract before the first pilot.

## Software companies

**Money.** Customers pay a subscription. The key number is net revenue retention: what the customers of last year pay today. Start with 10.0 million euro. Add 1.5 million from upgrades. Subtract 0.5 million from downgrades and 0.4 million from customers who left. You get 10.6 million, or 106%. The company grows even without new customers.

**Main processes.** Build, release, sell, bring customers in, support, renew.

| Word | Plain meaning |
|---|---|
| ARR | Annual recurring revenue, the yearly value of subscriptions |
| Churn | Customers or revenue that leave |
| CAC | Customer acquisition cost: what it costs to win one new customer |
| Tenant | One customer's separate space in a shared system |
| SLA | Service level agreement: a promise about uptime or answer time |
| SOC 2 | System and Organization Controls: an audit report about security |
| Ticket deflection | Questions solved before a ticket is created |
| Sub-processor | A supplier that handles personal data for your supplier |
| Product-led growth | People try the product alone and buy later |

**Systems and data.** Code hosting, ticket systems, CRM, billing, usage events. The data is clean compared with other industries, and the people understand APIs.

**First AI use cases.**

- A support agent that sees documents, status and account data.
- Coding agents for migrations, tests and small bugs.
- An assistant inside the customer's own product.

**What can go wrong.** One tenant sees the data of another. This is the worst failure, so filter by tenant in code before the search. The second risk is cost. If the price per seat is fixed, a few heavy users can use up the margin.

**Ask this.**

1. Which support topics need account data, and which only need documents?
2. What does one ticket cost you today?
3. How do you separate tenants in the database and in search?
4. Who pays for model use: you or your customers?
5. How do you release: with feature flags, and to which customers first?

**Germany and Europe.** The Data Act also makes it easier to move from one cloud service to another, since September 2025 [S14]. The Cyber Resilience Act covers digital products that are placed on the market, such as devices, apps and installed software. Its reporting duties started on 11 September 2026. The main duties start on 11 December 2027 [S25]. A service that runs only in the browser is normally not such a product, says Commission guidance of November 2026. The cloud part of a product can be covered [S26]. So ask what the customer really ships.

## Put it together: the two-minute industry talk

::: script
**Money:** "You earn premiums and lose money on claims and work."

**Process:** "I looked at small car claims. A person reads the message, checks the policy, asks for photos and decides."

**Pain:** "My guess is that files wait for missing documents."

**First step:** "I would start with a reader for the first message. It asks for missing papers on the same day. It does not decide."

**Number:** "We measure the days until the file is complete, before and after."

**Risk:** "The main danger is a wrong refusal, so refusals stay with your people."

**Question:** "What do I have wrong?"
:::

Practise this for three industries. A good first use case looks similar everywhere: many similar cases, text as input, and a person who already checks the result.

## Check yourself

1. **What are the three things you follow to learn an industry?** One euro, one item and one mistake.
2. **A bank wants AI for credit scores of private customers. What do you say first?** This is on the EU high-risk list. Fraud detection is excepted. I would involve risk and legal now, or start with a use case that supports staff.
3. **Why can a tool that saves time fail in a law firm?** If the firm bills by the hour, saved time can lower income. Start with fixed-fee work.
4. **What is a combined ratio of 103%?** Claims and costs are higher than premiums. The insurance business itself loses money.
5. **Why do you put driver hours in code and not in the prompt?** It is a hard legal limit. A model can ignore a prompt. Code checks every plan.
6. **A German utility wants one chatbot for grid and sales. What is the problem?** The grid operator must keep sensitive information secret from the sales part.
7. **A pharma customer wants automatic model updates. What do you answer?** In a validated process I pin the version. A new version needs a test and an approval.
8. **Which question should end your industry talk?** "What do I have wrong?"

## Remember

- You are not paid to know the industry. You are paid to learn it fast and to respect it.
- Money, process, mistake: these three give you value, data and risk.
- Job ads of the customer are a free list of its systems.
- Start where a person already checks the result. Let AI prepare and let people decide.
- Refusals, scores, prices for people, benefits and emergencies need legal advice early.
- In Germany, ask in week one about the works council, the data location and the C5 report.
- Hard limits belong in code. Sources belong in every answer.
- Rules change. Check the date of each rule before the interview.

## Sources

S1. Art. 9 GDPR, Processing of special categories of personal data, gdpr-info.eu. https://gdpr-info.eu/art-9-gdpr/ (read 23 Dec 2026)
S2. Art. 22 GDPR, Automated individual decision-making, gdpr-info.eu. https://gdpr-info.eu/art-22-gdpr/ (read 23 Dec 2026)
S3. AI Act, Annex III, AI Act Service Desk, European Commission. https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3 (read 23 Dec 2026)
S4. AI Act: regulatory framework and application dates, European Commission. https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai (read 23 Dec 2026)
S5. § 87 BetrVG, German Federal Ministry of Justice (in German). https://www.gesetze-im-internet.de/betrvg/__87.html (read 23 Dec 2026)
S6. § 203 StGB, German Federal Ministry of Justice (in German). https://www.gesetze-im-internet.de/stgb/__203.html (read 23 Dec 2026)
S7. Digital Operational Resilience Act (DORA), EIOPA. https://www.eiopa.europa.eu/digital-operational-resilience-act-dora_en (read 23 Dec 2026)
S8. BAIT and DORA, Deutsche Bundesbank. https://www.bundesbank.de/en/tasks/banking-supervision/individual-aspects/risk-management/bait (read 23 Dec 2026)
S9. Regulation (EU) 2017/745 on medical devices, recital 19, EUR-Lex. https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32017R0745 (read 23 Dec 2026)
S10. Guidance on HIPAA and cloud computing, U.S. Department of Health and Human Services. https://www.hhs.gov/hipaa/for-professionals/special-topics/health-information-technology/cloud-computing/index.html (read 23 Dec 2026)
S11. § 393 SGB V, German Federal Ministry of Justice (in German). https://www.gesetze-im-internet.de/sgb_5/__393.html (read 23 Dec 2026)
S12. Die ePA für alle, German Federal Ministry of Health (in German). https://www.bundesgesundheitsministerium.de/themen/digitalisierung/elektronische-patientenakte/epa-fuer-alle.html (read 23 Dec 2026)
S13. Europe Tried to Ban Generative AI from Critical GMP, Pharmaceutical Technology, August 2026. https://www.pharmtech.com/view/europe-tried-to-ban-generative-ai-from-critical-gmp-the-ban-may-not-survive-it-does-not-matter- (read 23 Dec 2026)
S14. Data Act, European Commission. https://digital-strategy.ec.europa.eu/en/policies/data-act (read 23 Dec 2026)
S15. Returning goods, Your Europe, European Union. https://europa.eu/youreurope/citizens/consumers/shopping/returns/index_en.htm (read 23 Dec 2026)
S16. Driving time and rest periods, European Commission. https://transport.ec.europa.eu/transport-modes/road/social-provisions/driving-time-and-rest-periods_en (read 23 Dec 2026)
S17. § 3 TDDDG, German Federal Ministry of Justice (in German). https://www.gesetze-im-internet.de/ttdsg/__3.html (read 23 Dec 2026)
S18. § 6a EnWG, German Federal Ministry of Justice (in German). https://www.gesetze-im-internet.de/enwg_2005/__6a.html (read 23 Dec 2026)
S19. Press release on the smart meter rollout, 27 March 2026, Bundesnetzagentur (in German). https://bundesnetzagentur.de/SharedDocs/Pressemitteilungen/DE/2026/20260327_AufsichtsverfahrenMesswesen.html (read 23 Dec 2026)
S20. § 35a VwVfG, German Federal Ministry of Justice (in German). https://www.gesetze-im-internet.de/vwvfg/__35a.html (read 23 Dec 2026)
S21. EU procurement thresholds for 2026 and 2027, IHK Hannover (in German). https://www.ihk.de/hannover/hauptnavigation/unternehmensfoerderung/oeffentliches-auftragswesen/aktuell-auftragswesen/neue-schwellenwerte-fuer-eu-ausschreibungen-fuer-2026-und-2027-6927176 (read 23 Dec 2026)
S22. OpenAI Deployment Company FDE interview review, London, Glassdoor, posted 2 December 2026 (one anonymous candidate). https://www.glassdoor.es/Entrevista/OpenAI-Entrevista-E2210885-RVW106499485.htm (read for our research notes, Dec 2026)
S23. AI Hallucination Cases, database by Damien Charlotin. https://www.damiencharlotin.com/hallucinations/ (read 23 Dec 2026)
S24. § 43e BRAO, German Federal Ministry of Justice (in German). https://www.gesetze-im-internet.de/brao/__43e.html (read 23 Dec 2026)
S25. Cyber Resilience Act, European Commission. https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act (read 23 Dec 2026)
S26. EU Commission clarifies how the Cyber Resilience Act applies to software, open source and cloud, CMS law firm (about the guidance of 17 November 2026). https://cms.law/en/hun/legal-updates/eu-commission-clarifies-how-cyber-resilience-act-applies-to-software-open-source-and-cloud (read 23 Dec 2026)
S27. NIS2 Directive: questions and answers, European Commission. https://digital-strategy.ec.europa.eu/en/faqs/directive-measures-high-common-level-cybersecurity-across-union-nis2-directive-faqs (read 23 Dec 2026)
S28. Centralised authorisation procedure for medicines, European Commission. https://health.ec.europa.eu/medicinal-products/legal-framework-governing-medicinal-products-human-use-eu/authorisation-procedures-centralised-procedure_en (read 23 Dec 2026)
S29. Consultation on EudraLex Volume 4: Chapter 4, Annex 11 and Annex 22, European Commission. https://health.ec.europa.eu/consultations/stakeholders-consultation-eudralex-volume-4-good-manufacturing-practice-guidelines-chapter-4-annex_en (copy of 19 Dec 2026, read 23 Dec 2026)
S30. 21 CFR Part 11, Electronic Records; Electronic Signatures, eCFR, US government. https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-11 (read 23 Dec 2026)
S31. Krankenhausreform, German Federal Ministry of Health, 22 April 2026 (in German). https://www.bundesgesundheitsministerium.de/themen/krankenhaus/krankenhausreform/ (read 23 Dec 2026)
