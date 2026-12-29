# IEEE Template Typography

Read this only when producing a formatted artifact. Skip it for markdown drafts.

## Do not build the template by hand

Download the official template rather than reconstructing the geometry. The IEEE Author Center hosts current Word and LaTeX templates per publication, and Overleaf carries the IEEEtran class as a one-click template. Building it manually is slow and produces a near-miss that reviewers notice.

Use this file for two purposes: when the user must work in Word without the official template, and when auditing whether an existing document matches the spec.

## Page geometry

| Property | Value |
|---|---|
| Paper size | US Letter, 8.5 x 11 in |
| Top margin | 0.75 in (first page often 1.0 in for the title block) |
| Bottom margin | 1.0 in |
| Left and right margins | 0.625 in |
| Columns | 2 |
| Column width | 3.5 in |
| Gutter between columns | 0.2 in |
| Column balance | Balanced on the final page |

Conference and Transactions templates differ slightly in the first-page top margin and in whether the title block spans both columns. It always spans both.

## Type

Times New Roman throughout. Nimbus Roman or Liberation Serif are acceptable metric substitutes when Times is unavailable; Georgia, Cambria and Calibri are not.

| Element | Size | Style |
|---|---|---|
| Title | 24 pt | Regular, centered, spans both columns |
| Author names | 11 pt | Regular, centered |
| Affiliations | 10 pt | Italic, centered |
| Abstract heading | 9 pt | Bold italic, run into the paragraph |
| Abstract body | 9 pt | Bold |
| Index Terms | 9 pt | Bold, run in after a bold italic heading |
| Body text | 10 pt | Regular, justified |
| Section heading | 10 pt | Small caps or caps, centered, Roman numeral |
| Subsection heading | 10 pt | Italic, flush left, capital letter |
| Sub-subsection | 10 pt | Italic, run into the paragraph, `1)` |
| Figure caption | 8 pt | Regular, below the figure |
| Table caption | 8 pt | Small caps, above the table |
| Table body | 8 pt | Regular |
| References | 8 pt | Regular, hanging indent |
| Footnotes | 8 pt | Regular |
| Author biography | 8 pt | Regular, with a 1 in square photo |

Single line spacing throughout. No extra space between paragraphs; first-line indent instead, typically 0.2 in. No space added before or after headings beyond the template's own.

Body text is justified. Hyphenation on. Widows and orphans suppressed.

## Common near-misses

These are the errors that make a document look wrong even when the content is right:

- 12 pt body text instead of 10 pt. The single most common giveaway.
- Double spacing. IEEE camera-ready is single spaced. Some instructors want double spaced drafts, which is a different thing; ask.
- 1 in margins all around instead of the asymmetric IEEE values.
- Space between paragraphs plus a first-line indent. Pick the indent.
- Table caption below the table.
- Figures placed inline in a single-column flow inside a two-column document.
- Reference list at 10 pt instead of 8 pt.
- Unbalanced final page with one column running long.

## LaTeX

Use `assets/ieeetran-skeleton.tex` as the starting point. Key points:

```latex
\documentclass[conference]{IEEEtran}   % conference paper
\documentclass[journal]{IEEEtran}      % Transactions
\documentclass[10pt,twocolumn,letterpaper]{IEEEtran}
```

Use `\IEEEtran` bibliography style (`\bibliographystyle{IEEEtran}`) with BibTeX, or `biblatex` with `style=ieee`. Both produce compliant output; IEEEtran.bst is the safer choice for submission because it is what IEEE ships.

Do not load packages that fight the class: `geometry` (breaks the column spec), `setspace` (breaks line spacing), `titlesec` (breaks heading format), `fancyhdr` (IEEE controls headers). `graphicx`, `amsmath`, `amssymb`, `booktabs`, `algorithmic` and `cite` are safe and commonly needed.

For balanced final columns in a conference paper, `\balance` from the `balance` package before the bibliography, or `flushend`.

## Word

Follow `assets/docx-style-spec.md` for the named styles to define. Build the document with the docx skill rather than by hand-formatting runs, so the styles stay consistent and the user can adjust them globally afterward.

Section numbering in Word is easier to control manually than with automatic list numbering, because IEEE mixes Roman numerals, capital letters and Arabic numerals across levels in a way Word's built-in schemes handle badly.

## Single-column exception

A large amount of "IEEE format" coursework is actually single column, double spaced, 12 pt, because the instructor wants readable drafts and only cares about the citation style. If the user is a student and has not specified, the citation system is almost certainly what they need and the two-column template is almost certainly not. Ask before spending effort on typesetting.
