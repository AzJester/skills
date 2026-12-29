# Astrion docx-js Implementation Patterns

Copy-paste code patterns for generating Astrion-branded Word documents with the `docx` npm package. These patterns implement the mandatory styling rules from SKILL.md.

## Document-Level Defaults

Set the Normal style to justified alignment and Verdana so any paragraph without an explicit override still renders correctly:

```javascript
const doc = new Document({
  styles: {
    default: {
      document: {
        run: {
          font: "Verdana",
          size: 22, // 11pt
        },
      },
    },
    paragraphStyles: [
      {
        id: "Normal",
        name: "Normal",
        paragraph: {
          alignment: AlignmentType.JUSTIFIED,
        },
        run: {
          font: "Verdana",
          size: 22,
        },
      },
    ],
  },
  sections: [{ children: [/* content */] }],
});
```

## Body Text (Justified)

```javascript
new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  children: [
    new TextRun({
      text: "Your body text here.",
      font: "Verdana",
      size: 22, // 11pt
    }),
  ],
});
```

## Headings (Left-Aligned)

```javascript
// Heading 1
new Paragraph({
  heading: HeadingLevel.HEADING_1,
  alignment: AlignmentType.LEFT,
  children: [
    new TextRun({
      text: "SECTION TITLE",
      font: "Verdana",
      bold: true,
      size: 32, // 16pt
      color: "442C81",
    }),
  ],
});

// Heading 2
new Paragraph({
  heading: HeadingLevel.HEADING_2,
  alignment: AlignmentType.LEFT,
  children: [
    new TextRun({
      text: "Subsection Title",
      font: "Verdana",
      bold: true,
      size: 26, // 13pt
      color: "442C81",
    }),
  ],
});

// Heading 3
new Paragraph({
  heading: HeadingLevel.HEADING_3,
  alignment: AlignmentType.LEFT,
  children: [
    new TextRun({
      text: "Paragraph Heading",
      font: "Verdana",
      bold: true,
      size: 24, // 12pt
      color: "442C81",
    }),
  ],
});
```

## Full-Width Table with Branded Styling

```javascript
new Table({
  width: { size: 100, type: WidthType.PERCENTAGE },
  rows: [
    // Header row: Force background, white text
    new TableRow({
      tableHeader: true,
      children: [
        new TableCell({
          width: { size: 30, type: WidthType.PERCENTAGE },
          shading: { type: ShadingType.SOLID, color: "442C81", fill: "442C81" },
          children: [
            new Paragraph({
              alignment: AlignmentType.LEFT,
              children: [
                new TextRun({
                  text: "Column Header",
                  font: "Verdana",
                  bold: true,
                  color: "FFFFFF",
                  size: 22,
                }),
              ],
            }),
          ],
        }),
        // ... additional header cells with same shading pattern
      ],
    }),
    // Even data row: Platinum fill
    new TableRow({
      children: [
        new TableCell({
          width: { size: 30, type: WidthType.PERCENTAGE },
          shading: { type: ShadingType.SOLID, color: "DDDDDD", fill: "DDDDDD" },
          children: [
            new Paragraph({
              alignment: AlignmentType.LEFT,
              children: [
                new TextRun({ text: "Cell data", font: "Verdana", size: 22 }),
              ],
            }),
          ],
        }),
        // ... additional data cells
      ],
    }),
    // Odd data row: no fill (white background)
    new TableRow({
      children: [
        new TableCell({
          width: { size: 30, type: WidthType.PERCENTAGE },
          children: [
            new Paragraph({
              alignment: AlignmentType.LEFT,
              children: [
                new TextRun({ text: "Cell data", font: "Verdana", size: 22 }),
              ],
            }),
          ],
        }),
        // ... additional data cells
      ],
    }),
  ],
});
```

## Helper: Build Alternating Rows

Use this pattern to generate data rows with alternating Platinum/white backgrounds:

```javascript
function buildDataRow(cells, rowIndex) {
  const isShaded = rowIndex % 2 === 0;
  return new TableRow({
    children: cells.map(({ text, widthPct }) =>
      new TableCell({
        width: { size: widthPct, type: WidthType.PERCENTAGE },
        shading: isShaded
          ? { type: ShadingType.SOLID, color: "DDDDDD", fill: "DDDDDD" }
          : undefined,
        children: [
          new Paragraph({
            alignment: AlignmentType.LEFT,
            children: [
              new TextRun({ text, font: "Verdana", size: 22 }),
            ],
          }),
        ],
      })
    ),
  });
}
```

## Page Setup

```javascript
sections: [{
  properties: {
    page: {
      size: {
        width: 12240,  // 8.5 inches in twips
        height: 15840,  // 11 inches in twips
      },
      margin: {
        top: 1440,    // 1 inch in twips
        right: 1440,
        bottom: 1440,
        left: 1440,
      },
    },
  },
  children: [/* content */],
}]
```
