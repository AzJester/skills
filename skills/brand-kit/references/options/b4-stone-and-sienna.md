# B4 Stone and Sienna

Premium advisory. Set B, Cross-industry. Status: Candidate.

Quiet luxury: warm stone, espresso and a sienna accent, with a high-contrast display serif.

- Informed by: Premium houses and luxury automotive, where color is warm and sparse and type carries the prestige.
- How it differs: The furthest of the eight from any contractor.
- Distinct from Astrion: None. Nothing here resembles Astrion.
- Watch out: Can read as boutique to an acquisition audience. Better for a book, keynote or premium course than a capture briefing.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary + text + dark | Espresso | `#3A2E26` | 58 46 38 | 0 21 34 77 | Black 4 C |
| Secondary | Slate Blue | `#44576D` | 68 87 109 | 38 20 0 57 | 7545 C |
| Accent | Sienna | `#A5512A` | 165 81 42 | 0 51 75 35 | 7586 C |
| Accent on dark | Pale Sienna | `#E0A07E` | 224 160 126 | 0 29 44 12 | 7577 C (verify) |
| Background | Stone | `#EFEBE4` | 239 235 228 | 0 2 5 6 | Warm white stock |
| Mid-gray (text-safe) | Taupe | `#6B625A` | 107 98 90 | 0 8 16 58 | Warm Gray 10 C |
| Light gray | Limestone | `#DAD8D1` | 218 216 209 | 0 1 4 15 | Warm Gray 1 C |

Card and section fill: `#E7E3DC` (the light gray at 40% over the background).

Proportions: 65% Stone, 25% Espresso, 7% Slate Blue, 3% Sienna.

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | Stone `#EFEBE4` |
| Body text | Espresso `#3A2E26` |
| Primary (headings, dark bands, links) | Espresso `#3A2E26` |
| Secondary (sub-headings, labels) | Slate Blue `#44576D` |
| Accent (rules, key figures, one highlight) | Sienna `#A5512A` |
| Accent as text on light | Sienna `#A5512A` |
| Accent on dark | Pale Sienna `#E0A07E` |
| Mid-gray text (captions, footers) | Taupe `#6B625A` |
| Light gray (rules, borders) | Limestone `#DAD8D1` |
| Dark background | Espresso `#3A2E26` |
| Text on dark | Stone `#EFEBE4` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings (20pt and up) | Playfair Display | 600, 700 | Georgia | SIL OFL, free |
| Body | Libre Franklin | 400, 600 | Arial | SIL OFL, free |
| Data | IBM Plex Mono | 400 | Consolas | SIL OFL, free |

- Google Fonts families to install: Playfair Display, Libre Franklin, IBM Plex Mono.
- CSS stacks: headings `'Playfair Display', Georgia, serif`; body `'Libre Franklin', Arial, sans-serif`; data `'IBM Plex Mono', Consolas, monospace`.
- Shared .docx and .pptx files: set Georgia for headings and Arial for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Times New Roman, or whatever Section L requires.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Espresso on Stone | 11.1:1 | AAA | Body text |
| Slate Blue on Stone | 6.2:1 | AA | Body text |
| Sienna on Stone | 4.6:1 | AA | Body text |
| White on Sienna | 5.5:1 | AA | Body text |
| Taupe on Stone | 5.0:1 | AA | Body text |
| Stone on Espresso | 11.1:1 | AAA | Body text |
| Pale Sienna on Espresso | 5.9:1 | AA | Body text |

## Color vision

**Watch.** Sienna text drops from 4.6:1 to 4.2:1 for green-blind viewers, under AA. Use Sienna for rules and large text only.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Blue `#4477AA`
2. Red `#EE6677` (label directly on light backgrounds)
3. Green `#228833`
4. Yellow `#CCBB44` (label directly on light backgrounds)
5. Cyan `#66CCEE` (label directly on light backgrounds)
6. Purple `#AA3377`
7. Gray `#BBBBBB` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Slate Blue `#44576D` for the highlight and a 35% tint of Taupe `#6B625A` for the rest.

## Icons

1.25 stroke on a 24 px grid with rounded ends, in Espresso. Tiles are espresso circles.

- Line icons: 1.25 stroke, round ends, rounded joins, Espresso `#3A2E26`.
- Tiles: circles in Espresso `#3A2E26`, icon in Stone `#EFEBE4`.
- Export: `python3 scripts/export_icons.py --palette B4 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** No color band. Black badge at the top left. Kicker "WHITE PAPER" in Sienna `#A5512A`, small caps tracked 0.14 em. Title 40 pt in Playfair Display 700, Espresso `#3A2E26`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in Libre Franklin, Taupe `#6B625A`. A 4 pt rule, 1.5 in long, in Sienna `#A5512A`, above the author line. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Taupe `#6B625A`.

**Title slide.** Background Espresso `#3A2E26`. Title in Playfair Display 700, 36 to 40 pt, Stone `#EFEBE4`. Subtitle 18 to 20 pt in Libre Franklin, Pale Sienna `#E0A07E`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background Stone `#EFEBE4`. Title 28 to 32 pt in Espresso `#3A2E26`. Body Libre Franklin 14 to 16 pt in Espresso `#3A2E26`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Slate Blue `#44576D`. Cards use the `#E7E3DC` fill, never an edge stripe.

**Website hero.** Background Stone `#EFEBE4`. Eyebrow 14 px uppercase in Sienna `#A5512A`. H1 60 px in Playfair Display 700, Espresso `#3A2E26`. Lede 20 px in Taupe `#6B625A`. Button 48 px tall, 2 px radius, Espresso `#3A2E26` with a Stone `#EFEBE4` label. Text link in Slate Blue `#44576D`. Stat card: Stone `#EFEBE4` with a 1 px Taupe `#6B625A` border and numerals in Espresso `#3A2E26`.

**YouTube thumbnail (1280 x 720).** Field Espresso `#3A2E26`. Headline of four words or fewer in Playfair Display 700, 140 to 180 px, Stone `#EFEBE4`. One accent word in Pale Sienna `#E0A07E`. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Espresso `#3A2E26` with the white badge (`assets/logo/badge-white.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Let type carry the prestige. Keep Sienna to rules and one highlight.
- Don't: Set Sienna text smaller than 12pt. At 4.6:1 it passes AA with little margin.
- Don't: Add gold.

## Scores (from the October 2026 research)

Defense and government credibility: 2 · Distinct from the primes: 5 · Distinct from Astrion: 5 · Technology and AI signal: 1 · Legibility and accessibility: 4 · Setup ease in Word, PowerPoint and web: 4 · Thumbnail strength: 2 · Total 23
