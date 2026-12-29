# Venue Variants

"IEEE format" means different things depending on where the document is going. Establish the venue before formatting.

## Transactions and journal papers

Full length, 8 to 14 pages typical, page charges beyond the threshold. `\documentclass[journal]{IEEEtran}`.

Requires: author biographies with photos, a first-page footnote carrying manuscript dates and funding, Index Terms, a structured abstract of 150 to 250 words.

Peer reviewed with revision rounds, so the submitted version is double spaced in some Transactions and single spaced in others. The author kit says which. Camera-ready is always the two-column single-spaced form.

Reference lists run long. 30 to 60 entries is normal and a thin list reads as inadequate literature coverage.

## Conference papers

Typically 6 to 8 pages including references, hard limit, over-length charges or outright rejection. `\documentclass[conference]{IEEEtran}`.

Requires: affiliations under the author names, Index Terms in most cases.

Omits: author biographies, the first-page manuscript-history footnote.

Many conferences are double blind. Strip the author block, strip identifying acknowledgments, neutralize self-citations. IEEE conference papers also require the copyright notice block on the first page for some venues, which the template provides as a commented-out block.

Conference reference entries commonly use the `in 2024 IEEE Int. Conf. ...` form rather than `in Proc. ...`. Match the venue's sample paper.

## Letters

3 to 5 pages, sometimes 4 pages hard. Abstract capped near 100 words in some Letters publications. Compressed structure: Introduction, Method, Results, Conclusion, with Related Work folded into the Introduction.

Reference lists are short by design, often capped at 15 to 20 entries.

## Magazines

IEEE Spectrum, Computer, Security & Privacy and similar. Substantially different from Transactions: accessible prose, fewer equations, sidebars, a much shorter reference list, sometimes an informal citation style. Do not apply Transactions conventions to a magazine piece. Get the specific author guidelines.

## Theses and dissertations

The university's format requirements override IEEE. Typically single column, double spaced, 12 pt, 1 in or wider margins for binding, with IEEE used only for the citation and reference style. Chapters replace sections, and numbering runs `1.1`, `1.2` rather than `I`, `A`.

Confirm what the graduate college requires before applying any IEEE typography.

## Coursework and lab reports

The most common real case, and the one most often over-engineered. When a student says "my professor wants IEEE format," the professor almost always means the bracketed citation system and the numbered reference list. They usually do not mean the two-column camera-ready template, and often explicitly want single column double spaced for margin comments.

Default to: single column, 12 pt, double spaced, 1 in margins, IEEE citations and reference list, numbered sections. Ask before building the two-column template.

If the assignment sheet is available, read it. It overrides everything in this skill.

## Standards contributions and working documents

IEEE standards drafts use their own style guide, not the publication style in this skill. Do not apply Transactions formatting to a standards contribution.

## Quick reference

| | Transactions | Conference | Letters | Coursework |
|---|---|---|---|---|
| Length | 8-14 pp | 6-8 pp | 3-5 pp | per assignment |
| Columns | 2 | 2 | 2 | usually 1 |
| Abstract | 150-250 w | 150-250 w | ~100 w | per assignment |
| Index Terms | yes | usually | yes | rarely |
| Biographies | yes | no | no | no |
| Double blind | no | often | varies | no |
| Typical refs | 30-60 | 15-30 | 10-20 | 5-15 |
