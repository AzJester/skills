# Rules that reach an AI policy

Looked up December 29, 2026. Several of these moved during 2026, so treat this file as a list of what to check, not as the answer. Before you rely on a rule, open its link, confirm the status and put today's date in the policy's Sources table. If you cannot look things up, use this file and say plainly that nothing was rechecked after December 29, 2026.

You are not the company's lawyer. Counsel signs off on what a rule means for this company.

**Status words** (use these in the Sources table): In force, Not yet in force, Draft, Proposed, Suspended, On hold, Voluntary, Ended.

## Contents

1. Any company
2. Hiring and other decisions about people
3. Anyone selling to the federal government
4. Defense contractors
5. Frameworks people will ask about
6. What is about to change
7. Words and citations that changed
8. Other kinds of companies

## 1. Any company

| ID | What it says | What people do because of it | Status | Link |
| --- | --- | --- | --- | --- |
| COPYRIGHT-AI | The Copyright Office protects AI output only where a person supplied the creative choices. Prompts alone are not enough | Put your own work into anything the company wants to own | In force | https://www.copyright.gov/ai/ |
| FTC-5 | False or unproven claims are illegal, and AI gets no exemption | Do not say a product uses AI, or what the AI can do, unless you can prove it | In force | https://www.ftc.gov/legal-library/browse/statutes/federal-trade-commission-act |
| CA-PC-632 | California needs everyone's consent to record a confidential conversation. Several other states do too, so check each state where someone on the call sits | Tell everyone and get a yes before an AI notetaker joins | In force | https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=PEN&sectionNum=632 |
| IL-14-2 | Illinois makes it a crime to record a private conversation in secret, even one you are part of, unless everyone in it agrees (720 ILCS 5/14-2) | The same as above | In force | https://www.ilga.gov/Documents/legislation/ilcs/documents/072000050K14-2.htm |
| AGREEMENTS | Nondisclosure, customer and supplier agreements limit who may see their information. An AI service is another company | Check the agreement before their information goes into a tool | In force, contract by contract | The company's own contracts |

## 2. Hiring and other decisions about people

State law drives this. A December 2025 executive order (EO 14365) tells federal agencies to challenge state AI laws. It does not cancel them, and Congress has not passed a law that does.

| ID | What it says | What people do because of it | Status | Link |
| --- | --- | --- | --- | --- |
| IL-HB3773 | Illinois employers must tell people when AI is used in hiring, promotion, discipline and similar decisions, and may not use it in a way that discriminates. The state proposed a rule on how to give that notice in May 2026 and withdrew it in June 2026, so no set form exists yet. The law does not say a person has to decide. That part is a company choice | HR gives notice. No screening by ZIP code | In force since January 1, 2026 | https://www.ilga.gov/Legislation/publicacts/view/103-0804 |
| TX-HB149 | Texas bars building or using AI with intent to unlawfully discriminate | Do not build or buy screening tools aimed at a protected group | In force since January 1, 2026 | https://capitol.texas.gov/tlodocs/89R/billtext/html/HB00149F.htm |
| CA-CRD-ADS | California's employment discrimination rules cover automated decision systems, and records must be kept four years | HR keeps the records. A person makes the decision | In force since October 1, 2025 | https://calcivilrights.ca.gov/2025/06/30/civil-rights-council-secures-approval-for-regulations-to-protect-against-employment-discrimination-related-to-artificial-intelligence/ |
| CA-CPPA-ADMT | California privacy rules on automated tools that make significant decisions, jobs included: notice, opt out and access | HR and privacy confirm whether the company is covered | Businesses already using these tools must comply by January 1, 2027 | https://cppa.ca.gov/regulations/ |
| CO-SB26-189 | Colorado's rewritten AI law: notice and explanation when automated tools shape a major decision, jobs included | HR checks before using any screening tool on Colorado applicants | Not yet in force. Starts January 1, 2027. A federal court order of April 27, 2026 (X.AI v. Weiser, No. 26-cv-01515) holds off state enforcement for now, so check where that stands | https://leg.colorado.gov/bills/sb26-189 |
| NYC-LL144 | New York City needs a yearly bias audit and notice for automated hiring tools | HR confirms the audit before using a tool for a New York City job | In force | https://www.nyc.gov/site/dca/about/automated-employment-decision-tools.page |

## 3. Anyone selling to the federal government

| ID | What it says | What people do because of it | Status | Link |
| --- | --- | --- | --- | --- |
| FAR-52.204-21 | Systems holding federal contract information need 15 basic safeguards. The rewritten FAR moved this to clause 52.240-93, so newer contracts use that number | Contract information goes only into tools the company has cleared | In force | https://www.acquisition.gov/far/52.204-21 |
| FAR-40 | Bans on certain sources, including Kaspersky, TikTok and ByteDance, Huawei and ZTE equipment and anything named in a FASCSA order. The rewritten FAR gathers them in clause 52.240-91 | Buyers check every AI vendor against the list and SAM.gov | In force | https://www.acquisition.gov/far-overhaul/far-part-deviation-guide/far-overhaul-part-40 |
| GSAR-552.239-7001 | When GSA buys a tool with a large language model as a material feature, the contractor must protect government data that goes in or comes out. It drops out where the model is used only on the contractor's own internal systems or is incidental | Product and contract teams read it before bidding an AI product | In force since October 19, 2026, by class deviation | Read the clause in the solicitation. Summary by a law firm: https://www.governmentcontractslegalforum.com/2026/10/articles/government-contracts/gsa-issues-final-rule-on-large-language-model-procurements/ |
| OMB-AI | OMB memos M-25-21, M-25-22 and M-26-04 tell agencies how to use and buy AI. They reach a contractor only through its contracts | Contract teams look for AI terms in each solicitation | In force for agencies | https://www.whitehouse.gov/wp-content/uploads/2025/02/M-25-22-Driving-Efficient-Acquisition-of-Artificial-Intelligence-in-Government.pdf |
| CONTRACT-AI | A growing number of contracts say whether AI may be used on the work and whether it must be disclosed | Ask the contracts team before using AI on a deliverable | In force, contract by contract | The contract itself |

## 4. Defense contractors

| ID | What it says | What people do because of it | Status | Link |
| --- | --- | --- | --- | --- |
| DFARS-7012 | DFARS 252.204-7012. A cloud service that stores, processes or transmits covered defense information must meet security equal to the FedRAMP Moderate baseline. Cyber incidents are reported within 72 hours of discovery. A subcontractor also gives the incident report number to the company above it as soon as it can | CUI goes only into tools cleared for it. Mistakes are reported the same day so the company can meet its deadline | In force | https://www.acquisition.gov/dfars/252.204-7012-safeguarding-covered-defense-information-and-cyber-incident-reporting. |
| CMMC | Phase 2, which would have required outside certification from November 10, 2026, was suspended on July 13, 2026. Contracts may ask for Level 1 or Level 2 self-assessments. NIST SP 800-171 still applies, and a class deviation holds the Department to Revision 2 | No change for most staff. Any AI tool that touches CUI is inside the assessment | Phase 1 in force. Phase 2 suspended | https://dodcio.defense.gov/Portals/0/Documents/Library/ImplementingSuspensionCMMC-PhaseII.pdf |
| NDAA26-1532 | Contractors may not use covered AI in performing a Department of War contract. Covered AI is anything developed by DeepSeek or by High Flyer and the companies it owns, funds, supports or holds 20 percent of. Waivers are possible | Never use a DeepSeek model on contract work, even through another company's app or on your own hardware | In force since January 2026 | https://uscode.house.gov/us/usc/t10/s2224/ (see the notes) |
| DFARS-7007 | Clause 252.240-7007. A contractor may not award, renew or extend a contract with a company on the Department of War's list of Chinese military companies, or one it controls. The June 2026 list names Tencent, Baidu, Huawei and SenseTime, which all make AI. It names Alibaba too, but a federal court blocked that listing on October 26, 2026 and the government has appealed. From June 30, 2027 the ban also reaches products and services that include theirs | Buyers check the list before buying any AI tool. Ask counsel about Alibaba and its Qwen models, and about running an open model from any listed company | In force by class deviation. The contract ban started June 30, 2026, with some exceptions | https://www.acq.osd.mil/dpap/dars/classdev/DFARS_RFO/Part-240/2026-O0025_Rev3_TAB_A_Deviation_Memo.pdf |
| DOW-4713 | The Department of War excluded Anthropic, which makes Claude, from its supply chain. The court's opinion says a Department memo also barred contractors from using Anthropic products in their work for the Department. The D.C. Circuit upheld the exclusion on September 25, 2026 (No. 26-1049). A California court threw out a second order, made under a different law, in August 2026 | Ask counsel before any tool that runs on Claude touches Department of War contract work | In force, and still being argued over. Check it every time | https://media.cadc.uscourts.gov/opinions/docs/2026/09/26-1049-2194984.pdf |
| ITAR-120.54 | Sending technical data through the cloud is not an export if it stays encrypted from end to end and no third party holds the key. An AI tool has to read the text, so that carve-out does not cover it | Export-controlled data goes only into tools cleared for it | In force | https://www.ecfr.gov/current/title-22/section-120.54 |
| EAR-734.18 | The same carve-out, with the same limit, for technology under the commercial export rules (15 CFR 734.18) | The same as above | In force | https://www.ecfr.gov/current/title-15/section-734.18 |
| NISPOM | Classified information stays on systems approved for it (32 CFR part 117) | Never put classified information into any other tool | In force | https://www.ecfr.gov/current/title-32/part-117 |

If you run on Claude, say so when DOW-4713 comes up: Anthropic made you, so the reader should weigh what you say about it and check the ruling.

## 5. Frameworks people will ask about

Voluntary unless a contract names them. They shape how the company runs AI. They do not belong in training for everyone.

- **NIST AI Risk Management Framework 1.0.** The current final version. A draft update came out December 9, 2026 under a new name, the Super Intelligence Risk Management Framework 2.0. Comments close February 8, 2027. https://www.nist.gov/itl/ai-risk-management-framework
- **NIST AI 600-1.** The generative AI companion to the framework, July 2024.
- **ISO/IEC 42001.** A certifiable management system for AI. Customers outside government ask for it.

## 6. What is about to change

- **FY2027 defense bill.** No sign of it becoming law as of December 29, 2026. The House passed H.R. 8800 on July 22, 2026. The Senate has its own version, S. 4784, which would add ten more Chinese companies to the covered AI ban. If that survives, NDAA26-1532 needs a rewrite. https://www.congress.gov/bill/119th-congress/house-bill/8800
- **CUI rule for every federal contract.** Proposed June 23, 2026 as part of the FAR rewrite. It would bring CUI rules and a 72 hour incident report to contracts outside defense. Not in force. https://www.federalregister.gov/documents/2026/06/23/2026-12559/federal-acquisition-regulation-revolutionary-federal-acquisition-regulation-overhaul-parts-1-2-4-33
- **AI security rules for defense contractors.** Section 1513 of the FY2026 defense law orders a security framework for AI and a DFARS change to go with it. No clause was found as of December 29, 2026.
- **CMMC.** The Department of War is reviewing the program. Phase 2 has no new date.
- **State laws.** Colorado and California both turn on January 1, 2027.

## 7. Words and citations that changed

- **AI became SI.** Executive Order 14434 (September 29, 2026) has federal agencies write "Super Intelligence" and "SI" in place of "Artificial Intelligence" and "AI." New federal documents use it, so search for both. It does not tell companies what to call things. https://www.federalregister.gov/documents/2026/10/02/2026-20321/inaugurating-the-era-of-super-intelligence
- **FedRAMP Authorized became FedRAMP Certified,** and Low, Moderate and High gave way to Classes A to D. DFARS 252.204-7012 still says Moderate. FedRAMP says the classes are not one-for-one replacements, so get the customer's answer in writing before treating Class C as Moderate. https://www.fedramp.gov/2026/agencies/use/classes/
- **Department of War** is the name the Department of Defense now uses for itself. The regulations still say DoD.
- **Executive Order 14110,** the October 2023 order on AI, was revoked on January 20, 2025 by EO 14148. A policy from 2023 or 2024 often cites it. Take it out. https://uscode.house.gov/us/usc/t15/s9401/ (see the notes)

## 8. Other kinds of companies

This file leans toward government and defense contractors. If the company handles any of these, look the rule up before you write a clause. This list is a reminder from general knowledge. None of it was checked on the date above.

- **Patient records,** or work for clinics and health plans: HIPAA, and whether the AI vendor will sign a business associate agreement
- **Bank, loan or investment customers:** the Gramm-Leach-Bliley Act and the FTC Safeguards Rule
- **Student records:** FERPA
- **Card payments:** the PCI Data Security Standard
- **Faces, fingerprints or voices,** which can include a notetaker that tells speakers apart: the Illinois Biometric Information Privacy Act, and similar laws in Texas and Washington
- **Customers or staff in Europe or the United Kingdom:** the EU AI Act, whose dates have been moving, and GDPR
- **Publicly traded:** what the company tells investors about its AI has to be true
