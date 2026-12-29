// Astrion 2026 Word (.docx) helpers for the `docx` npm package (v8 or v9).
//
//   const A = require("<this skill's base directory>/scripts/astrion_docx.js");
//   const doc = A.document({
//     cover: { label: "White paper  ·  Maritime autonomy", title: "Missions are won at the seams",
//              subtitle: "One line on what the reader gets", meta: "December 2026  ·  Astrion" },
//     headerLabel: "Maritime autonomy",
//     children: [A.label("01  ·  Context"), A.h1("Context"), A.lead("..."), A.body("..."),
//                A.table(["Requirement", "Evidence"], [["Mission fit", "Field validation"]])],
//   });
//   await A.save(doc, "out.docx");
//
// Rules built in: white page with Ink text (the kit's "signal light" print surface), Archivo
// Regular/Bold and JetBrains Mono only (the kit's Office fonts), headings left and uppercase at
// H1, body justified, tables 100% of the text width with the template's dark header band, Ion
// used only for rules, fills and marks (it fails contrast as text on white).
const fs = require("fs");
const path = require("path");
const D = require("docx");

const ASSETS = path.join(__dirname, "..", "assets");
const C = {
  void: "050607", carbon: "0B0D10", gunmetal: "171B22", steel: "8A8F99", bone: "EEEDE7",
  ion: "23CEF0", flare: "E2FDFF",
  ink: "111418",          // template text colour on light surfaces
  signalLight: "F3F4F1",  // template light surface: callouts, table bands
  ionTint: "E6F8FA",      // template highlight row
  secondary: "585A5D",    // ink at 70% on white: labels, captions, lead text
  hairline: "D5D7D8",     // row separators on white
  bone70: "A8A8A4",       // bone at 70% on void: body text on the dark cover
};
const F = { display: "Archivo", body: "Archivo", mono: "JetBrains Mono" };
const AUTO = D.LineRuleType.AUTO;
const pt = (n) => Math.round(n * 2);                           // half-points
const track = (em, sizePt) => Math.round(em * sizePt * 20);   // character spacing in twips

function styles(o = {}) {
  const align = o.align === "left" ? D.AlignmentType.LEFT : D.AlignmentType.JUSTIFIED;
  return {
    default: { document: { run: { font: F.body, size: pt(10.5), color: C.ink } } },
    paragraphStyles: [
      { id: "Normal", name: "Normal", run: { font: F.body, size: pt(10.5), color: C.ink },
        paragraph: { alignment: align, spacing: { after: 160, line: 300, lineRule: AUTO } } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.display, bold: true, size: pt(24), allCaps: true, color: C.ink, characterSpacing: track(-0.01, 24) },
        paragraph: { alignment: D.AlignmentType.LEFT, keepNext: true, outlineLevel: 0, spacing: { before: 360, after: 160, line: 240, lineRule: AUTO } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.display, bold: true, size: pt(14), color: C.ink },
        paragraph: { alignment: D.AlignmentType.LEFT, keepNext: true, outlineLevel: 1, spacing: { before: 280, after: 100, line: 264, lineRule: AUTO } } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.display, bold: true, size: pt(11.5), color: C.ink },
        paragraph: { alignment: D.AlignmentType.LEFT, keepNext: true, outlineLevel: 2, spacing: { before: 220, after: 80, line: 264, lineRule: AUTO } } },
      { id: "Lead", name: "Lead", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.body, size: pt(13), color: C.secondary },
        paragraph: { alignment: D.AlignmentType.LEFT, spacing: { after: 240, line: 312, lineRule: AUTO } } },
      { id: "Label", name: "Label", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.mono, size: pt(7.5), allCaps: true, color: C.secondary, characterSpacing: track(0.22, 7.5) },
        paragraph: { alignment: D.AlignmentType.LEFT, keepNext: true, spacing: { before: 240, after: 60 } } },
      { id: "Caption", name: "Caption", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.mono, size: pt(7.5), color: C.secondary, characterSpacing: track(0.04, 7.5) },
        paragraph: { alignment: D.AlignmentType.LEFT, spacing: { before: 80, after: 220 } } },
      { id: "Heading4", name: "Heading 4", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.mono, size: pt(8), allCaps: true, color: C.ink, characterSpacing: track(0.16, 8) },
        paragraph: { alignment: D.AlignmentType.LEFT, keepNext: true, outlineLevel: 3, spacing: { before: 200, after: 60 } } },
      ...[5, 6].map((n) => ({ id: `Heading${n}`, name: `Heading ${n}`, basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.body, bold: true, size: pt(10.5), color: C.ink },
        paragraph: { alignment: D.AlignmentType.LEFT, keepNext: true, outlineLevel: n - 1, spacing: { before: 160, after: 40 } } })),
      { id: "Title", name: "Title", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.display, bold: true, size: pt(30), allCaps: true, color: C.ink },
        paragraph: { alignment: D.AlignmentType.LEFT, spacing: { after: 200, line: 240, lineRule: AUTO } } },
      { id: "Callout", name: "Callout", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F.body, size: pt(10.5), color: C.ink },
        paragraph: { alignment: D.AlignmentType.LEFT, spacing: { before: 200, after: 200, line: 300, lineRule: AUTO },
          shading: { type: D.ShadingType.CLEAR, color: "auto", fill: C.signalLight },
          border: { left: { style: D.BorderStyle.SINGLE, size: 18, color: C.ion, space: 8 } },
          indent: { left: 180, right: 180 } } },
    ],
    characterStyles: [
      { id: "Hyperlink", name: "Hyperlink", basedOn: "DefaultParagraphFont",
        run: { color: C.ink, underline: { type: D.UnderlineType.SINGLE, color: C.ion } } },
    ],
  };
}

const run = (text, o = {}) => new D.TextRun({ text, ...o });
// Titles, headings, subtitles and labels never end with a period. A period between two
// clauses inside a title stays ("Change the technology. Preserve the mission").
const noStop = (t) => String(t == null ? "" : t).replace(/\s+$/, "").replace(/(?<!\.)\.$/, "");
// link(): external hyperlink in Ink with an Ion underline, for use inside body([...])
const link = (text, url) => new D.ExternalHyperlink({ link: url, children: [new D.TextRun({ text, style: "Hyperlink" })] });
const para = (style, text) => new D.Paragraph({ style, children: [run(text)] });
const label = (text) => para("Label", noStop(text));
const lead = (text) => para("Lead", text);
const caption = (text) => para("Caption", text);
const callout = (text) => para("Callout", text);
const h1 = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, children: [run(noStop(text))] });
const h2 = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_2, children: [run(noStop(text))] });
const h3 = (text) => new D.Paragraph({ heading: D.HeadingLevel.HEADING_3, children: [run(noStop(text))] });
// body() takes a string or an array of TextRuns (for bold words or links inside a paragraph)
const body = (content) => new D.Paragraph({ children: typeof content === "string" ? [run(content)] : content });
const bullet = (text, level = 0) => new D.Paragraph({ bullet: { level }, alignment: D.AlignmentType.LEFT, children: [run(text)] });

// The seam: a 1 pt Ion rule. One per major break, never between every paragraph.
const seam = () => new D.Paragraph({ spacing: { before: 120, after: 240 },
  border: { bottom: { style: D.BorderStyle.SINGLE, size: 8, color: C.ion, space: 1 } }, children: [] });

const NONE = { style: D.BorderStyle.NONE, size: 0, color: "FFFFFF" };
const TEXT_WIDTH = 9360; // 6.5 in in twips (Letter, 1 in margins)

// Full-width table in the template's style: Ink header band with Bone mono caps, hairline rows.
// opts.highlight = row index to mark (Ion tint row, Ion first cell); opts.numeric = column indexes
// to right-align; opts.light = header as mono caps on white with an Ion top rule (lighter pages).
function table(headers, rows, widthsPct, opts = {}) {
  const n = headers.length;
  const cols = (widthsPct || Array(n).fill(100 / n)).map((p) => Math.round((p / 100) * TEXT_WIDTH));
  const headCell = (h, i) => new D.TableCell({
    width: { size: cols[i], type: D.WidthType.DXA },
    shading: opts.light ? undefined : { type: D.ShadingType.CLEAR, color: "auto", fill: C.ink },
    margins: { top: 110, bottom: 110, left: 140, right: 140 },
    borders: opts.light
      ? { top: { style: D.BorderStyle.SINGLE, size: 12, color: C.ion }, bottom: { style: D.BorderStyle.SINGLE, size: 6, color: C.ink }, left: NONE, right: NONE }
      : { top: NONE, bottom: NONE, left: NONE, right: NONE },
    children: [new D.Paragraph({ alignment: D.AlignmentType.LEFT, spacing: { after: 0 }, children: [run(h, {
      font: F.mono, size: pt(7.5), allCaps: true, characterSpacing: track(0.16, 7.5), color: opts.light ? C.secondary : C.bone })] })],
  });
  const bodyRow = (r, ri) => new D.TableRow({ cantSplit: true, children: r.map((cell, i) => {
    const hl = opts.highlight === ri;
    return new D.TableCell({
      width: { size: cols[i], type: D.WidthType.DXA },
      shading: hl ? { type: D.ShadingType.CLEAR, color: "auto", fill: i === 0 ? C.ion : C.ionTint } : undefined,
      margins: { top: 100, bottom: 100, left: 140, right: 140 },
      borders: { top: NONE, bottom: { style: D.BorderStyle.SINGLE, size: 4, color: C.hairline }, left: NONE, right: NONE },
      children: [new D.Paragraph({ alignment: opts.numeric && opts.numeric.includes(i) ? D.AlignmentType.RIGHT : D.AlignmentType.LEFT,
        spacing: { after: 0, line: 264, lineRule: AUTO }, children: [run(String(cell), { size: pt(9.5), bold: hl && i === 0 })] })],
    });
  }) });
  return new D.Table({ width: { size: TEXT_WIDTH, type: D.WidthType.DXA }, columnWidths: cols, layout: D.TableLayoutType.FIXED,
    borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE },
    rows: [new D.TableRow({ tableHeader: true, children: headers.map(headCell) }), ...rows.map(bodyRow)] });
}

function image(file, widthPx, heightPx) {
  const type = path.extname(file).slice(1).toLowerCase().replace("jpeg", "jpg");
  return new D.ImageRun({ type, data: fs.readFileSync(file), transformation: { width: widthPx, height: heightPx } });
}
// figure(): width in px at 96 dpi; height follows the image's own aspect ratio if omitted
function figure(file, widthPx, heightPx) {
  if (!heightPx) {
    const buf = fs.readFileSync(file);
    let w, h;
    if (buf[0] === 0x89) { w = buf.readUInt32BE(16); h = buf.readUInt32BE(20); }
    else { let i = 2; while (i < buf.length) { const m = buf[i + 1], len = buf.readUInt16BE(i + 2);
      if (m >= 0xc0 && m <= 0xc3) { h = buf.readUInt16BE(i + 5); w = buf.readUInt16BE(i + 7); break; } i += 2 + len; } }
    heightPx = Math.round((widthPx * h) / w);
  }
  return new D.Paragraph({ alignment: D.AlignmentType.LEFT, spacing: { before: 120, after: 60 }, children: [image(file, widthPx, heightPx)] });
}

const WORDMARK_ASPECT = 1120 / 324; // official PNGs include the SVG's built-in clear space
function header(text) {
  const wm = path.join(ASSETS, "wordmark", "astrion-wordmark-dark-transparent.png");
  return new D.Header({ children: [new D.Paragraph({
    tabStops: [{ type: D.TabStopType.RIGHT, position: TEXT_WIDTH }],
    border: { bottom: { style: D.BorderStyle.SINGLE, size: 4, color: C.hairline, space: 6 } },
    children: [image(wm, 100, Math.round(100 / WORDMARK_ASPECT)),
      run("\t" + (text || ""), { font: F.mono, size: pt(7), allCaps: true, characterSpacing: track(0.22, 7), color: C.secondary })],
  })] });
}
function footer(text) {
  const mono = { font: F.mono, size: pt(7), allCaps: true, characterSpacing: track(0.22, 7), color: C.secondary };
  return new D.Footer({ children: [new D.Paragraph({
    tabStops: [{ type: D.TabStopType.RIGHT, position: TEXT_WIDTH }],
    children: [run(text || "Astrion  ·  astrion.us", mono), run("\tPage ", mono), new D.TextRun({ children: [D.PageNumber.CURRENT], ...mono })],
  })] });
}

const page = { size: { width: 12240, height: 15840 }, margin: { top: 1440, right: 1440, bottom: 1440, left: 1440, header: 720, footer: 720 } };

// Dark "cinematic" cover: the hero poster (uncropped, never upscaled) fading into Void behind live text.
function coverSection(c) {
  const bg = new D.ImageRun({ type: "jpg", data: fs.readFileSync(path.join(ASSETS, "derived", "word-cover-letter-1700x2200.jpg")),
    transformation: { width: 816, height: 1056 },
    floating: { horizontalPosition: { relative: D.HorizontalPositionRelativeFrom.PAGE, offset: 0 },
      verticalPosition: { relative: D.VerticalPositionRelativeFrom.PAGE, offset: 0 },
      behindDocument: true, allowOverlap: true, wrap: { type: D.TextWrappingType.NONE } } });
  const wm = image(path.join(ASSETS, "wordmark", "astrion-wordmark-light-transparent.png"), 150, Math.round(150 / WORDMARK_ASPECT));
  const mono = (t, color) => run(t, { font: F.mono, size: pt(8), allCaps: true, characterSpacing: track(0.22, 8), color });
  return {
    properties: { page },
    headers: { default: new D.Header({ children: [new D.Paragraph({ children: [] })] }) },
    footers: { default: new D.Footer({ children: [new D.Paragraph({ children: [] })] }) },
    children: [
      new D.Paragraph({ alignment: D.AlignmentType.LEFT, children: [bg, wm] }),
      new D.Paragraph({ alignment: D.AlignmentType.LEFT, spacing: { before: 6600 }, children: [mono(noStop(c.label), C.ion)] }),
      new D.Paragraph({ alignment: D.AlignmentType.LEFT, spacing: { before: 120, after: 220, line: 240, lineRule: AUTO },
        children: [run(noStop(c.title), { font: F.display, bold: true, size: pt(c.titleSize || 36), allCaps: true, color: C.bone, characterSpacing: track(-0.01, 36) })] }),
      new D.Paragraph({ alignment: D.AlignmentType.LEFT, spacing: { after: 420, line: 300, lineRule: AUTO },
        children: [run(noStop(c.subtitle), { font: F.body, size: pt(13), color: C.bone70 })] }),
      new D.Paragraph({ alignment: D.AlignmentType.LEFT, border: { top: { style: D.BorderStyle.SINGLE, size: 8, color: C.ion, space: 8 } },
        children: [mono(c.meta || "", C.steel)] }),
    ],
  };
}

function document(o) {
  const sections = [];
  if (o.cover) sections.push(coverSection(o.cover));
  sections.push({ properties: { page }, headers: { default: header(o.headerLabel) }, footers: { default: footer(o.footerText) }, children: o.children });
  return new D.Document({ creator: o.author || "Astrion", title: o.title || (o.cover && o.cover.title) || "Astrion",
    styles: styles(o), numbering: o.numbering, sections });
}
const save = async (doc, file) => { fs.writeFileSync(file, await D.Packer.toBuffer(doc)); return file; };

module.exports = { noStop, C, F, styles, document, save, label, h1, h2, h3, lead, body, bullet, caption, callout, seam, table, figure, image, run, link, header, footer, D };
