# Bidder Comparison Matrix Column Specification

Layout for the XLSX bidder comparison matrix. Single worksheet with one row per bidder (offeror plus each named competitor) and columns for each comparison dimension. The matrix supports filtering and sorting; capture managers use it during capture review and bid/no-bid validation.

## Header rows

- Row 1: "Bidder Comparison Matrix" (large font, bold, merged across columns)
- Row 2: Solicitation, Customer, Capture Lead, Date
- Row 3: Confidence note explaining inferred-vs-documented assessments

Column headers in row 4. Data starts row 5.

## Columns

| Column | Description | Width |
|---|---|---|
| Bidder | Offeror or competitor name | 24 |
| Bidder Type | Offeror / Competitor | 14 |
| Capability Fit | High / Medium / Low / Unknown - rationale | 30 |
| Past Performance Relevance | Highly Relevant / Relevant / Somewhat Relevant / Not Relevant | 22 |
| Customer Relationship | Strong / Working / None / Unknown | 20 |
| Certifications | Match / Partial / Gap / Unknown - list relevant certs | 30 |
| Personnel and Scale | Sufficient / Tight / Insufficient / Unknown - rationale | 24 |
| Probable Price Position | Aggressive / Competitive / Premium / Unknown | 22 |
| Discriminators | Bullet list of discriminators with public sources | 50 |
| Known Weaknesses | Bullet list of weaknesses with public sources | 50 |
| Incumbency Status | Incumbent / Adjacent prior work / No prior work | 24 |
| Confidence in Assessment | High / Medium / Low | 20 |
| Public Sources Cited | Source list for this bidder | 50 |
| Notes | Capture lead notes, validation status | 40 |

## Validation rules

Drop-down validation where applicable:
- Bidder Type: Offeror / Competitor
- Capability Fit: High / Medium / Low / Unknown
- Past Performance Relevance: Highly Relevant / Relevant / Somewhat Relevant / Not Relevant / Unknown
- Customer Relationship: Strong / Working / None / Unknown
- Certifications: Match / Partial / Gap / Unknown
- Personnel and Scale: Sufficient / Tight / Insufficient / Unknown
- Probable Price Position: Aggressive / Competitive / Premium / Unknown
- Incumbency Status: Incumbent / Adjacent prior work / No prior work / Unknown
- Confidence in Assessment: High / Medium / Low

## Conditional formatting

Bidder type (offeror highlighted distinctly):
- Offeror row: light blue fill (DCE6F1) across all columns to distinguish from competitor rows

Capability Fit column:
- High: green fill (C6EFCE)
- Medium: yellow fill (FFEB9C)
- Low: red fill (FFC7CE)
- Unknown: gray fill (D9D9D9)

Customer Relationship column:
- Strong: green fill
- Working: yellow fill
- None: light red fill
- Unknown: gray fill

Confidence in Assessment column:
- Low confidence: orange text, bold (warning that the assessment is preliminary)

## Header formatting

Row 1 title: 16pt bold.
Row 2 metadata: 11pt regular.
Row 3 confidence note: 9pt italic.
Row 4 column headers: bold, white text, dark blue fill (1F4E78).

## Filtering and sorting

Auto-filter enabled on header row. Capture managers typically:
- Sort by Confidence in Assessment to identify weak intelligence areas.
- Filter to Bidder Type = Competitor for competitor-only views.
- Sort by Capability Fit to compare bidders on this dimension.

## Summary section

Below the data rows, a summary block:

- Total bidders profiled
- Offeror's relative position summary (e.g., "Offeror leads in 3 of 8 dimensions, ties in 2, lags in 3")
- Highest-confidence competitor (most public-source intelligence available)
- Lowest-confidence competitor (least public-source intelligence; flagged for additional capture work)
- Competitor count by Capability Fit assessment

## Source attribution discipline

Every cell with a competitor assessment includes the public-source citation in the cell or in the Public Sources Cited column for the row. The skill rejects cells with assessment but no source.

The Notes column captures any source-attribution caveats: "Source confidence medium; SEC filing is 18 months old," "Inferred from prior bid pattern; not directly documented."

## Filename convention

`<opportunity-id>_bidder_comparison_matrix.xlsx`
