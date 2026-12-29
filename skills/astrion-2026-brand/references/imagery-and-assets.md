# Imagery and assets

Kit rules (from `assets/kit-guides/Astrion-Brand-Kit-Guide.pdf`):
- Use the outlined SVG or transparent PNG wordmark that suits the background.
- Keep supplied social and domain artwork at native dimensions. Do not crop or upscale.
- Choose text-free or labeled domain artwork intentionally.
- Replace presentation sample copy, data and dates before use.
- Review draft cards were excluded from the kit; do not recreate them.

General rules: never imply concept imagery is documentary proof (caption renders as concept when it matters), never use stock photos with other companies' marks, never place text on a busy area without a Void scrim, and never add filters, color casts or frames. The look is dark, cinematic, desaturated steel and water with one point of cyan light.

## Inventory (paths under `assets/`)

| Folder | Files | Size (px) | Use |
|---|---|---|---|
| `wordmark/` | `astrion-wordmark-light-outlined.svg`, `-light-transparent.png`; `-dark-outlined.svg`, `-dark-transparent.png` | PNG 1120 x 324 | Light art on dark, dark art on light |
| `hero/` | `astrion-hero-calm-pulse.mp4`, `-poster.jpg`, `-poster.webp` | 1920 x 1076, 8 s loop, 24 fps | Web hero, cinematic covers, deck openers. Uncrewed surface vessels off a rocky coast with a cyan beacon pulse |
| `imagery/` | `Coastal-trial` (1672 x 941), `Coastal-unit` (1448 x 1086), `Earth-observation` (1586 x 992), `Engineering-hangar` (1916 x 821), `Field-test-team` (1916 x 821), `Integration-lab` (1448 x 1086), all `-presentation-native.jpg` | as listed | Narrative + image slides, document figures, web sections. Daylight, documentary-style concept imagery |
| `domains/` | `Orbit`, `Atmosphere`, `Terrain`, `Maritime`, `Subsea`, `Cyber` `.jpg` (text-free) | 1122 x 1402 (4:5) | Domain cards and footprint slides |
| `social/` | `Engineer-the-Handoff`, `Prove-It-Under-Pressure`, `The-Field-Informs-the-Work` `.jpg` | 1122 x 1402 (4:5) | Finished social posts; reuse as supplied |
| `palette/` | `astrion-palette-1600x900.png`, `astrion-palette.pdf` | 1600 x 900 | Reference only |
| `presentation/` | Template PPTX, 19-page preview PDF, README | 16:9 | See `presentations.md` |
| `derived/` | `word-cover-letter-1700x2200.jpg` | Letter at 200 dpi | Word cover; hero poster scaled down (not cropped) and faded into Void |
| `templates/` | `astrion-page-starter.html` | | See `web-and-html.md` |
| `fonts/` | `desktop/` (kit TTFs), `web/` (full-axis WOFF2), `licenses/` | | See `typography.md` |
| `tokens/` | kit `astrion-color-tokens.json`, `astrion-web-tokens.css`; full `astrion-2026-tokens.css`, `.json` | | Colors and components |
| `kit-guides/` | Brand kit guide PDF, typography guide PDF, install notes, `asset-index.csv` (SHA-256 of every original file) | | Source of record |

Not bundled to keep the plugin small: the kit's six labeled domain cards (same art with the name added), the archived "wider headline" social versions, and the kit's own web Archivo files. They remain in the original brand kit zip.

## Domain cards

The labeled versions put the domain name in JetBrains Mono caps, wide tracking, Bone, small, at the bottom left, over a slight Void fade. To make a labeled card, set that label as live text over the text-free art (HTML, slide or document), not as a new flattened image. Order when showing all six: Orbit, Atmosphere, Terrain, Maritime, Subsea, Cyber.

## Social posts

The supplied family (4:5, 1122 x 1402): full-bleed dark cinematic image with one cyan light event, the spaced wordmark small at top left, and a two-line headline at bottom left in condensed Archivo display caps (800, about 78% width), Bone. The supplied posts end their headlines with a period; new posts do not. One line of copy at most beyond the headline; no logos, hashtags or URLs on the image.

To make a new post in the same family:
1. Start from text-free kit art (a domain image, a native image or the hero poster). If the art must be cropped to 4:5, crop only kit imagery that is not a finished social or domain asset, and never upscale. If no kit image fits, say so and ask for approved imagery rather than generating a lookalike.
2. Lay it out in HTML with the bundled web fonts (`astrion-2026-tokens.css`, `.display` for the headline, the light wordmark SVG), add a Void scrim behind the headline, and render to PNG at the native size with Playwright.
3. Headline: two to five words, a command or a verdict ("Engineer the handoff"), no closing period. Run it past `voice-and-messaging.md`.

## Picking imagery

| Need | Use |
|---|---|
| Opening impact, maritime, autonomy | Hero poster or loop |
| Space, Earth observation | `Earth-observation`, `domains/Orbit.jpg` |
| Test, field work, people | `Field-test-team`, `Coastal-trial` |
| Engineering, integration, labs | `Integration-lab`, `Engineering-hangar` |
| Infrastructure, deployed gear | `Coastal-unit` |
| Abstract cyber or data | `domains/Cyber.jpg` |

Generated images: only when the user asks, styled to match (dark, desaturated, one cyan light source, no text, no insignia or real unit markings), labeled as concept, and never presented as documentary.
