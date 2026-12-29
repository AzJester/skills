# C1 Amber Field

A3 with amber video art. Set C, Variation on A3. Status: Variation (estimated scores).

Test Range for documents, slides and the website, with a full field of Range Amber on every thumbnail and channel graphic. The accent A3 already owns becomes what people spot in a feed.

- Informed by: B1's full-field ownership of one color, applied to the amber A3 already has.
- How it differs: Same palette and type as A3. Only video art changes, so the brand never splits in two.
- Distinct from Astrion: Low. No near-black plus cyan, no navy plus copper, IBM Plex instead of Archivo or JetBrains Mono, and light-first layouts.
- Watch out: Amber in large fields can read as caution or construction signage. Keep the full field to video art.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary | Gunmetal | `#2F3E46` | 47 62 70 | 33 11 0 73 | 7546 C |
| Secondary | Instrument Blue | `#3A6EA5` | 58 110 165 | 65 33 0 35 | 7683 C |
| Accent | Range Amber | `#F2A900` | 242 169 0 | 0 30 100 5 | 130 C |
| Accent text | Amber Text | `#8A5A00` | 138 90 0 | 0 35 100 46 | Screen only (print 130 C) |
| Text | Ink | `#1E2529` | 30 37 41 | 27 10 0 84 | 433 C |
| Background | Clean Room | `#F5F7F8` | 245 247 248 | 1 0 0 3 | Paper |
| Mid-gray (text-safe) | Gauge Gray | `#5D6B73` | 93 107 115 | 19 7 0 55 | 431 C |
| Light gray | Grid | `#CBD2D6` | 203 210 214 | 5 2 0 16 | 7541 C |
| Dark background | Night Range | `#161D21` | 22 29 33 | 33 12 0 87 | Black 6 C |

Card and section fill: `#E4E8EA` (the light gray at 40% over the background).

Proportions: 60% Clean Room, 25% Gunmetal + Ink, 10% Instrument Blue, 5% Range Amber.

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | Clean Room `#F5F7F8` |
| Body text | Ink `#1E2529` |
| Primary (headings, dark bands, links) | Gunmetal `#2F3E46` |
| Secondary (sub-headings, labels) | Instrument Blue `#3A6EA5` |
| Accent (rules, key figures, one highlight) | Range Amber `#F2A900` |
| Accent as text on light | Amber Text `#8A5A00` |
| Accent on dark | Range Amber `#F2A900` |
| Mid-gray text (captions, footers) | Gauge Gray `#5D6B73` |
| Light gray (rules, borders) | Grid `#CBD2D6` |
| Dark background | Night Range `#161D21` |
| Text on dark | Clean Room `#F5F7F8` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings | IBM Plex Sans | 600 (slides 700) | Arial | SIL OFL, free |
| Body | IBM Plex Sans | 400, 500 | Arial (Calibri works) | SIL OFL, free |
| Tables | IBM Plex Sans Condensed | 400, 500 | Arial Narrow | SIL OFL, free |
| Data | IBM Plex Mono | 400, 500 | Consolas | SIL OFL, free |

- Google Fonts families to install: IBM Plex Sans, IBM Plex Mono, IBM Plex Sans Condensed.
- CSS stacks: headings `'IBM Plex Sans', Arial, sans-serif`; body `'IBM Plex Sans', Arial, sans-serif`; data `'IBM Plex Mono', Consolas, monospace`; tables `'IBM Plex Sans Condensed', 'Arial Narrow', sans-serif`.
- Shared .docx and .pptx files: set Arial for headings and Arial for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Arial, or whatever Section L requires.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Ink on Clean Room | 14.5:1 | AAA | Body text |
| Gunmetal on Clean Room | 10.3:1 | AAA | Body text |
| White on Gunmetal | 11.1:1 | AAA | Body text |
| Instrument Blue on Clean Room | 4.9:1 | AA | Body text |
| White on Instrument Blue | 5.3:1 | AA | Body text |
| Amber Text on Clean Room | 5.5:1 | AA | Body text |
| Gauge Gray on Clean Room | 5.1:1 | AA | Body text |
| Range Amber on Night Range | 8.5:1 | AAA | Body text |
| Night Range on Range Amber | 8.5:1 | AAA | Body text |
| Clean Room on Night Range | 15.9:1 | AAA | Body text |
| Range Amber on Clean Room | 1.9:1 | Fail | Decoration only |
| White on Range Amber | 2.0:1 | Fail | Decoration only |

## Color vision

**Holds up.** Same colors as A3. The reversed-out highlight block works for every type because it relies on shape as well as color.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Blue `#0072B2`
2. Orange `#E69F00` (label directly on light backgrounds)
3. Bluish Green `#009E73`
4. Vermillion `#D55E00`
5. Sky Blue `#56B4E9` (label directly on light backgrounds)
6. Reddish Purple `#CC79A7` (label directly on light backgrounds)
7. Yellow `#F0E442` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Instrument Blue `#3A6EA5` for the highlight and a 35% tint of Gauge Gray `#5D6B73` for the rest.

## Icons

1.5 stroke on a 24 px grid with square-cut ends, in Gunmetal. Tiles are amber squares with Night Range icons, matching the video art.

- Line icons: 1.5 stroke, square ends, mitered joins, Gunmetal `#2F3E46`.
- Tiles: squares with a 3 px corner radius at 56 px in Range Amber `#F2A900`, icon in Night Range `#161D21`.
- Export: `python3 scripts/export_icons.py --palette C1 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** Top band, 2.25 in deep, in Gunmetal `#2F3E46`. Place the white badge in the band, 1 in across, on the 0.75 in left margin. Kicker "WHITE PAPER" in Amber Text `#8A5A00`, small caps tracked 0.14 em. Title 32 pt in IBM Plex Sans 600, Ink `#1E2529`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in IBM Plex Sans, Gauge Gray `#5D6B73`. A 4 pt rule, 1.5 in long, in Range Amber `#F2A900`, above the author line. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Gauge Gray `#5D6B73`.

**Title slide.** Background Night Range `#161D21`. Title in IBM Plex Sans 700, 36 to 40 pt, Clean Room `#F5F7F8`. Subtitle 18 to 20 pt in IBM Plex Sans, Grid `#CBD2D6`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background Clean Room `#F5F7F8`. Title 28 to 32 pt in Gunmetal `#2F3E46`. Body IBM Plex Sans 14 to 16 pt in Ink `#1E2529`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Instrument Blue `#3A6EA5`. Cards use the `#E4E8EA` fill, never an edge stripe.

**Website hero.** Background Clean Room `#F5F7F8`. Eyebrow 14 px uppercase in Instrument Blue `#3A6EA5` set in IBM Plex Mono. H1 60 px in IBM Plex Sans 600, Gunmetal `#2F3E46`. Lede 20 px in Gauge Gray `#5D6B73`. Button 48 px tall, 2 px radius, Gunmetal `#2F3E46` with a White `#FFFFFF` label. Text link in Instrument Blue `#3A6EA5`. Stat card: Night Range `#161D21` with numerals in IBM Plex Mono, Range Amber `#F2A900`.

**YouTube thumbnail (1280 x 720).** Field Range Amber `#F2A900`. Headline of four words or fewer in IBM Plex Sans 700, 140 to 180 px, Night Range `#161D21`. One accent word in Range Amber `#F2A900` reversed out of a Night Range `#161D21` block. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Range Amber `#F2A900` with the black badge (`assets/logo/badge-black.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Use the amber field only for video: thumbnails, the channel banner and end screens.
- Do: Set thumbnail text in Night Range. It passes AAA on amber.
- Don't: Put white text on amber. It fails at 2.0:1.
- Don't: Carry the amber field into documents or slides. There it stays a 5% accent.

## Scores (estimated, not research ratings)

Defense and government credibility: 5 · Distinct from the primes: 4 · Distinct from Astrion: 5 · Technology and AI signal: 4 · Legibility and accessibility: 5 · Setup ease in Word, PowerPoint and web: 5 · Thumbnail strength: 5 · Total 33
