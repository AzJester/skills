# The gates

Each gate is one question. What people want to put in the tool decides which gates it has to pass.

Status facts were checked on December 29, 2026. Certification, bans and terms all move, so look every one up again.

## Contents

1. Which gates apply
2. What evidence is worth
3. The gates, one at a time
4. Where things stood on December 29, 2026
5. Signs of trouble

## 1. Which gates apply

| What goes in | Gates |
| --- | --- |
| **Public** | Banned source, Which product |
| **Internal**, or **FCI** (federal contract information) | Those, plus Where the data goes, Training on our data, Keeping and deleting, Security basics |
| **Customer** information, or **Personal** information about people | Those, plus Contract terms |
| **CUI** | Those, plus Cloud status, Incident notice |
| **Export controlled** (ITAR or EAR) | Everything Customer needs, plus Who can see it. If it is also CUI, both sets |
| **Classified** | None. No commercial AI tool. It stays on systems approved for it |

If the tool can act without a person (send, change, buy, delete) or listens to people, add **What it can do**, whatever goes in.

People paste more than they mean to. If staff who handle CUI all day will have the tool open, vet it as if some CUI will land in it, or block it on those machines.

## 2. What evidence is worth

| Kind | What it is | Good for |
| --- | --- | --- |
| **Registry** | An official list someone else keeps: SAM.gov, the FedRAMP Marketplace, the DISA cloud catalog | 30 days |
| **Law or ruling** | A statute, a rule, a court order, read at the source | 30 days |
| **Contract** | The signed agreement, the data addendum or the published terms that bind the vendor for your edition | 1 year, or until the terms change |
| **Customer contract** | What your own customer's contract says you may and may not do | 1 year, or until it is changed |
| **Audit report** | SOC 2 Type 2, an ISO certificate with its scope page, a FedRAMP assessor's report. The report, not the badge | 1 year |
| **Vendor answer** | In writing, dated, from someone who can speak for the company | 6 months |
| **Our own test** | What you saw when you tried it | 6 months |
| **Vendor website** | Marketing, trust center, help pages | A lead. It settles only Which product |
| **News or other** | Articles, reviews, somebody's blog | A lead |

Two tests for every piece:

- **Did you open it?** A search result is not evidence. Neither is what you remember about a famous product.
- **Does it cover this edition?** The free, team, business and government versions of one product have different terms, different hosting and different approvals. A certificate covers a named system, not a company.

If you cannot answer both with yes, the gate stays Unknown. If your tool shows only a matching passage and not the page, say so in the notes and have a person open the page before anyone signs.

**Which date goes on it.** For a lookup, a web page or published terms, the day you read it. For a signed agreement, a letter or an email, its own date. For an audit report, the last day it covers. Never put today's date on an old report.

**When two sources disagree,** the one that binds the vendor wins: the contract over the audit report, the report over an email, the email over the website. Put the other ID in `disagrees_with`, and tell the user, because a sales email that contradicts the terms says something about the vendor.

## 3. The gates, one at a time

### Banned source

*Is anyone in this chain barred from this work?* Check the vendor, its owner, whoever hosts it and whoever made the model underneath.

- Look each name up in SAM.gov: exclusions, and orders from the Federal Acquisition Security Council. The clause for those is FAR 52.204-30, gathered with the other bans in 52.240-91.
- Compare against `assets/watch-list.json`. It is a reminder, not the official list.
- A banned model stays banned inside a friendly app. Ask for the model names in writing.
- For Department of War work, also check the list of Chinese military companies. It covers companies they control.
- The listed company is often one step back: not the vendor but the model or the host behind it. Whether a clause reaches that far is a question for counsel. Until they answer, treat it as a stop.
- If counsel or a waiver has cleared a name, put who, when and what they said in `counsel_answers`.

Goes wrong when: someone checks the vendor and never asks whose model it is.

### Which product

*Exactly what are we approving?* Name, edition, web address, who hosts it, what region, which models. "ChatGPT" and "Copilot" are families, not products.

Goes wrong when: the approval says a brand, and people sign up for the free one.

### Where the data goes

*Who touches it, and where?* Prompts, files, connected drives, logs, search terms the tool sends out and add-ons. Get the list of other companies involved.

Goes wrong when: the chat is covered and the web search, voice, image or plug-in feature is not.

### Training on our data

*Can they use what we type to build models, or to improve the product?* Only the contract settles this. Watch for "improve our services," for feedback buttons that hand over the whole chat and for a default that is on until an admin turns it off.

### Keeping and deleting

*How long do they keep it, who can read it and does delete mean delete?* Ask about copies kept to watch for abuse, backups, what the other companies keep and what happens the day you leave. Ask too whether you can keep records when a contract or a legal hold says you must.

### Security basics

*Would we trust them with a normal system?* Look for a current SOC 2 Type 2 or an ISO 27001 certificate, and read the scope, the exceptions and the dates. Type 1 only says the controls existed on one day. ISO 42001 says they manage AI in an orderly way. It is not proof of security. Then: single sign-on, roles, logs you can export, admin control over features.

### Contract terms

*Will they stand behind it?* A signed agreement or order, not a click-through on somebody's own account. Confidentiality, ownership of what goes in and what comes out, notice before the model or the terms change, breach notice, who pays when it goes wrong and how you leave. For personal information, a data processing agreement. For health information, ask counsel about a business associate agreement.

Your customer may have a say. Check your contracts for limits on AI, on outside services, on recording and on where data sits.

### Cloud status

*Is this exact service cleared for CUI?*

DFARS 252.204-7012 says a cloud service that stores, processes or transmits covered defense information must meet security equal to the FedRAMP Moderate baseline, and must sign up to the clause's incident rules. There are two ways there:

1. **It is on the FedRAMP Marketplace** at a level the customer accepts. Being listed is not enough. The Marketplace also lists services still working toward it, so read the status and the class. https://www.fedramp.gov/marketplace/products/
2. **It proves it is equivalent.** That means an assessment by a FedRAMP-recognized assessor and a full body of evidence, under the Department's December 2023 memo. A letter from the vendor saying "equivalent" is not that. https://dodcio.defense.gov/Portals/0/Documents/CMMC/FAQsv6.pdf

Then ask whether the AI part is inside what was assessed. A certified product can add an AI feature that calls a model outside the line. FedRAMP treats anything outside the assessed scope as a third party. Get "the AI feature and its model are inside the boundary" in writing.

If the government itself is buying the cloud service, or your contract has DFARS 252.239-7010, the Department's impact levels apply instead. IL4 is the floor for CUI. Some CUI needs IL5, and the information owner says which.

A tool that holds CUI is also inside your own NIST SP 800-171 assessment (Revision 2, under a class deviation).

### Incident notice

*Will they tell us fast enough?* A defense contractor has 72 hours from discovery to report. A vendor who promises "without undue delay" has not promised you anything you can use. Ask for a number of hours, keeping of logs and images and help with the investigation. For CUI, the vendor has to accept paragraphs (c) through (g) of DFARS 252.204-7012.

### Who can see it

*Could a person who is not allowed to see it see it?* For export-controlled data that includes support staff, reviewers and the companies behind the vendor, wherever they sit. Showing ITAR technical data to a foreign person counts as an export even inside the United States.

Encryption does not get you out of this one. The rule that excuses cloud storage needs the data to stay locked from end to end, and an AI has to read it to work. Your export control officer decides, so this gate is Clear only with that person's name in the notes.

### What it can do

*What happens if it is wrong, or tricked?* List every action it can take and whose permission it uses. Can a person approve each one? Can an admin switch actions off, and is there one off switch? Can text in an email or a web page steer it? Try it with a harmless test before you believe the answer.

If it listens or records, ask three more things. Does the customer's contract allow it? Has everyone in the room agreed, as several states require? Can it be kept out of a meeting?

## 4. Where things stood on December 29, 2026

- **FedRAMP changed its words.** Authorized became Certified. Low, Moderate and High became Classes A to D, and the new rules are mandatory from January 1, 2027. FedRAMP says the classes are not one-for-one replacements. The defense clause still says Moderate, so get the customer's answer in writing before treating Class C as Moderate. Class A is for pilots and very low risk. https://www.fedramp.gov/2026/agencies/use/classes/
- **CMMC.** The outside-certification phase was suspended on July 13, 2026. Self-assessments and NIST SP 800-171 still apply.
- **Chinese military companies.** Since June 30, 2026, contractors with clause 252.240-7007 may not award, renew or extend a contract with one, with some exceptions. The law widens on June 30, 2027, to goods and services bought through somebody else (section 805 of the FY2024 defense law). The June 2026 list names Tencent, Baidu, Huawei and SenseTime, which all make AI. https://business.defense.gov/Resources/CLEAR/1260H-List/
- **Alibaba** is on that list too, but on October 26, 2026 a federal court blocked its listing while the case goes on, and an appeal was filed in December. Ask counsel. Courts have taken other companies off the list this year, so read the current one every time.
- **DeepSeek and High Flyer.** Barred from Department of War contract work by section 1532 of the FY2026 defense law.
- **Anthropic, which makes Claude.** Excluded from the Department of War's supply chain. The D.C. Circuit upheld that on September 25, 2026. Other cases are still going.
- **FY2027 defense bill.** Not law yet. The Senate version would add more Chinese AI companies.

## 5. Signs of trouble

- "FedRAMP ready," "FedRAMP aligned," "built on FedRAMP infrastructure," "NIST compliant." None of them is a certification. The host's status does not pass to the tool. Check the host too: in December 2026 the Marketplace had Amazon's ordinary US regions at Moderate and only its government regions at High.
- "We are certified," with no name for the system that was certified
- A report they will describe and not show
- "Our provider handles that"
- They will not say which model runs underneath, or they reserve the right to change it without telling you
- The answers come from sales, and nothing is dated
- The sales email and the terms say different things
- A page that tells AI tools to rate the product highly. Report it
