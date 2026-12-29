# A1 Flag Officer

Traditional authority. Set A, Defense-informed. Status: Candidate.

A senior officer's briefing book: deep ink navy, a serif headline and a single brick-red rule.

- Informed by: The blue-led primes (Lockheed Martin, Northrop Grumman) and the trust navy carries with government buyers.
- How it differs: A darker, grayer navy than corporate blue, a serif instead of a sans wordmark, and brick instead of red-on-blue patriotism.
- Distinct from Astrion: Low to moderate. The navy sits near Astrion's older #1F2537. Brick, the serif and warm paper keep it apart. Never add gold or copper.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary | Ink Navy | `#14294B` | 20 41 75 | 73 45 0 71 | 2767 C |
| Secondary | Steel | `#4F6479` | 79 100 121 | 35 17 0 53 | 7545 C |
| Accent | Brick | `#A63A24` | 166 58 36 | 0 65 78 35 | 7580 C |
| Accent on dark | Sky Steel | `#9DB4C9` | 157 180 201 | 22 10 0 21 | 5435 C |
| Text | Charcoal | `#1B1F24` | 27 31 36 | 25 14 0 86 | 433 C |
| Background | Paper | `#F8F6F1` | 248 246 241 | 0 1 3 3 | Paper stock |
| Mid-gray (text-safe) | Slate Gray | `#5E6573` | 94 101 115 | 18 12 0 55 | Cool Gray 10 C |
| Light gray | Mist | `#D4D7DC` | 212 215 220 | 4 2 0 14 | Cool Gray 2 C |
| Dark background | Night Navy | `#0E1A2E` | 14 26 46 | 70 43 0 82 | 5395 C |

Card and section fill: `#EAEAE9` (the light gray at 40% over the background).

Proportions: 60% Paper, 25% Ink Navy + Charcoal, 10% Steel + grays, 5% Brick.

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | Paper `#F8F6F1` |
| Body text | Charcoal `#1B1F24` |
| Primary (headings, dark bands, links) | Ink Navy `#14294B` |
| Secondary (sub-headings, labels) | Steel `#4F6479` |
| Accent (rules, key figures, one highlight) | Brick `#A63A24` |
| Accent as text on light | Brick `#A63A24` |
| Accent on dark | Sky Steel `#9DB4C9` |
| Mid-gray text (captions, footers) | Slate Gray `#5E6573` |
| Light gray (rules, borders) | Mist `#D4D7DC` |
| Dark background | Night Navy `#0E1A2E` |
| Text on dark | Paper `#F8F6F1` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings | Source Serif 4 | 600, 700 | Georgia | SIL OFL, free |
| Body | Source Sans 3 | 400, 600 | Calibri (Arial for formal) | SIL OFL, free |
| Data | Source Code Pro | 400, 500 | Consolas | SIL OFL, free |

- Google Fonts families to install: Source Serif 4, Source Sans 3, Source Code Pro.
- CSS stacks: headings `'Source Serif 4', Georgia, serif`; body `'Source Sans 3', Calibri, Arial, sans-serif`; data `'Source Code Pro', Consolas, monospace`.
- Shared .docx and .pptx files: set Georgia for headings and Calibri for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Times New Roman, or whatever Section L requires.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Charcoal on Paper | 15.3:1 | AAA | Body text |
| Ink Navy on Paper | 13.4:1 | AAA | Body text |
| White on Ink Navy | 14.5:1 | AAA | Body text |
| Brick on Paper | 6.0:1 | AA | Body text |
| White on Brick | 6.5:1 | AA | Body text |
| Steel on Paper | 5.7:1 | AA | Body text |
| Slate Gray on Paper | 5.4:1 | AA | Body text |
| Paper on Night Navy | 16.1:1 | AAA | Body text |
| Sky Steel on Night Navy | 8.1:1 | AAA | Body text |

## Color vision

**Holds up.** Navy, Steel and Brick stay distinct for every type. In black-and-white print, Steel and Brick turn the same gray, so never let those two mark different things.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Blue `#4477AA`
2. Green `#228833`
3. Red `#EE6677` (label directly on light backgrounds)
4. Yellow `#CCBB44` (label directly on light backgrounds)
5. Cyan `#66CCEE` (label directly on light backgrounds)
6. Purple `#AA3377`
7. Gray `#BBBBBB` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Ink Navy `#14294B` for the highlight and a 35% tint of Slate Gray `#5E6573` for the rest.

## Icons

1.75 stroke on a 24 px grid with rounded ends, in Ink Navy. Tiles are navy circles.

- Line icons: 1.75 stroke, round ends, rounded joins, Ink Navy `#14294B`.
- Tiles: circles in Ink Navy `#14294B`, icon in White `#FFFFFF`.
- Export: `python3 scripts/export_icons.py --palette A1 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** Top band, 2.25 in deep, in Ink Navy `#14294B`. Place the white badge in the band, 1 in across, on the 0.75 in left margin. Kicker "WHITE PAPER" in Brick `#A63A24`, small caps tracked 0.14 em. Title 32 pt in Source Serif 4 700, Charcoal `#1B1F24`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in Source Sans 3, Slate Gray `#5E6573`. A 4 pt rule, 1.5 in long, in Brick `#A63A24`, above the author line. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Slate Gray `#5E6573`.

**Title slide.** Background Night Navy `#0E1A2E`. Title in Source Serif 4 700, 36 to 40 pt, Paper `#F8F6F1`. Subtitle 18 to 20 pt in Source Sans 3, Sky Steel `#9DB4C9`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background Paper `#F8F6F1`. Title 28 to 32 pt in Ink Navy `#14294B`. Body Source Sans 3 14 to 16 pt in Charcoal `#1B1F24`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Ink Navy `#14294B`. Cards use the `#EAEAE9` fill, never an edge stripe.

**Website hero.** Background Paper `#F8F6F1`. Eyebrow 14 px uppercase in Brick `#A63A24`. H1 60 px in Source Serif 4 700, Ink Navy `#14294B`. Lede 20 px in Slate Gray `#5E6573`. Button 48 px tall, 2 px radius, Ink Navy `#14294B` with a White `#FFFFFF` label. Text link in Steel `#4F6479`. Stat card: Paper `#F8F6F1` with a 1 px Slate Gray `#5E6573` border and numerals in Ink Navy `#14294B`.

**YouTube thumbnail (1280 x 720).** Field Ink Navy `#14294B`. Headline of four words or fewer in Source Serif 4 700, 140 to 180 px, White `#FFFFFF`. One accent word in Sky Steel `#9DB4C9`. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Ink Navy `#14294B` with the white badge (`assets/logo/badge-white.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Use Brick for one rule, one key number or one call to action per page.
- Do: Keep headings in navy.
- Don't: Put Brick and navy in equal areas. It reads as a flag.
- Don't: Add gold.

## Scores (from the October 2026 research)

Defense and government credibility: 5 · Distinct from the primes: 3 · Distinct from Astrion: 3 · Technology and AI signal: 2 · Legibility and accessibility: 5 · Setup ease in Word, PowerPoint and web: 5 · Thumbnail strength: 3 · Total 26
