# astrion-2026-brand

Applies the 2026 Astrion identity to anything Claude makes with the Astrion name on it: web pages and HTML artifacts, Word documents and PDFs, PowerPoint decks, Slides decks, social graphics, domain cards and plain copy. Built from the Astrion Brand Kit v1.0 (2026-10-01), which matches the live astrion.us site.

## Skills

| Skill | What it does |
|---|---|
| `astrion-2026-brand` | The brand standards and the tools to apply them. Loads automatically when a request mentions Astrion branding, an Astrion deck, document, page or graphic, or Astrion colors, fonts, logo or voice. |
| `brand-check` | Audits a finished .docx, .pptx, .html, .css, .svg or .md file: retired 2025 colors and fonts, off-palette colors, non-brand fonts, leftover template sample copy and notes, em dashes, hype words, "unmanned", and handling markings to verify. |

## What is inside

- Palette (Void, Carbon, Gunmetal, Bone, Steel, Ion, Flare) with light-surface companions, contrast ratios and chart rules.
- Typography for web (Archivo condensed display, JetBrains Mono labels, Space Grotesk wordmark) and for Office (Archivo Regular and Bold, JetBrains Mono), with the kit's desktop fonts and full-axis web fonts.
- Official outlined wordmarks, light and dark.
- Voice and messaging drawn from astrion.us: tagline, pillars, mission areas, domains, word choices, headline patterns, facts that may be used and things never to invent.
- The Astrion Edge PowerPoint template (unchanged), its 19-page preview and a slide-by-slide guide for building decks from it.
- A Word builder (`astrion_docx.js`) with a dark cover, branded headings, labels, callouts, the seam rule and template-style tables.
- A web tokens stylesheet with the site's components, a starter page on the calm-pulse hero loop, and a script that inlines fonts for standalone HTML.
- Hero loop and posters, six native-resolution images, six text-free domain artworks and the three supplied social posts.

## Notes

- This plugin replaces the 2025 standards (Force purple, Sky blue, Obvia, Verdana). If the older `astrion-branding` skill is still enabled, turn it off so the two do not compete.
- Install the desktop fonts in `skills/astrion-2026-brand/assets/fonts/desktop/` on any machine that opens Astrion Office files.
- Not bundled, to keep the plugin small: the six labeled domain cards, the archived wider-headline social versions and the kit's own web Archivo files. They remain in the original brand kit.
- Fonts are SIL Open Font License; the licenses travel with them.
