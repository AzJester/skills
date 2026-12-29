# Presentations

The kit ships the Astrion Edge presentation system: `assets/presentation/Astrion_Edge_PowerPoint_Template.pptx` (16:9, 13.33 x 7.5 in, 19 sample slides, 20 named layouts), its 19-page preview `Astrion_Edge_PowerPoint_Template_Preview.pdf` rendered with the intended fonts, and `README.txt`.

Kit instructions, verbatim in substance: use the template as a starting point, not as finished copy. Replace all sample narrative, metrics and dates (including the illustrative 5,500 embedded engineers figure and the August date) with approved current information. Preserve the presentation system and use Archivo, Space Grotesk and JetBrains Mono. The template file itself must stay byte-exact: always work on a copy and never rewrite its historical language in place.

## Which path

- User asks for a PowerPoint or .pptx: build from the template with the pptx skill (below).
- User asks for "a deck" or "slides" with no format and the Slides artifact type is available: build in Slides using this brand (palette, type, surfaces, rules below), with images from `assets/`. Offer the .pptx path if they need PowerPoint.

## Building a .pptx from the template

Load the pptx skill and follow its "Editing existing decks and templates" workflow on a copy of the template:

1. `cp <skill-dir>/assets/presentation/Astrion_Edge_PowerPoint_Template.pptx work/deck.pptx`
2. Map each section of the content to one of the 19 sample slides (table below). The sample slides carry the finished design as free-positioned shapes; the named layouts carry placeholders but plain styling, so duplicate sample slides rather than adding blank layouts.
3. Do all structure first with the pptx skill's `add_slide.py` (duplicate) and `<p:sldIdLst>` edits (delete, reorder), then `clean.py`.
4. Replace text run by run inside the slide XML so the formatting survives. Keep uppercase titles uppercase. The sample titles and subtitles end in periods ("THE MISSION BREAKS BETWEEN SYSTEMS."); new titles and subtitles have none.
5. Swap images only with kit imagery (`assets/imagery/`, `assets/domains/`, `assets/hero/`) or approved mission imagery the user supplies. Images that need text over them must leave negative space.
6. Delete the GUIDE slide (19) from audience-facing decks. Remove any slide you did not use.
7. Install fonts (`bash <skill-dir>/scripts/install_fonts.sh`), render, inspect every slide, then run the pptx skill's `validate.py out.pptx --original <template>` and the `brand-check` script.

## Slide map

| # | Layout | Job | Template guidance |
|---|---|---|---|
| 1 | COVER — CINEMATIC | High-stakes external or executive opening | One image, one title, one metadata line. Use approved imagery with negative space for copy |
| 2 | COVER — EXECUTIVE | Formal or print-first opening | No imagery; title under two lines |
| 3 | SECTION — TRANSITION | Between chapters | Change the section code, declaration and image. Declare a strategic shift, not a topic name |
| 4 | AGENDA — BRIEFING ROUTE | The route to a decision | Three to six chapters, each stating the question or outcome it owns |
| 5 | STATEMENT — THESIS | One governing claim | Never add a second argument |
| 6 | CONTENT — CORE NARRATIVE | Default workhorse | Left column the claim, right column the consequence or proof; under about 100 words |
| 7 | CONTENT — NARRATIVE + IMAGE | Claim with visual evidence | Image right, compact copy left |
| 8 | VISUAL — FULL BLEED | Visual evidence | Short caption; distinguish concept visualization from documentary imagery |
| 9 | CONTENT — COMPARISON | Before/after, A/B, current/future | Same dimensions both sides; cyan goes to the recommended or target state |
| 10 | CONTENT — THREE-PART LOGIC | Three reinforcing capabilities, priorities or phases | Do not turn the fields into rounded cards |
| 11 | DATA — METRICS | One dominant number | At most two supporting proof points; cyan marks the signal, not every number |
| 12 | DATA — CHART + MEANING | A chart that drives a decision | Native editable chart; replace every illustrative value; title states the conclusion; side column says why it matters (signal light surface) |
| 13 | DATA — TABLE / MATRIX | Exact mappings, requirements, owners, criteria | Split the table before body type drops below 16 pt (signal light surface) |
| 14 | SYSTEM — MISSION FLOW | Three to five sequential handoffs | Neutral solid lines for flow; cyan for the critical path |
| 15 | SYSTEM — TIMELINE | Three to six milestones | Show status, ownership and the decision gate |
| 16 | SYSTEM — ARCHITECTURE | Layered systems or capability stacks | Critical seam in cyan, supporting relationships neutral |
| 17 | FOOTPRINT — DOMAINS | Domains, sites, ranges, reach | Swap the image for an approved map when geography must be exact |
| 18 | CLOSE — DECISION | End on a decision, action, owner or question | Never a generic thank-you slide |
| 19 | GUIDE — TEMPLATE USE | Rules for authors | Keep in the working template; remove from exports |

## The system rules (from the template's guide slide)

1. **One claim.** Every slide owns one narrative job and one point the presenter can say aloud. The title is that point, written as a statement with no closing period.
2. **One focal point.** A decisive image, metric, chart or system view, not a collection of cards.
3. **One cyan signal.** Cyan carries meaning: the active state, the critical path, or the decision-driving series.
4. **Three surfaces.** Cinematic dark for impact, operational dark for narrative, signal light for data and print.

Also: "Every section should create the need for the one that follows." Titles are uppercase Archivo Bold; labels are JetBrains Mono caps; the wordmark sits top left as spaced Space Grotesk text on cover, section, visual and close slides.

The template's built-in cyan is `#38DBF0` and its light surface `#F3F4F1` with `#111418` text. Keep those inside template-derived decks so new and existing slides match.

## Building in the Slides artifact type (or from scratch)

Recreate the same system: 16:9; Void background for most slides, one cinematic cover from `assets/hero/astrion-hero-calm-pulse-poster.jpg` or a kit image with a Void scrim on the text side; Signal Light slides for charts and tables; Archivo bold uppercase titles at 36 to 40 pt (the condensed 800 / 78% style is allowed here because these render from web fonts); body 16 to 20 pt in Bone 70% on dark; JetBrains Mono caps labels with section codes ("01 / MISSION"); a short Ion seam under cover and statement titles; Ion used once per slide. Keep the 19-layout vocabulary above as the menu of slide types.

## Handling markings

The template does not invent handling markings and neither should any deck built from it. For CUI or classified material, tell the user to use Astrion Security's approved master.
