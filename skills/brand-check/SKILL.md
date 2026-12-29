---
name: brand-check
description: Checks a finished Word, PowerPoint, HTML, CSS, SVG or Markdown file against the Astrion 2026 brand and reports retired 2025 colors or fonts, off-palette colors, non-brand fonts, leftover template sample copy and speaker notes, titles or subtitles that end with a period, em dashes, hype words, "unmanned", and handling markings to verify. Use when the user asks to check, review, audit or QA something for Astrion branding, asks "is this on brand", or before delivering any Astrion-branded file.
---

# Astrion brand check

Run the checker, read the report, fix what it finds, and run it again until no ERROR remains.

```bash
python3 <this skill's base directory>/scripts/brand_check.py path/to/file.pptx [more files]
```

It reads .docx and .pptx packages (text, styles, layouts, theme and speaker notes), and .html, .htm, .css, .svg, .md, .txt and .json as text. Exit code 1 means at least one ERROR.

## Reading the report

| Level | Meaning | Action |
|---|---|---|
| ERROR | Retired 2025 color (Force purple, Sky blue and the rest), Obvia or Verdana, the retired "Engineering Delivered, Guaranteed Excellence" line, or sample copy from the PowerPoint template (5,500 figure, August date, "Illustrative" labels, the guide slide) | Fix before delivering |
| WARN | Off-palette color (with the nearest brand color named), non-brand font, a title, heading or subtitle ending in a period, em dash, hype word, "unmanned", template speaker notes still present, or a handling marking | Fix, or tell the user why it stays |
| INFO | `[CONFIRM ...]` placeholders | List them for the author when delivering |

Notes on false alarms:
- The PowerPoint template's own theme uses Calibri as its fallback theme font and names its layouts with em dashes; these live in theme and layout files, so a template-derived deck can show a Calibri warning that needs no fix if every visible run uses Archivo, Space Grotesk or JetBrains Mono.
- Image files are not inspected. Look at rendered pages or slides yourself: Ion used once per view, no Ion text on light backgrounds, wordmark from the official files, imagery not cropped or upscaled when it is supplied social or domain art.
- The trademarked tagline "Defend this world. Build the next.™" is exempt from the period check.
- Handling markings are never added by the brand plugin. If the checker finds one, confirm with the user that it came from Astrion Security's approved master.

Brand rules behind each check live in the `astrion-2026-brand` skill (`references/colors.md`, `typography.md`, `voice-and-messaging.md`, `presentations.md`).
