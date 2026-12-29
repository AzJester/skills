---
name: ieee-writing
description: Write, format, convert and audit documents in IEEE style — the numbered bracketed citation system, the IEEE reference list, and the IEEE manuscript and two-column template. Use this skill whenever the user mentions IEEE format, IEEE style, IEEE citations, an IEEE Transactions or conference or Letters submission, an author kit, IEEEtran, a two-column paper, bracketed or numbered citations, or says their professor, advisor, journal or reviewer wants IEEE. Also trigger when the user asks to format or fix a bibliography or reference list, renumber citations, convert references from APA, MLA, BibTeX, Chicago or raw URLs into a numbered style, structure an engineering or computer science paper, check a draft for citation or formatting compliance, or produce a paper for an electrical engineering, computer science, telecommunications, robotics or aerospace venue — even if they never say the word "IEEE." Do NOT use for APA, MLA, Chicago, Vancouver or AMA output; those are different styles.
---

# IEEE Writing

Encoded from the IEEE Reference Guide, 2024 revision, plus the IEEE Editorial Style Manual for prose conventions. IEEE revises these, so for a real submission treat the venue's own author kit as authoritative over this skill.

IEEE style is a lookup-and-verify domain, not a judgment domain. You already half-know it, and that is the problem: recalled IEEE references come out looking right and being wrong in the punctuation, the abbreviation or the ordering. Reviewers and instructors catch exactly those errors.

So work by exemplar, not by memory. Find the matching pattern in `references/reference-formats.md`, copy its punctuation shape, substitute the content. Then run the validator before you hand anything back.

## Pick a mode

Read the request and route:

| The user wants | Mode | Go to |
|---|---|---|
| A bibliography formatted, citations fixed or renumbered, sources converted from another style | **Format** | Below, then `references/reference-formats.md` |
| A paper drafted, restructured or assembled into IEEE manuscript form | **Author** | Below, then `references/manuscript-structure.md` |
| An existing draft checked against IEEE rules, with findings reported | **Audit** | Below, then run the validator first |

Modes combine. "Write my related work section and format the citations" is Author plus Format. When the request is ambiguous, the cheapest read is what artifact they have in hand: a pile of sources means Format, an outline or draft means Author, a finished paper plus anxiety means Audit.

## Establish the target before formatting anything

Two questions change the output, and guessing wrong wastes the user's time:

1. **Venue.** A Transactions submission, a conference paper, a thesis chapter and a lab report have different requirements. Author biographies belong in journal papers and not conference papers. Coursework often wants single column even when the instructor says "IEEE format." See `references/venue-variants.md`.
2. **Output format.** LaTeX with IEEEtran is the path of least resistance for a real submission and the default when the user has no stated constraint. Word is what most coursework and internal review actually requires. Markdown is fine for a draft that will be pasted somewhere else.

Ask only if the answer is not inferable. A user who says "my professor wants IEEE" is doing coursework in Word. A user who says "Transactions on Signal Processing" is in LaTeX.

For a real submission, the venue's own author kit overrides this skill. IEEE revises the Reference Guide and individual publications carry their own quirks (author count before `et al.`, whether `Proc.` appears in conference entries, page limits). Say so once, do not belabor it, and point the user at the IEEE Author Center rather than inventing a rule.

## Format mode

1. Read `references/reference-formats.md`. Identify the type of every source. Type identification is where most errors originate: an arXiv paper is a preprint and not a journal article, a conference paper posted on a personal site is still a conference paper, an IEEE standard is not a book.
2. Order the list by first appearance in the text. Not alphabetically. This is the single most common failure when converting from APA and it is worth checking twice.
3. Abbreviate journal titles using `assets/journal-abbreviations.tsv`. Do not abbreviate from memory. If a title is not in the file, apply the word-level rules at the top of that file and say which entries you were unsure about.
4. Fix in-text citations to bracketed numerals. Watch for author-date leakage (`Smith [7] argues` is fine, `(Smith, 2019)` is not) and for `[1, 3, 6]` where IEEE wants `[1], [3], [6]`.
5. Run the validator. Fix what it reports.
6. Report anything you could not resolve: missing DOIs, sources with no retrievable page range, entries where the type was genuinely unclear. Do not silently invent a volume number or an access date.

Never fabricate bibliographic data. A missing page range is reported as missing, not filled with plausible numbers. This matters more here than in most writing tasks because a fabricated DOI or volume looks authoritative and survives into a published paper.

## Author mode

1. Read `references/manuscript-structure.md` for section order, heading numbering, caption placement, abstract limits and equation handling.
2. Read `references/template-typography.md` only if you are producing a formatted artifact (LaTeX, docx). Skip it for markdown drafts.
3. For LaTeX, start from `assets/ieeetran-skeleton.tex`. For Word, follow `assets/docx-style-spec.md` and use the docx skill for the mechanics of building the file.
4. Write the prose to `references/prose-style.md`: units, numbers, abbreviation-on-first-use, `Acknowledgment` singular and American spelling, no first-person plural where the venue forbids it.
5. Assemble the reference list per Format mode.
6. Run the validator.

Draft substance before formatting. A perfectly typeset paper with a weak contribution statement is a worse deliverable than a plain-markdown paper with a sharp one. If the user's Introduction does not state the contribution explicitly, say so.

## Audit mode

1. Run the validator first. It catches the mechanical errors faster and more reliably than reading.
2. Then read for what the script cannot see: section order, whether the abstract contains citations or equations (it should not), whether captions sit on the correct side of their float, whether the contribution is stated, whether acronyms are expanded on first use.
3. Report as a findings table: location, what is wrong, the corrected form. Group by severity, with anything that would trigger a desk reject or a lost grade first.
4. Offer to apply the fixes. Do not apply them unasked to a document the user may have under review elsewhere.

## Always run the validator

```bash
python scripts/check_ieee.py <path-to-file>
```

It accepts `.tex`, `.md`, `.txt` and `.bib`-adjacent text, and checks the things that are deterministic and unreliable when eyeballed:

- reference list order against order of first in-text appearance
- numbering gaps, duplicate entries, cited-but-unlisted, listed-but-uncited
- bracket syntax, comma-separated groups, `reference [7]` phrasing, author-date leakage
- per-type punctuation: quotes around article titles, `vol.` / `no.` / `pp.` presence and order, `doi:` casing, three-letter month abbreviation
- unabbreviated journal titles
- caption side and `Fig.` abbreviation, table numbering in Roman numerals
- equation references written as `Eq. (1)` instead of `(1)`

Add `--json` for machine-readable output, `--strict` to treat warnings as failures.

Fix what it reports before returning the document. A skill that ends with generation is worse than one that ends with a verification gate, and this is that gate. If the script cannot parse a file, say so rather than skipping the check silently.

## Precedence over other skills

Skills do not know about each other, so resolve these explicitly.

**IEEE beats personal and corporate branding.** If `shane-docx-branding`, `astrion-brand`, `mcbranding`, `brand-styler`, `dod-brand` or any similar skill is also active, IEEE typography wins for the paper itself: Times New Roman, IEEE column geometry, IEEE heading numbering. Brand palettes and display fonts do not belong in an IEEE submission. A cover memo or transmittal letter wrapped around the paper can follow the brand skill.

**Anti-AI voice guardrails apply partially.** Bans on filler openers, hollow closers, throat-clearing and manufactured emphasis still hold. Bans that fight academic register do not: IEEE prose legitimately uses the passive voice for method description, hedged claims for results that do not warrant certainty, and formulaic section transitions ("Section IV describes the experimental setup"). Keep the voice discipline, drop the register objection.

**Never co-apply Simplified Technical English.** `ste-writing` targets a controlled vocabulary for maintenance procedures. IEEE academic prose is the opposite register. If the user wants both, they want two documents.

## What to hand back

Format mode: the reference list, the corrected in-text citations, a short note on anything unresolved.

Author mode: the artifact, in the requested format, plus the validator's clean run.

Audit mode: the findings table. Nothing else unless asked.

Skip the preamble in all three. The user asked for IEEE output, not a description of IEEE.
