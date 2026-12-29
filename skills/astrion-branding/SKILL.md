---
name: astrion-branding
description: >
  Apply Astrion brand standards to any document, slide deck, proposal, template, report, or written content. Use this skill whenever the user asks to create or format anything with Astrion branding, Astrion styling, Astrion colors, or Astrion-branded outputs. Also trigger when the user references Astrion documents, wants to match existing Astrion materials, asks about brand voice or messaging, or needs correct color codes, fonts, logo usage rules, or brand-approved language for any deliverable. If Astrion, branding, or document styling is mentioned, consult this skill first.
---

# Astrion Brand Standards

Reference this skill for any output that will carry the Astrion name or identity. Do not guess or substitute values.

## When to Read Reference Files

Load only what the task requires:

| Task | Read |
|------|------|
| Writing proposals, capability statements, positioning content | `references/brand-identity.md` |
| Generating a .docx file | `references/docx-patterns.md` |
| Need Pantone, CMYK, or RGB values beyond quick-reference hex | `references/colors.md` |
| Font selection, type hierarchy, or logo placement decisions | `references/typography.md` |

---

## Quick Reference Colors

Use these hex values for inline styling. For full Pantone/CMYK/RGB specs, read `references/colors.md`.

- Force: `#442C81` (purple, primary accent, headings, table headers)
- Sky: `#29AAE1` (blue, secondary accent, callouts, divider lines)
- Refraction: `#1ED872` (green accent)
- Midnight: `#222230` (near-black, dark backgrounds)
- Platinum: `#DDDDDD` (light neutral, alternating table row fill)
- Silver: `#BDBDBD` (medium neutral, alternating table row fill)
- Supernova: `#FFAF2E` (amber highlight/callout)
- Twilight: `#FC5442` (red-orange alert/risk callout)

---

## Brand Voice Guidelines

Apply these rules to all Astrion-branded prose:

- Write in active voice. Astrion does things; it does not "support the enablement of" things.
- State capability claims with specificity. Avoid vague phrases like "world-class" or "best-in-class."
- Lead with mission impact, not corporate attributes. Customers care about what gets done in the field, not internal process maturity.
- Use "mission-ready," "field-proven," and "validated" as approved differentiating language.
- The EDGE acronym expands to: Engineering Delivered, Guaranteed Excellence. Spell it out on first use.
- "Astrion EDGE" takes a trademark symbol: Astrion EDGE(TM)

---

## Document Styling Defaults

These rules are mandatory for all Astrion-branded Word/DOCX outputs.

### Text Alignment

- **Body text / normal paragraphs: JUSTIFIED alignment.** Every paragraph of running body text must use justified alignment. Non-negotiable.
- **All headings (H1 through H6): LEFT alignment.** Never center or justify headings.
- Bullet and numbered lists: left-aligned.
- Table cell text: left-aligned unless data requires centering (numeric columns).

### Table Formatting

- **Table width: 100% of page width.** Every table must span the full available page width. Tables must never be narrower than the text margins.
- Table header row background: Force (`#442C81`) with white text.
- Alternating row fill: Platinum (`#DDDDDD`) or Silver (`#BDBDBD`).
- Table borders: thin lines in Force or Sky.
- Column widths: distribute proportionally using percentages so they scale within the 100% table width.

### Colors and Fonts

- Primary accent for headings and table headers: `#442C81` (Force)
- Secondary accent / callout color: `#29AAE1` (Sky)
- Body font: Verdana (Obvia unavailable in Word)
- Heading font: Verdana Bold

### Page Setup

- Margins: 1 inch all sides
- Page size: US Letter (8.5 x 11 in)
- Divider lines: Force or Sky

### Slide Decks (PowerPoint)

- Font: Verdana (Obvia substitute)
- Dark slides: Midnight gradient or solid Force
- Light slides: white background with Force and Sky accents
- Gradient direction: 45-degree angle

---

When generating a .docx, read `references/docx-patterns.md` for copy-paste code patterns that implement these rules in docx-js.
