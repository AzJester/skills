# Competitor Analysis Discipline

The most legally sensitive part of the capture plan. Competitor analysis built on procurement-sensitive information, NDA-restricted content, or unverified market intelligence creates legal and ethical exposure that no win is worth. This reference codifies the source-acceptance rules.

## The source-acceptance principle

Every competitor claim in the capture plan traces to a public source. The skill rejects unsourced claims and flags claims that appear to draw on non-public information.

### Acceptable public sources

| Source | What it provides |
|---|---|
| USAspending.gov | Contract obligation history, transaction-level spending |
| SAM.gov | Contract awards, solicitations, vendor information |
| FAPIIS | Past performance information, integrity records |
| SEC filings (10-K, 10-Q, 8-K, proxy statements) | Public company capabilities, financial position, material developments |
| Company websites | Capability statements, leadership bios, certifications |
| GAO bid protest decisions | Some competitor capability information through redacted decisions |
| Industry trade press | Defense News, Federal News Network, etc. |
| CMMC marketplace | CMMC certification status and dates |
| GSA Schedule listings | Pricing, capability statements on Schedule contractors |
| FedRAMP marketplace | FedRAMP authorization status |
| Conference presentations | Public capability briefings at AFA, AUSA, Sea-Air-Space, etc. |
| Public Congressional testimony | When competitors' executives testify publicly |
| DoD Manufacturing Capability and Capacity database | When applicable |

### Unacceptable sources

The skill rejects competitor claims that draw on:

1. **Procurement-sensitive information** (FAR 3.104): source selection plans, evaluation criteria not yet released, bid prices, proposal contents.

2. **Source selection sensitive material**: anything marked SSI, FOUO with handling restrictions, or otherwise marked as restricted.

3. **NDA-restricted information from former employees**: when a former employee of Competitor X joins the offeror's team, that employee's knowledge about Competitor X's capabilities is often protected by NDA. Capture analysts cannot use this knowledge to drive capture plan content.

4. **Unverified market intelligence**: "we heard," "industry buzz says," "I was told that." Without traceable source, the claim cannot stand.

5. **Information from teaming partners about other competitors**: even when not formally NDA-restricted, this information is often shared in contexts that imply confidentiality.

6. **Speculation about competitor intent**: "Competitor X will probably bid low" without evidence of Competitor X's typical pricing pattern.

7. **Inferred capability not documented in public sources**: assuming a competitor has a capability because it would be logical for them to have it, without public-source evidence.

### Source-attribution failure patterns

The skill flags these patterns at QC:

- Competitor claims without citations.
- Citations that look generic ("based on industry research") rather than specific.
- Information that would only be known via NDA or procurement sensitivity.
- Confident assertions about competitor pricing or proposal content.
- Information that appears to come from former-employee knowledge.

## Per-competitor profile structure

For each named competitor in the pool, capture a structured profile:

### 1. Recent contract awards in this area

USAspending.gov is the primary source. Capture:
- Contract identifier
- Award date
- Customer
- Award amount and obligation history
- Period of performance
- Contract type
- Brief scope description (when public)

Pattern:
> **Recent awards (last 3 years, in this scope area)**:
> - FA8650-24-D-0042: $230M IDIQ, awarded September 2024 by AFRL, systems engineering support, 5-year POP. Source: USAspending.gov.
> - W56HZV-23-C-0017: $45M FFP, awarded March 2023 by Army CCDC, integration support. Source: USAspending.gov.

### 2. Capability portfolio

Sources: company website, SEC filings (for public companies), press releases, conference presentations.

Pattern:
> **Capability portfolio (per public company materials)**:
> - Systems engineering: described as 35% of revenue per 2024 10-K.
> - Cybersecurity: NIST SP 800-171 assessments and remediation per company website.
> - Integration: company website lists 15 active integration contracts.
>
> **Source confidence**: high (SEC filing); medium (company website, which may overstate or understate).

### 3. Past performance themes

Sources: FAPIIS public records, customer testimonials in trade press, GAO protest decisions when relevant.

Pattern:
> **Past performance themes (per public sources)**:
> - Technical depth on rotary-wing platforms (referenced in three GAO protest decisions in 2023-2024).
> - On-time delivery on tight schedules (Defense News article, March 2024, citing customer feedback).
> - Source: GAO B-422345; Defense News article URL.
>
> **Limitations of public source data**: FAPIIS public access is limited; CPARS narratives are not generally public; this is an inferential profile, not a complete view.

### 4. Known certifications and qualifications

Sources: CMMC marketplace, GSA Schedule listings, FedRAMP marketplace, industry-specific qualification databases.

Pattern:
> **Certifications**:
> - CMMC Level 3: certified November 2024 per CMMC marketplace public data.
> - GSA Schedule: holds GS-35F-0123 for IT services per GSA eLibrary.
> - FedRAMP: no FedRAMP authorization per public marketplace.

### 5. Probable positioning on this opportunity

This is inferential. Capture explicitly that the positioning analysis is inferred from competitor's prior positioning patterns and capability portfolio.

Pattern:
> **Probable positioning (inferred from prior patterns)**:
> - Likely win themes: technical depth on similar platforms, AFRL contract experience.
> - Likely discriminators: AFRL incumbent relationship, recent CMMC certification.
> - Inference basis: competitor's prior proposal patterns on similar opportunities (per public capture intelligence) and current capability portfolio.

The "inferred" labeling matters. Probable positioning is a working hypothesis, not established fact. The capture team monitors for confirming or disconfirming evidence as the pursuit progresses.

### 6. Known competitor weaknesses

This section requires the most discipline. Capture only weaknesses that trace to public sources:

Pattern:
> **Known weaknesses (with public sources)**:
> - CMMC certification only 18 months old (CMMC marketplace public data); cannot demonstrate continuous certification through multiple audit cycles.
> - No documented experience on this specific platform (no contract awards in this scope area per USAspending.gov in last 5 years).
> - Recent program management transitions (Defense News article, March 2026, reporting executive departures from systems engineering business unit).

Each weakness has a public source. Without a public source, the weakness cannot be cited and cannot drive ghosting strategy.

### 7. Probable price strategy

Sources: USAspending.gov for similar past contracts, GSA Schedule rates when applicable, public market analyses.

Pattern:
> **Probable price strategy (inferred)**:
> - Based on USAspending data for the four recent contracts: typical award value per labor hour ranges $X-$Y for similar scope.
> - GSA Schedule rates show competitor at the higher end of the labor-category range.
> - Inference: likely competitive pricing, probably not predatory; unlikely to bid below cost.

### 8. Incumbency status

Pattern:
> **Incumbency**:
> - Not the incumbent on this contract.
> - Currently performs adjacent work for the same customer (FA8730-23-C-0091, $18M FFP per USAspending.gov).
> - Implication: customer relationship exists but not on this specific scope.

## Bidder comparison matrix

The XLSX deliverable that tabulates the offeror against each named competitor across consistent dimensions for at-a-glance comparison.

### Dimensions to compare

- Capability fit (per scope area)
- Past performance relevance
- Customer relationship strength
- Certifications and qualifications
- Personnel and scale
- Probable price competitiveness
- Discriminators
- Known weaknesses

Each cell captures the assessment for that bidder on that dimension, with public-source citations. The matrix supports filtering and sorting; capture managers use it during capture review and bid/no-bid validation.

See `assets/bidder_comparison_matrix_columns.md` for the column specification.

## When competitor intelligence is thin

Some opportunities are early enough in the pursuit cycle that competitor intelligence is thin. The skill handles this with explicit OPEN markers:

> **Competitor pool (initial assessment)**:
> - [Competitor X]: profiled above; high confidence in inclusion based on incumbency in adjacent contracts.
> - [Competitor Y]: profiled above; medium confidence in inclusion based on capability portfolio match.
> - [Competitor Z]: OPEN: possible competitor based on industry pattern but no public-source evidence of pursuit yet. Action: monitor SAM.gov and trade press for signal. Owner: [BD analyst]. Target: ongoing.

The pool is dynamic. New competitors enter; some predicted competitors decline to bid. The capture plan tracks both confirmed and possible competitors with appropriate confidence labeling.

## Updating competitor intelligence

Competitor profiles age. The skill flags any competitor profile element older than 6 months as needing refresh. Examples:
- Recent contract awards in last 6 months may have changed the competitor's positioning.
- New SEC filings may disclose strategic shifts.
- Recent press releases or trade press coverage may reveal new capabilities or weaknesses.

The capture lead is responsible for triggering refresh; the skill makes the staleness visible.

## What the skill does not do

The skill does not:

- Generate competitor information without input. The capture team provides the public-source intelligence; the skill structures it.
- Validate sources. The user provides citations; the skill structures them. If the user provides a citation that turns out to be unacceptable (e.g., procurement-sensitive material disclosed inadvertently), the user is responsible for vetting before submission.
- Predict competitor proposal contents. Probable positioning is inferential, not predictive.
- Substitute for legal review. When competitor information edges into ambiguous territory, legal counsel reviews before the plan moves forward.
