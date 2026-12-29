# A4 Counsel

Executive advisor. Set A, Defense-informed. Status: Candidate.

A trusted advisor's monograph: deep forest green, ivory paper and an ink-blue accent, like notes in fountain-pen ink, led by a serif.

- Informed by: The gap in the survey. Green and serif type are almost absent from defense branding.
- How it differs: No surveyed contractor leads with green or a serif. Anduril's olive is lighter, grayer and paired with black.
- Distinct from Astrion: Low. Nothing in this system overlaps with Astrion old or new.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary | Forest | `#1F4B3F` | 31 75 63 | 59 0 16 71 | 3435 C |
| Secondary + mid-gray | Sage Gray | `#5F6863` | 95 104 99 | 9 0 5 59 | 445 C |
| Accent | Ink Blue | `#3F5AA8` | 63 90 168 | 63 46 0 34 | Not matched yet |
| Accent on dark | Pale Sage | `#A9C2B5` | 169 194 181 | 13 0 7 24 | 5585 C |
| Text | Black Green | `#1F2421` | 31 36 33 | 14 0 8 86 | Black 3 C |
| Background | Ivory | `#FAF8F3` | 250 248 243 | 0 1 3 2 | Paper stock |
| Light gray | Linen | `#DAD8D1` | 218 216 209 | 0 1 4 15 | Warm Gray 1 C |
| Dark background | Deep Forest | `#13241F` | 19 36 31 | 47 0 14 86 | Black 3 C |

Card and section fill: `#EDEBE5` (the light gray at 40% over the background).

Proportions: 65% Ivory, 20% Forest, 10% Black Green + grays, 5% Ink Blue.

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | Ivory `#FAF8F3` |
| Body text | Black Green `#1F2421` |
| Primary (headings, dark bands, links) | Forest `#1F4B3F` |
| Secondary (sub-headings, labels) | Sage Gray `#5F6863` |
| Accent (rules, key figures, one highlight) | Ink Blue `#3F5AA8` |
| Accent as text on light | Ink Blue `#3F5AA8` |
| Accent on dark | Pale Sage `#A9C2B5` |
| Mid-gray text (captions, footers) | Sage Gray `#5F6863` |
| Light gray (rules, borders) | Linen `#DAD8D1` |
| Dark background | Deep Forest `#13241F` |
| Text on dark | Ivory `#FAF8F3` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings | Lora | 600, 700 | Georgia | SIL OFL, free |
| Body | Lato | 400, 700 | Calibri (Arial for formal) | SIL OFL, free |
| Data | Roboto Mono | 400, 500 | Consolas | Apache 2.0, free |

- Google Fonts families to install: Lora, Lato, Roboto Mono.
- CSS stacks: headings `Lora, Georgia, serif`; body `Lato, Calibri, Arial, sans-serif`; data `'Roboto Mono', Consolas, monospace`.
- Shared .docx and .pptx files: set Georgia for headings and Calibri for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Times New Roman, or whatever Section L requires.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Black Green on Ivory | 14.8:1 | AAA | Body text |
| Forest on Ivory | 9.3:1 | AAA | Body text |
| White on Forest | 9.8:1 | AAA | Body text |
| Ink Blue on Ivory | 6.1:1 | AA | Body text |
| White on Ink Blue | 6.5:1 | AA | Body text |
| Sage Gray on Ivory | 5.4:1 | AA | Body text |
| Ivory on Deep Forest | 15.2:1 | AAA | Body text |
| Pale Sage on Deep Forest | 8.5:1 | AAA | Body text |

## Color vision

**Holds up.** Ink Blue replaced Claret in November 2026. Claret looked identical to Forest for red-green colorblind viewers and in black-and-white print. Ink Blue stays distinct from Forest and Sage Gray for red-blind and green-blind viewers and passes AA on Ivory. In black-and-white print it matches Sage Gray, so pull quotes keep their size and italics.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Green `#228833`
2. Blue `#4477AA`
3. Purple `#AA3377`
4. Yellow `#CCBB44` (label directly on light backgrounds)
5. Cyan `#66CCEE` (label directly on light backgrounds)
6. Red `#EE6677` (label directly on light backgrounds)
7. Gray `#BBBBBB` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Forest `#1F4B3F` for the highlight and a 35% tint of Sage Gray `#5F6863` for the rest.

## Icons

1.25 stroke on a 24 px grid with rounded ends, in Forest. Tiles are forest circles.

- Line icons: 1.25 stroke, round ends, rounded joins, Forest `#1F4B3F`.
- Tiles: circles in Forest `#1F4B3F`, icon in Ivory `#FAF8F3`.
- Export: `python3 scripts/export_icons.py --palette A4 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** Top band, 2.25 in deep, in Forest `#1F4B3F`. Place the white badge in the band, 1 in across, on the 0.75 in left margin. Kicker "WHITE PAPER" in Ink Blue `#3F5AA8`, small caps tracked 0.14 em. Title 32 pt in Lora 700, Black Green `#1F2421`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in Lato, Sage Gray `#5F6863`. A 4 pt rule, 1.5 in long, in Ink Blue `#3F5AA8`, above the author line. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Sage Gray `#5F6863`.

**Title slide.** Background Deep Forest `#13241F`. Title in Lora 700, 36 to 40 pt, Ivory `#FAF8F3`. Subtitle 18 to 20 pt in Lato, Pale Sage `#A9C2B5`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background Ivory `#FAF8F3`. Title 28 to 32 pt in Forest `#1F4B3F`. Body Lato 14 to 16 pt in Black Green `#1F2421`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Forest `#1F4B3F`. Cards use the `#EDEBE5` fill, never an edge stripe.

**Website hero.** Background Ivory `#FAF8F3`. Eyebrow 14 px uppercase in Ink Blue `#3F5AA8`. H1 60 px in Lora 700, Forest `#1F4B3F`. Lede 20 px in Sage Gray `#5F6863`. Button 48 px tall, 2 px radius, Forest `#1F4B3F` with a White `#FFFFFF` label. Text link in Ink Blue `#3F5AA8`. Stat card: Ivory `#FAF8F3` with a 1 px Sage Gray `#5F6863` border and numerals in Forest `#1F4B3F`.

**YouTube thumbnail (1280 x 720).** Field Deep Forest `#13241F`. Headline of four words or fewer in Lora 700, 140 to 180 px, Ivory `#FAF8F3`. One accent word in Pale Sage `#A9C2B5`. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Deep Forest `#13241F` with the white badge (`assets/logo/badge-white.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Use Ink Blue for pull quotes, key findings, links and rules.
- Do: Switch to Pale Sage on Forest or Deep Forest.
- Don't: Put Ink Blue on Forest or Deep Forest. It disappears there.
- Don't: Give Forest and Ink Blue equal weight. Ink Blue stays an accent.
- Don't: Use bright greens.

## Scores (from the October 2026 research)

Defense and government credibility: 4 · Distinct from the primes: 5 · Distinct from Astrion: 5 · Technology and AI signal: 2 · Legibility and accessibility: 5 · Setup ease in Word, PowerPoint and web: 5 · Thumbnail strength: 3 · Total 29
