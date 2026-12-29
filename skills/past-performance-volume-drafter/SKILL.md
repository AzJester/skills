---
name: past-performance-volume-drafter
description: Draft federal past performance volumes with relevance matrices and per-contract narratives mirroring CPARS evaluation areas (Quality, Schedule, Cost Control, Management, Small Business Subcontracting, Regulatory Compliance). Use this skill whenever the user asks to "draft a past performance narrative," "build a relevance matrix," "write up Contract X for past performance," "align this narrative to CPARS," "assess past performance relevance to the RFP," or anything similar involving past performance volume work. Also trigger when the user provides contract data (customer, scope, dollar value, period of performance, role, CPARS ratings) and RFP relevance criteria and asks for narrative or relevance assessment. Apply this skill any time the conversation is about translating contract performance history into proposal-ready past performance content. This skill is for past performance leads, capture managers, and proposal writers building the past performance volume.
---

# Past Performance Volume Drafter

Drafts past performance narratives and relevance matrices mirroring the CPARS evaluation framework. Every quantitative claim is sourced; every contract narrative traces to documented attribution; ratings cannot be asserted unless the offeror can prove them. This skill operates with strict attribution discipline because the past performance volume is the most auditable volume in any proposal.

The skill produces draft content for human verification, not finished content. Past performance attribution requires human verification before submission. The CPARS reform environment in 2026 makes this discipline more important, not less; the regulatory ambiguity means writers need defensible content that holds up under either the legacy or the reformed CPARS regime.

## Operating principles

1. **Only describe contracts with documented attribution to the offeror.** The offeror must have actually performed the work. If the contract is one where the offeror was a subcontractor, the narrative must explicitly identify the subcontractor role, the scope the offeror performed (not the prime's scope), and the customer's awareness of the offeror's role. Subcontractor past performance with no customer-side awareness of the offeror cannot be cited.

2. **Never assert ratings the offeror cannot prove.** CPARS ratings come from CPARS records. If the offeror has the CPARS rating documented (typically in their own files or via FAPIIS access), the rating can be cited with the date and rater identity. If the offeror does not have the CPARS rating documented, the narrative cannot assert a rating; it can describe outcomes (on-time delivery, customer commendation, contract extension) without claiming a specific rating.

3. **Flag any contract where prime/sub role is ambiguous.** Joint ventures, mentor-protege relationships, teaming arrangements where the offeror provided substantial work but was not the prime, and sub-subcontractor arrangements all create attribution ambiguity. Each ambiguous contract gets flagged for legal and contracts review before it can move into the volume.

4. **Every quantitative claim must be sourced.** "Delivered 14 months ahead of schedule" requires a source: a contract modification, customer letter, CPARS narrative quote, or program review record. "Achieved 99.7% system availability" requires a source: SLA reporting, customer acceptance documents, or operational metrics in CPARS. Quantitative claims without sources are flagged at QC.

5. **CPARS reform compliance**: as of FY26 NDAA enactment (December 18, 2025, Public Law 119-60), DoD CPARS is in transition. The skill applies the legacy CPARS framework (Quality, Schedule, Cost Control, Management, Small Business Subcontracting, Regulatory Compliance) because that remains the operative framework for contracts awarded before April 1, 2026 and for civilian agencies. For DoD opportunities with submission dates after the DFARS update implementing the reform (expected mid-2026), the skill flags the regulatory transition for the user's awareness. See `references/cpars-reform-transition.md`.

6. **Attribution requires human verification before submission.** The skill produces drafts. The drafts must be reviewed by the past performance lead, contracts, and (for ambiguous role attribution) legal before submission. The skill cannot replace this verification; it produces the content that verification operates on.

## Required inputs

Confirm before drafting. If any are missing, ask.

- **Contract data**: For each contract being included in the volume, the following:
  - Customer name and contracting agency
  - Contract number
  - Period of performance (start and end dates)
  - Total dollar value
  - Offeror's role (prime, subcontractor with %, joint venture partner, etc.)
  - Scope summary (what was performed)
  - CPARS ratings if available (per evaluation area) with date and rater
  - Customer references (named with contact information)
  - Quantitative outcomes that can be sourced
- **RFP relevance criteria**: The Section L instructions defining what constitutes relevant past performance for this opportunity. Typically includes recency criteria (often 3-5 years), scope similarity criteria, dollar magnitude criteria, complexity criteria, and customer/contract type criteria.
- **Solicitation number and agency**: For artifact headers, filenames, and DoD-vs-civilian determination affecting CPARS reform applicability.
- **Page or contract limit**: Section L typically specifies a maximum number of contracts (often 3-5) and may specify page limits per contract.
- **Optional - prior CPARS narrative text**: When the offeror has CPARS narratives from past evaluations, those narratives can be paraphrased (not quoted in their entirety) to support the proposal narrative.

If any contract is missing CPARS data, the skill flags the contract for the relevance matrix's CPARS column. If any contract has ambiguous role attribution, the skill flags the contract for legal/contracts review before drafting the narrative.

## Workflow

### Step 1: Validate contract attribution

For each contract, confirm:
- The offeror was the prime, OR
- The offeror was a subcontractor with documented role (subcontract agreement, customer-side awareness via team-of-teams identification or named subcontractor language in the prime's CPARS), OR
- The offeror was a joint venture partner with the JV documented in the contract.

If any contract fails attribution validation, flag it. The narrative for that contract cannot be drafted until attribution is resolved by the user.

### Step 2: Build the relevance matrix

Apply the RFP's relevance criteria to each contract. For each contract, score against:
- **Recency**: within the RFP's stated recency window (typically 3-5 years from proposal due date), or older.
- **Scope similarity**: direct match, similar, related-but-different, or dissimilar.
- **Dollar magnitude**: at or above RFP threshold, comparable, smaller, or much smaller.
- **Complexity**: comparable, simpler, more complex, or different complexity profile.
- **Customer type**: same customer, related customer, related agency, different customer.
- **Contract type**: same vehicle/type, similar, different.

The relevance matrix output captures the score per criterion per contract, plus an overall relevance assessment (Highly Relevant, Relevant, Somewhat Relevant, Not Relevant). The matrix is a planning artifact and a deliverable; volume leads use it to decide which contracts to feature in narrative form and which to cite as supporting references.

See `references/relevance-criteria-application.md` for detailed scoring rules and edge cases (e.g., older contracts that are still relevant due to scope match, or recent contracts that are not relevant due to scope mismatch).

### Step 3: Draft per-contract narratives

For each contract identified as Relevant or Highly Relevant in the matrix, draft a narrative organized around the CPARS evaluation areas:

1. **Quality**: technical performance, deliverable quality, requirements compliance.
2. **Schedule**: meeting milestones, on-time delivery, schedule risk management.
3. **Cost Control**: cost management, budget performance, cost-realism.
4. **Management**: program management approach, communication, risk management, key personnel performance.
5. **Small Business Subcontracting** (when applicable): meeting socioeconomic targets, subcontractor management.
6. **Regulatory Compliance**: cybersecurity, safety, export control, OCI, other compliance areas.

Each evaluation area gets a paragraph or short subsection. The narrative does not assert ratings unless the offeror has documented CPARS ratings; it describes performance outcomes with sourced quantitative claims.

The narrative structure varies by Section L instructions:
- Some agencies want a structured narrative with explicit headers per CPARS area.
- Other agencies want a flowing narrative that addresses CPARS areas implicitly.
- Some agencies want a CPARS data sheet (rating per area in tabular form) plus a narrative.

The skill defaults to the structured narrative with explicit headers; the user can adjust based on the Section L preference.

See `references/cpars-narrative-structure.md` for narrative patterns per evaluation area, including example language for each area at different rating levels.

### Step 4: Apply attribution discipline to every claim

Every claim in the narrative passes the attribution test:
- Is the offeror the actor in this claim, or is the prime/subcontractor?
- Is the action attributed correctly to the offeror's scope of work?
- Does the customer have visibility into this contribution?

Common failure modes:
- Claiming prime-led outcomes when the offeror was a sub.
- Claiming team-wide outcomes without identifying the offeror's specific role.
- Claiming customer praise that was directed at the prime, not at the offeror's work.

The skill applies attribution discipline during drafting. Claims that fail attribution are flagged; the user provides additional information to support attribution or removes the claim.

See `references/attribution-discipline.md` for detailed treatment.

### Step 5: Source every quantitative claim

For each numeric or quantified claim in the narrative, identify the source:
- Contract modification or change order
- Customer letter, commendation, or testimonial
- CPARS narrative or rating documentation
- Program review records
- Independent verification (SLA reports, customer acceptance documents)
- Public sources (USAspending.gov for contract value, SAM.gov for award details)

Quantitative claims without sources are flagged at QC. The skill does not invent numbers, does not round generously, and does not assert quantified outcomes without documentation.

### Step 6: Apply CPARS reform transition handling

Determine whether the opportunity is governed by legacy CPARS or the reformed CPARS framework:
- **Civilian agencies**: legacy CPARS framework continues to apply. Past performance volume uses the six evaluation areas.
- **DoD opportunities with awards before April 1, 2026**: legacy CPARS framework applies. Past performance volume uses the six evaluation areas.
- **DoD opportunities with awards after April 1, 2026**: transition zone. The DFARS update implementing FY26 NDAA Section 867 / 836 reform is expected mid-2026 (180 days from December 18, 2025 enactment). The reformed framework focuses on negative performance events with a standardized scoring mechanism rather than narrative ratings. During transition, the past performance volume should still use the legacy six evaluation areas (because the RFP was likely written under legacy framework) but should be prepared for the possibility that evaluators apply reformed criteria.

The skill flags the transition status in the relevance matrix and the QC report. The user verifies the operative framework with contracts/legal before submission.

See `references/cpars-reform-transition.md` for current status, monitoring sources, and recommended language adjustments.

### Step 7: QC checks

Run before delivering.

1. **Attribution check**: every contract has documented attribution. Ambiguous attributions are flagged.
2. **Quantitative claim sourcing**: every numeric or quantified claim has a source citation. Use `scripts/check_attribution.py` to identify candidates.
3. **CPARS rating discipline**: ratings asserted only when documented; otherwise outcomes described without rating claims.
4. **Section L compliance**: contract count and page count per contract within Section L limits.
5. **Recency compliance**: contracts within the recency window per the RFP, or with explicit rationale for older contracts.
6. **CPARS reform flag**: for DoD opportunities, transition status captured.
7. **Customer reference completeness**: every contract has named customer references with contact information.

## Output deliverables

Save to `/mnt/user-data/outputs/` and present with `present_files`.

### 1. Relevance matrix XLSX

Filename: `<solicitation-number>_past_performance_relevance_matrix.xlsx`

The relevance matrix with one row per contract, columns for each relevance criterion, and an overall relevance assessment. Color-coded by relevance. Includes a CPARS data column showing rating availability and a transition flag column for DoD-reform applicability.

### 2. Per-contract narratives Markdown

Filename: `<solicitation-number>_past_performance_narratives.md`

The narrative draft document. One section per Relevant or Highly Relevant contract, structured around the six CPARS evaluation areas. Inline annotations capture sources for every quantitative claim and flag any attribution or rating issues for human verification.

### 3. Attribution and verification checklist

Filename: `<solicitation-number>_attribution_checklist.md`

The checklist past performance leads, contracts, and legal use to verify each contract before submission. One row per contract; sign-off per role.

### 4. QC report

Filename: `<solicitation-number>_past_performance_qc.md`

The output of QC checks. Lists attribution issues, unsourced quantitative claims, rating-discipline violations, and CPARS reform transition flags. Used by writers to remediate before submission.

## Reference materials

- `references/cpars-narrative-structure.md`: Narrative patterns for each of the six CPARS evaluation areas. Example language at different rating levels. Section L variations in narrative structure.
- `references/relevance-criteria-application.md`: Scoring rules for the relevance matrix. Edge cases (older contracts with strong scope match, recent contracts with weak match). Multidimensional relevance handling.
- `references/attribution-discipline.md`: Detailed treatment of prime, subcontractor, joint venture, and ambiguous role attribution. Common failure modes and how to handle them.
- `references/cpars-reform-transition.md`: Current status of CPARS reform per FY26 NDAA Section 867/836. Monitoring sources for DFARS updates. Recommended drafting adjustments during transition.
- `references/source-citations.md`: Citations to CPARS Guidance, CPARS Evaluation Data Dictionary (Jul 2025), FAR Subpart 42.15, DAU CPARS ACQuipedia, with notes on what each contributes.

## Scripts

- `scripts/check_attribution.py`: Runs attribution and sourcing QC checks against a narrative Markdown file. Identifies quantitative claims without source citations, flags rating assertions, checks for attribution language patterns.
- `scripts/build_relevance_matrix.py`: Generates the relevance matrix XLSX from a structured contracts JSON.

## Templates

- `assets/relevance_matrix_columns.md`: Column-by-column specification for the XLSX.
- `assets/narrative_skeleton_template.md`: CPARS-aligned narrative skeleton for per-contract content.
- `assets/attribution_checklist_template.md`: Per-contract verification checklist for human sign-off.
- `assets/qc_report_template.md`: QC output structure.

## Example prompts and how to handle them

**"Draft a past performance narrative for Contract X aligned to RFP relevance criteria."**
Single-contract run. Confirm contract data and RFP relevance criteria. Validate attribution. Build narrative around the six CPARS evaluation areas. Source every quantitative claim. Apply attribution discipline. Run QC. Produce the narrative file plus an attribution checklist row for Contract X.

**"Build a relevance matrix for these five contracts."**
Multi-contract relevance run. Confirm contract data for all five. Apply RFP relevance criteria. Score each contract against each criterion. Generate the relevance matrix XLSX. Identify which contracts qualify as Relevant or Highly Relevant for narrative treatment. Output the relevance matrix only; narratives are a separate run.

**"Update this past performance narrative with the new CPARS rating data."**
Update run. Read the existing narrative. Integrate the new CPARS rating data per the rating discipline rules. Update sourcing. Re-run QC. The user must confirm the rating data is documented before insertion.

**"This is a DoD opportunity with awards expected late 2026. How does CPARS reform affect our narrative?"**
Transition-handling run. Confirm DoD agency. Determine likely award date relative to April 1, 2026 transition. Apply the legacy framework (since RFP was likely written under legacy) but produce a transition note in the QC report flagging the regulatory ambiguity for capture/legal review. Drafting proceeds under legacy framework with the flag captured.

**"Score these contracts for relevance and draft narratives for the top three."**
Combined run. First, build the relevance matrix. Second, identify top three by overall relevance assessment. Third, draft narratives for those three. Fourth, run QC across all artifacts. Produce all four deliverables.

## Anti-patterns

- Do not draft narratives for contracts with ambiguous role attribution. Resolve attribution first; draft second.
- Do not assert CPARS ratings without documented evidence. Describe outcomes; do not claim ratings the offeror cannot prove.
- Do not include quantitative claims without sources. Every number traces somewhere.
- Do not paraphrase CPARS narratives so closely that they read as quotes. CPARS narratives belong to the rating customer; paraphrase substantively or attribute as customer feedback.
- Do not include past performance from contracts where the customer is unaware of the offeror's role. Subcontracted work with no customer visibility is not citable.
- Do not exceed Section L contract count or page count limits. Federal evaluators stop reading at the limits.
- Do not produce narratives without the relevance matrix. The relevance matrix is the planning artifact; without it, narrative selection is not defensible.
- Do not skip the human verification step. The skill produces drafts; humans verify attribution and ratings before submission.
- Do not assume DoD opportunities use the legacy CPARS framework without checking the award date relative to April 1, 2026. Capture the transition status explicitly.
