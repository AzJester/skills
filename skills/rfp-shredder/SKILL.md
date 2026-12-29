---
name: rfp-shredder
description: Shred federal RFPs and solicitations into structured compliance matrices with verbatim requirement extraction. Use this skill whenever the user asks to "shred an RFP," "build a compliance matrix," "extract shall statements," "pull requirements from a solicitation," "map Section L to Section M," or anything similar involving FAR Part 15 / Uniform Contract Format documents. Also trigger on requests to analyze SOW, PWS, or SOO documents for requirements; cross-reference proposal instructions to evaluation criteria; identify imperatives (shall, must, will, should); or organize requirements by proposal volume. Apply this skill any time a user uploads or pastes an RFP, RFI, RFQ, or task order solicitation and asks for any kind of structured breakdown, even if they do not use the word "compliance matrix." This skill is for proposal managers and capture teams; assume the user knows the business and wants a working artifact, not an explanation of what an RFP is.
---

# RFP Shredder

A working skill for proposal managers. Takes a publicly released federal solicitation and produces a compliance matrix in CSV and Markdown, plus a UCF section map, with every requirement traced verbatim to its source.

## Operating principles

These are non-negotiable and apply to every run.

1. **Verbatim only.** Requirement text in the matrix is copied exactly from the source document. No paraphrasing. No "cleaning up" awkward phrasing. If the RFP says "The Contractor shall, at no additional cost to the Government, provide...," that is the entry. Paraphrasing is the single fastest way to lose a protest or miss an evaluation factor.

2. **Public release only.** Run this skill only on publicly released solicitations (posted to SAM.gov, eBuy, GSA eLibrary, agency procurement sites, or otherwise cleared for public distribution). Do not process draft RFPs, Q&A drafts, source-selection-sensitive material, competitor information, or anything marked "Source Selection Information - See FAR 3.104" or "For Official Use Only" without written confirmation from the user that it is releasable. If the user pastes content and the provenance is unclear, ask once before proceeding.

3. **No invented requirements.** Every row in the matrix corresponds to text that exists in the source document. If a requirement seems implied but is not stated, do not add it. Note implied requirements in the analysis section of the markdown output, separately, so the proposal team can chase them down.

4. **One requirement per row.** Compound sentences that contain multiple imperatives get split. "The Contractor shall provide monthly status reports and shall maintain a risk register" becomes two rows.

## Required inputs

Before shredding, confirm you have these. If any are missing, ask.

- **Source document**: PDF, DOCX, or pasted text of the RFP. PDF is the common case.
- **Agency name**: e.g., "USAF AFLCMC," "DHS TSA," "Army PEO STRI." Used in headers and filenames.
- **Vehicle type**: e.g., "IDIQ," "BPA," "Single-award task order under SeaPort-NxG," "OTA prototype." Affects how Section L/M map to deliverables.
- **Due date**: Proposal due date and time with timezone. Used in the cover page of the markdown deliverable.
- **Solicitation number**: e.g., "FA8730-26-R-0001." Used in filenames.

## Workflow

### Step 1: Read the source document

If the document is a PDF or DOCX, read it using the appropriate tool. For long PDFs, scan the table of contents first and identify which sections correspond to the FAR 15.204-1 Uniform Contract Format. The UCF structure is the backbone of every shred. See `references/ucf-section-map.md` for the full mapping and what to expect in each section.

If the document is non-UCF (some OTAs, some agency-specific formats), still try to map the content to the UCF logical structure: scope/work statement, instructions, evaluation criteria, deliverables. Note the deviation in the analysis section.

### Step 2: Build the UCF section index

Before extracting requirements, produce a section-by-section index of where each UCF section lives in the document (page numbers, section headings, paragraph numbering). Save this as the first deliverable. The proposal team uses this to navigate the source during writing.

The format is a small table with columns: UCF Section, Title, Start Page, End Page, Page Count, Notes. Notes flag anomalies (e.g., "Section L instructions appear in Attachment 5 instead of body").

### Step 3: Extract requirements

Walk through the document section by section. For each sentence containing an imperative verb, create a row in the compliance matrix. Use the extraction script in `scripts/extract_imperatives.py` to do a first pass on plain text input; it produces a starter CSV that you then refine by hand to catch context, split compound requirements, and assign volumes. The script's output is a draft, not a final product.

The imperatives that count, in order of strength:
- **shall** and **must**: hard requirements, binding
- **will**: usually government action (the Government will provide GFE), but treat any "will" attached to the contractor as binding
- **should**: a preference or evaluation discriminator; flag as "desired" not "required"

Capture these even when buried in narrative paragraphs. The most painful misses are requirements written into Section C scope text rather than enumerated in Section L.

### Step 4: Cross-reference Section L to Section M

For every Section L instruction (what to write), find the matching Section M evaluation criterion (how it will be scored) and put the M reference in the Cross-Reference column. If there is no M cross-reference for an L instruction, flag it. This is one of the highest-value outputs of the shred. Mismatches mean either the RFP is sloppy (note it in the Q&A list) or the team is about to write a volume against criteria the Government will not actually evaluate.

Run the same logic in reverse: every Section M factor should trace back to an L instruction. M factors without L instructions are a Q&A item.

### Step 5: Assign volumes and page limits

Read Section L for the proposal volume structure (Volume I Technical, Volume II Management, Volume III Cost, etc.) and the page limits for each. Assign each Section L instruction to its volume in the Volume Assignment column. Tag the page limit in the Page Limit Tag column using the format `V1:50pp` or `V2:no-limit`. If page limits are stated in font/margin requirements (Times New Roman 12, 1-inch margins, single-spaced), capture those in the analysis section.

### Step 6: QC checks

Run these before declaring done. They catch the failure modes that turn into red-team findings.

1. **Imperative count check**: Run `scripts/count_imperatives.py` on the source text. Compare its raw count of "shall" occurrences to the number of "shall" rows in your matrix. The matrix count should be equal to or slightly greater than the source count (greater because compound sentences split into multiple rows). If the matrix count is lower, you missed requirements. Investigate.

2. **Spot-check sample**: Pick five rows at random from the matrix. Open the source document to the cited section and confirm the verbatim text matches character-for-character. If any fail, redo extraction.

3. **Section M coverage**: For every row sourced from Section L, the Cross-Reference column must be populated or explicitly marked "NO M REF - Q&A ITEM." Empty cells in this column are a defect.

4. **Section J attachments**: Confirm every attachment listed in Section J is accounted for. Attachments often contain hidden requirements (CDRLs, SOO, sample task orders). Each attachment gets at least one row in the matrix even if it is just to flag "review required."

5. **CDRLs**: If the solicitation has a DD Form 1423 CDRL list, every CDRL is a deliverable requirement. Each CDRL gets its own row with the CDRL number in the Requirement ID column.

## Output deliverables

Produce all three. Save them to `/mnt/user-data/outputs/` and present them with `present_files`.

### 1. Compliance matrix CSV

Filename pattern: `<solicitation-number>_compliance_matrix.csv`

Columns, in this order:

| Column | Description |
|---|---|
| Requirement ID | Sequential ID with section prefix. Format: `L-001`, `M-014`, `C-007`, `J-A-003` (Attachment A, requirement 3), `CDRL-A001`. |
| Source Section | UCF section letter and paragraph number. Format: `L.3.2.1` or `M.4.b`. |
| Verbatim Text | Exact text from the source. No edits. |
| Imperative | One of: shall, must, will, should. |
| Volume Assignment | `V1`, `V2`, `V3`, `V4`, etc. For non-volume items (e.g., Section C scope), use `N/A-Scope`. |
| Page Limit Tag | Format `V1:50pp` or `V2:no-limit` or `N/A`. |
| Cross-Reference | Section M paragraph that evaluates this L instruction, or vice versa. Use `NO M REF - Q&A ITEM` when no cross-reference exists. |

Use the template at `assets/compliance_matrix_template.csv` as the starting structure.

### 2. Compliance matrix Markdown

Filename pattern: `<solicitation-number>_compliance_matrix.md`

Same data as the CSV, formatted for human reading. Include a cover header with agency, vehicle type, solicitation number, due date, and a one-paragraph orientation. Then the matrix as a Markdown table. Then an analysis section covering: anomalies found, missing M cross-references, suggested Q&A items, page limit summary, and any non-UCF deviations.

The analysis section is where judgment lives. Keep it brief and actionable. The proposal team should be able to read it in under five minutes and walk away with a Q&A list and a volume strategy.

### 3. UCF section map

Filename pattern: `<solicitation-number>_ucf_section_map.md`

The section index from Step 2, plus a paragraph noting any UCF deviations.

## Reference materials

Read these as needed. Do not load them all up front.

- `references/ucf-section-map.md`: Full FAR 15.204-1 Uniform Contract Format mapping with what to expect in each section.
- `references/imperative-rules.md`: How to handle edge cases: nested conditionals, "may" clauses, government-action "will" statements, requirements in attachments, CDRL handling.
- `references/source-citations.md`: Citations to FAR Part 15, DAU ACQuipedia "Statement of Work," and AcqNotes compliance matrix guidance, with notes on what each source contributes.
- `references/qc-checklist.md`: Expanded QC checklist with red-team-style probes.

## Scripts

- `scripts/extract_imperatives.py`: First-pass extraction from plain text. Produces a draft CSV with sentence-level matches on shall/must/will/should. Treat the output as 70% of the way there; manual cleanup follows.
- `scripts/count_imperatives.py`: Counts imperatives in raw text, broken down by type. Used in QC Step 1.

Both scripts read from stdin or a file path argument and write CSV/text to stdout. Run them, then refine the output.

## Templates

- `assets/compliance_matrix_template.csv`: Empty CSV with the seven columns and one example row.
- `assets/markdown_cover_template.md`: Cover header for the markdown deliverable with placeholder fields.

## Example prompts and how to handle them

**"Shred this RFP and produce a compliance matrix."**
Standard run. Confirm inputs (agency, vehicle, due date, sol number). Read the document. Execute the workflow. Produce all three deliverables.

**"Extract all shall statements and group by volume."**
A subset of the standard run. Skip the UCF section map if the user does not want it, but still produce both the CSV and Markdown matrix. Sort by Volume Assignment, then by Source Section.

**"Do a Section L to M crosswalk only."**
Skip the full requirement extraction. Walk Section L, walk Section M, build a two-column table showing which L paragraphs map to which M factors. Flag mismatches.

**"This is a draft RFP, can you shred it?"**
Stop. Confirm with the user that the draft is publicly releasable (some agencies post drafts on SAM.gov for industry comment, which is fine; internal drafts are not). If publicly released, proceed with a note in the cover header that the document is a draft and requirements will change.

## Anti-patterns

Do not do these. They show up in lazy shreds and they cause downstream failures.

- Do not paraphrase verbatim text "for clarity." The proposal volume gets graded against the RFP's actual words, not yours.
- Do not skip Section J attachments. CDRLs and SOO documents are where evaluators find compliance failures.
- Do not assume "will" always means government action. Read the subject of each clause.
- Do not collapse compound requirements into a single row "to save space." One imperative, one row.
- Do not omit page limits because they appear in font/margin instructions rather than a stated page count. A 50-page volume in 10-point font is not the same as one in 12-point.
- Do not produce only the CSV. Proposal managers want the markdown for the kickoff brief and the CSV for the tracking spreadsheet.
