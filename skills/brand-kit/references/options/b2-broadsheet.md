# B2 Broadsheet

Media and publishing. Set B, Cross-industry. Status: Candidate.

A serious journal: ink on warm newsprint, an editorial serif and one deep-teal accent. Built for long-form research and white papers.

- Informed by: Editorial brands that win on typography and restraint rather than color.
- How it differs: The only option that leads with reading comfort over corporate signaling.
- Distinct from Astrion: Low to moderate. Keep the teal dark and on light paper. Don't let it drift toward bright cyan, and don't run the site dark.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary + text + dark | Ink | `#1A1A1A` | 26 26 26 | 0 0 0 90 | Neutral Black C |
| Secondary + mid-gray | Warm Gray | `#645F57` | 100 95 87 | 0 5 13 61 | Warm Gray 11 C |
| Accent | Deep Teal | `#0E6E6E` | 14 110 110 | 87 0 0 57 | 7714 C |
| Accent on dark | Sand | `#D9C7A3` | 217 199 163 | 0 8 25 15 | 7501 C |
| Background | Newsprint | `#FBF9F4` | 251 249 244 | 0 1 3 2 | Paper stock |
| Light gray | Rule | `#E3DED3` | 227 222 211 | 0 2 7 11 | Warm Gray 1 C |

Card and section fill: `#F1EEE7` (the light gray at 40% over the background).

Proportions: 75% Newsprint, 20% Ink, 4% Warm Gray rules, 1% Deep Teal (1 to 3).

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | Newsprint `#FBF9F4` |
| Body text | Ink `#1A1A1A` |
| Primary (headings, dark bands, links) | Ink `#1A1A1A` |
| Secondary (sub-headings, labels) | Warm Gray `#645F57` |
| Accent (rules, key figures, one highlight) | Deep Teal `#0E6E6E` |
| Accent as text on light | Deep Teal `#0E6E6E` |
| Accent on dark | Sand `#D9C7A3` |
| Mid-gray text (captions, footers) | Warm Gray `#645F57` |
| Light gray (rules, borders) | Rule `#E3DED3` |
| Dark background | Ink `#1A1A1A` |
| Text on dark | Newsprint `#FBF9F4` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings + long reads | Newsreader | 600 display, 400 text | Georgia (Times New Roman for formal) | SIL OFL, free |
| Slides, captions, UI | Source Sans 3 | 400, 600 | Calibri or Arial | SIL OFL, free |
| Data | Source Code Pro | 400 | Consolas | SIL OFL, free |

- Google Fonts families to install: Newsreader, Source Sans 3, Source Code Pro.
- CSS stacks: headings `Newsreader, Georgia, Cambria, serif`; body `Newsreader, Georgia, Cambria, serif`; data `'Source Code Pro', Consolas, monospace`.
- Shared .docx and .pptx files: set Georgia for headings and Georgia for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Times New Roman, or whatever Section L requires.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Ink on Newsprint | 16.5:1 | AAA | Body text |
| Deep Teal on Newsprint | 5.7:1 | AA | Body text |
| White on Deep Teal | 6.0:1 | AA | Body text |
| Warm Gray on Newsprint | 6.0:1 | AA | Body text |
| Newsprint on Ink | 16.5:1 | AAA | Body text |
| Sand on Ink | 10.5:1 | AAA | Body text |

## Color vision

**Watch.** Deep Teal reads as gray to red-green colorblind viewers, so teal links look like Warm Gray text. Underline every link and never let teal be the only signal.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Blue `#4477AA`
2. Red `#EE6677` (label directly on light backgrounds)
3. Green `#228833`
4. Yellow `#CCBB44` (label directly on light backgrounds)
5. Cyan `#66CCEE` (label directly on light backgrounds)
6. Purple `#AA3377`
7. Gray `#BBBBBB` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Deep Teal `#0E6E6E` for the highlight and a 35% tint of Warm Gray `#645F57` for the rest.

## Icons

1.25 stroke on a 24 px grid with rounded ends, in Ink. Tiles are hairline rings, like a printed index.

- Line icons: 1.25 stroke, round ends, rounded joins, Ink `#1A1A1A`.
- Tiles: circles in Newsprint `#FBF9F4`, icon in Ink `#1A1A1A`, 1 px Ink `#1A1A1A` ring.
- Export: `python3 scripts/export_icons.py --palette B2 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** No color band. Black badge at the top left. The title block sits between two 0.5 pt Ink rules, one above and one below. Kicker "WHITE PAPER" in Deep Teal `#0E6E6E`, small caps tracked 0.14 em. Title 40 pt in Newsreader 600, Ink `#1A1A1A`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in Newsreader, Warm Gray `#645F57`. A 4 pt rule, 1.5 in long, in Ink `#1A1A1A`, above the author line. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Warm Gray `#645F57`.

**Title slide.** Background Ink `#1A1A1A`. Title in Newsreader 600, 36 to 40 pt, Newsprint `#FBF9F4`. Subtitle 18 to 20 pt in Source Sans 3, Sand `#D9C7A3`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background Newsprint `#FBF9F4`. Title 28 to 32 pt in Ink `#1A1A1A`. Body Source Sans 3 14 to 16 pt in Ink `#1A1A1A`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Deep Teal `#0E6E6E`. Cards use the `#F1EEE7` fill, never an edge stripe.

**Website hero.** Background Newsprint `#FBF9F4`. Eyebrow 14 px uppercase in Warm Gray `#645F57`. H1 60 px in Newsreader 600, Ink `#1A1A1A`. Lede 20 px in Warm Gray `#645F57`. Button 48 px tall, 2 px radius, Ink `#1A1A1A` with a Newsprint `#FBF9F4` label. Text link in Deep Teal `#0E6E6E`. Stat card: Newsprint `#FBF9F4` with a 1 px Warm Gray `#645F57` border and numerals in Ink `#1A1A1A`.

**YouTube thumbnail (1280 x 720).** Field Ink `#1A1A1A`. Headline of four words or fewer in Newsreader 600, 140 to 180 px, Newsprint `#FBF9F4`. One accent word in Sand `#D9C7A3`. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Ink `#1A1A1A` with the white badge (`assets/logo/badge-white.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Use hairline rules, generous margins and drop caps on long reads.
- Don't: Use Deep Teal for large fields.
- Don't: Set slide bullets in the serif. Use Source Sans 3 on slides.

## Scores (from the October 2026 research)

Defense and government credibility: 3 · Distinct from the primes: 4 · Distinct from Astrion: 4 · Technology and AI signal: 2 · Legibility and accessibility: 5 · Setup ease in Word, PowerPoint and web: 4 · Thumbnail strength: 3 · Total 25
