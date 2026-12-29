# Evidence Types and Sources

What evidence is acceptable for each factor, what public sources support each evidence type, and how to rank evidence strength when multiple types are available.

## Evidence requirement principle

Every factor score requires at least one piece of evidence cited from a public source. The skill rejects unevidenced scores. The principle is not bureaucratic; it is operational. A bid/no-bid recommendation that cannot be defended with evidence cannot survive executive scrutiny when the recommendation goes to leadership for B&P approval.

## Evidence types by factor

### Pwin evidence types

In order of strength:

1. **Documented incumbent CPARS rating** (Very Good or Exceptional): the strongest. Public via FAPIIS for some contracts; otherwise referenced via past performance documentation.
2. **Customer preference statement in writing**: rare but unambiguous. Documented capture call notes count when the customer has explicitly expressed preference.
3. **Recent comparable wins with this customer**: contracts won within the past 24 months on similar scope. Public via SAM.gov, USAspending.gov.
4. **Multi-year customer relationship at senior level**: documented relationship contacts at named seniority, with documented engagement on this opportunity.
5. **Capture call documentation**: capture activity logs showing customer engagement on this opportunity.
6. **Customer touchpoint evidence**: any documented interaction with the customer related to this opportunity.

Pwin scores at Tier 7+ require evidence type 1, 2, or 3. Tier 5-6 accepts type 4 or 5. Below that, type 6 is acceptable for low tiers.

### Capability evidence types

In order of strength:

1. **Named past contracts on identical scope with CPARS Very Good or higher** within last 5 years. Public via FAPIIS, SAM.gov, USAspending.gov.
2. **Named past contracts on similar scope with strong customer references** within last 5 years.
3. **Named past contracts in the domain** (any time period, any rating).
4. **Fragment evidence**: specific labor categories, methodologies, or tools the company has used in adjacent contexts.

Capability scores at Tier 7+ require type 1 or 2. Tier 5-6 accepts type 3. Tier 3-4 accepts type 4. Below that, the capability gap is real.

### Competitive position evidence types

In order of strength:

1. **Validated discriminators against named competitors** with public-source evidence of competitor capability gaps. The win-theme-discriminator-generator skill output qualifies.
2. **Documented competitor capability assessment** from public sources.
3. **General competitor profile** showing the competitor pool and known capabilities.

Competitive position scores at Tier 7+ require type 1. Tier 5-6 accepts type 2 or 3. Below that, the position is unclear or weak.

### Price viability evidence types

In order of strength:

1. **Price-to-win analysis** based on historical contract awards for similar scope, plus internal cost data.
2. **Competitor pricing intelligence** from public sources (USAspending.gov for similar past contracts, GAO protests that disclose pricing).
3. **Internal cost data** without external comparison.
4. **Industry benchmark data** for the labor categories and scope type.

Price viability scores at Tier 7+ require type 1 or 2. Tier 5-6 accepts type 3 or 4. Below that, pricing position is uncertain.

### Strategic fit evidence types

In order of strength:

1. **Stated strategic plan alignment** with named strategic accounts, technology investments, or market expansion priorities.
2. **Executive priority documentation** showing this opportunity is in the company's stated focus areas.
3. **General strategic consistency**: the opportunity is in an area the company supports.

Strategic fit scores at Tier 7+ require type 1 or 2. Tier 5-6 accepts type 3. Below that, the fit is weak.

## Public source list

### For customer and contract intelligence

- **SAM.gov**: contract awards, solicitations, vendor information.
- **USAspending.gov**: contract obligation history, transaction-level spending data.
- **FAPIIS** (Federal Awardee Performance and Integrity Information System): past performance, integrity records.
- **CPARS** (Contractor Performance Assessment Reporting System): past performance ratings (limited public access; rated "publicly available" through FAPIIS for active vendors).
- **Agency procurement forecasts**: many agencies publish forecasts of upcoming contracts. DoD, DHS, DOE, NASA all do.
- **Agency budget documents**: program element budgets, justification books (R-docs, P-docs, OCO).
- **Industry day presentations**: public capture intelligence.
- **Draft RFP releases**: when agencies post drafts for industry comment.

### For competitor intelligence

- **SEC filings** (10-K, 10-Q, 8-K, proxy statements): for publicly traded competitors.
- **Company websites**: capability statements, leadership bios, certifications.
- **GAO bid protest decisions**: redacted decisions sometimes disclose competitor capabilities.
- **Industry trade press**: defense news, federal news outlets.
- **CMMC marketplace, GSA Schedule listings, FedRAMP marketplace**: certification and qualification databases.
- **DoD Manufacturing Capability and Capacity database** (where applicable).

### For market and pricing intelligence

- **USAspending.gov contract values**: for similar past contracts.
- **Industry compensation surveys**: Mercer, Willis Towers Watson, Bureau of Labor Statistics OES data.
- **GSA labor category rates**: published rates for time-and-materials work.
- **Public agency cost benchmarks**: when agencies publish program cost data.

### Unacceptable sources

These cannot be cited as evidence:

- **Procurement-sensitive information** (FAR 3.104): includes source selection plans, evaluation criteria not yet released, source selection deliberations.
- **Source selection sensitive material**: marked SSI or otherwise restricted.
- **NDA-restricted information from former employees** of competitors.
- **Unverified market intelligence**: "we heard...," "industry buzz says...".
- **Speculation about customer or competitor intent**.
- **Information from teaming partners about other competitors**, often NDA-restricted even when not formally so.

The skill rejects any score citing unacceptable sources.

## Evidence strength ranking

When multiple evidence types are available for a single factor, the skill prefers the strongest. Evidence stacking (multiple types reinforcing the same conclusion) increases confidence but does not change the tier; the tier reflects the strongest evidence type, with stacking captured in the rationale.

## Citation format

Every evidence citation in the scorecard includes:
- Evidence type (e.g., "Named past contract")
- Source (e.g., "USAspending.gov contract identifier W9128F-22-D-0042")
- Specific content (e.g., "$45M IDIQ awarded to company in 2022 for systems engineering support to Customer X")

Citations without all three fields are incomplete and rejected at QC.

## Evidence aging

Past performance evidence ages. The skill flags any evidence older than 5 years and requires the user to confirm the evidence is still relevant. CPARS ratings older than 5 years may not reflect current capability. Customer relationships from 5+ years ago may have lapsed.

The skill applies an aging discount to scores supported only by aging evidence: a Tier 8 supported only by 6-year-old evidence is treated as Tier 6 unless the user provides current confirmation.

## When evidence is thin

The skill defaults to the highest tier the evidence supports. If evidence supports Tier 5 but the user wants Tier 7, the skill scores Tier 5 and captures the gap on the missing-data list. The user can provide additional evidence to support a higher tier; the skill rescores after.

This discipline is non-negotiable. Inflating tiers because the BD team feels good about the opportunity is the most common cause of bid recommendations that fail downstream.
