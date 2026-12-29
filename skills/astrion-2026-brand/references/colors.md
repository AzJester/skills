# Colors

Source: Astrion Brand Kit v1.0, `assets/tokens/astrion-color-tokens.json` and `assets/palette/astrion-palette.pdf` (identical to the astrion.us stylesheet). Light-surface values come from the kit's PowerPoint template. Use these values exactly.

## Palette

| Name | Hex | RGB | OKLCH | Role |
|---|---|---|---|---|
| Void | `#050607` | 5, 6, 7 | oklch(0.121 0.0039 245.47) | Default background for screens, covers and decks |
| Carbon | `#0B0D10` | 11, 13, 16 | oklch(0.1582 0.0072 258.37) | Alternate dark sections, cards, button fill |
| Gunmetal | `#171B22` | 23, 27, 34 | oklch(0.2212 0.015 261.62) | Raised panels, table header bands on dark, muted fills |
| Bone | `#EEEDE7` | 238, 237, 231 | oklch(0.9452 0.0081 98.88) | Primary text on dark |
| Steel | `#8A8F99` | 138, 143, 153 | oklch(0.6491 0.016 264.46) | Mono labels, metadata, neutral chart series (dark surfaces only) |
| Ion | `#23CEF0` | 35, 206, 240 | oklch(0.7856 0.1345 216.5) | The one cyan signal |
| Flare | `#E2FDFF` | 226, 253, 255 | oklch(0.9757 0.0288 205.5) | Hover text, the brightest point of an Ion glow |

Light-surface companions (from the PowerPoint template):

| Name | Hex | Role |
|---|---|---|
| Signal Light | `#F3F4F1` | Background for data, tables and print slides; callout fill in Word |
| Ink | `#111418` | Text on light surfaces |
| Ion Tint | `#E6F8FA` | Highlighted table row on light |
| Secondary on white | `#585A5D` | Ink at 70% on white: labels, captions, lead text |

The template's theme accent is `#38DBF0`, a slightly lighter cyan than Ion. Leave it alone inside the template. Everywhere else use Ion `#23CEF0`.

The website shows risk or error text in `#FF777B`. It is not a kit color: use it only for a genuine risk or failure state, on dark, with a text label that carries the meaning.

## Surfaces

| Surface | Background | Text | Use |
|---|---|---|---|
| Cinematic dark | Void with one strong image, scrimmed into Void where text sits | Bone | Covers, section openers, hero, social |
| Operational dark | Void, Carbon for alternating bands, Gunmetal for panels | Bone, body at 70% | Narrative pages and slides, web sections |
| Signal light | Signal Light (slides, web) or white (Word pages) | Ink, secondary at 70% | Data, charts, tables, print, anything read at length on paper |

Dark is the default for screens. Print-first documents use white pages with a dark cover.

## Contrast (WCAG ratios, computed)

| Pair | Ratio | Verdict |
|---|---|---|
| Bone on Void | 17.3 | All text |
| Bone on Gunmetal | 14.7 | All text |
| Bone 70% (`#A8A8A4`) on Void | 8.5 | Body copy |
| Steel on Void | 6.3 | Labels and small text |
| Ion on Void | 10.8 | Labels, numbers, links on dark |
| Void on Ion | 10.8 | Text on an Ion fill |
| Ink on Signal Light | about 17 | All text |
| Ink 70% on Signal Light | about 6.6 | Secondary text |
| Steel on white | 3.3 | Fails for body text; large or decorative only |
| Ion on white or Bone | 1.6 to 1.9 | Never as text. Rules, fills, bars and markers only |

## Opacity steps used on the site

Body text on dark: Bone 70%. Footer and nav links: Bone 75%. Button outline: Bone 45% (80% on hover). Hairlines: Bone 10%; table top rule Bone 15%. Button fill: Carbon 60% with an 8 px backdrop blur. Ion glow: Ion 55% as `box-shadow: 0 0 22px 3px`. Seam line: Ion 85% at the centre fading to transparent at both ends. Text selection: Ion 45% with Flare text.

## Gradients and effects

Only three are allowed:
1. The seam: `linear-gradient(90deg, transparent, Ion 85%, transparent)`, 1 px high.
2. The flare under a primary button: `linear-gradient(90deg, transparent, Flare, Ion, transparent)` with the Ion glow.
3. Scrims that fade an image into Void so text can sit on it.

No purple, no rainbow or multi-hue gradients, no drop shadows on text, no bevels.

## Charts and data

The template rule: "Use cyan for the decision-driving series. Keep context neutral, gridlines sparse, and the interpretation explicit."

- One series in Ion: the one that carries the decision. Everything else in Steel (on dark) or a mid gray such as `#9EA2A8` / Ink at 40% (on light).
- More than three series: label lines and bars directly, or use Steel at stepped opacities (100%, 60%, 35%). Do not add hues.
- A second highlight, only if the chart needs it: Flare on dark, Ion Tint fill on light.
- Gridlines: Bone 10% on dark, Ink 12% on light. No chart borders, no 3-D, no legends when direct labels fit.
- Put the conclusion in the title ("One signal should carry the decision") and the meaning beside the chart.

## Retired 2025 values

Do not use, and replace on sight: Force `#442C81`, Sky `#29AAE1`, Refraction `#1ED872`, Daylight `#4DD3F7`, Zenith `#9382F9`, Midnight `#222230`, Platinum `#DDDDDD`, Silver `#BDBDBD`, Supernova `#FFAF2E`, Twilight `#FC5442`, Water `#307EEF`, Alabaster `#F1E9DB`, and the old purple, sky and metal gradients.
