---
name: brand-kit
description: Applies Shane Turner's brand systems to any document, slide deck, report, brief, web page, YouTube thumbnail, chart, icon set or logo placement. Covers his personal brand (Dr. Shane Turner, st-dba.com, the ST badge) with six approved palettes and eleven candidate systems from the October 2026 brand study, plus the S&L Milestone brand. Use when Shane asks to create, format or brand anything, names a palette or option ("Deep Harbor", "Test Range", "A3", "C1 Amber Field", "S&L Milestone"), asks for brand colors, fonts, icons, avatars, favicons or logo files, or wants the same piece built in several brands to compare. Routes Astrion work to Astrion's own branding.
---

# Brand Kit

One skill holds every brand. Pick the brand, pick the palette, then load only the files the task needs. Every output states the brand and palette used, in one line.

## 1. Pick the brand

| Signal in the request | Brand | Next step |
|---|---|---|
| Astrion, or Astrion proposals, decks, reports or corporate material | Astrion | Stop using this kit. Use the astrion-brand plugin if it is installed, otherwise the astrion-branding skill. Never mix Astrion and personal-brand assets in one file. |
| S&L Milestone Solutions (older files say Milestone Consulting), or a client deliverable for the consulting practice with no brand named | S&L Milestone | Read `references/sl-milestone/brand.md` and follow it. |
| "My brand", Dr. Shane Turner, st-dba.com, the YouTube channel, personal research, speaking or training, or any palette or option name | Personal brand | Go to step 2. |
| No brand signal at all | Unknown | Ask one question: which brand. |

## 2. Pick the palette (personal brand)

Two families share the personal brand's logo, voice and naming rules.

- **Approved palettes, in use today:** Deep Harbor (default), Slate & Copper, Signal, Forest & Gold, Oxblood & Ink, Violet Sharp. Colors in `references/current-palettes.md`, type in `references/current-typography.md`.
- **Candidate systems, under evaluation:** A1 Flag Officer, A2 Autonomy, A3 Test Range (recommended), A4 Counsel, B1 Ultramarine (runner-up), B2 Broadsheet, B3 Violet Mark, B4 Stone and Sienna, C1 Amber Field, C2 Range Report, C3 Steel and Brick. Each one carries its own colors, fonts, chart order, icon style and recipes in `references/options/`.

Rules:

- Use the palette Shane names, by name or code. "The recommended one" means A3. "The runner-up" means B1.
- If he names none, use the default, **Deep Harbor**, and say so.
- If a name could match more than one palette (for example "the amber one"), ask instead of guessing.
- To compare, build the same content once per named palette, label each version with its code and name, and keep the content identical.
- `references/brand-index.md` lists every palette with a one-line description, its status and the study's scores.

## 3. Load what the task needs

| Task | Read |
|---|---|
| Any personal-brand output | `references/personal-brand.md` |
| Logo, avatar or favicon | `references/logo-usage.md`, files in `assets/logo/`, `scripts/export_marks.py` |
| Approved palette, any format | `references/current-palettes.md`, `references/current-typography.md` |
| Approved palette, Word | `references/docx-patterns.md` |
| Approved palette, PowerPoint | `references/pptx-patterns.md` |
| Candidate system specs | `references/options/<code>-<name>.md` |
| Candidate system, any format | `references/applying-candidates.md` |
| Icons | `references/icons.md`, `assets/icons/`, `scripts/export_icons.py` |
| CSS for a website | `scripts/css_tokens.py` |
| Values for a script | `scripts/tokens.json` |
| S&L Milestone | `references/sl-milestone/brand.md`, then its colors, typography and docx-patterns files |
| Shane wants to see all options side by side | Open `assets/brand-board.html` |

For .docx, .pptx, .xlsx or .pdf files, also use the matching file skill and apply these values on top of it.

## 4. Rules for every brand

- **Logo:** place only the exact files in `assets/logo/`. Black badge on light surfaces, white badge on dark. Never redraw, trace, recolor, stretch or add effects. Keep the badge at 32 px or larger on screen and 0.4 in or larger in print, with clear space of 25% of its diameter. If a needed file is missing (the wordmark files are not supplied yet), leave labeled space and ask. Never generate a stand-in mark, for any brand.
- **Markings:** never add classification banners, distribution statements or CUI and FOUO markings unless Shane asks.
- **Alignment:** left-align body text and headings. Center only slide titles when a layout calls for it.
- **Voice:** lead with the point. No em dashes. No filler. Never use: delve, intricate, tapestry, interplay, foster, garner, underscore, pivotal, showcase, multifaceted, nuanced, landscape, comprehensive, leverage, seamless.
- **Fonts in shared files:** recipients may not have brand fonts. For a .docx or .pptx that leaves Shane's machine, set each palette's Office-safe fallback fonts unless the file ships as PDF.
- **Formal submissions:** Section L, an agency style guide or a publisher's rules override brand fonts and colors. On an Astrion or customer template, use that template.
- **Contrast:** body text pairs must reach WCAG AA (4.5:1). Each option file lists which pairs pass and which are decoration only.
- **Charts:** assign series in the palette's chart order every time, and label light colors directly.
- **Color vision:** about 1 in 12 men are colorblind. Never let color alone carry meaning: pair it with a word, an underline, position or an icon shape. Show status with the Status icons plus a word. Follow the color vision note and text-use rules for the active palette (`references/current-palettes.md` or the option file).

## 5. Candidate status

The candidate systems are under evaluation. The study recommends A3, with B1 as runner-up; Set C (C1 to C3) are variations on A3 with estimated scores. When Shane picks a winner and wants it as the default, update the default in this file and in `scripts/tokens.json`, then deliver an updated plugin file.
