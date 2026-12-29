# Word documents and PDFs

Use for reports, white papers, memos, briefs, one-pagers, proposals sections and anything delivered as .docx or a PDF made from it. When the docx skill is available, load it for the general .docx mechanics (validation, editing existing files); use this reference and `scripts/astrion_docx.js` for everything Astrion-specific.

## The helper

`scripts/astrion_docx.js` wraps the `docx` npm package with the brand built in. Load it with an absolute path from this skill's base directory; if `require('docx')` fails, run Node with `NODE_PATH=$(npm root -g)` or install `docx`.

```js
const A = require("<skill-dir>/scripts/astrion_docx.js");
const doc = A.document({
  cover: { label: "White paper  ·  Maritime autonomy",
           title: "Missions are won at the seams",
           subtitle: "One line on what the reader gets",     // no closing period
           meta: "December 2026  ·  Astrion" },          // omit cover for memos and short notes
  headerLabel: "Maritime autonomy",                       // mono caps, right side of every page header
  footerText: "Astrion  ·  astrion.us",                   // optional; page numbers are automatic
  align: "justified",                                     // default; "left" if the user asks
  children: [
    A.label("01  ·  Context"),
    A.h1("Change the technology. Preserve the mission."),
    A.lead("A one or two sentence lead in secondary color."),
    A.body("Running text. Pass an array of A.run(...) for bold words or links."),
    A.h2("Engineering for deployed conditions"),
    A.callout("A single sentence the reader must not miss."),
    A.figure("<skill-dir>/assets/imagery/Coastal-trial-presentation-native.jpg", 624),
    A.caption("Figure 1. Coastal trial. Concept imagery."),
    A.seam(),
    A.table(["Requirement", "Evidence", "Owner"], rows, [40, 35, 25], { highlight: 2 }),
    A.caption("Table 1. ..."),
  ],
});
await A.save(doc, "out.docx");
```

Exports: `document, save, label, h1, h2, h3, lead, body, bullet, caption, callout, seam, table, figure, image, run, header, footer, styles, C (colors), F (fonts), D (the docx module)`.

`table(headers, rows, widthsPct, opts)`: full text width always. Default is the template's look (Ink header band, Bone mono caps, hairline rows). `opts.highlight` marks one row as the signal (Ion first cell, Ion Tint row). `opts.numeric` right-aligns listed columns. `opts.light` uses mono caps on white under an Ion top rule, for lighter pages.

## Page and type rules

- US Letter, 1 in margins. White pages with Ink `#111418` text. Dark cinematic cover from the hero poster (`assets/derived/word-cover-letter-1700x2200.jpg`) behind live text, then white interior pages.
- Header: dark wordmark PNG left, mono caps label right, hairline below. Footer: mono caps text left, "Page N" right.
- H1 Archivo Bold 24 pt uppercase. H2 Archivo Bold 14 pt. H3 Archivo Bold 11.5 pt. All headings left aligned, with no closing period. The helper strips a trailing period from headings, labels and the cover title, subtitle and label, so pass them either way.
- Body Archivo 10.5 pt, line 1.25, justified. Bullets, captions and table cells left aligned.
- Labels and section codes in JetBrains Mono 7.5 pt caps ("01 · Context").
- Ion only as the seam rule, the callout bar, the table signal row and chart marks. Never as text on the white page.
- Figures at full text width (624 px at 96 dpi = 6.5 in) or half; caption every figure and table in mono; label concept renders as concept.
- One seam per major break at most. No colored heading bars, no boxed sections, no clip art.

## Conversions and checks

1. Install fonts in the workspace first: `bash <skill-dir>/scripts/install_fonts.sh`.
2. Render to check: `soffice --headless --convert-to pdf out.docx`, then `pdftoppm -r 60 -png out.pdf page` and look at the pages.
3. Run the brand checker from the `brand-check` skill on the .docx.
4. Deliver the .docx. Add the PDF when the document leaves the organization or the reader may lack Archivo.

## Editing an existing Word file

Keep the user's file format. Restyle in place: set Normal to Archivo 10.5 pt Ink justified, headings to the sizes above, replace retired colors (Force purple, Sky blue, Verdana, Obvia) with the 2026 values, swap any old logo for the official wordmark PNG, and convert colored table headers to the Ink band style. Do not rewrite the author's content unless asked.
