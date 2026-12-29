# S&L Milestone Consulting: docx-js Implementation Patterns

Copy-paste code patterns for generating S&L Milestone-branded Word documents with the `docx` npm package. These patterns implement the mandatory styling rules from SKILL.md.

## Brand Color Constants

Always define these at the top of every document generation script:

```javascript
const OBSIDIAN = "1C1C1E";
const MARINE = "1E5470";
const ACCENT = "5A9AB5";
const LIGHT_BG = "F0F4F6";
const DARK_TEXT = "141416";
const WHITE = "FFFFFF";
const MED_GRAY = "5A5A5C";
const LIGHT_GRAY = "E8EAEC";
```

## Document-Level Defaults

Set Garamond as the default body font so any paragraph without explicit styling renders correctly:

```javascript
const doc = new Document({
  styles: {
    default: {
      document: {
        run: {
          font: "Garamond",
          size: 24, // 12pt
          color: DARK_TEXT,
        },
      },
    },
    paragraphStyles: [
      {
        id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Aptos", size: 36, bold: true, color: OBSIDIAN },
        paragraph: { spacing: { before: 240, after: 240 }, outlineLevel: 0 },
      },
      {
        id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Aptos", size: 28, bold: true, color: OBSIDIAN },
        paragraph: { spacing: { before: 480, after: 180 }, outlineLevel: 1 },
      },
      {
        id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Aptos", size: 24, bold: true, color: MARINE },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 2 },
      },
    ],
  },
  sections: [{ children: [/* content */] }],
});
```

## Page Setup

```javascript
sections: [{
  properties: {
    page: {
      size: {
        width: 12240,   // 8.5 inches
        height: 15840,  // 11 inches
      },
      margin: {
        top: 1440,      // 1 inch
        right: 1440,    // 1 inch
        bottom: 1440,   // 1 inch
        left: 1800,     // 1.25 inches (binding clearance)
      },
    },
  },
  children: [/* content */],
}]
// Content width = 12240 - 1440 - 1800 = 9000 DXA
```

## Headings

```javascript
// Heading 1 (report titles, major sections)
new Paragraph({
  heading: HeadingLevel.HEADING_1,
  children: [
    new TextRun({ text: "Report Title", font: "Aptos", size: 36, bold: true, color: OBSIDIAN }),
  ],
})

// Heading 2 (section headers)
new Paragraph({
  heading: HeadingLevel.HEADING_2,
  children: [
    new TextRun({ text: "Section Header", font: "Aptos", size: 28, bold: true, color: OBSIDIAN }),
  ],
})

// Heading 3 (subsections)
new Paragraph({
  heading: HeadingLevel.HEADING_3,
  children: [
    new TextRun({ text: "Subsection Header", font: "Aptos", size: 24, bold: true, color: MARINE }),
  ],
})

// Heading 4 (detail level)
new Paragraph({
  spacing: { before: 180, after: 120 },
  children: [
    new TextRun({ text: "Detail Header", font: "Aptos", size: 22, color: MARINE }),
  ],
})
```

## Body Text

```javascript
new Paragraph({
  spacing: { after: 120, line: 312 },  // 6pt after, 1.3x line spacing
  children: [
    new TextRun({ text: "Body text content.", font: "Garamond", size: 24, color: DARK_TEXT }),
  ],
})
```

## Callout Box

```javascript
new Paragraph({
  spacing: { before: 120, after: 120, line: 312 },
  indent: { left: 360, right: 360 },
  border: { left: { style: BorderStyle.SINGLE, size: 12, color: ACCENT, space: 8 } },
  children: [
    new TextRun({
      text: "Key Finding: This is the callout text.",
      font: "Garamond", size: 22, italics: true, color: DARK_TEXT,
    }),
  ],
})
```

## Section Label (above tables or callout boxes)

```javascript
new Paragraph({
  spacing: { before: 300, after: 120 },
  children: [
    new TextRun({
      text: "SECTION LABEL",
      font: "Aptos", size: 18, bold: true, color: MARINE, characterSpacing: 60,
    }),
  ],
})
```

## Tables

### Border and Margin Definitions

```javascript
const thinBorder = { style: BorderStyle.SINGLE, size: 1, color: LIGHT_GRAY };
const thinBorders = { top: thinBorder, bottom: thinBorder, left: thinBorder, right: thinBorder };
const cellMargins = { top: 80, bottom: 80, left: 120, right: 120 };
```

### Full-Width Table with Branded Styling

Content width with 1.25"/1" left/right margins = 9000 DXA.

```javascript
const CONTENT_WIDTH = 9000;
const colWidths = [3000, 6000]; // Must sum to CONTENT_WIDTH

new Table({
  width: { size: CONTENT_WIDTH, type: WidthType.DXA },
  columnWidths: colWidths,
  rows: [
    // Header row: Obsidian background, white text
    new TableRow({
      tableHeader: true,
      children: [
        new TableCell({
          width: { size: colWidths[0], type: WidthType.DXA },
          borders: thinBorders,
          margins: cellMargins,
          shading: { fill: OBSIDIAN, type: ShadingType.CLEAR },
          children: [new Paragraph({
            spacing: { before: 0, after: 0 },
            children: [new TextRun({
              text: "Column Header", font: "Aptos", size: 20, bold: true, color: WHITE,
            })],
          })],
        }),
        new TableCell({
          width: { size: colWidths[1], type: WidthType.DXA },
          borders: thinBorders,
          margins: cellMargins,
          shading: { fill: OBSIDIAN, type: ShadingType.CLEAR },
          children: [new Paragraph({
            spacing: { before: 0, after: 0 },
            children: [new TextRun({
              text: "Column Header", font: "Aptos", size: 20, bold: true, color: WHITE,
            })],
          })],
        }),
      ],
    }),
    // Data rows use the helper below
  ],
})
```

### Helper: Build Alternating Rows

```javascript
function buildDataRow(cells, rowIndex, colWidths) {
  const isShaded = rowIndex % 2 === 0;
  return new TableRow({
    children: cells.map((text, i) =>
      new TableCell({
        width: { size: colWidths[i], type: WidthType.DXA },
        borders: thinBorders,
        margins: cellMargins,
        shading: isShaded
          ? { fill: LIGHT_BG, type: ShadingType.CLEAR }
          : undefined,
        children: [new Paragraph({
          spacing: { before: 0, after: 0 },
          children: [new TextRun({ text, font: "Aptos", size: 20, color: DARK_TEXT })],
        })],
      })
    ),
  });
}
```

### Layout Table (label/value pairs, no header row)

```javascript
function layoutRow(label, value, colWidths) {
  return new TableRow({
    children: [
      new TableCell({
        width: { size: colWidths[0], type: WidthType.DXA },
        borders: thinBorders,
        margins: cellMargins,
        shading: { fill: LIGHT_BG, type: ShadingType.CLEAR },
        children: [new Paragraph({
          spacing: { before: 0, after: 0 },
          children: [new TextRun({ text: label, font: "Aptos", size: 18, bold: true, color: OBSIDIAN })],
        })],
      }),
      new TableCell({
        width: { size: colWidths[1], type: WidthType.DXA },
        borders: thinBorders,
        margins: cellMargins,
        children: [new Paragraph({
          spacing: { before: 0, after: 0 },
          children: [new TextRun({ text: value, font: "Garamond", size: 20, color: DARK_TEXT })],
        })],
      }),
    ],
  });
}
```

## Headers and Footers

```javascript
headers: {
  default: new Header({
    children: [
      new Paragraph({
        border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: MARINE, space: 4 } },
        spacing: { after: 0 },
        children: [
          new TextRun({
            text: "S&L MILESTONE CONSULTING",
            font: "Aptos", size: 16, bold: true, color: OBSIDIAN, characterSpacing: 80,
          }),
          new TextRun({ text: "\tDocument Title", font: "Aptos", size: 16, color: MED_GRAY }),
        ],
        tabStops: [{ type: TabStopType.RIGHT, position: TabStopPosition.MAX }],
      }),
    ],
  }),
},
footers: {
  default: new Footer({
    children: [
      new Paragraph({
        border: { top: { style: BorderStyle.SINGLE, size: 4, color: LIGHT_GRAY, space: 4 } },
        spacing: { before: 0 },
        children: [
          new TextRun({ text: "S&L Milestone Consulting", font: "Aptos", size: 14, color: MED_GRAY }),
          new TextRun({ text: "\tPage ", font: "Aptos", size: 14, color: MED_GRAY }),
          new TextRun({ children: [PageNumber.CURRENT], font: "Aptos", size: 14, color: MED_GRAY }),
        ],
        tabStops: [{ type: TabStopType.RIGHT, position: TabStopPosition.MAX }],
      }),
    ],
  }),
},
```

## Required Imports

Every S&L Milestone document script needs these imports from the docx package:

```javascript
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, HeadingLevel, BorderStyle, WidthType,
  ShadingType, VerticalAlign, PageNumber, PageBreak, TabStopType, TabStopPosition
} = require("docx");
const fs = require("fs");
```
