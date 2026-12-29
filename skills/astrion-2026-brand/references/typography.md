# Typography

Source: kit `assets/kit-guides/astrion-typography-guide.pdf` and `typography-installation.txt`, plus the astrion.us stylesheet for the web scale.

## Families and jobs

| Family | Job | Never |
|---|---|---|
| Archivo | Display headlines and all body copy | Replace with Arial, Calibri, Verdana or Obvia when Archivo is available |
| JetBrains Mono | Labels, metadata, section codes (01, 02), buttons, navigation, dimensions, versions, table headers | Use for paragraphs |
| Space Grotesk | The typed web wordmark only: 400, uppercase, 0.32em tracking | Use for headings or body |

All three are SIL OFL. Keep the files in `assets/fonts/licenses/` with any redistributed font files.

## Web scale (from astrion.us)

| Style | Spec |
|---|---|
| Display (`.display`) | Archivo 800, `font-stretch: 78%`, uppercase, tracking -0.01em, leading 0.92. Hero about 5 to 5.6 rem on desktop, section heads 3.8 to 4.5 rem, card heads 1.125 rem at leading 1.3 |
| Editorial (`.editorial`) | Archivo 600, `font-stretch: 96%`, sentence case, tracking -0.005em, leading 1.15. Sub-heads and long-form h2/h3 (1.5 rem and 1.15 rem) |
| Body | Archivo 400, 16 px (14 px on small screens), leading 1.625, Bone 70% on dark, max width about 46 to 72 characters |
| Label (`.label-mono`) | JetBrains Mono 11 px, uppercase, 0.22em tracking, Steel |
| Navigation | JetBrains Mono 12 px, uppercase, 0.24em tracking |
| Button | JetBrains Mono 11 px, uppercase, 0.24em tracking |
| Table header | JetBrains Mono 10 px, uppercase, 0.16em tracking, Steel |
| Footer legal | JetBrains Mono 10 px, uppercase, 0.1em tracking |
| Wordmark (`.wordmark`) | Space Grotesk 400, uppercase, 0.32em tracking, about 18 px in the header |

The web fonts in `assets/fonts/web/` carry the full Archivo width (62 to 125) and weight (100 to 900) axes. The kit's own web Archivo files stop at weight 700 and width 100, which cannot draw the 800 / 78% display style, so use the files here for HTML.

## Office scale (Word and PowerPoint)

Office cannot reach Archivo's width axis, so titles run at normal width. This is how the kit's PowerPoint template is set.

| Element | Word | PowerPoint (template sizes) |
|---|---|---|
| Cover title | Archivo Bold, uppercase, 36 pt, Bone on the dark cover | Archivo Bold, uppercase, 51 to 54 pt |
| Slide or H1 title | Archivo Bold, uppercase, 24 pt | Archivo Bold, uppercase, 36 to 39 pt |
| H2 | Archivo Bold, 14 pt, sentence case | Archivo Bold, 20 to 22 pt |
| H3 | Archivo Bold, 11.5 pt | Archivo Bold, 14 to 16 pt |
| Lead | Archivo Regular 13 pt, secondary color | Archivo Regular 16 to 19 pt |
| Body | Archivo Regular 10.5 pt, line 1.25, justified | Archivo Regular 14 to 16.5 pt; tables never below 16 pt in the template's guidance (split the table instead) |
| Labels and section codes | JetBrains Mono 7.5 pt, uppercase, wide tracking | JetBrains Mono 8 to 9 pt, uppercase |
| Hero metric | | Archivo Bold 90+ pt |

Word headings are left aligned. Word body text is justified (house rule for Astrion documents); bullets, captions and table cells are left aligned.

## Installing fonts

- In this workspace, before converting any Office file to PDF or images: `bash scripts/install_fonts.sh`.
- For the user's machine: install each family's Regular and Bold static TTFs from `assets/fonts/desktop/` through the operating system font manager, then restart Office. The variable TTFs are for design apps. On a locked-down corporate machine, the user may need IT to install them.
- If Archivo is missing on the viewing machine, Word substitutes a default sans. For files leaving the building, also deliver a PDF with fonts embedded.

## Fallback stacks

- Web display: `"Archivo", "Arial Narrow", sans-serif`
- Web body: `"Archivo", system-ui, sans-serif`
- Web mono: `"JetBrains Mono", ui-monospace, monospace`
- Office, only when the user says Archivo cannot be installed: Arial for Archivo, Consolas for JetBrains Mono. Say so when delivering.

## Wordmark

Use the outlined art in `assets/wordmark/` (font independent):

| File | Background |
|---|---|
| `astrion-wordmark-light-outlined.svg`, `astrion-wordmark-light-transparent.png` (1120 x 324) | Dark surfaces and imagery |
| `astrion-wordmark-dark-outlined.svg`, `astrion-wordmark-dark-transparent.png` | Light surfaces and white pages |

The files include built-in clear space (the SVG viewBox is padded), so do not add more padding inside a lockup. Typical size: about 1.1 to 1.6 in wide in documents, 18 px cap height in a web header. On the web the wordmark may be live text in Space Grotesk with the `.wordmark` class. In decks the template sets it as spaced text ("A S T R I O N") in Space Grotesk; keep that inside the template.

Do not stretch, recolor (other than the light and dark files), outline, add glow, place on busy imagery without a scrim, or combine with another logo in one lockup.
