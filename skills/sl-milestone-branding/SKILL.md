---
name: sl-milestone-branding
description: >
  Apply S&L Milestone Consulting brand standards to any document, slide deck, report, brief, executive summary, template, or written deliverable. Use this skill whenever the user asks to create or format anything with S&L Milestone branding, S&L Milestone styling, S&L Milestone colors, or S&L Milestone-branded outputs. Also trigger when the user references S&L Milestone documents, wants to match existing S&L Milestone materials, asks about brand colors or fonts, or needs correct color codes, font pairings, or brand-approved formatting for any deliverable. If "S&L Milestone," "Milestone Consulting," "SL Milestone," or the user's consulting brand is mentioned in the context of document creation, formatting, or branding, consult this skill first. This skill also applies when the user asks to create reports, briefs, or executive summaries for their consulting practice without naming a specific brand, since S&L Milestone Consulting is their default consulting brand.
---

# S&L Milestone Consulting Brand Standards

Reference this skill for any output that will carry the S&L Milestone Consulting name or identity. Do not guess or substitute values.

## When to Read Reference Files

Load only what the task requires:

| Task | Read |
|------|------|
| Need full color specs (RGB, CMYK, usage rules) | `references/colors.md` |
| Font selection, type hierarchy, spacing rules | `references/typography.md` |
| Generating a .docx file | `references/docx-patterns.md` |

---

## Quick Reference: Color Palette (Obsidian & Marine)

Use these hex values for inline styling. For full RGB/CMYK specs and usage rules, read `references/colors.md`.

- Primary (Obsidian): `#1C1C1E` (headers, primary brand elements, table header backgrounds)
- Secondary (Marine): `#1E5470` (H3/H4 headings, section labels, accent borders)
- Accent (Light Marine): `#5A9AB5` (callout box left borders, highlight elements)
- Light Background: `#F0F4F6` (surface fills, alternating table rows, layout table label cells)
- Dark Text: `#141416` (body text, primary reading color)

Supporting values:

- White: `#FFFFFF` (text on dark backgrounds, page background)
- Medium Gray: `#5A5A5C` (captions, footnotes, page numbers)
- Light Gray: `#E8EAEC` (table borders, subtle dividers)

---

## Font Pairing

- Headings: Aptos (ships with Microsoft Office 365+)
- Body text: Garamond (ships with most Windows and Mac installations)

This pairing eliminates font substitution risk when sharing .docx files with clients.

---

## Document Styling Defaults

These rules apply to all S&L Milestone Consulting Word/DOCX outputs.

### Text Alignment

- Body text / normal paragraphs: LEFT alignment.
- All headings (H1 through H4): LEFT alignment.
- Bullet and numbered lists: left-aligned.
- Table cell text: left-aligned unless data requires centering (numeric columns).

### Heading Hierarchy

| Level | Font | Size | Weight | Color |
|-------|------|------|--------|-------|
| Heading 1 | Aptos | 18pt | Bold (700) | Obsidian `#1C1C1E` |
| Heading 2 | Aptos | 14pt | Semibold (600) | Obsidian `#1C1C1E` |
| Heading 3 | Aptos | 12pt | Semibold (600) | Marine `#1E5470` |
| Heading 4 | Aptos | 11pt | Medium (500) | Marine `#1E5470` |

### Body Text

- Font: Garamond, 12pt, Regular
- Color: `#141416`
- Line spacing: 1.3 (Multiple)
- Paragraph spacing: 6pt after

### Supporting Text Elements

- Captions and footnotes: Garamond, 9pt, Italic, color `#5A5A5C`
- Table text: Aptos, 10pt, Regular, color `#141416`
- Table headers: Aptos, 10pt, Bold, white text on `#1C1C1E` background
- Callout boxes: Garamond, 11pt, Italic, with 2pt left border in `#5A9AB5`
- Block quotes: Garamond, 11pt, Regular, indented 0.5" from both margins
- Page numbers: Aptos, 9pt, Regular, color `#5A5A5C`

### Table Formatting

- Table width: 100% of content width (9360 DXA for US Letter with 1"/1.25" margins, or 9000 DXA for 1"/1.25" margins)
- Table header row: Obsidian (`#1C1C1E`) background with white text
- Alternating rows: Light Background (`#F0F4F6`) on even rows, white on odd rows
- Table borders: thin lines in Light Gray (`#E8EAEC`)
- Cell margins: top/bottom 80 DXA, left/right 120 DXA

### Page Setup

- Page size: US Letter (8.5 x 11 inches)
- Top / bottom margins: 1 inch
- Left margin: 1.25 inches (binding clearance for printed reports)
- Right margin: 1 inch
- Maximum body text line width: 6.25 inches
- Space before H2: 24pt

### Headers and Footers

- Header: Company name left-aligned in Aptos 8pt Bold with character spacing, document type right-aligned in Aptos 8pt Gray. Separated from content by a thin Marine-colored bottom border.
- Footer: Palette name or document identifier left-aligned, page number right-aligned. Separated from content by a thin Light Gray top border.
- Both in Aptos, 9pt, color `#5A5A5C`.

### Classification Markings

Never add classification banners, classification statements, distribution statements, or FOUO/CUI markings to any document unless the user explicitly requests them. This applies to headers, footers, title pages, and body text. Default behavior is no classification content of any kind.

---

## Weight and Emphasis Rules

- Garamond Bold in body text: use sparingly. If bolding more than a few words per page, restructure with headings instead.
- Italics in body text: titles of publications, defined terms on first use, short emphasized phrases. Not for full sentences.
- Section labels (above tables, before callout boxes): Aptos, 9pt, Bold, Marine color, with letter spacing. All caps.

---

When generating a .docx, read `references/docx-patterns.md` for copy-paste code patterns that implement these rules in docx-js.
