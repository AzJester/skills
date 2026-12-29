# Relevance Matrix Column Specification

Layout for the XLSX relevance matrix. Single worksheet with one row per contract being evaluated for inclusion in the past performance volume.

## Header rows

- Row 1: "Past Performance Relevance Matrix" (large font, bold, merged across columns)
- Row 2: Solicitation number, Agency, Volume context
- Row 3: Past performance lead, Date, RFP recency window
- Row 4: column headers

## Columns

| Column | Description | Width |
|---|---|---|
| Contract ID | Sequential identifier (PP-001, PP-002, etc.) | 10 |
| Customer | Customer name and contracting agency | 30 |
| Contract Number | Government contract number | 20 |
| POP Start | Period of performance start date | 14 |
| POP End | Period of performance end date or "Active" | 14 |
| Dollar Value | Total contract value (TCV) | 16 |
| Offeror Role | Prime / Subcontractor (X%) / JV partner (X%) | 24 |
| Recency | Recent / Borderline / Older | 14 |
| Scope Similarity | Direct match / Similar / Related-but-different / Dissimilar | 24 |
| Dollar Magnitude | At or above / Comparable / Smaller / Much smaller | 22 |
| Complexity | Comparable / Simpler / More complex / Different profile | 24 |
| Customer Type | Same / Related customer / Related agency / Different | 22 |
| Contract Type | Same / Similar / Different | 14 |
| Overall Relevance | Highly Relevant / Relevant / Somewhat Relevant / Not Relevant | 22 |
| CPARS Rating Available | Yes (per area) / Partial / No | 22 |
| Attribution Status | Confirmed / Subcontractor (verified) / Subcontractor (review needed) / Ambiguous | 30 |
| CPARS Reform Flag | N/A (civilian) / Pre-April 2026 / Post-April 2026 (transition) | 28 |
| Featuring Decision | Full narrative / Supporting reference / Omit | 22 |
| Notes | Past performance lead notes, attribution evidence, source pointers | 40 |

## Validation rules

Drop-down validation where applicable:
- Recency: Recent / Borderline / Older
- Scope Similarity: Direct match / Similar / Related-but-different / Dissimilar
- Dollar Magnitude: At or above / Comparable / Smaller / Much smaller
- Complexity: Comparable / Simpler / More complex / Different profile
- Customer Type: Same / Related customer / Related agency / Different
- Contract Type: Same / Similar / Different
- Overall Relevance: Highly Relevant / Relevant / Somewhat Relevant / Not Relevant
- CPARS Rating Available: Yes / Partial / No
- Attribution Status: Confirmed / Subcontractor (verified) / Subcontractor (review needed) / Ambiguous / Personnel-based (review needed)
- CPARS Reform Flag: N/A (civilian) / Pre-April 2026 / Post-April 2026 (transition)
- Featuring Decision: Full narrative / Supporting reference / Omit

## Conditional formatting

Row fill color based on Overall Relevance:
- Highly Relevant: green fill (C6EFCE)
- Relevant: light green fill (D9E8C7)
- Somewhat Relevant: yellow fill (FFEB9C)
- Not Relevant: gray fill (D9D9D9)

Attribution Status column:
- Confirmed: green text
- Subcontractor (verified): green text
- Subcontractor (review needed): orange text, bold
- Ambiguous: red text, bold
- Personnel-based (review needed): red text, bold

CPARS Reform Flag column:
- N/A (civilian): no special formatting
- Pre-April 2026: no special formatting
- Post-April 2026 (transition): orange text

## Header formatting

Row 1 title: 16pt bold.
Row 2 metadata: 11pt regular.
Row 4 column headers: bold, white text, dark blue fill (1F4E78).

## Filtering and sorting

Auto-filter enabled on header row. Past performance leads typically:
- Filter to Highly Relevant + Relevant to identify featuring candidates.
- Filter to Attribution Status not Confirmed to identify review needs.
- Sort by Overall Relevance to see strongest candidates first.

## Summary section

Below the data rows, a summary block:

- Total contracts evaluated
- Highly Relevant count
- Relevant count
- Somewhat Relevant count
- Not Relevant count
- Attribution issues requiring review
- CPARS data gaps
- Reform transition flags

## Filename convention

`<solicitation-number>_past_performance_relevance_matrix.xlsx`
