# DOCX patterns (docx-js)

Copy-paste patterns that implement the brand in `docx-js` (`npm install -g docx`).
Pick the active palette, then reuse the `P` object below. Default is Deep Harbor.

## Palette map

```javascript
const PALETTES = {
  "deep-harbor":   { primary:"14284B", secondary:"0C737C", accent:"E0A83D", ink:"1F2023", fog:"F4F5F3", ash:"D7D8D5", slate:"6B6F76" },
  "slate-copper":  { primary:"37414D", secondary:"B5623A", accent:"C99B6E", ink:"1F2023", fog:"F4F5F3", ash:"D7D8D5", slate:"6B6F76" },
  "signal":        { primary:"1B39C4", secondary:"5B8DEF", accent:"12B3A6", ink:"1F2023", fog:"F4F5F3", ash:"D7D8D5", slate:"6B6F76" },
  "forest-gold":   { primary:"1C4A3A", secondary:"6E8F7D", accent:"C9A227", ink:"1F2023", fog:"F4F5F3", ash:"D7D8D5", slate:"6B6F76" },
  "oxblood-ink":   { primary:"6E1F2E", secondary:"3A4A63", accent:"B08A46", ink:"1F2023", fog:"F4F5F3", ash:"D7D8D5", slate:"6B6F76" },
  "violet-sharp":  { primary:"3B2E8C", secondary:"6454D6", accent:"16A5C0", ink:"1F2023", fog:"F4F5F3", ash:"D7D8D5", slate:"6B6F76" }
};
// secText: false means the secondary color is too light for small text in that palette (see current-palettes.md).
const SEC_TEXT = { "deep-harbor":true, "slate-copper":false, "signal":false, "forest-gold":false, "oxblood-ink":true, "violet-sharp":true };
const KEY = "deep-harbor";
const P = Object.assign({ secText: SEC_TEXT[KEY] }, PALETTES[KEY]); // state which palette you used
```

## Fonts by document type

- Technical documents / reports: body Cambria, headings Cambria (bold). This is the default here.
- Research articles: Times New Roman throughout, black text (publisher rules usually override brand color).
- Set the default font in `styles.default.document.run.font`.

## Document skeleton (US Letter, technical-doc defaults)

```javascript
const doc = new Document({
  styles: {
    default: { document: { run: { font: "Cambria", size: 24, color: P.ink } } }, // 12pt
    paragraphStyles: [
      { id:"Heading1", name:"Heading 1", basedOn:"Normal", next:"Normal", quickFormat:true,
        run:{ font:"Cambria", size:32, bold:true, color:P.primary },
        paragraph:{ spacing:{ before:240, after:160 }, outlineLevel:0 } },
      { id:"Heading2", name:"Heading 2", basedOn:"Normal", next:"Normal", quickFormat:true,
        run:{ font:"Cambria", size:26, bold:true, color:P.primary },
        paragraph:{ spacing:{ before:200, after:120 }, outlineLevel:1 } },
      { id:"Heading3", name:"Heading 3", basedOn:"Normal", next:"Normal", quickFormat:true,
        run:{ font:"Cambria", size:23, bold:true, color: P.secText ? P.secondary : P.primary },
        paragraph:{ spacing:{ before:160, after:80 }, outlineLevel:2 } },
    ]
  },
  sections: [{
    properties: { page: { size:{ width:12240, height:15840 }, margin:{ top:1440, right:1440, bottom:1800, left:1440 } } },
    headers: { default: brandHeader() },
    footers: { default: brandFooter() },
    children: [ /* content */ ]
  }]
});
```

## Header and footer (no tables; use paragraph border + tab stops)

```javascript
function brandHeader(){
  return new Header({ children:[ new Paragraph({
    tabStops:[{ type: TabStopType.RIGHT, position: 9360 }],
    border:{ bottom:{ style: BorderStyle.SINGLE, size:6, color:P.primary, space:4 } },
    children:[
      new TextRun({ text:"Dr. Shane Turner, DBA", font:"Cambria", size:16, bold:true, color:P.primary, characterSpacing:20 }),
      new TextRun({ text:"\tst-dba.com", font:"Cambria", size:16, color:P.slate }),
    ]
  })]});
}
function brandFooter(){
  return new Footer({ children:[ new Paragraph({
    tabStops:[{ type: TabStopType.RIGHT, position: 9360 }],
    border:{ top:{ style: BorderStyle.SINGLE, size:4, color:P.ash, space:4 } },
    children:[
      new TextRun({ text:"Dr. Shane Turner", font:"Cambria", size:16, color:P.slate }),
      new TextRun({ text:"\tPage ", font:"Cambria", size:16, color:P.slate }),
      new TextRun({ children:[PageNumber.CURRENT], font:"Cambria", size:16, color:P.slate }),
    ]
  })]});
}
```

## Branded table (primary header, Fog zebra, Ash borders)

```javascript
const b = { style: BorderStyle.SINGLE, size:1, color:P.ash };
const borders = { top:b, bottom:b, left:b, right:b };
function headCell(t){ return new TableCell({ borders, width:{ size:4680, type:WidthType.DXA },
  shading:{ fill:P.primary, type:ShadingType.CLEAR },
  margins:{ top:80, bottom:80, left:120, right:120 },
  children:[ new Paragraph({ children:[ new TextRun({ text:t, bold:true, color:"FFFFFF", font:"Cambria", size:20 }) ] }) ] }); }
function cell(t, i){ return new TableCell({ borders, width:{ size:4680, type:WidthType.DXA },
  shading:{ fill: i%2 ? P.fog : "FFFFFF", type:ShadingType.CLEAR },
  margins:{ top:80, bottom:80, left:120, right:120 },
  children:[ new Paragraph({ children:[ new TextRun({ text:t, font:"Cambria", size:20, color:P.ink }) ] }) ] }); }
```

## Rules

- Left-align body and headings. Numeric table columns may center.
- Use the accent color for a thin paragraph bottom-border rule. Never set accent-colored text or numbers on white; key figures on white go in primary.
- Labels and tags in secondary only where `P.secText` is true; otherwise use primary.
- Status in tables and lists: an icon shape plus a word (Complete, Warning, Critical). Never color alone.
- Never add classification/distribution/CUI markings unless explicitly requested.
- Logo: insert the exact file from `assets/logo/` with `ImageRun` (type required). If missing, leave the space and ask; never substitute.
- Validate after build: `python scripts/office/validate.py out.docx` (from the docx skill directory).
