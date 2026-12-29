# Discriminator Validity Rules

The two-condition validity test is the analytical core of this skill. A capability is a discriminator only when (1) the customer values it and (2) competitors lack it. Both conditions must be evidenced. Either condition without the other does not qualify.

This reference covers the rules in detail, including how to evaluate each condition, how to handle partial cases, and how to weight customer values intensity.

## Condition 1: Customer values it

The customer must value the capability for it to qualify as a discriminator. Without customer value, even a unique capability is irrelevant.

### Evidence types

Customer values can be evidenced in five ways, in order of strength:

1. **Section M evaluation factor**: the most authoritative. If Section M evaluates the capability, the customer values it.
2. **Section L instruction**: if Section L asks the offeror to address the capability, the customer values it.
3. **Stated hot button**: captured during capture activities through customer calls, RFI responses, industry day attendance, draft RFP comments. Authoritative when sourced; weak when generic.
4. **Inferred hot button from program context**: the program's nature (e.g., classified work, urgent timeline, specific technical requirement) implies the customer values certain capabilities. Useful but weaker than direct statements.
5. **Industry pattern**: the customer base typically values this capability. Weakest. Use only when other evidence types are absent.

The skill prefers stronger evidence. A capability evidenced by Section M evaluation has stronger discriminator potential than one evidenced only by industry pattern.

### Customer values intensity

Not all values are equal. The skill should weight intensity:

- **Critical hot button**: the customer has explicitly said this is a top priority or that program success depends on it. Themes addressing critical hot buttons get highest emphasis.
- **Important hot button**: the customer values this but it is not a top priority. Themes are valuable but should not dominate.
- **Background hot button**: the customer values this in general but it is not a focus on this specific opportunity. Themes here may be misweighted.

The validity matrix should capture intensity, not just presence. A capability addressing a critical hot button outranks a capability addressing a background hot button even if both pass the validity test.

### When customer values is unclear

If capture intelligence is thin or contradictory:
- Mark the capability "Customer values: Unclear."
- Flag for capture manager input before classification.
- Do not promote to discriminator without resolution.

Themes built on unclear customer values are themes that fail at evaluator review.

## Condition 2: Competitor lacks it

Competitors must lack the capability for it to qualify as a discriminator. The lack must be evidenced with public-source citations. This is the more rigorous of the two conditions because procurement-sensitive and unverified competitor information is common and tempting to use.

### Public source types

Acceptable public sources for competitor capability claims:

- **SAM.gov contract awards**: shows what contracts a competitor has been awarded, which implies what capabilities they have demonstrated.
- **USAspending.gov**: shows obligation history and contract scope.
- **Agency press releases**: Government announcements of awards, capabilities, or partnerships.
- **Company SEC filings**: 10-K, 10-Q, and 8-K filings disclose capabilities, certifications, and material developments.
- **Public conference presentations**: industry day presentations, AFA, AUSA, Sea-Air-Space, etc.
- **GAO bid protest decisions**: protests sometimes disclose competitor capabilities through the redacted decision.
- **News articles**: industry trade press, defense news outlets.
- **Competitor's own website**: capability statements, certifications, leadership bios.
- **CMMC marketplace, GSA Schedule listings, FedRAMP marketplace**: certification and qualification databases.
- **DoD Manufacturing Capability and Capacity database** (where applicable).

### Unacceptable sources

These are not public sources and cannot be cited:

- Procurement-sensitive information (FAR 3.104).
- Source-selection-sensitive information.
- Information from former employees still under NDA with the competitor.
- Unverified market intelligence ("we heard...").
- Conjecture about competitor capability.
- Information from teaming partners about other competitors (often NDA-restricted even when not formally so).

The skill rejects any competitor claim without an acceptable source. The user is asked to provide one or to remove the claim.

### Competitor lack determination

The condition requires that competitors lack the capability. Determination logic:

- **All competitors lack**: strongest. Discriminator with high confidence.
- **Most competitors lack**: still a discriminator, but with caveat. Specify which competitors have the capability.
- **Some competitors have, some lack**: not a discriminator in the pure sense. May be a strength theme depending on which competitors are most likely to win.
- **All competitors have**: not a discriminator. Either a strength theme (if execution differs) or a compliance theme.

The skill captures the breakdown explicitly rather than collapsing to a binary.

### When competitor lack is unclear

If public sources are thin on a specific competitor capability:
- Mark "Competitor lacks: Unclear."
- Specify which competitors are documented and which are unknown.
- Flag for capture manager input. The capture team may have additional public-source intelligence not yet integrated.
- Do not promote to discriminator without resolution.

## The Yes/Yes test

A capability passes the validity test only when:
- Customer values it: Yes (with evidence)
- Competitor lacks it: Yes (with public-source evidence)

Both must be Yes. Anything else is:
- Yes / No: me-too (customer values, competitors have)
- Yes / Mixed: strength theme candidate
- Yes / Unclear: cannot validate, capture input needed
- No / Yes: irrelevant
- No / No: irrelevant
- No / Anything: irrelevant
- Unclear / Anything: cannot validate

## Partial differentiation handling

The most common ambiguous case: the company has a capability and competitors have it too, but at materially different scale, maturity, or recency. Examples:

- Company has 50 cleared engineers; competitors have 5-10.
- Company achieved certification 5 years ago; competitors achieved it last month.
- Company has used the methodology on 20 programs; competitors have used it on 1-2.

These are not pure discriminators (the capability is shared) but they are not pure me-toos either (the difference is material).

### Treatment rules

1. **If the difference materially affects program execution**, treat the difference as the discriminator (not the underlying capability). The continuous-certification example: the certification is shared, but continuous certification through three audit cycles is a discriminator because audit readiness is a distinct capability.

2. **If the difference is quantitative but not material**, treat as a strength theme. The 50 vs 5-10 cleared engineer example: if the program needs 30 cleared engineers, the difference is material (competitors cannot scale). If the program needs 5 cleared engineers, the difference is not material.

3. **If the difference is recency-only without operational implication**, treat as a strength theme rather than a discriminator. Older does not always mean better; older with continuous use does.

The skill applies these rules but flags the call for capture manager validation.

## Customer values intensity weighting

When sorting validated discriminators for proposal emphasis, the skill weights by hot button intensity:

- Critical hot button + validated discriminator: highest emphasis. These themes anchor volume executive summaries and graphics.
- Important hot button + validated discriminator: moderate-to-high emphasis. Feature in section narrative.
- Background hot button + validated discriminator: lower emphasis. Mention in passing rather than featuring.

A validated discriminator on a background hot button is not as valuable as a strength theme on a critical hot button. The proposal should follow customer priority, not just differentiation logic.

## Theme staleness

Discriminator validity is time-bounded. Competitors close gaps. The skill should flag any discriminator built on a competitor lack that is more than 12 months old without recent public-source confirmation.

Example: in 2024, only the company had CMMC Level 3 certification. In 2026, two competitors have achieved it. The 2024 discriminator is no longer valid. The skill cannot detect this automatically; it flags discriminators with older sources for capture manager re-validation.
