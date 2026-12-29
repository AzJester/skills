# Word documents

Shane set these rules on 23 December 2026. They override the kit's own Word files, which use wider margins and left-aligned text, and any older S&L skill.

| Item | Rule |
|---|---|
| Page | US Letter, Word "Narrow" margins: 0.5 in on all four sides, header and footer at 0.25 in |
| Normal text | Justified. Inter 11 pt, Midnight, 1.32 line spacing, 8 pt after |
| Lists, intro, callouts | Justified, like normal text |
| Titles, headings, captions, labels, addresses, notes | Left aligned |
| Table text | 10 pt or smaller, never justified. Text columns left, number columns right |
| Table look | Midnight header with white bold text, Porcelain and white rows, Mist rules, full 7.5 in width |
| Headings | Manrope Bold: H1 26 pt Midnight, H2 16 pt Cobalt, H3 13 pt Midnight, H4 11 pt Steel. Sentence case, no final period |
| Labels, header tag, page numbers | DM Mono 9 to 9.5 pt |
| Captions and notes | Inter 9.5 pt. Captions bold and above tables, below figures |

A paragraph with forced line breaks (Shift+Enter) is left aligned, because Word stretches those lines when justified. Use separate paragraphs.

## New document

Use `scripts/sl_word.py` (needs python-docx, lxml, Pillow). Its docstring shows every call. `Report` covers reports, briefs, white papers, plans and memos. `Letter` is the letterhead.

- Lead with the answer: `intro` is the finding or the request, in one or two sentences.
- `label` is a short topic line, for example "Test plan / Sensors". `doc_type` prints in the header.
- `highlight` colors a short phrase of the title in Cobalt.
- `cover` takes a picture and puts the title on its own page. Use it for white papers and longer reports. When the picture comes from `assets/imagery`, set `cover_note` to say it is an AI-generated illustration.
- Pass real `widths` for tables so number columns stay narrow and text columns get the room. Drop to `size=9` for tables of six or more columns before you turn the page sideways.
- `mantra=True` adds the three principles on a cover. Leave it off elsewhere.
- `save()` applies the rules and runs the check. It stops with FAIL lines if anything breaks a rule.

## Existing document

    python scripts/word_rules.py apply in.docx out.docx
    python scripts/word_rules.py check out.docx

`apply` changes margins, alignment and table text size, widens full-width tables and pictures to match, and embeds the brand fonts. It leaves the wording, fonts and colors alone. To bring someone else's file fully onto the brand, rebuild it with `sl_word.py`. Pass `--no-embed` for a file that will not use the brand fonts.

## Templates in assets/templates

| File | Use |
|---|---|
| `SL-Report.dotx` | Blank report for Shane to open in Word. New tables pick up the 10 pt style by default |
| `SL-Letterhead.dotx` | Letters |
| `SL-Capabilities.dotx` | One-page service sheet. Confirm the services against what he offers now |
| `SL-Case-Study.dotx` | Case study plus an internal release page. Never send the release page outside |
| `SL-Technical-Brief.dotx` | Worked example with a cover. Its data is fictional |
| `SL-Base.docx`, `SL-Letterhead-Base.docx` | Starting files for the builder. Do not hand these over |

When he asks for a template, send the .dotx. When he asks for a document, build a .docx.

## Before you hand it over

1. The check prints PASS.
2. Convert to PDF, look at every page, and fix split tables, stranded headings and wide gaps in justified lines. Long unbroken strings such as URLs cause the gaps: turn them into linked words.
3. No bracketed prompts or sample text remain.

Fonts are embedded, so Word shows them on machines without the brand fonts. Google Docs, Pages and some phone viewers ignore embedded fonts. Send a PDF when the look matters.

A solicitation, journal or client template that sets its own format wins over these rules. Say so when that happens.
