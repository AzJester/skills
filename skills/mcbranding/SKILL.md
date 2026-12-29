---
name: mcbranding
description: >
  Apply the MCBranding visual system to any document, slide deck, report, chart, dashboard, HTML page, or written deliverable. MCBranding is a high-contrast consulting identity: Deep Blue #051C2C set hard against white, Electric Blue #2251FF for emphasis and interaction, Cyan #00A9F4 as a data accent, Georgia display type over Arial body, and numbered exhibits whose titles state the finding. Use this skill whenever the user mentions MCBranding, MC branding, MC style, MC colors, the deep blue consulting look, or asks for exhibit-style charts, action titles, or the high-contrast blue-and-white document style. Also trigger when the user wants to restyle an existing deliverable into MCBranding or asks for the MCBranding hex values, fonts, or chart rules. Consult this skill first whenever MCBranding is named in the context of creating or formatting anything.
---

# MCBranding

A high-contrast consulting identity built on two dominant colors (Deep Blue and white), two accents (Electric Blue and Cyan), a serif-over-sans type pairing (Georgia over Arial) and a strict exhibit discipline for charts. Reference this skill for any output that carries the MCBranding style. Do not guess or substitute values.

Refer to this style only as MCBranding. Never attribute it to any outside firm, and never place any third-party firm's name, wordmark, or logo on MCBranding deliverables.

## When to Read Reference Files

Load only what the task requires:

| Task | Read |
|------|------|
| Full color specs, contrast table, weighting, gradient recipe | `references/colors.md` |
| Type scales per medium, kicker spec, hierarchy rules | `references/typography.md` |
| Charts, graphs, or any data display | `references/exhibits.md` |
| HTML pages, dashboards, or web artifacts | `references/html-patterns.md` |

---

## Quick Reference: Color Palette

Use these hex values for inline styling. Full RGB/CMYK specs and contrast rules live in `references/colors.md`.

- Deep Blue: `#051C2C` (the anchor: backgrounds, display type, table headers, lead chart series)
- White: `#FFFFFF` (equal partner to Deep Blue: page fields, reversed type, breathing room)
- Electric Blue: `#2251FF` (emphasis and interaction: links, kickers, callout borders, second chart series)
- Cyan: `#00A9F4` (data accent and highlights on dark grounds; never text on white)

Functional neutrals:

- Light field: `#F0F0F0` (surface fills, alternating table rows)
- Rules and borders: `#D0D0D0`
- Muted support: `#B3B3B3` (fourth chart series)
- Body text on white: `#333333`
- Captions and source lines: `#757575`

Two colors dominate and two accent. Deep Blue and white should cover roughly 85% of any surface. If Electric Blue or Cyan starts covering large areas, the design has drifted off-system.

---

## Font Pairing

- Display and headings: Georgia (serif, ships on Windows, Mac, and in browsers)
- Body, labels, tables, captions: Arial (sans, universal)
- Spec values and code: Courier New or Consolas

Both faces are system fonts, so there is zero substitution risk when files leave the building. The serif carries personality, the sans does the reading work. Georgia never drops below subhead level and never sets long body copy.

---

## Core Principles

1. High contrast. Very dark blue against clean white. No muddy midtones as fields.
2. The title states the finding. Slide titles, chart titles, and section heads are full sentences carrying the takeaway ("Growth outpaced the market in every region"), not topic labels ("Regional growth").
3. Exhibit discipline. Every chart in a formal document is a numbered exhibit with a kicker, a finding-as-title, a unit line, direct data labels, and a source line. See `references/exhibits.md`.
4. Kickers organize. Tracked-out all-caps Arial labels in Electric Blue identify sections, series, dates, and exhibit numbers.
5. White space is a feature. Wide margins, short line lengths, one message per slide or exhibit.
6. Soft gradients only on dark fields. Linear 160deg from `#051C2C` to `#082A42` for depth on covers and dividers. Never gradient a data fill.

---

## Document Defaults (DOCX / print)

### Heading Hierarchy

| Level | Font | Size | Weight | Color |
|-------|------|------|--------|-------|
| H1 | Georgia | 20pt | Bold | `#051C2C` |
| H2 | Georgia | 15pt | Bold | `#051C2C` |
| H3 | Georgia | 13pt | Bold | `#051C2C` |
| H4 | Arial | 11pt | Bold | `#051C2C` |
| Kicker / section label | Arial | 9pt | Bold, all caps, +1pt letter spacing | `#2251FF` |

### Body and Supporting Text

- Body: Arial, 11pt, `#333333`, line spacing 1.25, 6pt after paragraphs
- Captions, footnotes, source lines: Arial, 9pt, `#757575`
- Callout boxes: Arial 11pt with a 2.5pt left border in `#2251FF`, optional `#F0F0F0` fill
- Table headers: Arial 10pt Bold, white text on `#051C2C`
- Table body: Arial 10pt `#333333`, alternating rows `#F0F0F0`, thin borders `#D0D0D0`, numeric columns right-aligned
- All headings and body text left-aligned

### Page Setup

- US Letter, top/bottom/right margins 1", left margin 1.25" (binding clearance)
- Header: document kicker left, document type right, Arial 8pt `#757575`, thin `#D0D0D0` bottom rule
- Footer: identifier left, page number right, Arial 9pt `#757575`, thin `#D0D0D0` top rule
- Space before H2: 24pt

### Classification Markings

Never add classification banners, distribution statements, or FOUO/CUI markings unless the user explicitly requests them. Default is no classification content of any kind.

---

## Slide Defaults (PPTX)

- 16:9. Covers and section dividers on Deep Blue (gradient permitted), content slides on white.
- Slide titles are action titles: Georgia Bold, 24 to 28pt, `#051C2C`, two lines maximum.
- Kicker above the title: Arial 10pt, all caps, tracked, `#2251FF`.
- Body and bullets: Arial 12 to 14pt, `#333333`. Bullets are square, `#2251FF`.
- One message per slide. Charts follow `references/exhibits.md` exactly.
- Footer: source line bottom-left, page number bottom-right, Arial 9pt `#757575`.
- Reversed slides (white and Cyan type on Deep Blue) are for covers, dividers, and closing slides, not dense content.

---

## Contrast Rules (memorize these four)

- Deep Blue and white pair freely in both directions (17.4:1).
- Electric Blue text works on white (5.7:1) but only at large sizes on Deep Blue (3.1:1).
- Cyan text works on Deep Blue (6.6:1) but never on white (2.6:1). On white, Cyan is a fill color only.
- `#757575` passes for caption text on white (4.6:1). `#7F7F7F` and lighter grays are for large or decorative elements only.

Full table with computed ratios: `references/colors.md`.
