# B1 Ultramarine

Technology restraint. Set B, Cross-industry. Status: Runner-up.

One saturated ultramarine plus black and white, used with IBM-like discipline and set in Public Sans, the U.S. Web Design System's open typeface.

- Informed by: Single-color ownership (IBM, Samsung) and the monochrome restraint of Apple and Palantir.
- How it differs: The primes use dark, grayed navy. This is a bright blue-violet used as a full field.
- Distinct from Astrion: Low. No cyan and no near-black-first system.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary | Ultramarine | `#2B3FD6` | 43 63 214 | 80 71 0 16 | 2728 C |
| Secondary + dark background | Deep Ultramarine | `#1A2799` | 26 39 153 | 83 75 0 40 | 2736 C |
| Accent on blue and dark | Ultramarine Tint | `#C9D0FF` | 201 208 255 | 21 18 0 0 | 2706 C |
| Text | Ink | `#111827` | 17 24 39 | 56 38 0 85 | Black 6 C |
| Background | White | `#FFFFFF` | 255 255 255 | 0 0 0 0 | Paper |
| Surface | Cloud | `#F3F4F8` | 243 244 248 | 2 2 0 3 | Cool Gray 1 C tint |
| Mid-gray (text-safe) | Slate Gray | `#5E6573` | 94 101 115 | 18 12 0 55 | Cool Gray 10 C |
| Light gray | Line | `#D6D9E0` | 214 217 224 | 4 3 0 12 | Cool Gray 1 C |

Card and section fill: `#F3F4F8`.

Proportions: 70% White + Cloud, 20% Ink, 10% Ultramarine (full field on covers).

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | White `#FFFFFF` |
| Body text | Ink `#111827` |
| Primary (headings, dark bands, links) | Ultramarine `#2B3FD6` |
| Secondary (sub-headings, labels) | Deep Ultramarine `#1A2799` |
| Accent (rules, key figures, one highlight) | Ultramarine `#2B3FD6` |
| Accent as text on light | Ultramarine `#2B3FD6` |
| Accent on dark | Ultramarine Tint `#C9D0FF` |
| Mid-gray text (captions, footers) | Slate Gray `#5E6573` |
| Light gray (rules, borders) | Line `#D6D9E0` |
| Dark background | Deep Ultramarine `#1A2799` |
| Text on dark | White `#FFFFFF` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings | Public Sans | 700 (800 for thumbnails) | Arial | SIL OFL, free |
| Body | Public Sans | 400, 600 | Arial | SIL OFL, free |
| Data | IBM Plex Mono | 400 | Consolas | SIL OFL, free |

- Google Fonts families to install: Public Sans, IBM Plex Mono.
- CSS stacks: headings `'Public Sans', Arial, sans-serif`; body `'Public Sans', Arial, sans-serif`; data `'IBM Plex Mono', Consolas, monospace`.
- Shared .docx and .pptx files: set Arial for headings and Arial for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Arial, or whatever Section L requires.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Ink on White | 17.7:1 | AAA | Body text |
| Ultramarine on White | 7.5:1 | AAA | Body text |
| White on Ultramarine | 7.5:1 | AAA | Body text |
| Ultramarine on Cloud | 6.9:1 | AA | Body text |
| White on Deep Ultramarine | 11.7:1 | AAA | Body text |
| Ultramarine Tint on Deep Ultramarine | 7.8:1 | AAA | Body text |
| Slate Gray on White | 5.9:1 | AA | Body text |

## Color vision

**Holds up.** One blue with black and white is about as colorblind-safe as a palette gets. Blue text drops from AAA to AA for red-blind viewers, still a pass.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Blue `#0072B2`
2. Orange `#E69F00` (label directly on light backgrounds)
3. Bluish Green `#009E73`
4. Vermillion `#D55E00`
5. Sky Blue `#56B4E9` (label directly on light backgrounds)
6. Reddish Purple `#CC79A7`
7. Yellow `#F0E442` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Ultramarine `#2B3FD6` for the highlight and a 35% tint of Slate Gray `#5E6573` for the rest.

## Icons

2 stroke on a 24 px grid with rounded ends, in Ultramarine. Tiles are full ultramarine squares.

- Line icons: 2 stroke, round ends, rounded joins, Ultramarine `#2B3FD6`.
- Tiles: squares with a 12 px corner radius at 56 px in Ultramarine `#2B3FD6`, icon in White `#FFFFFF`.
- Export: `python3 scripts/export_icons.py --palette B1 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** The top half of the page in Ultramarine `#2B3FD6`, with the title block reversed out in white. Place the white badge in the blue half. Kicker "WHITE PAPER" in Ultramarine `#2B3FD6`, small caps tracked 0.14 em. Title 32 pt in Public Sans 700, White `#FFFFFF`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in Public Sans, Ultramarine Tint `#C9D0FF`. A 4 pt rule, 1.5 in long, in Ultramarine Tint `#C9D0FF`, above the author line. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Slate Gray `#5E6573`.

**Title slide.** Background Ultramarine `#2B3FD6`. Title in Public Sans 700, 36 to 40 pt, White `#FFFFFF`. Subtitle 18 to 20 pt in Public Sans, Ultramarine Tint `#C9D0FF`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background White `#FFFFFF`. Title 28 to 32 pt in Ink `#111827`. Body Public Sans 14 to 16 pt in Ink `#111827`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Ultramarine `#2B3FD6`. Cards use the `#F3F4F8` fill, never an edge stripe.

**Website hero.** Background White `#FFFFFF`. Eyebrow 14 px uppercase in Ultramarine `#2B3FD6`. H1 60 px in Public Sans 700, Ink `#111827`, with one phrase in Ultramarine `#2B3FD6`. Lede 20 px in Slate Gray `#5E6573`. Button 48 px tall, 2 px radius, Ultramarine `#2B3FD6` with a White `#FFFFFF` label. Text link in Ultramarine `#2B3FD6`. Stat card: White `#FFFFFF` with a 1 px Slate Gray `#5E6573` border and numerals in Ultramarine `#2B3FD6`.

**YouTube thumbnail (1280 x 720).** Field Ultramarine `#2B3FD6`. Headline of four words or fewer in Public Sans 800, 140 to 180 px, White `#FFFFFF`. One accent word in Ultramarine Tint `#C9D0FF`. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Ultramarine `#2B3FD6` with the white badge (`assets/logo/badge-white.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Use Ultramarine as a whole surface on covers, title slides and thumbnails. That is how one color becomes yours.
- Don't: Introduce a second bright color.
- Don't: Use gradients.

## Scores (from the October 2026 research)

Defense and government credibility: 4 · Distinct from the primes: 4 · Distinct from Astrion: 5 · Technology and AI signal: 4 · Legibility and accessibility: 5 · Setup ease in Word, PowerPoint and web: 5 · Thumbnail strength: 5 · Total 32
