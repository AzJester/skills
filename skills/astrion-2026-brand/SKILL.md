---
name: astrion-2026-brand
description: Applies the 2026 Astrion brand (Void/Carbon/Bone palette with a single Ion cyan signal, Archivo + Space Grotesk + JetBrains Mono, the spaced ASTRION wordmark) to anything that carries the Astrion name. Use when the user asks for Astrion branding, Astrion styling, an Astrion deck, PowerPoint, document, white paper, one-pager, web page, social post, domain card or graphic, or asks for Astrion colors, fonts, logo, imagery, tagline or brand voice. Supersedes the 2025 Force-purple/Sky-blue Obvia standards.
---

# Astrion 2026 brand

The source of record is the Astrion Brand Kit v1.0 (2026-10-01) bundled in `assets/`, which matches the live astrion.us site. Never use the 2025 standards (Force #442C81, Sky #29AAE1, Obvia, Verdana, the "EDGE: Engineering Delivered, Guaranteed Excellence" line). If an older Astrion skill or memory says otherwise, this skill wins.

All paths below are relative to this skill's base directory.

## Start every job here

1. Name the output: web/HTML, Word, PowerPoint or Slides, social or domain graphic, or plain copy.
2. Read the matching reference before building. Read `references/colors.md` and `references/typography.md` for any visual output, and `references/voice-and-messaging.md` whenever writing copy.
3. Gather content first, then build with the helpers listed below.
4. Before delivering, run the checker in the `brand-check` skill on the finished file.

| Output | Read | Build with |
|---|---|---|
| Web page, HTML artifact, dashboard, email HTML | `references/web-and-html.md` | `assets/tokens/astrion-2026-tokens.css`, `assets/templates/astrion-page-starter.html`, `scripts/embed_fonts.py` |
| Word document, report, white paper, memo, PDF | `references/word-documents.md` | `scripts/astrion_docx.js` (docx npm package) |
| PowerPoint (.pptx) | `references/presentations.md` | `assets/presentation/Astrion_Edge_PowerPoint_Template.pptx` with the pptx skill's template workflow |
| Deck in the Slides artifact type | `references/presentations.md` | Slides type, styled with the tokens here |
| Social graphic, domain card, poster, image | `references/imagery-and-assets.md` | Supplied artwork first; HTML render or Pillow only for new layouts |
| Copy only (post, bio, boilerplate, headline) | `references/voice-and-messaging.md` | |

## The identity in one screen

**Palette** (kit names, exact values):

| Name | Hex | Use |
|---|---|---|
| Void | `#050607` | Default background |
| Carbon | `#0B0D10` | Alternate dark sections, cards, button fill |
| Gunmetal | `#171B22` | Raised panels, bands |
| Bone | `#EEEDE7` | Text on dark |
| Steel | `#8A8F99` | Mono labels, metadata, neutral data (on dark only) |
| Ion | `#23CEF0` | The one cyan signal |
| Flare | `#E2FDFF` | Hover text, the hot core of a glow |

Light surfaces (data, tables, print) use Signal Light `#F3F4F1` with Ink `#111418` text and Ion Tint `#E6F8FA` for a highlighted row. Word pages are white with Ink text.

**Three surfaces.** Cinematic dark (Void plus one strong image) for impact. Operational dark (Void or Carbon) for narrative. Signal light for data and print. Dark is the default.

**One cyan signal.** Ion marks meaning: the active state, the critical path, the decision-driving series, the recommended option, the seam. Never decorate with it, never use it for body text, and never use it as text on a light surface (1.6 to 1.9:1 contrast).

**The seam.** The brand's one graphic device: a thin horizontal Ion line that fades out at both ends, sometimes with a soft glow below. Use it under a cover title, beneath a primary button, or at one major break. Not between every section.

**Type.** Archivo for display and body. JetBrains Mono for labels, metadata, buttons and navigation, always uppercase with wide tracking. Space Grotesk only for the typed web wordmark.
- Web and rendered images: display headlines are Archivo 800 at 78% width, uppercase, leading 0.92 (the site and the supplied social posts).
- Office: Archivo Bold uppercase at normal width for titles, Archivo Regular for body, JetBrains Mono for labels. The condensed cut is not available in Word or PowerPoint; do not fake it with character spacing.

**Wordmark.** ASTRION in Space Grotesk 400, uppercase, 0.32em tracking. In files, place the official art from `assets/wordmark/`: `astrion-wordmark-light-*` on dark, `astrion-wordmark-dark-*` on light. Never retype it in another font, recolor it, add effects, or lock it up with other marks.

## Non-negotiables

- Use only the palette above. No gradients other than the seam, scrims that fade imagery into Void, and the Ion glow.
- One claim per slide or section, one focal point (an image, a metric, a chart or a system view), one cyan signal.
- Headlines state the conclusion. Body copy is short, concrete and active. No em dashes. No hype ("world-class", "best-in-class", "cutting-edge", "revolutionary").
- No period at the end of a title, heading, subtitle, slide title, cover line, card label or social headline. A period between two short clauses inside a title stays ("Change the technology. Preserve the mission"). Body sentences keep their periods. The template's sample titles end in periods; drop them when reusing a layout.
- Say "uncrewed", not "unmanned". Spell out an acronym on first use.
- Keep supplied social and domain artwork at native dimensions: no cropping, no upscaling. Never present concept imagery as documentary proof; caption it as concept when it matters.
- Replace every sample figure, date and narrative from the template (including "5,500 embedded engineers" and the August 2026 date) with approved current information, or mark it for the author to confirm.
- Never invent CUI or classification markings. For CUI or classified material, tell the user to use Astrion Security's approved master.
- Do not invent company metrics, customers, contract values or program names. Ask, or leave a clearly marked placeholder.

## Assets at a glance

`assets/` holds: `wordmark/` (outlined SVG and transparent PNG, light and dark), `fonts/desktop/` (kit TTFs for Office) and `fonts/web/` (full-axis WOFF2 for HTML), `tokens/` (kit JSON and CSS plus the full `astrion-2026-tokens` CSS and JSON), `palette/`, `presentation/` (the PowerPoint template, its 19-page preview PDF and readme), `social/` (three supplied posts), `domains/` (six text-free domain artworks), `hero/` (the calm-pulse loop MP4 and posters), `imagery/` (six native-resolution images), `derived/` (Word cover background built from the hero poster), `templates/` (HTML starter page), `kit-guides/` (the kit's own PDFs, index and install notes). Full inventory with sizes and rules: `references/imagery-and-assets.md`.

Fonts for rendering in this workspace: run `bash scripts/install_fonts.sh` once before converting Office files to PDF or images, or the render falls back to other fonts.
