# B3 Violet Mark

AI-native consultancy. Set B, Cross-industry. Status: Candidate.

Strict black and white, with one small violet mark (a period, a dot, an underline) doing all the brand work. Geist adds a software accent.

- Informed by: Consultancies built on monochrome plus one ownable device, and the neutral look of AI-era tech brands.
- How it differs: The primes don't use violet. Leidos's purple-magenta is redder, and here violet stays under 5% of any surface.
- Distinct from Astrion: Low to moderate. Astrion reportedly retired a green-to-violet gradient. Never use gradients here, and keep layouts light-led.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary + text + dark | Ink | `#121212` | 18 18 18 | 0 0 0 93 | Neutral Black C |
| Accent (the mark) | Violet | `#5A3FD6` | 90 63 214 | 58 71 0 16 | 2725 C |
| Accent on dark | Light Violet | `#B8A9FF` | 184 169 255 | 28 34 0 0 | 2645 C |
| Background | White | `#FFFFFF` | 255 255 255 | 0 0 0 0 | Paper |
| Surface | Porcelain | `#F4F4F2` | 244 244 242 | 0 0 1 4 | Paper |
| Mid-gray (text-safe) | Graphite Gray | `#5B5E66` | 91 94 102 | 11 8 0 60 | Cool Gray 10 C |
| Light gray | Hairline | `#E2E2DF` | 226 226 223 | 0 0 1 11 | Cool Gray 1 C |
| Dark surface | Off-Black | `#1E1E21` | 30 30 33 | 9 9 0 87 | Black 6 C |

Card and section fill: `#F4F4F2`.

Proportions: 75% White + Porcelain, 21% Ink, 4% Violet.

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | White `#FFFFFF` |
| Body text | Ink `#121212` |
| Primary (headings, dark bands, links) | Ink `#121212` |
| Secondary (sub-headings, labels) | Graphite Gray `#5B5E66` |
| Accent (rules, key figures, one highlight) | Violet `#5A3FD6` |
| Accent as text on light | Violet `#5A3FD6` |
| Accent on dark | Light Violet `#B8A9FF` |
| Mid-gray text (captions, footers) | Graphite Gray `#5B5E66` |
| Light gray (rules, borders) | Hairline `#E2E2DF` |
| Dark background | Ink `#121212` |
| Text on dark | White `#FFFFFF` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings | Geist | 600, 700 | Segoe UI or Arial | SIL OFL, free |
| Body | Geist | 400, 500 | Arial | SIL OFL, free |
| Data | Geist Mono | 400 | Consolas | SIL OFL, free |

- Google Fonts families to install: Geist, Geist Mono.
- CSS stacks: headings `Geist, 'Segoe UI', Arial, sans-serif`; body `Geist, 'Segoe UI', Arial, sans-serif`; data `'Geist Mono', Consolas, monospace`.
- Shared .docx and .pptx files: set Segoe UI for headings and Arial for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Arial, or whatever Section L requires.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Ink on White | 18.7:1 | AAA | Body text |
| Ink on Porcelain | 17.0:1 | AAA | Body text |
| Violet on White | 6.7:1 | AA | Body text |
| White on Violet | 6.7:1 | AA | Body text |
| Light Violet on Ink | 9.1:1 | AAA | Body text |
| Graphite Gray on White | 6.5:1 | AA | Body text |

## Color vision

**Holds up.** Violet reads as blue to red-green colorblind viewers, but the mark still stands out against black and white.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Blue `#0072B2`
2. Orange `#E69F00` (label directly on light backgrounds)
3. Bluish Green `#009E73`
4. Vermillion `#D55E00`
5. Reddish Purple `#CC79A7`
6. Sky Blue `#56B4E9` (label directly on light backgrounds)
7. Yellow `#F0E442` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Violet `#5A3FD6` for the highlight and a 35% tint of Graphite Gray `#5B5E66` for the rest.

## Icons

1.5 stroke on a 24 px grid with rounded ends, in Ink. Tiles are ink squares that carry the violet dot.

- Line icons: 1.5 stroke, round ends, rounded joins, Ink `#121212`.
- Tiles: squares with a 10 px corner radius at 56 px in Ink `#121212`, icon in White `#FFFFFF`, Light Violet `#B8A9FF` dot at the top right.
- Export: `python3 scripts/export_icons.py --palette B3 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** No color band. Black badge at the top left. Every title ends with the violet period mark. Title 32 pt in Geist 700, Ink `#121212`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in Geist, Graphite Gray `#5B5E66`. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Graphite Gray `#5B5E66`.

**Title slide.** Background Ink `#121212`. Title in Geist 700, 36 to 40 pt, White `#FFFFFF`, ending in a Light Violet `#B8A9FF` period. Subtitle 18 to 20 pt in Geist, Light Violet `#B8A9FF`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background White `#FFFFFF`. Title 28 to 32 pt in Ink `#121212`. Body Geist 14 to 16 pt in Ink `#121212`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Violet `#5A3FD6`. Cards use the `#F4F4F2` fill, never an edge stripe.

**Website hero.** Background White `#FFFFFF`. Eyebrow 14 px uppercase in Graphite Gray `#5B5E66`. H1 60 px in Geist 700, Ink `#121212`, ending in the violet period. Lede 20 px in Graphite Gray `#5B5E66`. Button 48 px tall, 2 px radius, Ink `#121212` with a White `#FFFFFF` label. Text link in Violet `#5A3FD6`. Stat card: White `#FFFFFF` with a 1 px Graphite Gray `#5B5E66` border and numerals in Ink `#121212`.

**YouTube thumbnail (1280 x 720).** Field Ink `#121212`. Headline of four words or fewer in Geist 700, 140 to 180 px, White `#FFFFFF`. One accent word underlined in Light Violet `#B8A9FF`. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Ink `#121212` with the white badge (`assets/logo/badge-white.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Put the violet mark in the same place every time, like the period in "Shane Turner."
- Don't: Flood surfaces with violet.
- Don't: Use neon or glow effects. They push the look toward a generic AI startup.

## Scores (from the October 2026 research)

Defense and government credibility: 3 · Distinct from the primes: 4 · Distinct from Astrion: 4 · Technology and AI signal: 5 · Legibility and accessibility: 5 · Setup ease in Word, PowerPoint and web: 4 · Thumbnail strength: 4 · Total 29
