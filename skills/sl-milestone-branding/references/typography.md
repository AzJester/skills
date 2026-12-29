# S&L Milestone Consulting: Typography Specifications

## Font Pairing

**Headings:** Aptos
**Body text:** Garamond

Both fonts ship with Microsoft Office and standard Windows/Mac installations, eliminating substitution risk when sharing .docx files with clients.

## Heading Hierarchy

| Level | Font | Size (pt) | Size (half-pt) | Weight | Color Hex | Usage |
|-------|------|-----------|-----------------|--------|-----------|-------|
| H1 | Aptos | 18 | 36 | Bold (700) | 1C1C1E | Report titles, major section breaks. Most reports use only one H1. |
| H2 | Aptos | 14 | 28 | Semibold (600) | 1C1C1E | Section headers. Primary structural heading for reports and briefs. |
| H3 | Aptos | 12 | 24 | Semibold (600) | 1E5470 | Subsection headers. Marine color provides hierarchy without larger size. |
| H4 | Aptos | 11 | 22 | Medium (500) | 1E5470 | Rarely needed. If used frequently, document structure needs revision. |

### Heading Spacing

- H1: 240 twips before, 240 twips after (equivalent to ~12pt spacing)
- H2: 480 twips before, 180 twips after (24pt before creates clear section breaks)
- H3: 240 twips before, 120 twips after
- H4: 180 twips before, 120 twips after

## Body Text

| Element | Font | Size (pt) | Size (half-pt) | Weight | Color Hex | Notes |
|---------|------|-----------|-----------------|--------|-----------|-------|
| Body text | Garamond | 12 | 24 | Regular (400) | 141416 | Line spacing 1.3 (Multiple), 6pt after paragraph |
| Callout text | Garamond | 11 | 22 | Italic | 141416 | Inside callout boxes with left accent border |
| Block quote | Garamond | 11 | 22 | Regular | 141416 | Indented 0.5" from both margins |
| Captions | Garamond | 9 | 18 | Italic | 5A5A5C | Below figures, tables, images |
| Footnotes | Garamond | 9 | 18 | Italic | 5A5A5C | Same styling as captions |

## Table Text

| Element | Font | Size (pt) | Size (half-pt) | Weight | Color Hex | Background |
|---------|------|-----------|-----------------|--------|-----------|------------|
| Table header | Aptos | 10 | 20 | Bold (700) | FFFFFF | 1C1C1E (Obsidian) |
| Table body | Aptos | 10 | 20 | Regular (400) | 141416 | White / F0F4F6 alternating |

Tables use Aptos (sans-serif) rather than Garamond because serif strokes lose clarity at small sizes in tight table cells.

## Supporting Elements

| Element | Font | Size (pt) | Size (half-pt) | Weight | Color Hex | Notes |
|---------|------|-----------|-----------------|--------|-----------|-------|
| Section labels | Aptos | 9 | 18 | Bold | 1E5470 | All caps, 60 twips character spacing |
| Page numbers | Aptos | 9 | 18 | Regular | 5A5A5C | In footer, right-aligned |
| Header text | Aptos | 8 | 16 | Bold / Regular | 1C1C1E / 5A5A5C | Company name bold, doc type regular |

## Weight Usage Rules

1. Garamond Bold should appear only for rare emphasis within body text. More than a few bolded words per page signals a structural problem, not a formatting solution.
2. Italics in body text are for: titles of publications, defined terms on first use, and short emphasized phrases. Never italicize full sentences.
3. Aptos weights: 700 (Bold) for H1 and table headers. 600 (Semibold) for H2 and H3. 500 (Medium) for H4. 400 (Regular) for table body text and page numbers.
4. Never use Garamond for headings. Never use Aptos for body text paragraphs. The pairing is strictly separated by function.

## Line Spacing and Paragraph Spacing

- Body text line spacing: 1.3 (set as Multiple in Word, or 312 in docx-js line property with rule "auto")
- Paragraph spacing after: 120 twips (6pt)
- Between sections (before H2): 480 twips (24pt)
- Lists: same line spacing as body text, 60 twips after each item
