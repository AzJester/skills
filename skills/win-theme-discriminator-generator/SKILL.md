---
name: win-theme-discriminator-generator
description: Generate theme statements in Newman feature-benefit-proof-discriminator form, classify strengths and capabilities as discriminators, me-toos, or ghosts, and produce ghost language candidates. Use this skill whenever the user asks to "draft win themes," "generate theme statements," "develop discriminators," "classify these as discriminators," "find ghosting opportunities," "write feature-benefit-proof statements," or anything similar involving theme development, strength positioning, or competitor differentiation. Also trigger when the user provides customer hot buttons, capability descriptions, proof points, or competitor profiles and asks for theme work. Apply this skill any time the conversation is about strategic positioning of capabilities for proposal use, including pre-storyboard theme development, Blue Team preparation, and discriminator validation. This skill is for capture managers and proposal writers building the theme architecture before drafting begins.
---

# Win Theme and Discriminator Generator

Generates structured theme statements and classifies capabilities as discriminators, me-toos, or ghosts using the OST three-category framework. Theme statements follow Newman's feature-benefit-proof-discriminator structure. The skill enforces strict validation: a theme statement is valid only if the discriminator condition is met (competitor lacks the capability AND customer values it). Unvalidated themes are flagged, not promoted.

This skill operates upstream of storyboarding. The output is the theme architecture that storyboards develop, that draft writers integrate, and that color teams validate. Theme work done well here saves rework everywhere downstream.

## Operating principles

1. **Discriminator validity requires both conditions.** A claim is a discriminator only when (a) the customer values the capability and (b) competitors lack it. One condition without the other does not qualify. Capabilities the customer values but competitors also have are me-toos. Capabilities competitors lack but the customer does not value are irrelevant. The skill tags every claim against both conditions independently and refuses to promote a theme to discriminator status without evidence on both.

2. **Never assert without evidence.** The skill produces draft theme statements with citations to the source material the user provides (hot buttons, capability descriptions, proof points, competitor profile). Themes without traceable evidence are flagged "EVIDENCE NEEDED" rather than promoted. Capture manager validates before the theme moves into storyboards.

3. **Public sources only for competitor profiles.** Competitor information must come from publicly available sources: SAM.gov contract awards, USAspending.gov, agency press releases, company SEC filings, public conference presentations, GAO bid protest decisions, news articles, the competitor's own website. Procurement-sensitive information, source-selection-sensitive information, information from former employees still under NDA, and unverified market intelligence are not acceptable. The skill asks for source citations on every competitor claim and rejects unsourced claims.

4. **Theme statements follow Newman structure.** Feature, Benefit, Proof, Discriminator. All four components present. Feature is the capability. Benefit is what it gives the customer. Proof is the evidence. Discriminator is what makes it differentiated from competitors. A theme missing any of the four components is not a theme; it is a claim or a marketing statement.

5. **Litmus test enforcement.** Every theme passes the test: would the most likely competitor write the same statement? If yes, it is a parity claim, not a theme. Demote to me-too or rewrite.

## Required inputs

Confirm before generating. Missing inputs produce weak themes.

- **Customer hot buttons**: What does the customer actually care about on this opportunity? Captured during capture activities through customer calls, RFI responses, industry day attendance, draft RFP comments. Without hot buttons, there is no validation that the capabilities being themed are valued.
- **Offering features**: The capabilities the company brings. Specific, not generic. "Cybersecurity expertise" is too generic. "CMMC Level 3 certified facility with 15 years of continuous operation supporting Tier 1 DoD customers" is specific.
- **Proof points**: Evidence supporting each capability. Past performance contracts (named or anonymized appropriately), tooling, methodologies, certifications, key personnel, awards, independent assessments, customer testimonials in writing.
- **Competitor profile**: Most likely competitors with public-source intelligence on their capabilities, recent past performance, known weaknesses, and probable positioning. Drives the discriminator validity check.
- **Section being themed**: Which proposal section or volume the themes will support. Different sections need different theme architectures (technical themes versus management themes versus past performance themes).
- **Optional - Solicitation number and agency**: For artifact headers and filenames.

If the user provides offering features without proof points, ask. Themes without proof are weak. If the user provides offering features without competitor profile, ask. Themes without competitor context cannot be classified as discriminators.

## Workflow

### Step 1: Validate inputs

Confirm the user has provided the four required inputs (hot buttons, features, proof points, competitor profile). For each competitor claim, confirm the source. Reject any claim without a public source.

If hot buttons are stated as generic categories ("the customer cares about cost") rather than specific articulations ("the customer is concerned about labor category 1102 contracting officer turnover affecting program continuity"), ask for specifics. Generic hot buttons produce generic themes.

### Step 2: Generate the discriminator-validity matrix

For each offering feature, build a row in the validity matrix with these columns:
- Feature
- Hot button alignment (which customer hot button does this address?)
- Customer values it (Yes / No / Unclear)
- Competitor lacks it (Yes / No / Mixed / Unclear)
- Classification (Discriminator / Me-too / Irrelevant / Cannot validate)
- Evidence (proof points and competitor source citations)

Classification logic:
- Customer values + competitor lacks = **Discriminator**
- Customer values + competitor has = **Me-too**
- Customer does not value (regardless of competitor) = **Irrelevant**
- Either condition Unclear = **Cannot validate** (flag for capture manager input)

Discriminators are gold. Me-toos still need to be addressed in the proposal (compliance) but should not consume strategic emphasis. Irrelevant items should not appear in themes at all. Cannot-validate items go back to capture for additional research before they can be used.

See `references/discriminator-validity-rules.md` for detailed rules including how to handle partial differentiation and how to weigh customer values intensity.

### Step 3: Apply the OST three-category sort

OST Global Solutions classifies win themes into three categories. Sort each validated discriminator into one of these categories:

- **Discriminator themes**: capabilities competitors lack that customers value. These earn the highest emphasis in the proposal.
- **Strength themes**: capabilities competitors and the company both have, but the company executes better. These need proof of better execution.
- **Compliance themes**: capabilities required for award. The proposal addresses them but does not feature them strategically.

The three-category sort layers on top of the discriminator-validity matrix. Discriminators (validated) are candidates for discriminator themes. Me-toos may become strength themes if there is execution evidence. Compliance items that are not differentiators stay in the compliance bucket.

See `references/ost-three-categories.md` for the sort rules and how to handle ambiguous cases.

### Step 4: Draft theme statements in Newman structure

For each discriminator theme and strength theme, draft a theme statement using the Newman feature-benefit-proof-discriminator structure:

> **Feature**: [the capability]
> **Benefit**: [what the customer gains]
> **Proof**: [the evidence]
> **Discriminator**: [what makes this different from competitors]

The four components must be present and connected. The Feature drives the Benefit, the Proof supports the Feature, and the Discriminator is what makes the Feature unavailable from competitors.

Theme statements have two forms:
- **Long form**: full feature-benefit-proof-discriminator articulation, used in capture briefs and Blue Team materials.
- **Short form**: distilled into one or two sentences for proposal integration. Volume leads weave the short form into draft narrative.

The skill produces both forms for each theme. Long form for capture review and validation; short form for writers.

See `references/newman-theme-structure.md` for examples and common pitfalls.

### Step 5: Generate ghost language candidates

For each discriminator, draft ghost language: copy that highlights competitor weakness without naming the competitor. Effective ghost language is implicit. The customer reads it and recognizes the competitor weakness without the proposal naming names.

Ghost language has constraints:
- Never name competitors directly. Naming creates legal and ethical risk.
- Never make claims about competitors that cannot be supported by public sources.
- Frame as customer benefit, not competitor critique. "Programs requiring continuous CMMC Level 3 certification benefit from facility certifications older than 12 months" rather than "Competitor X just received certification last year."
- Use "some approaches" or "alternative approaches" framing when contrast is needed.

See `references/ghosting-patterns.md` for ghost language patterns and APMP-NCA's ghosting framework.

### Step 6: Run the litmus test

For each theme statement (long form and short form), apply the litmus test: would the most likely competitor write the same statement?

If yes, the theme is a parity claim and must be rewritten or demoted to me-too. If unclear, flag for capture manager review. If no, the theme passes.

The test is not theoretical. The skill checks the competitor profile and tries to construct the competitor's version of the statement. If the construction is plausible from public-source competitor information, the theme fails the test.

### Step 7: Build deliverables and run QC

Produce the four deliverables (theme matrix XLSX, theme statements Markdown, ghost language Markdown, validation checklist). Run QC:

1. **Discriminator validity**: every theme classified as a discriminator has both conditions documented (customer values + competitor lacks) with evidence cited.
2. **Newman completeness**: every theme statement has all four components (feature, benefit, proof, discriminator).
3. **Litmus test**: every theme passes (would the competitor write the same?). Failed themes are flagged.
4. **Source compliance**: every competitor claim has a public-source citation.
5. **Hot button traceability**: every theme traces to at least one stated hot button. Themes without hot button alignment are flagged.

Use `scripts/validate_themes.py` to automate the QC checks against a structured theme JSON.

## Output deliverables

Save to `/mnt/user-data/outputs/` and present with `present_files`.

### 1. Theme matrix XLSX

Filename: `<solicitation-number>_theme_matrix.xlsx`

The discriminator-validity matrix plus the OST three-category sort. Columns: Feature, Hot Button Alignment, Customer Values, Competitor Lacks, Classification, OST Category, Evidence, Theme ID. Rows colored by classification (Discriminator green, Me-too yellow, Irrelevant gray, Cannot-validate red).

### 2. Theme statements Markdown

Filename: `<solicitation-number>_theme_statements.md`

For each validated theme: long form (feature-benefit-proof-discriminator), short form (1-2 sentences), litmus test result, source citations.

### 3. Ghost language Markdown

Filename: `<solicitation-number>_ghost_language.md`

For each discriminator, candidate ghost language that highlights the competitive contrast without naming competitors. Includes the competitor weakness being ghosted (with public source) and the proposal-ready ghost language.

### 4. Discriminator validation checklist

Filename: `<solicitation-number>_validation_checklist.md`

The checklist the capture manager uses to validate themes before they move into storyboards. One row per theme. Capture manager signs off on each.

## Reference materials

- `references/newman-theme-structure.md`: Newman's feature-benefit-proof-discriminator framework. Examples of strong and weak theme statements. Common pitfalls.
- `references/ost-three-categories.md`: OST Global Solutions' discriminator/strength/compliance categorization. Sort rules and ambiguous case handling.
- `references/discriminator-validity-rules.md`: Detailed rules for the two-condition validity test. Partial differentiation handling. Customer values intensity weighting.
- `references/ghosting-patterns.md`: Ghost language pattern library. APMP-NCA framework. Legal and ethical guardrails.
- `references/source-citations.md`: Citations to Shipley "Effective Theme Statements" and "Discriminators and Theme Statements," OST "Three Categories of Win Themes," APMP-NCA ghosting article.

## Scripts

- `scripts/validate_themes.py`: Validates a theme JSON against the discriminator validity rules, Newman completeness, litmus test flagging, and source citation completeness. Reports findings.
- `scripts/build_theme_matrix.py`: Builds the theme matrix XLSX from a structured input JSON.

## Templates

- `assets/theme_matrix_columns.md`: Column-by-column specification for the XLSX.
- `assets/theme_statement_template.md`: Markdown template for individual theme statements.
- `assets/ghost_language_template.md`: Markdown template for ghost language candidates.
- `assets/validation_checklist_template.md`: Capture manager sign-off checklist.

## Example prompts and how to handle them

**"Generate three theme statements for the management approach section based on these hot buttons."**
Standard run, scoped to management section. Confirm the four inputs are present (hot buttons, features relevant to management, proof points, competitor profile). Build validity matrix for management-relevant features. Apply OST sort. Draft three theme statements in Newman form. Run litmus test on each. Produce all four deliverables but emphasize the theme statements file.

**"Classify these strengths as discriminators, me-toos, or ghosts."**
Subset run. Skip the theme statement generation. Build the validity matrix and the OST sort. Output the theme matrix XLSX with classifications and the ghost language file. Note that "ghosts" in the user's framing maps to ghost language candidates for the discriminators that earn it; pure compliance items do not get ghost language.

**"We have these three discriminators. Help me write the theme statements."**
The user has done Steps 2 and 3. Skip to Step 4. Confirm the discriminators have both validity conditions met before drafting. If conditions are not documented, ask. Draft Newman-structure theme statements. Run litmus test. Output the theme statements file.

**"Run the litmus test on these draft themes."**
QC-only run. Skip theme generation. For each theme provided, construct the most likely competitor's version of the statement using the competitor profile. Compare. Flag pass/fail with rationale. Output the validation checklist file.

## Anti-patterns

- Do not generate themes without a competitor profile. Themes are strategic positioning relative to competitors; without a competitor profile, the discriminator condition cannot be evaluated.
- Do not promote a feature to discriminator without both validity conditions documented. One-condition discriminators are speculative claims, not validated discriminators.
- Do not produce theme statements missing any of the four Newman components. A theme without proof is a marketing slogan. A theme without discriminator language is a feature description.
- Do not use procurement-sensitive or NDA-restricted competitor information. Public sources only.
- Do not name competitors in ghost language. Naming creates legal and ethical risk.
- Do not write themes the customer would not recognize as addressing their hot buttons. Generic differentiation that does not connect to stated customer concerns produces weak themes.
- Do not skip the litmus test. A theme that passes Newman structure and validity matrix can still fail the litmus test if a competitor would write the same statement.
