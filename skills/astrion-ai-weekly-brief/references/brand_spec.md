# Astrion Brief Brand Specification

Full color, typography, and layout reference for the AI Weekly Intelligence Brief. Use this when the quick reference in SKILL.md is insufficient.

## Color system

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Force | `#442C81` | 68, 44, 129 | Primary brand purple. Masthead brand line, section numbers, primary headers, footer left column label. |
| Sky | `#29AAE1` | 41, 170, 225 | Secondary accent. Eyebrow labels, divider lines under section headers, BLUF border accent (left edge). |
| Refraction | `#1ED872` | 30, 216, 114 | Success or stable indicator. Use sparingly. Reserved for low-severity meters and gradient end-stops. |
| Midnight | `#222230` | 34, 34, 48 | Masthead background, dark fills. Use as a deep neutral, not a black substitute for body text. |
| Platinum | `#DDDDDD` | 221, 221, 221 | Light divider lines, subtle borders, alternate row fills. |
| Silver | `#BDBDBD` | 189, 189, 189 | Secondary footer text, deemphasized labels. |
| Supernova | `#FFAF2E` | 255, 175, 46 | BLUF top accent bar, tagline color in footer right column. |
| Twilight | `#FC5442` | 252, 84, 66 | High-severity threat indicators only. Section 2 severity meter when rating is HIGH. |
| Paper | `#F7F7FA` | 247, 247, 250 | Card background fill. Used behind Section 1, 2, and 3 content blocks. |
| Ink | `#1A1A24` | 26, 26, 36 | Default body text color. Slightly warmer than pure black, reads well on Paper background. |

## Severity color mapping

- **HIGH** severity: Twilight (`#FC5442`)
- **ELEVATED** severity: Supernova (`#FFAF2E`)
- **MODERATE** (not currently used): Sky (`#29AAE1`)
- **LOW** (not currently used): Refraction (`#1ED872`)

The brief currently only supports HIGH and ELEVATED. Reject any other rating from the input config.

## Typography

| Element | Font | Size | Weight | Color | Treatment |
|---------|------|------|--------|-------|-----------|
| Brand line ("ASTRION INTEL") | Verdana | 10 pt | Bold | Sky | All caps, 2 pt letter spacing |
| Brief title ("AI Weekly Intelligence Brief") | Verdana | 22 pt | Bold | White | Title case |
| Date subhead | Verdana | 9 pt | Regular | Silver | All caps |
| Section subtitle ("Defense AI Intelligence") | Verdana | 10 pt | Regular | Platinum | Title case |
| Headline | Verdana | 16 pt | Bold | White | Sentence case |
| Section number ("01", "02", "03") | Verdana | 28 pt | Bold | Force | Numerals only |
| Section label ("AI DEVELOPMENT AND TACTICAL USE") | Verdana | 11 pt | Bold | Force | All caps, 1.5 pt letter spacing |
| Card eyebrow | Verdana | 8 pt | Bold | Sky | All caps, 1 pt letter spacing |
| Card title | Verdana | 13 pt | Bold | Ink | Sentence case |
| Card body | Verdana | 10 pt | Regular | Ink | Justified |
| BLUF body | Verdana | 11 pt | Regular | Ink | Justified |
| So What statement | Verdana | 14 pt | Bold | Force | Sentence case |
| So What body | Verdana | 10 pt | Regular | Ink | Justified |
| Footer label | Verdana | 8 pt | Bold | Silver | All caps, 1.5 pt letter spacing |
| Footer value | Verdana | 9 pt | Regular | Ink | Sentence case |

## Page setup

- Page size: US Letter (8.5 x 11 inches)
- Margins: 0.5 inch top, 0.5 inch bottom, 0.6 inch left, 0.6 inch right
- The masthead bleeds to the page edge by overriding margins on the first row of the document
- Section spacing: 18 pt before, 12 pt after
- Card spacing: 9 pt between cards in the same section

## Card layout

Section 1 and Section 2 use a two-card horizontal layout:

- Two columns, equal width, 0.2 inch gutter
- Each card has Paper background, 6 pt corner radius (approximated in DOCX with table cell shading)
- 12 pt internal padding all sides
- Top accent: 3 pt colored bar matching the card's accent color from the config

Section 3 uses a vertical action list:

- Single column full width
- 6 pt left accent bar in Force
- Action title bold, body in regular weight beneath

## BLUF block

- Full-page-width container
- 4 pt top border in Supernova
- "BLUF" label in upper left, all caps, Force color
- 12 pt internal padding

## So What block

- Full-page-width container
- Force background fill at 8 percent opacity (approximated as a tinted Paper variant)
- 4 pt left border in Supernova
- "SO WHAT FOR ASTRION" label in upper left, all caps, Force
- Statement in 14 pt bold
- Body in 10 pt regular

## Footer

Three equal columns (33 percent width each), separated by 1 pt Platinum vertical rules:

- Left column:
  - Label: "CURATED BY" in 8 pt Silver all caps
  - Value: "Shane Turner, D.B.A." in 9 pt Ink
- Center column:
  - Label: "BRIEF DATE" in 8 pt Silver all caps
  - Value: brief date in 9 pt Ink
- Right column:
  - Tagline: "MISSION-DRIVEN | INNOVATION-LED" in 9 pt Bold Supernova
  - Sub-line: "AI Weekly Intelligence Brief" in 8 pt Silver

The footer is fixed. Do not parameterize.
