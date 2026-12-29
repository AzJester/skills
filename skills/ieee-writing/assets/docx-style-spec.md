# Word Style Spec for IEEE

Define these named styles rather than hand-formatting runs, so the document stays consistent and the user can adjust globally.

Build the file with the docx skill. Read that skill before writing any code that produces a .docx.

## Page setup

- Paper: Letter, 8.5 x 11 in
- Margins: top 0.75 in, bottom 1.0 in, left 0.625 in, right 0.625 in
- Columns: 2, width 3.5 in, spacing 0.2 in
- Title block: continuous section break so the title spans one column across the full width, body in two columns below

For the single-column coursework variant, use 1 in margins all around, one column, and change body spacing to double. Everything else below still applies.

## Styles

| Style name | Font | Size | Format | Spacing |
|---|---|---|---|---|
| IEEE Title | Times New Roman | 24 pt | Regular, centered | 0 before, 12 after |
| IEEE Author | Times New Roman | 11 pt | Regular, centered | 0 before, 0 after |
| IEEE Affiliation | Times New Roman | 10 pt | Italic, centered | 0 before, 10 after |
| IEEE Abstract | Times New Roman | 9 pt | Bold, justified | 0 before, 6 after |
| IEEE Keywords | Times New Roman | 9 pt | Bold, justified | 0 before, 12 after |
| IEEE Heading 1 | Times New Roman | 10 pt | Small caps, centered | 12 before, 6 after |
| IEEE Heading 2 | Times New Roman | 10 pt | Italic, left | 6 before, 3 after |
| IEEE Heading 3 | Times New Roman | 10 pt | Italic, run-in | inherit body |
| IEEE Body | Times New Roman | 10 pt | Justified, first line 0.2 in | 0 before, 0 after, single |
| IEEE Caption Figure | Times New Roman | 8 pt | Regular, centered | 6 before, 12 after |
| IEEE Caption Table | Times New Roman | 8 pt | Small caps, centered | 12 before, 6 after |
| IEEE Table Text | Times New Roman | 8 pt | Regular | 0 before, 0 after |
| IEEE Reference | Times New Roman | 8 pt | Hanging indent 0.2 in | 0 before, 0 after |
| IEEE Footnote | Times New Roman | 8 pt | Regular | 0 before, 0 after |
| IEEE Biography | Times New Roman | 8 pt | Justified | 0 before, 6 after |

Single line spacing on everything unless the venue or instructor asks for double. No space between body paragraphs; the first-line indent does that work.

## Section numbering

Number headings manually. Word's built-in multilevel list schemes handle the IEEE mix of Roman numerals, capital letters and Arabic numerals badly, and automatic numbering breaks when a heading is deleted mid-document.

```
I. INTRODUCTION
A. Subsection Title
  1) Sub-subsection:
```

Do not number ACKNOWLEDGMENT or REFERENCES.

## Figures and tables

Insert figures as inline images anchored in their own paragraph, styled IEEE Caption Figure below them. Tables get IEEE Caption Table above.

Figures wider than 3.5 in must span both columns, which in Word means placing them in a full-width section or a floating frame anchored to the top of the page. This is fiddly. If several figures need full width, LaTeX is the better tool and it is worth telling the user so.

## Reference list

Use the IEEE Reference style with a hanging indent and manual bracketed numbers, `[1]`, `[2]`. Do not use Word's automatic numbered list; it fights the hanging indent and renumbers unpredictably when entries are reordered.

Word's built-in IEEE citation style in the References ribbon is close but not exact and mishandles several source types. Zotero, Mendeley and EndNote all ship a more accurate IEEE style. Recommend one of those when the user has more than about 15 sources.

## What to hand the user

The .docx plus a one-line note on which variant was built (two-column camera-ready or single-column coursework) so they can catch a wrong assumption immediately.
