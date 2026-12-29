# IEEE Manuscript Structure

## Section order

```
Title
Author block (names, affiliations, contact)
Abstract
Index Terms
I.    Introduction
II.   Related Work / Background
III.  Method / System Model / Approach
IV.   Experimental Setup
V.    Results
VI.   Discussion
VII.  Conclusion
      Appendix / Appendices
      Acknowledgment
      References
      Author biographies (journal papers only)
```

Sections III through VI flex by paper type. A theory paper replaces Experimental Setup with Analysis. A systems paper may merge Results and Discussion. What does not flex: Introduction is first and numbered, Conclusion is last of the numbered sections, References is last of everything except biographies.

Appendices sit after the Conclusion and before the Acknowledgment. Label them `APPENDIX` when there is one, `APPENDIX A`, `APPENDIX B` when there are several.

## Heading numbering

```
I. INTRODUCTION                      Roman numeral, all caps, centered in template
A. Experimental Setup                Capital letter, title case, italic in template
  1) Sensor calibration:             Arabic numeral with close paren, run into the paragraph
    a) Drift correction:             Lowercase letter, run in
```

Introduction and Conclusion are numbered. `ACKNOWLEDGMENT` and `REFERENCES` are not numbered. Appendix headings are not numbered with Roman numerals.

The spelling is `Acknowledgment`, singular, one `e`. IEEE uses American spelling throughout.

## Title

Concise, specific, no more than about 12 words. Sentence-style capitalization in some publications and title-style in others; the template's own sample title tells you which. Avoid acronyms in the title unless the acronym is more recognizable than the expansion (`MIMO`, `GPS`, `CMOS`). No question marks, no colons splitting a cute phrase from the real title.

## Author block

Names in publication form, affiliations below, one corresponding author with an email. Journal papers use a footnote on the first page for manuscript dates, funding and contact details. Conference papers put affiliations directly under the names.

For double-blind venues, strip the author block and any self-identifying acknowledgment, and neutralize self-citations ("our earlier work [4]" becomes "earlier work [4]").

## Abstract

One paragraph. 150 to 250 words for most publications; some Letters cap at 100. No citations, no equations, no footnotes, no undefined acronyms, no figures referenced.

Structure that works: one sentence of context, one of the gap, two or three on what was done, two on the quantified result, one on the implication. Give numbers. An abstract that says "results show significant improvement" wastes the most-read paragraph of the paper.

## Index Terms

Alphabetized, comma-separated, sentence-capitalized except proper nouns and acronyms, period at the end. Five to eight terms. Draw from the IEEE Thesaurus when the venue requires it.

```
Index Terms—Autonomous systems, model-based test, sensor fusion, test and
evaluation, verification.
```

## Figures and tables

Figure captions sit **below** the figure. Table captions sit **above** the table. Getting this backwards is one of the most visible formatting errors.

```
Fig. 1. Block diagram of the proposed estimator.

TABLE I
CONVERGENCE TIME BY SENSOR CONFIGURATION
```

Figures use `Fig.` abbreviated with a period, Arabic numerals, sentence capitalization, and a period at the end of the caption. Tables use `TABLE` plus a Roman numeral, with the caption in all caps or small caps per the template.

In body text, `Fig. 3` mid-sentence. Spell out `Figure 3` only when it opens a sentence. Tables are always `Table I`, never abbreviated.

Every float must be cited in the text before it appears. Floats are placed at the top of a column where possible. Multi-part figures use `Fig. 2(a)` and `Fig. 2(b)`.

Axis labels carry quantity and unit: `Frequency (GHz)`, not `Freq`. Figures must be legible in grayscale, since color is not guaranteed in print. Do not encode meaning in color alone.

## Equations

Numbered consecutively in parentheses, flush right:

```
    y = Hx + n                                        (1)
```

Reference them as `(1)`. Not `Eq. (1)`, not `equation (1)`. Exception: at the start of a sentence, write `Equation (1) describes...`

Punctuate equations as part of the sentence that contains them. A displayed equation ending a sentence takes a period. One introduced by "where" continues with a comma.

```
The received signal is modeled as

    y = Hx + n,                                       (2)

where H is the channel matrix and n is additive noise.
```

Define every symbol at first use. Italicize scalar variables, bold vectors and matrices, upright roman for units, operators and function names (`sin`, `log`, `max`, `d` in a differential).

## Acronyms and abbreviations

Expand on first use in the body with the acronym in parentheses, then use the acronym exclusively. Do not expand in the title unless necessary. Do not expand in the abstract and then again in the Introduction; the abstract stands alone, so expansion in both places is correct and expected.

Never define an acronym you use fewer than three times. Never use an undefined acronym in a caption, since captions are read out of order.

## References section

Numbered in order of first appearance. Hanging indent in the template. Every entry cited, every citation listed. See `reference-formats.md`.

## Author biographies

Journal papers only. One paragraph per author, 100 words or less, third person, starting with degrees in chronological order, then positions held, then current position and research interests, then society memberships and awards. Conference papers omit these entirely.

## Supplementary material

Video, code, datasets and extended proofs go in supplementary files, cited in the text as such. Do not put load-bearing content there. A reviewer may never open it.

## Length

Conference papers are typically capped at 6 to 8 pages including references, with over-length page charges. Transactions papers run 8 to 14 pages with charges beyond a threshold. Letters run 3 to 5. Check the venue. Trimming for length after the paper is typeset is much harder than writing to the limit, so establish the limit before drafting.
