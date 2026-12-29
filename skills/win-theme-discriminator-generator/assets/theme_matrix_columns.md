# Theme Matrix Column Specification

The columns of the theme matrix XLSX, in order, with example values and formatting notes. The matrix is the working artifact capture managers use to validate themes before they move into storyboards.

## Worksheet structure

Single worksheet titled "Theme Matrix." Each row is one capability or feature being evaluated for theme potential.

## Columns

| Column | Description | Width |
|---|---|---|
| Theme ID | Sequential identifier (T-001, T-002) | 10 |
| Feature | The capability being evaluated. Specific, not generic. | 40 |
| Hot Button Alignment | Which customer hot button this addresses. Reference the hot button by short name or ID. | 30 |
| Customer Values | Yes / No / Unclear | 14 |
| Customer Values Evidence | The source of the customer values determination. Section M citation, Section L citation, capture intelligence note, or industry pattern reference. | 40 |
| Customer Values Intensity | Critical / Important / Background | 16 |
| Competitor Lacks | Yes / No / Mixed / Unclear | 14 |
| Competitor Lacks Evidence | Public-source citation for the competitor capability claim. | 50 |
| Classification | Discriminator / Me-too / Irrelevant / Cannot validate | 18 |
| OST Category | Discriminator theme / Strength theme / Compliance theme / None | 18 |
| Recommended Emphasis | High / Moderate / Low / None | 18 |
| Theme Statement (short) | The short-form theme statement from the Newman drafting step. Blank if classification is Me-too or Irrelevant. | 60 |
| Litmus Test | Pass / Fail / Flag for review | 14 |
| Notes | Capture manager notes, validation status, rework needed | 40 |

## Validation rules

- **Customer Values**: dropdown with Yes, No, Unclear.
- **Customer Values Intensity**: dropdown with Critical, Important, Background, blank.
- **Competitor Lacks**: dropdown with Yes, No, Mixed, Unclear.
- **Classification**: dropdown with Discriminator, Me-too, Irrelevant, Cannot validate.
- **OST Category**: dropdown with Discriminator theme, Strength theme, Compliance theme, None.
- **Recommended Emphasis**: dropdown with High, Moderate, Low, None.
- **Litmus Test**: dropdown with Pass, Fail, Flag for review.

## Conditional formatting

Row fill color based on Classification:
- Discriminator: green fill (C6EFCE)
- Me-too: yellow fill (FFEB9C)
- Irrelevant: gray fill (D9D9D9)
- Cannot validate: red fill (FFC7CE)

Litmus Test column:
- Pass: green text
- Fail: red text, bold
- Flag for review: orange text

## Header

Three rows above the column headers:
- Row 1: "Theme Matrix" (large font, bold)
- Row 2: Solicitation number, Agency, Section being themed
- Row 3: Capture manager name, Date

Column headers in row 4. Data starts row 5.

## Summary section

Below the data rows, a summary block with counts:
- Total Features Evaluated
- Discriminators (validated)
- Me-toos
- Irrelevant
- Cannot Validate (flagged for capture input)
- Themes by OST Category (Discriminator / Strength / Compliance / None)
- Themes by Recommended Emphasis (High / Moderate / Low / None)
- Litmus Test results (Pass / Fail / Flag)

## Filtering and sorting

Auto-filter enabled on header row. Capture managers typically:
- Filter to Classification = Discriminator and review for litmus test results.
- Filter to Cannot validate to identify capture intelligence gaps.
- Sort by Recommended Emphasis to see highest-priority themes first.

## Multi-section variant

When themes span multiple proposal sections (Volume I Technical, Volume II Management, etc.), add a Section column near the front of the matrix and group rows by section. The skill produces a single matrix per request; if the user wants per-section matrices, they generate multiple runs.
