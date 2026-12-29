# PPTX patterns (pptxgenjs)

Patterns for `pptxgenjs` (`npm install -g pptxgenjs`) that implement the brand while following
the deck design rules. Pick the active palette; default is Deep Harbor.

## Fonts (portability)

PowerPoint renders fonts from the viewer's machine. Archivo and Inter are not installed by
default, so for shared decks use safe fonts that ship with Office:

- Headers: **Cambria** (safe serif with personality; also Shane's preferred technical face).
- Body: **Calibri** or **Arial**.
- Only use Archivo/Inter if the deck will be exported to PDF or the machine has them installed.

## Palette map

```javascript
const PALETTES = {
  "deep-harbor":  { primary:"14284B", secondary:"0C737C", accent:"E0A83D", ink:"1F2023", paper:"FFFFFF", fog:"F4F5F3" },
  "slate-copper": { primary:"37414D", secondary:"B5623A", accent:"C99B6E", ink:"1F2023", paper:"FFFFFF", fog:"F4F5F3" },
  "signal":       { primary:"1B39C4", secondary:"5B8DEF", accent:"12B3A6", ink:"1F2023", paper:"FFFFFF", fog:"F4F5F3" },
  "forest-gold":  { primary:"1C4A3A", secondary:"6E8F7D", accent:"C9A227", ink:"1F2023", paper:"FFFFFF", fog:"F4F5F3" },
  "oxblood-ink":  { primary:"6E1F2E", secondary:"3A4A63", accent:"B08A46", ink:"1F2023", paper:"FFFFFF", fog:"F4F5F3" },
  "violet-sharp": { primary:"3B2E8C", secondary:"6454D6", accent:"16A5C0", ink:"1F2023", paper:"FFFFFF", fog:"F4F5F3" }
};
const P = PALETTES["deep-harbor"];
```

## Structure

- Sandwich: dark title + closing slides use `P.primary` background with white text. Content slides use white.
- Sizes: title 36–44pt bold, section header 20–24pt bold, body 14–16pt, captions 10–12pt.
- Stat callouts: 54–72pt numbers with a small label under them. On white slides, use `P.primary` or `P.secondary` (Signal: `P.primary` only). On a `P.primary` background, `P.accent` numbers work in every palette. Accent numbers on white fail contrast in five of the six palettes.
- Small text on a `P.primary` background is white. Accent-colored small text passes only in Deep Harbor.
- Charts: label series directly or add a legend with markers. Never rely on color alone, and follow each palette's color vision note in `current-palettes.md`.
- Status: an icon shape plus a word, from the Status icons. Never a colored dot alone.

## Hard rules (from deck design guidance)

- NEVER put an accent line under a title.
- NEVER add color bars, header/footer stripes, sidebar stripes, or single-edge card borders. Set cards apart with a subtle `P.fog` fill, not an edge stripe.
- Every slide needs a visual element (icon, stat, chart, image). No plain title + bullets.
- Left-align body; center only titles. Keep 0.5in margins.
- Logo: place the exact file from `assets/logo/`; if absent, use the text lockup "Dr. Shane Turner, DBA" and ask for the file. Never substitute artwork.

## Title slide (dark)

```javascript
const s = pptx.addSlide(); s.background = { color:P.primary };
s.addText("Dr. Shane Turner, DBA", { x:0.6,y:2.3,w:8.8,h:1.0, fontFace:"Cambria", fontSize:40, bold:true, color:"FFFFFF" });
s.addText("Strategy · Capture · Applied AI", { x:0.62,y:3.25,w:8.8,h:0.5, fontFace:"Calibri", fontSize:18, color:"CAD3E0" });
s.addText("st-dba.com", { x:0.62,y:4.9,w:4,h:0.4, fontFace:"Calibri", fontSize:12, color:"E0A83D" }); // amber at 12 pt passes only in Deep Harbor; use "FFFFFF" in other palettes
```

## Content slide with stat callout (light)

```javascript
const c = pptx.addSlide(); c.background = { color:"FFFFFF" };
c.addText("Why clarity wins", { x:0.6,y:0.5,w:8.8,h:0.8, fontFace:"Cambria", fontSize:32, bold:true, color:P.primary });
c.addText("+18%", { x:0.6,y:1.8,w:3,h:1.2, fontFace:"Cambria", fontSize:60, bold:true, color:P.secondary });
c.addText("win-rate lift on captured pursuits", { x:0.6,y:3.0,w:3.3,h:0.6, fontFace:"Calibri", fontSize:13, color:P.ink });
```
