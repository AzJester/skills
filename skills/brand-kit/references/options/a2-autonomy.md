# A2 Autonomy

Modern defense tech. Set A, Defense-informed. Status: Candidate.

The look of the venture-backed entrants (graphite, white, a tight grotesk) broken by one safety-orange signal.

- Informed by: Anduril's black-and-white minimalism and Palantir's high-contrast restraint.
- How it differs: A deliberate orange accent where they use none, and Inter instead of Helvetica Now or Alliance.
- Distinct from Astrion: Moderate. A dark-first, flat, single-accent system is structurally close to Astrion's 2026 direction. Lead with white, never use cyan, and avoid heavy all-caps headlines. Skip this option if you want zero overlap.
- Watch out: The research recommends dropping this option because of the Astrion resemblance.

## Palette

| Role | Name | HEX | RGB | CMYK | Pantone (nearest) |
|---|---|---|---|---|---|
| Primary + text | Graphite | `#1D2024` | 29 32 36 | 19 11 0 86 | Black 6 C |
| Secondary (non-text) | Concrete | `#8A8F96` | 138 143 150 | 8 5 0 41 | Cool Gray 8 C |
| Accent | Signal Orange | `#E4570E` | 228 87 14 | 0 62 94 11 | 1665 C |
| Accent text | Burnt Signal | `#B4430A` | 180 67 10 | 0 63 94 29 | Screen only (print 1665 C) |
| Background | White | `#FFFFFF` | 255 255 255 | 0 0 0 0 | Paper |
| Surface | Fog | `#F1F2F3` | 241 242 243 | 1 0 0 5 | Cool Gray 1 C tint |
| Mid-gray (text-safe) | Slate Gray | `#5E6573` | 94 101 115 | 18 12 0 55 | Cool Gray 10 C |
| Dark background | Carbon Black | `#111315` | 17 19 21 | 19 10 0 92 | Black 6 C |

Card and section fill: `#F1F2F3`.

Proportions: 70% White + Fog, 22% Graphite, 6% Grays, 2% Signal Orange.

## Role map

Use these roles in every format. `scripts/tokens.json` holds the same values for scripts.

| Role | Color |
|---|---|
| Background | White `#FFFFFF` |
| Body text | Graphite `#1D2024` |
| Primary (headings, dark bands, links) | Graphite `#1D2024` |
| Secondary (sub-headings, labels) | Concrete `#8A8F96` |
| Accent (rules, key figures, one highlight) | Signal Orange `#E4570E` |
| Accent as text on light | Burnt Signal `#B4430A` |
| Accent on dark | Signal Orange `#E4570E` |
| Mid-gray text (captions, footers) | Slate Gray `#5E6573` |
| Light gray (rules, borders) | Concrete `#8A8F96` |
| Dark background | Carbon Black `#111315` |
| Text on dark | White `#FFFFFF` |

## Type

| Role | Brand font | Weights | Office-safe fallback | License |
|---|---|---|---|---|
| Headings | Inter | 700, tracked -1% | Arial (Aptos for Microsoft 365 readers) | SIL OFL, free |
| Body | Inter | 400, 500 | Arial | SIL OFL, free |
| Data | IBM Plex Mono | 500 | Consolas | SIL OFL, free |

- Google Fonts families to install: Inter, IBM Plex Mono.
- CSS stacks: headings `Inter, Arial, sans-serif`; body `Inter, Arial, sans-serif`; data `'IBM Plex Mono', Consolas, monospace`.
- Shared .docx and .pptx files: set Arial for headings and Arial for body unless the file ships as PDF or the reader has the brand fonts.
- Formal submissions: switch to Arial, or whatever Section L requires.
- Headings track at -0.01em.

## Contrast (WCAG 2.x, calculated from HEX)

| Pair | Ratio | Grade | Use for |
|---|---|---|---|
| Graphite on White | 16.4:1 | AAA | Body text |
| Graphite on Fog | 14.6:1 | AAA | Body text |
| Signal Orange on White | 3.7:1 | Large + UI only | Large text and UI only |
| Burnt Signal on White | 5.6:1 | AA | Body text |
| Carbon Black on Signal Orange | 5.0:1 | AA | Body text |
| Signal Orange on Carbon Black | 5.0:1 | AA | Body text |
| White on Carbon Black | 18.6:1 | AAA | Body text |
| Slate Gray on White | 5.9:1 | AA | Body text |
| Concrete on White | 3.3:1 | Large + UI only | Large text and UI only |

## Color vision

**Watch.** For red-blind viewers, orange on Carbon Black drops from 5.0:1 to 3.8:1. Keep orange text and button labels bold, at 14 pt or larger.

Checked at full strength for red-blind (protanopia), green-blind (deuteranopia) and blue-blind (tritanopia) vision and in grayscale, with the Machado, Oliveira and Fernandes (2009) model. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Chart colors, in order

1. Blue `#0072B2`
2. Orange `#E69F00` (label directly on light backgrounds)
3. Bluish Green `#009E73`
4. Vermillion `#D55E00`
5. Reddish Purple `#CC79A7`
6. Sky Blue `#56B4E9` (label directly on light backgrounds)
7. Yellow `#F0E442` (label directly on light backgrounds)

Assign series in this order every time. For single-series "highlight one" charts, use Signal Orange `#E4570E` for the highlight and a 35% tint of Slate Gray `#5E6573` for the rest.

## Icons

2 stroke on a 24 px grid with square-cut ends, in Graphite. Tiles are sharp Carbon Black squares with orange icons.

- Line icons: 2 stroke, square ends, mitered joins, Graphite `#1D2024`.
- Tiles: squares with a 0 px corner radius at 56 px in Carbon Black `#111315`, icon in Signal Orange `#E4570E`.
- Export: `python3 scripts/export_icons.py --palette A2 --style line` (or `--style tile`).

## Recipes

**Word cover (US Letter).** Top band, 2.25 in deep, in Graphite `#1D2024`. Place the white badge in the band, 1 in across, on the 0.75 in left margin. Kicker "WHITE PAPER" in Burnt Signal `#B4430A`, small caps tracked 0.14 em. Title 32 pt in Inter 700, Graphite `#1D2024`, starting 3.5 in down, 5.5 in wide. Subtitle 14 pt in Inter, Slate Gray `#5E6573`. A 4 pt rule, 1.5 in long, in Signal Orange `#E4570E`, above the author line. Author line "Shane Turner, DBA | S&L Milestone Solutions" at 11 pt. Footer "st-dba.com" at 9 pt in Slate Gray `#5E6573`.

**Title slide.** Background Carbon Black `#111315`. Title in Inter 700, 36 to 40 pt, White `#FFFFFF`. Subtitle 18 to 20 pt in Inter, Concrete `#8A8F96`. Name and date at 12 pt in the same color. White badge at the lower right, 0.6 in across. No accent bars or stripes.

**Content slide.** Background White `#FFFFFF`. Title 28 to 32 pt in Graphite `#1D2024`. Body Inter 14 to 16 pt in Graphite `#1D2024`. One visual per slide (chart, stat, icon tile or image). Stat numerals 54 to 72 pt in Signal Orange `#E4570E`. Cards use the `#F1F2F3` fill, never an edge stripe.

**Website hero.** Background White `#FFFFFF`. Eyebrow 14 px uppercase in Burnt Signal `#B4430A`. H1 60 px in Inter 700, Graphite `#1D2024`. Lede 20 px in Slate Gray `#5E6573`. Button 48 px tall, 2 px radius, Signal Orange `#E4570E` with a Carbon Black `#111315` label. Text link in Graphite `#1D2024`. Stat card: White `#FFFFFF` with a 1 px Slate Gray `#5E6573` border and numerals in Graphite `#1D2024`.

**YouTube thumbnail (1280 x 720).** Field Carbon Black `#111315`. Headline of four words or fewer in Inter 800, 140 to 180 px, White `#FFFFFF`. One accent word in Signal Orange `#E4570E`. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp. Check it at 168 x 94 px before publishing.

**Channel avatar and favicon.** Field Carbon Black `#111315` with the white badge (`assets/logo/badge-white.png`) centered at 66% of the diameter (25% clear space). Never below 32 px. Export favicons at 32, 48, 180 and 512 px from the badge file; do not draw a simplified mark.

## Rules

- Do: Use orange for one thing per screen: a status dot, a key metric or a button.
- Don't: Set body text in Signal Orange on white. Use Burnt Signal.
- Don't: Put white text on orange buttons. Use Carbon Black.

## Scores (from the October 2026 research)

Defense and government credibility: 3 · Distinct from the primes: 4 · Distinct from Astrion: 2 · Technology and AI signal: 5 · Legibility and accessibility: 4 · Setup ease in Word, PowerPoint and web: 5 · Thumbnail strength: 5 · Total 28
