# Scorecard Column Specification

Layout for the XLSX scorecard. The scorecard has two worksheets: the Scorecard sheet (per-factor scoring) and the Summary sheet (recommendation, gates, flags, missing data).

## Scorecard worksheet

Single header block followed by the five factor rows.

### Header rows

- Row 1: "Bid/No-Bid Scorecard" (large font, bold, merged across columns)
- Row 2: Opportunity ID, Customer, Vehicle, Dollar Value, Period of Performance
- Row 3: Capture Lead, Date of Scoring, Capture Lead Time (days)
- Row 4: column headers

### Columns

| Column | Description | Width |
|---|---|---|
| Factor | Pwin / Capability / Competitive Position / Price Viability / Strategic Fit | 24 |
| Weight | Numeric weight (25 / 25 / 20 / 15 / 15) | 10 |
| Score (0-10) | Reviewer-filled or skill-computed | 14 |
| Tier | Lock / Strong / Competitive / Long shot / Outsider / Cannot score | 18 |
| Evidence Type | Strongest evidence type cited for the score | 30 |
| Evidence Source | Public source citation | 40 |
| Evidence Content | Specific content of the evidence | 50 |
| Contribution | Computed: Score × (Weight / 10) | 14 |
| Notes | Capture lead notes, validation status | 30 |

### Data rows

Five rows, one per factor. Order: Pwin, Capability, Competitive Position, Price Viability, Strategic Fit.

The Contribution column has a formula: `=C5*(B5/10)` for row 5, etc.

### Summary block (below data rows)

| Field | Value |
|---|---|
| Total Weighted Score | =SUM(H5:H9) |
| Maximum Possible | 100 |
| Score Percentage | =I12/100 |

## Summary worksheet

Single worksheet titled "Summary" with the recommendation, gates, flags, and missing data.

### Sections

**Recommendation**
- Recommendation value: Strong bid / Bid / Bid with conditions / Bid only with executive override / No-bid / Cannot recommend - evidence needed
- Total weighted score
- Score band (which threshold range)
- Date of recommendation
- Capture lead

**Gate evaluations**
- Gate 1 (65-without-incumbency): Pass / Fail / N/A
  - Rationale
- Gate 2 (All-factors-must-score): Pass / Fail
  - Rationale
- Gate 3 (Critical capability gap): Pass / Fail / N/A
  - Rationale

**Flags**
- One row per active flag with: Flag name, Trigger, Implication, Recommended remediation.

**Missing data list**
- One row per item with: Data needed, Why it matters, Source to consult, Owner.

**Sensitivity analysis** (optional, if user requested)
- Factors closest to tier boundary
- Factors at Tier 0
- Gates and flags near triggering threshold

## Conditional formatting

### Score column (per-factor)

- 0-3: red fill
- 4-5: yellow fill
- 6-7: light green fill
- 8-10: green fill
- "Cannot score" (Tier 0): gray fill

### Recommendation cell (Summary worksheet)

- Strong bid: dark green fill, white text
- Bid: green fill
- Bid with conditions: yellow fill
- Bid only with executive override: orange fill
- No-bid: red fill, white text
- Cannot recommend - evidence needed: gray fill

### Gate Pass/Fail

- Pass: green text
- Fail: red text, bold

### Flags

- Active flags: orange or red row fill depending on severity
- 90-day flag: orange fill (informational)
- OCI flag, set-aside mismatch flag: red fill (potentially blocking)

## Data validation

- Score column: integer 0-10.
- Tier column: dropdown with the six tier values.
- Recommendation cell (Summary): dropdown with the six recommendation values.
- Gate Pass/Fail: dropdown with Pass, Fail, N/A.

## Freeze and filter

- Scorecard sheet: freeze top 4 rows. No auto-filter (only 5 data rows).
- Summary sheet: no freeze; sections separated by blank rows.

## Header formatting

Row 1 title: 18pt bold.
Row 2 metadata: 11pt regular.
Row 4 column headers: bold, white text, dark blue fill (1F4E78).

## Filename convention

`<opportunity-id>_bid_no_bid_scorecard.xlsx` where opportunity-id is a short identifier provided by the user (e.g., FA8730-26-R-0001 or TRMC-RFS-26-02). If no identifier is provided, default to `<customer>_<date>_scorecard.xlsx`.
