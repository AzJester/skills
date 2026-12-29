# Compliance Matrix Column Specification

The fourteen columns of the output XLSX, in order, with example values and formatting notes. This is the canonical reference for what goes in each column.

## Column 1: Req ID

The unique identifier for the row. Carried over from the shredded RFP input.

Format: Section letter prefix plus sequential number. Examples: `L-001`, `M-014`, `C-007`, `J-A-003`, `CDRL-A001`.

Formatting: Left-aligned, fixed-width font preferred, ~12 character column width.

## Column 2: L

Section L paragraph reference for this requirement.

Values:
- A specific paragraph: `L.3.2.1`, `L.5.b`, `L.6.2.a.iii`
- `N/A` if the requirement does not originate from Section L (i.e., it's a Section M factor, Section C scope, or Section J attachment row)

Formatting: Center-aligned, ~12 character column width.

## Column 3: M

Section M evaluation factor that evaluates this requirement.

Values:
- A specific paragraph: `M.4.a`, `M.5.b.ii`
- `ORPHAN` if no Section M factor evaluates this requirement (highlight cell red)
- `N/A` if the row is itself a Section M row (in which case L column would point back to L)
- `N/A-Contract Term` for Section H clauses that are contract terms rather than evaluation factors

Formatting: Center-aligned, ~12 character column width. Red fill (FFCCCC) for `ORPHAN`.

## Column 4: C

Section C scope language that establishes the underlying requirement.

Values:
- A specific paragraph: `C.5.2`, `C.3.1.a`
- `C-various` when Section L points to "all of Section C" without paragraph specificity
- `ORPHAN` if no Section C language exists for this requirement (highlight red)
- `N/A` for purely instructional or evaluation rows

Formatting: Center-aligned, ~12 character column width.

## Column 5: J

Section J attachment reference.

Values:
- Attachment letter and number: `J-Att-A`, `J-Att-3`
- CDRL: `CDRL-A001`, `CDRL-A002`
- `N/A` for rows not tied to a Section J attachment

Formatting: Center-aligned, ~12 character column width.

## Column 6: Volume

The proposal volume this requirement is addressed in.

Values: `V1-Technical`, `V2-Management`, `V3-Past Performance`, `V4-Cost`, `N/A-Scope` (for Section C scope rows that are reference-only), `N/A-Contract Term` (for Section H clauses).

Formatting: Left-aligned, ~14 character column width.

## Column 7: Section

The proposal section/outline number where this requirement is addressed in the response.

Values: Free-form, but typically follows the proposal outline structure: `1.2.3`, `2.4.a`. Default to `TBD` when populated at kickoff before outline development.

Formatting: Center-aligned, ~12 character column width.

## Column 8: Page

The target or actual page number in the proposal volume where this requirement is addressed.

Values: Numeric or numeric-range: `12`, `12-14`. Default to `TBD`.

Formatting: Center-aligned, ~8 character column width.

## Column 9: Owner

The team member accountable for the requirement's response.

Values: Person's name. Default to `UNASSIGNED` if no responsibility list is available.

Formatting: Left-aligned, ~18 character column width.

## Column 10: Status

The current state of the response.

Values (in order of progress):
- `Not Started`
- `In Progress`
- `Draft Complete`
- `Pink Team Ready`
- `Red Team Ready`
- `Final`

Formatting: Center-aligned, ~16 character column width. Conditional formatting recommended:
- `Not Started`: light gray fill
- `In Progress`: yellow fill
- `Draft Complete`: light blue fill
- `Pink Team Ready`: medium blue fill
- `Red Team Ready`: dark blue fill, white text
- `Final`: green fill

## Column 11: Strength Callout

Whether this requirement is a candidate for a strength callout in the response.

Values:
- `STRENGTH CANDIDATE`: language signals a discriminator opportunity (highlight yellow fill FFF2CC)
- `Compliance only`: administrative or procedural; no strength opportunity
- Blank: not classified; volume lead decides during writing

Formatting: Center-aligned, ~20 character column width.

## Column 12: Notes

Free-text field for ambiguities, dependencies, Q&A items, secondary contributors, and review comments.

Formatting: Left-aligned, wrap text, ~30 character column width minimum. The most heavily used column during proposal development; size generously.

## Column 13: Verbatim Text

The exact text from the source document. Carried over from the shred. Never paraphrased.

Formatting: Left-aligned, wrap text, ~60 character column width. The widest column.

## Column 14: Imperative

The imperative verb classification. Carried over from the shred.

Values: `shall`, `must`, `will`, `should`.

Formatting: Center-aligned, ~12 character column width.

## Worksheet-level formatting

- Header row 1: bold, white text, dark blue fill (1F4E78), centered, wrap text
- Freeze panes at B2 (top row and column A frozen)
- Auto-filter on header row covering all data
- Column A through F pinned for filtering and sorting

## Optional second worksheet: Summary

For larger proposals (200+ requirements), add a second worksheet titled "Summary" with:
- Total row count
- Count by Volume
- Count by Status (when populated during proposal development)
- Count of orphans (M and C)
- Count of strength candidates
- Count of unassigned owners

The Summary sheet is built with formulas that reference the Compliance Matrix sheet so it updates automatically as the matrix is filled in.
