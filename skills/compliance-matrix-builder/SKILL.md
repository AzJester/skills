---
name: compliance-matrix-builder
description: Build Excel-ready compliance matrices with full Section L/M/C/J crosswalk and orphan detection from shredded RFP output. Use this skill whenever the user asks to "build a compliance matrix," "do a Section L to M crosswalk," "identify orphan requirements," "find L instructions without M cross-references," "assign owners to RFP requirements," or anything similar involving traceability between proposal instructions, evaluation factors, scope statements, and attachments. Also trigger when the user provides shredded RFP output (CSV from rfp-shredder or equivalent) and a team responsibility list and asks for the next step in proposal kickoff. Apply this skill any time the user wants to convert a flat requirements list into a working tracking artifact with owners, status, strength callouts, and missing cross-reference reports. This skill is the bridge between RFP shredding and proposal volume execution; it is for proposal managers running kickoff briefs and color teams.
---

# Compliance Matrix Builder

Takes shredded RFP output and a team responsibility list and produces an Excel-ready compliance matrix with full L/M/C/J traceability, plus a separate orphan report flagging instructions and evaluation factors that do not connect.

This skill is the second step in the proposal kickoff workflow. The first step is rfp-shredder, which produces a flat list of verbatim requirements. This skill turns that list into a working artifact: cross-referenced, owner-assigned, status-tracked, and structured for color-team review.

## Operating principles

1. **No invented cross-references.** If Section L instruction L.3.2.1 has no matching language in Section M, the matrix flags it as an orphan. Do not stretch interpretation to manufacture a connection. Orphans are the single most valuable output of this skill; they drive the Q&A list.

2. **Owner assignment requires the responsibility list.** If the user has not provided a team responsibility list, ask for one before populating the Owner column. Do not assign owners by guessing role-to-section mappings. An empty Owner column is better than a wrong one.

3. **Strength callouts are judgment calls, flagged for human review.** The skill identifies candidate strength opportunities (clauses where evaluation language signals a discriminator) but does not assert that any specific item is a strength. Final strength designation is a capture/proposal manager decision.

4. **No client cost data, no competitor data.** Cost strategy and competitor analysis live in separate artifacts with separate access controls. If the user provides cost or competitor information in this context, set it aside and continue without it. This matrix is shared widely with the proposal team; it cannot contain price-to-win, competitor pursuit data, or Bid/No-Bid rationale.

5. **Row count parity with the shred.** Every requirement in the shredded input appears as a row in the output matrix. The skill does not drop, merge, or filter rows. Quantity in equals quantity out.

## Required inputs

Confirm before starting. If any are missing, ask.

- **Shredded RFP output**: CSV from rfp-shredder, or any equivalent flat requirements list with at minimum: Requirement ID, Source Section, Verbatim Text, and Imperative columns. DOCX or pasted tables also acceptable.
- **Team responsibility list**: Mapping of team members to roles or sections. Format flexible: a list, a table, or a paragraph naming who owns what. Common patterns: by volume (Volume 1 lead, Volume 2 lead), by domain (technical, management, past performance, cost), or by section (Section L, Section M).
- **Solicitation number and agency**: For matrix headers and filenames.
- **Optional - Section M factor structure**: If known, the user can provide the high-level M factor breakdown (e.g., "Factor 1 Technical, Factor 2 Management, Factor 3 Past Performance, Factor 4 Cost"). If not provided, derive from the shredded input.

## Workflow

### Step 1: Validate the shredded input

Read the shredded CSV. Confirm it has the required columns. Count rows by Source Section letter (L, M, C, J, etc.) and by Imperative type (shall, must, will, should). Hold these counts for the QC step.

Flag any obvious issues in the input before proceeding: empty Verbatim Text cells, missing Source Section values, malformed Requirement IDs. If the input is broken, fix or ask before building on top of it.

### Step 2: Build the cross-reference map

For each Section L instruction in the shred, find the matching Section M evaluation factor and the matching Section C requirement.

The matching logic, in order of confidence:

1. **Explicit reference**: Section L paragraph cites Section M paragraph by number, or vice versa. Highest confidence. Capture both directions.
2. **Subject-matter match**: Section L instruction asks for content on Topic X; Section M factor evaluates Topic X. High confidence if the language overlaps. Note the M paragraph as the cross-reference.
3. **Volume-level match**: Section L assigns content to Volume N; Section M evaluates Volume N at a factor level. Medium confidence. Use when paragraph-level matching fails.
4. **No match**: Orphan. Flag in the matrix and in the orphan report.

Run the same logic in reverse for Section M factors: every M factor should trace back to at least one L instruction. M factors with no L instruction are also orphans.

For Section C requirements, find the L instruction that tells the offeror to address that scope element. Section C scope without an L instruction means the offeror has to volunteer it; flag as a write-in opportunity in the Notes column.

For Section J attachments (CDRLs, SOO, etc.), trace each to the L instruction that tells the offeror to acknowledge or address the attachment, and to the C language that establishes the deliverable.

See `references/cross-reference-logic.md` for detailed matching rules and edge cases.

### Step 3: Assign owners

Use the team responsibility list to populate the Owner column. Match logic depends on the format of the responsibility list:

- **By volume**: Owner = the volume lead for the row's assigned volume.
- **By domain**: Owner = the domain lead whose subject matter the row addresses.
- **By section**: Owner = the section lead for the row's source section.

Where the responsibility list is ambiguous (e.g., a row could fit multiple owners), assign the most likely owner and add a note in the Notes column flagging the ambiguity. The proposal manager resolves at kickoff.

### Step 4: Identify strength callout candidates

Read each row's verbatim text and the cross-referenced Section M language. Flag candidates for the Strength Callout column when any of these patterns appear:

- Section M language uses "discriminator," "best value," "key," "critical," or "exceeds requirements."
- Section L asks for examples, demonstrations, or evidence beyond a basic statement of compliance.
- The requirement aligns with a known company strength (only flag this if the user has provided strength themes; otherwise skip).
- Section M weights this factor heavily (if weighting is stated).

Mark candidates as "STRENGTH CANDIDATE" in the Strength Callout column. Mark items where compliance alone is sufficient as "Compliance only." Leave the column blank where neither pattern applies; the volume lead will fill it during writing.

The skill does not declare strengths. It surfaces candidates for human review. See `references/strength-identification.md` for the pattern library.

### Step 5: Populate the matrix

Build the matrix with these columns, in this order:

| Column | Description |
|---|---|
| Req ID | From the shred. Sequential within the matrix; preserve the shred's ID. |
| L | Section L paragraph reference, or `N/A` if not from L. |
| M | Section M paragraph reference, or `ORPHAN` if no match found. |
| C | Section C paragraph reference, or `ORPHAN` if no match found. |
| J | Section J attachment reference (e.g., `J-Att-A` or `CDRL-A001`), or `N/A`. |
| Volume | Proposal volume assignment. From the shred. |
| Section | Proposal section/outline number where this requirement is addressed. Populate during outline development; default to `TBD`. |
| Page | Target page number in the proposal volume. Default to `TBD`. |
| Owner | Team member assigned. From the responsibility list. |
| Status | One of: `Not Started`, `In Progress`, `Draft Complete`, `Pink Team Ready`, `Red Team Ready`, `Final`. Default to `Not Started`. |
| Strength Callout | One of: `STRENGTH CANDIDATE`, `Compliance only`, blank. From Step 4. |
| Notes | Free text. Capture ambiguities, dependencies, Q&A items. |
| Verbatim Text | From the shred. Preserved exactly. |
| Imperative | From the shred. |

The Verbatim Text and Imperative columns come last because volume leads filter on the leftmost columns most often. Excel users typically pin columns A through F.

### Step 6: Generate the orphan report

A separate Markdown file. Three sections:

1. **L without M**: Section L instructions with no Section M cross-reference. Each entry shows the L paragraph number, verbatim text, and a Q&A recommendation.
2. **M without L**: Section M evaluation factors with no Section L instruction telling the offeror to address them. Each entry shows the M paragraph number, verbatim text, and a Q&A recommendation.
3. **C without L**: Section C scope elements with no Section L instruction. These are write-in opportunities; flag for proposal manager decision.

The orphan report drives the Q&A list. Most proposal teams send Government Q&A within a defined window after RFP release; this report should be ready within 24 hours of the shred.

### Step 7: QC checks

Run before delivering.

1. **Row count parity**: Count rows in the input shred. Count rows in the output matrix. They must be equal. Use `scripts/check_parity.py` to verify.
2. **Cross-reference completeness**: Every Section L row has a Section M reference or `ORPHAN`. Every Section M row has a Section L reference or `ORPHAN`. No empty cells in the L or M columns for those source types.
3. **Owner coverage**: Every row has an Owner assignment, or `UNASSIGNED` with a note explaining why. Empty Owner cells are a defect.
4. **Top-5 strength review**: Pull the first five rows tagged `STRENGTH CANDIDATE`. Review each one manually: does the Section M language genuinely signal a discriminator, or is it a false positive? Flag false positives in the analysis section of the markdown deliverable.
5. **Compliance scope check**: Confirm no rows reference cost data, competitor data, price-to-win, or B/P pursuit information. If any are present, remove and document in a separate (non-shared) note.

## Output deliverables

Save to `/mnt/user-data/outputs/` and present with `present_files`.

### 1. Compliance matrix XLSX

Filename: `<solicitation-number>_compliance_matrix.xlsx`

Single worksheet, fourteen columns (Req ID through Imperative), formatted with:
- Header row in bold with cell fill
- Frozen top row and frozen first column
- Auto-filter enabled on the header row
- Column widths sized to typical content
- Status column with conditional formatting (color-coded by status value)
- Strength Callout column highlighted where `STRENGTH CANDIDATE`

Use the xlsx skill. See `assets/matrix_columns.md` for the exact column structure.

### 2. Orphan report Markdown

Filename: `<solicitation-number>_orphan_report.md`

Three sections (L without M, M without L, C without L) plus a summary header showing counts and a recommended Q&A submission timeline.

### 3. Optional: CSV mirror of the matrix

Filename: `<solicitation-number>_compliance_matrix.csv`

Same data as the XLSX, exported to CSV for users who want to import into other tracking tools (Jira, Confluence, SharePoint lists). Produce by default unless the user says they only want XLSX.

## Reference materials

- `references/cross-reference-logic.md`: Detailed matching rules for L-to-M, L-to-C, and J handling. Edge cases (multi-paragraph L instructions, M factors with subfactors, Section H special clauses).
- `references/strength-identification.md`: Pattern library for identifying strength callout candidates. Examples of language that signals discriminators.
- `references/source-citations.md`: Citations to FAR 15.204-1, DoD Source Selection Procedures Appendix C, PropLIBRARY compliance matrix article, OST cross-reference matrix article.
- `references/owner-assignment-patterns.md`: Common team responsibility list formats and how to map them to the Owner column.

## Scripts

- `scripts/check_parity.py`: Compares row counts between the shredded input CSV and the output matrix. Reports any discrepancies.
- `scripts/build_matrix.py`: Reads a shredded CSV, applies cross-reference logic from a simple rule file, and writes a draft XLSX. The cross-reference logic is heuristic; manual review follows.

## Templates

- `assets/matrix_columns.md`: Column-by-column specification for the XLSX with example values and formatting notes.
- `assets/orphan_report_template.md`: Template for the orphan report markdown deliverable.

## Example prompts and how to handle them

**"Build a compliance matrix from the shredded RFP."**
Standard run. Confirm you have the shredded CSV and the team responsibility list. If the responsibility list is missing, ask. Run all seven workflow steps. Produce all three deliverables.

**"Identify any L instruction without an M cross-reference."**
A subset run. Skip the full matrix build; jump to Step 2 (cross-reference map) and Step 6 (orphan report). Produce the orphan report only, with a focus on the "L without M" section. Note in the cover that the full matrix was not built.

**"Update the matrix; we got Q&A answers back."**
Read the existing matrix and the new Q&A answers. For each Q&A answer, identify which row(s) it modifies. Update the verbatim text, cross-references, or notes column as appropriate. Add a "Modified by Q&A #N" entry in the Notes column for each affected row. Re-run the orphan report.

**"Assign volume leads to all the Section L requirements."**
A subset run. Read the matrix and the responsibility list. Populate the Owner column for L-sourced rows only. Leave M and C rows untouched unless asked.

## Anti-patterns

- Do not invent cross-references to make the matrix look complete. Orphans are findings, not failures.
- Do not auto-assign owners without the responsibility list. Wrong owner assignments are worse than missing ones; they create accountability gaps that surface at red team.
- Do not auto-mark items as "Strength" without the proposal team's themes and discriminators. Mark as "STRENGTH CANDIDATE" so the volume lead reviews.
- Do not include cost data, competitor data, or pursuit strategy in the matrix. The matrix is shared with the full proposal team including subcontractors; access controls cannot reach into a shared spreadsheet.
- Do not drop rows from the input shred. Row count parity is a hard QC check.
- Do not produce only the XLSX. The orphan report is half the value of this skill; without it, the matrix is just a tracking spreadsheet.
