---
name: sl-advanced-systems
description: Applies the S&L Advanced Systems brand (Signal Blue palette, Manrope, Inter and DM Mono, the angular S&L symbol) and Shane Turner's Word rules, which are narrow margins, justified body text and tables at 10 pt or smaller. Use for any Word document, report, brief, white paper, letter, slide deck, web page, chart, social post or graphic for S&L, S&L Advanced Systems or his consulting practice, for its logo, colors, fonts, icons, tagline or voice, and for checking or reformatting a file to match. Also use when he says S&L Milestone, S&L Solutions or Signal Blue. Replaces sl-milestone-branding.
---

# S&L Advanced Systems

Source of record: Brand Kit 5.0, "Signal Blue", 23 December 2026. The company was S&L Milestone Solutions. If an older S&L skill, memory or file shows the Obsidian and Marine palette, Garamond, or left-aligned Word text, this skill wins.

Paths are relative to this folder.

## Word rules, always

1. **Narrow margins**: 0.5 in on all four sides.
2. **Normal text is justified.** Headings, captions and labels stay left.
3. **Table text is 10 pt or smaller and never justified.** Text left, numbers right.

These come from Shane and beat the kit's own templates. They apply to Word files and to PDFs made from them, not to slides or web pages.

## Pick the path

| Task | Do this |
|---|---|
| New Word document or letter | Read `references/word.md`, build with `scripts/sl_word.py` |
| Fix or check an existing Word file | `scripts/word_rules.py apply` or `check` |
| Slides | Read `references/slides-web-graphics.md`, build with `scripts/sl_deck.py` |
| Web page, chart, icon, picture, social | Read `references/slides-web-graphics.md` |
| Colors, fonts, logo | Read `references/brand.md` |
| Any copy that speaks for the company | Read `references/voice.md` |

If python-docx, python-pptx, lxml or Pillow is missing, install it with pip.

## The brand in brief

- Colors: Midnight #102541 text, Cobalt #174ED1 accent, Steel #415873 support, Ice #DDEAFF panels, Mist #CFDBEA lines, Porcelain #F7F9FD page. Clay #A43817 warns, Deep teal #075D66 compares.
- Type: Manrope Bold headings, Inter body, DM Mono labels.
- Logo: use the files in `assets/logos`. Primary on light, Reverse on Midnight, White on Cobalt. Never retype or redraw it.
- Name: **S&L Advanced Systems**. Author line: **Shane Turner, D.B.A.**
- Promise: Turn complexity into clarity. Turn innovation into capability.
- Voice: lead with the decision or result, name the evidence and its limits, no em dashes.

## Do not

- Add classification, distribution or CUI markings, Shane's location, or private contact details unless he asks.
- Invent clients, results, credentials or a legal form such as LLC.
- Pass off AI illustrations, sample data or fictional scenarios as real.
- Mix in another company's brand.

## Finish

Render the file and look at every page. For Word, `word_rules.py check` must print PASS. Tell Shane about any rule you had to break and why.
