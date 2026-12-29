# Color, type and logo

## Signal Blue palette

| Name | Hex | Use |
|---|---|---|
| Porcelain | #F7F9FD | Page background, alternate table rows |
| Midnight | #102541 | Text, headings, table headers, dark backgrounds |
| Cobalt | #174ED1 | H2, links, the main action, one emphasis per view |
| Steel | #415873 | Supporting text, captions |
| Ice | #DDEAFF | Callouts and quiet panels |
| White | #FFFFFF | Surfaces |
| Storm | #6F84A0 | Control edges and axis lines, not text |
| Mist | #CFDBEA | Dividers and table rules |
| Clay | #A43817 | Warnings and negative values, always with words or a sign |
| Deep teal | #075D66 | Second chart series, positive values |
| Sky | #5C9DFF | Accent on Midnight only |

Dark mode: page #102541, surface #182F50, tint #213F69, text #F7F9FD, muted #CFDBEA, accent #5C9DFF, warning #FFC09E, second series #88DCD8, line #415873, edge #9DB3D0.

Machine-readable values are in `assets/palette/`: JSON, CSV with CMYK, ASE for Adobe, GPL for GIMP and Inkscape, THMX for the Office theme gallery.

## Type

- **Manrope Bold**: headings and titles. Sentence case, no final period, question marks stay.
- **Inter** Regular and Bold: body, tables, controls. 11 pt in Word, 19 px at 1.7 line spacing on the web.
- **DM Mono** Regular: short labels, units, references, page numbers.

Fonts are in `assets/fonts` (desktop TTF, web WOFF2, licenses). All three are open licensed. Copy the TTF files to `~/.fonts` and run `fc-cache -f` before rendering a file to check it. If a fallback is unavoidable, use Aptos or Arial for Inter and Manrope, and Consolas for DM Mono.

## Logo

Three shapes: Horizontal (headers), Stacked (square spaces), Symbol (avatars, icons). Five colors:

| Version | Background |
|---|---|
| Primary | Porcelain or white |
| Reverse | Midnight |
| White | Cobalt, or a dark photo |
| Navy | White, one-ink printing |
| Black | White, black-and-white printing |

Files: `assets/logos/svg` for web, `png` for Office, `pdf` for print, `favicon` for sites and apps. Names follow `SL-<Shape>-<Color>`.

- Clear space on every side: half the visible height of the symbol.
- Minimum width: Horizontal 240 px or 1.8 in, Stacked 200 px or 1.5 in, Symbol 24 px or 0.25 in. Below that use the favicon files.
- Never retype the name, redraw, recolor, stretch, add effects, or attach the tagline or principles to the logo.
- Write the company name in text as **S&L Advanced Systems**. Older names (S&L Milestone Solutions, S&L Milestone Consulting) are retired.
