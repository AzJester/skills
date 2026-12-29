---
name: capture-plan-generator
description: Draft Shipley-format capture plans covering customer profile, competitive analysis, gap analysis, win themes, teaming approach, and action plan, with every element backed by evidence or marked as an open question. Use this skill whenever the user asks to "draft a capture plan," "build a capture plan for this pursuit," "identify gaps in our approach," "develop a teaming strategy," "build a competitor profile," "generate capture intelligence," or anything similar involving pre-RFP capture work. Also trigger when the user provides customer profile data, competitor lists, capability assessments, or opportunity scope and asks for capture-phase deliverables. Apply this skill any time the conversation is about positioning for an opportunity before the RFP releases, including pre-capture qualification follow-up, capture review preparation, and capture-to-proposal handoff. This skill is for capture managers running pursuits between qualification and RFP release.
---

# Capture Plan Generator

Drafts capture plans following the Shipley methodology. The plan covers customer profile, competitive analysis, gap analysis, win themes (preliminary, to be validated through win-theme-discriminator-generator), teaming approach, and the action plan with assigned owners and dates. Every element is either backed by evidence or marked explicitly as an open question. The skill enforces this discipline because capture plans built on assumption rather than evidence produce predictably weak proposals.

This skill operates between the bid/no-bid decision and the RFP release. It produces the working artifact capture managers use to drive the pursuit through the capture phase. The plan is updated continuously as new intelligence arrives; the skill produces drafts that the capture team refines.

## Operating principles

1. **Every element is evidenced or marked open.** Capture plans fail when they substitute confidence for evidence. The skill structures every section to require either a documented evidence source or an explicit "open question" flag. Sections without either are rejected at QC. Marking something as open is acceptable; pretending evidence exists when it does not is the failure mode.

2. **Competitor analysis comes from public sources only.** Procurement-sensitive information, NDA-restricted information from former employees, unverified market intelligence, and information from teaming partners about other competitors cannot drive the analysis. Public sources include SAM.gov, USAspending.gov, FAPIIS, SEC filings, GAO bid protest decisions, agency announcements, conference presentations, and competitor websites. The skill rejects competitor claims without acceptable source citations.

3. **Win themes must tie to documented hot buttons.** A theme without a documented customer hot button is speculation. The skill enforces this by requiring every preliminary theme to cite the hot button it addresses. Themes anchored to hot buttons that the capture team thinks the customer cares about (without documentation) are flagged as preliminary; the skill's output makes clear these need validation through customer engagement before they harden.

4. **Every gap has an action.** Capability gaps that are identified but unaddressed produce predictable proposal failures. The skill requires every identified gap to have an associated action: who closes the gap, by when, with what method (hire, team, partner, accept the limitation). Gaps without actions are flagged for resolution before the capture review.

5. **No source-selection-sensitive material.** Source selection plans not yet released, evaluation criteria not yet released, customer-specific procurement-sensitive content, and information from sources the capture team is not authorized to cite cannot appear in the plan. The skill rejects these patterns.

6. **The plan is a living document.** Capture plans do not freeze at first draft. They get updated as new intelligence arrives. The skill produces version-controlled drafts that capture managers refine across the capture phase. Each version captures what changed and what new evidence drove the change.

## Required inputs

Confirm before drafting. If any are missing, ask.

- **Opportunity facts**: customer, agency, program, vehicle type, estimated dollar value, period of performance, expected RFP release date, expected award date.
- **Customer profile data**: customer mission, organizational structure, key personnel (program manager, contracting officer, technical lead where known), recent procurement history, agency strategic priorities, known hot buttons.
- **Competitor list**: most likely competitors with public-source intelligence on each (recent past performance, capability profile, known strengths and gaps, probable positioning).
- **Internal team capability summary**: how the offeror's capabilities map to the expected scope, including past performance candidates, key personnel candidates, technology investments, certifications, and any known capability gaps.
- **Opportunity scope**: what the work involves at a working level. Detailed enough to assess capability fit. Sources include draft RFP language, industry day presentations, SOO/SOW language from related contracts, and capture intelligence.
- **Optional - existing capture artifacts**: prior capture plans on adjacent opportunities, customer-call notes, capture review materials. These accelerate drafting when available.

If any required input is thin or generic, ask for specifics. Generic inputs produce generic capture plans that fail at capture review.

## The Shipley capture plan structure

The Shipley methodology defines the capture plan around six core sections. The skill produces all six:

| Section | Purpose |
|---|---|
| **Customer Profile** | What the customer needs, why, and who in the customer organization drives the decision |
| **Competitive Analysis** | Who else is pursuing this opportunity and how they are likely positioned |
| **Gap Analysis** | What capabilities, relationships, or proof the offeror lacks against the opportunity's requirements |
| **Win Themes (Preliminary)** | What positioning will move evaluators toward selection of the offeror |
| **Teaming Approach** | What partnerships, subcontractors, or other arrangements close gaps and strengthen position |
| **Action Plan** | Specific activities with owners and dates that move the capture forward |

Each section has a defined structure with required content elements. See `references/shipley-capture-structure.md` for detailed treatment.

## Workflow

### Step 1: Validate inputs and identify gaps

Confirm the eight required inputs are present. For each, assess specificity:
- Generic customer profile (e.g., "DoD program office") gets flagged for refinement.
- Competitor list without public-source citations gets flagged for sourcing.
- Internal capability summary that lists capabilities without past performance evidence gets flagged.
- Opportunity scope without source documentation gets flagged.

The skill produces a draft using whatever inputs are provided. Generic inputs produce sections marked with "OPEN: [specific question]" rather than fabricated content.

### Step 2: Build the customer profile

The customer profile section answers: what does the customer need, why, and who decides?

Content elements:
- Customer mission and strategic priorities (with sources).
- Organizational structure relevant to this procurement.
- Key personnel: program manager, contracting officer, technical lead. Names and roles where known; "OPEN" placeholders where not.
- Recent procurement history: contracts in this area awarded recently with award amounts and incumbent.
- Customer hot buttons: stated priorities with documentation source.
- Customer financial situation: budget context, program element funding, agency budget pressure.

Every element has either a public-source citation or an "OPEN" flag. See `references/customer-profile-elements.md` for the detail.

### Step 3: Build the competitive analysis

The competitive analysis section answers: who else is pursuing this, and how will they position?

For each likely competitor:
- Public-source profile (recent contract awards, capability portfolio, past performance themes, known certifications).
- Probable positioning on this opportunity (what win themes they will likely claim, what discriminators they will assert).
- Known competitor weaknesses (with public sources).
- Probable price strategy (based on USAspending data for similar past contracts).
- Incumbency status if applicable.

The output includes a bidder comparison matrix that tabulates the offeror against each competitor across the same dimensions.

The skill rejects unsourced competitor claims. See `references/competitor-analysis-discipline.md` for the source-acceptance rules.

### Step 4: Build the gap analysis

The gap analysis section answers: where does the offeror's position fall short of what this opportunity requires?

Gap categories:
- **Capability gaps**: technical or management capabilities the offeror does not have at required scale.
- **Past performance gaps**: relevant past performance the offeror does not have.
- **Relationship gaps**: customer relationships the offeror does not have.
- **Personnel gaps**: key personnel the offeror does not currently employ.
- **Certification or qualification gaps**: required certifications the offeror does not have.
- **Geographic or facility gaps**: required infrastructure the offeror does not have.

For each gap, the analysis captures:
- The gap itself (specific, not generic).
- The opportunity requirement that exposes the gap.
- The proposed remediation: hire, team, partner, accept the limitation, or change pursuit strategy.
- The owner of the remediation.
- The target completion date.

Every gap has an action. Gaps without actions are flagged for resolution before capture review. See `references/gap-analysis-framework.md`.

### Step 5: Develop preliminary win themes

The win themes section establishes the initial positioning hypothesis. These are preliminary; final themes go through the win-theme-discriminator-generator skill once the capture is mature enough to validate them.

For each preliminary theme:
- The customer hot button it addresses (with documentation source).
- The capability or proof point that supports it.
- The probable competitor weakness it exploits (with public source).
- The validation status: validated through customer engagement, hypothesized pending validation, speculative.

Themes without documented hot buttons are flagged as speculative. The skill explicitly marks the validation status so the capture team knows what still needs customer engagement.

### Step 6: Develop the teaming approach

The teaming approach section answers: what partnerships, subcontractors, or other arrangements close gaps and strengthen position?

Content elements:
- Identified teaming targets with rationale (which gap each partner closes).
- Status of teaming discussions (not started, exploratory, NDA in place, teaming agreement drafted, agreement signed).
- Subcontracting plan implications (small business, socioeconomic targets).
- Risk: what happens if a target teaming arrangement falls through.

Teaming discussions in early stages get flagged with conditional status. The plan does not assume teaming partners that have not committed.

### Step 7: Build the action plan

The action plan section is the operational core: specific activities with owners and dates that move the capture forward.

Action categories:
- **Customer engagement**: capture calls, industry day attendance, RFI responses, draft RFP comments.
- **Intelligence gathering**: hot button validation, competitor intelligence updates, evaluation criteria intelligence.
- **Internal positioning**: gap remediation activities, teaming discussions, theme validation.
- **Proposal preparation**: storyboard development, past performance preparation, capture-to-proposal handoff.

Each action has owner, target date, status (not started, in progress, complete, blocked), and dependencies. The skill produces actions in tabular form for tracking.

### Step 8: Run QC

Before delivering, run the QC checks.

1. **Evidence completeness**: every section element has either a documented source or an "OPEN" flag. Use `scripts/check_evidence_completeness.py` against the structured plan input.
2. **Source compliance**: competitor claims trace to public sources. No procurement-sensitive content.
3. **Theme-to-hot-button traceability**: every win theme cites a hot button.
4. **Gap-to-action coverage**: every identified gap has an associated action.
5. **Action plan completeness**: every action has owner, date, and status.
6. **Source-selection-sensitive flag**: no patterns suggesting use of restricted information.

## Output deliverables

Save to `/mnt/user-data/outputs/` and present with `present_files`.

### 1. Capture plan (Markdown)

Filename: `<opportunity-id>_capture_plan.md`

The full Shipley-format capture plan. Six sections per the structure above. Every element marked with evidence source or OPEN flag.

### 2. Bidder comparison matrix (XLSX)

Filename: `<opportunity-id>_bidder_comparison_matrix.xlsx`

The competitive analysis tabulated for at-a-glance comparison. Rows for the offeror and each named competitor; columns for the comparison dimensions (capability, past performance, certifications, probable positioning, known weaknesses, etc.).

### 3. Action plan tracker (XLSX)

Filename: `<opportunity-id>_action_plan.xlsx`

The action plan in spreadsheet form for ongoing tracking. One row per action with owner, target date, status, and dependencies.

### 4. QC report (Markdown)

Filename: `<opportunity-id>_capture_plan_qc.md`

The output of QC checks. Lists evidence gaps, source compliance issues, theme-to-hot-button traceability problems, gaps without actions, and any flagged source-selection-sensitive patterns.

## Reference materials

- `references/shipley-capture-structure.md`: Detailed treatment of the six Shipley capture plan sections. Content patterns, length guidance, and structure for each section.
- `references/customer-profile-elements.md`: What goes in the customer profile section. Public sources for customer intelligence. Hot button documentation patterns.
- `references/competitor-analysis-discipline.md`: Source-acceptance rules for competitor analysis. Public source list. Patterns that signal procurement-sensitive content. Bidder comparison matrix construction.
- `references/gap-analysis-framework.md`: Gap categorization, gap-to-action logic, common failure modes in gap analysis.
- `references/source-citations.md`: Citations to Shipley Capture Guide, Lohfeld capture lessons-learned, APMP BOK capture topics, with notes on what each contributes.

## Scripts

- `scripts/check_evidence_completeness.py`: Validates a structured capture plan JSON for evidence completeness, theme-to-hot-button traceability, gap-to-action coverage, and source-selection-sensitive content patterns.
- `scripts/build_bidder_matrix.py`: Generates the bidder comparison matrix XLSX from a structured competitor JSON.
- `scripts/build_action_tracker.py`: Generates the action plan tracker XLSX from a structured actions JSON.

## Templates

- `assets/capture_plan_template.md`: Markdown skeleton for the six-section capture plan with placeholder fields and "OPEN" markers throughout.
- `assets/bidder_comparison_matrix_columns.md`: Column-by-column specification for the bidder comparison matrix XLSX.
- `assets/action_tracker_columns.md`: Column-by-column specification for the action plan tracker XLSX.
- `assets/qc_report_template.md`: QC output structure.

## Example prompts and how to handle them

**"Generate a capture plan for this opportunity."**
Standard run. Confirm the eight required inputs. Walk through all eight workflow steps. Produce all four deliverables. Surface any inputs that were too generic to support evidenced content.

**"Identify gaps in our approach versus the customer's stated priorities."**
Subset run focused on Step 4 (gap analysis). Confirm customer profile (especially hot buttons) and internal capability summary are provided. Produce the gap analysis section as a standalone Markdown file. Each identified gap includes the action that closes it. Note: this output feeds back into the full capture plan when the user is ready to expand.

**"Build a bidder comparison matrix for these four competitors."**
Subset run focused on the competitive analysis tabular output. Confirm public-source citations for each competitor. Produce the XLSX matrix only.

**"Update our capture plan with the new intelligence from yesterday's industry day."**
Update run. Read the existing plan. Identify which sections the new intelligence affects (typically customer profile and competitive analysis). Update those sections with the new information and source citations. Re-run QC. Produce a versioned update of the affected sections plus a change log.

**"What are the open questions in our capture position?"**
QC-only run. Read the existing plan. Identify all "OPEN" flags. Identify all sections where evidence is thin. Produce a focused report on what intelligence the capture team still needs to gather before the bid/no-bid review or proposal kickoff.

## Anti-patterns

- Do not fabricate evidence. Mark "OPEN: [specific question]" rather than producing content that sounds plausible but lacks sources.
- Do not include competitor claims without public-source citations.
- Do not use procurement-sensitive or NDA-restricted information.
- Do not produce win themes anchored to assumed hot buttons. Document the hot button source or mark the theme as speculative.
- Do not identify gaps without actions. Every gap requires a remediation owner and target date, even if the remediation is "accept the limitation."
- Do not assume teaming partners that have not committed. Capture plans that depend on aspirational teaming arrangements fail when the partners decline.
- Do not omit the action plan. Capture plans without operational action plans are descriptive documents, not capture artifacts.
- Do not let the plan freeze. Capture plans are living documents updated as intelligence arrives.
