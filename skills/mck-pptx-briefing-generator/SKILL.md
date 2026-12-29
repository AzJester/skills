---
name: mck-pptx-briefing-generator
description: Convert finished deck content into a copy-pasteable Claude-in-PowerPoint build instruction set with brand colors, slide layouts, and dimensions. Use whenever the user asks to "generate a PowerPoint briefing," "turn this content into PPTX instructions," "build the deck in PowerPoint," "create a Claude in PowerPoint prompt," "format this for Claude in PowerPoint," "produce build instructions for my deck," or anything similar involving the handoff from finished content to slide construction. Also trigger when slide content (titles, bullets, callouts, speaker notes) is complete and the user asks for the next step in producing the actual deck file. Runs a brand intake (primary, accent, body, dark colors; logo placement; font sizes), assigns each slide a layout type (COVER, TITLE+BULLETS, TABLE, THREE-COLUMN, FOUR-CARD, PROCESS, CLOSING), and emits exact build instructions with dimensions and placement. For managers and consultants ready to convert reviewed content into a finished slide file.
---

# PPTX Briefing Generator

Converts approved deck content into a single copy-pasteable instruction block for Claude in PowerPoint. The skill runs a brand intake, assigns each slide an appropriate layout type, and writes exact build instructions with colors, fonts, dimensions, and placement filled in.

This skill is the last step in the McKinsey deck pipeline. It assumes the content has already passed mck-action-title-reviewer, mck-storyline-reviewer, and mck-slide-content-reviewer. If the user invokes this skill on un-reviewed content, the output will faithfully render whatever was given, including any logical flaws.

## Operating principles

1. **Brand intake first.** Before generating any briefing, collect the brand specifications. Without colors and font sizes, the output cannot be a complete build instruction.

2. **One layout per slide.** Each slide gets exactly one layout type from the supported set. The skill decides based on content shape, not the user's preference. If the user wants a specific layout that does not match the content, push back and explain.

3. **Exact instructions, not suggestions.** The output is a build instruction set. Every dimension, color hex code, font size, and position is specified. The downstream operator (Claude in PowerPoint or a human) should not need to make creative decisions.

4. **Slide-by-slide pacing.** The instruction block tells Claude in PowerPoint to build one slide, wait for feedback, then build the next. Batch building introduces compounding errors.

5. **Default fallback.** If the user does not have brand colors, the skill suggests defaults that work for most professional contexts (navy primary, orange accent, dark gray body, near-black background) and notes they can be replaced.

## Required inputs

- **Approved deck content.** Title, bullets, callout, speaker notes, source tags for every slide. Output from mck-deck-builder or equivalent.
- **Brand specifications (collected via Step 0):**
  - Primary color (hex) for slide titles and key highlights
  - Accent color (hex) for callouts and emphasis
  - Body text color (hex) for body and subtitle text
  - Dark background color (hex) for the closing slide
  - Logo placement: footer, top-left, or no logo
  - Font size preferences: defaults (48 pt titles, 20 pt body) or custom

If brand specifications are missing, ask before generating the briefing. If the user does not have hex codes, ask for plain-language descriptions and suggest equivalents (for example, "corporate navy" maps to #1A3A5C; "warm orange" maps to #E07A2B).

## Workflow

### Step 0: Brand intake

Ask in this order:
1. Primary color hex (or plain-language description)
2. Accent color hex (or description)
3. Body text color hex (or description)
4. Dark background color hex (or description)
5. Logo placement: footer / top-left / no logo
6. Font sizes: defaults or custom

If user provides plain-language descriptions, propose hex equivalents and confirm.

If user has no brand at all, propose a professional default palette:
- Primary: #1A3A5C (corporate navy)
- Accent: #E07A2B (warm orange)
- Body: #333333 (dark gray)
- Dark background: #0F1E2E (near-black navy)
- Logo: footer
- Fonts: 48 pt titles, 20 pt body

### Step 1: Assign layout types

For each slide, choose one layout from the supported set based on content shape:

- **COVER**: Slide 1 only. Deck title, subtitle, presenter, date.
- **TITLE+BULLETS**: Default for most slides. Action title at top, 3 to 5 bullets below, callout box on the right or bottom.
- **TABLE**: Use when content is naturally tabular (comparisons, scorecards, before/after). Title at top, table fills the slide, callout below.
- **THREE-COLUMN**: Use for three parallel ideas (three drivers, three options, three workstreams). Title at top, three equal columns.
- **FOUR-CARD**: Use for four parallel items, often a 2x2 quadrant. Title at top, four cards.
- **PROCESS**: Use for sequential steps or timelines. Title at top, horizontal arrow flow with stages, callout below.
- **CLOSING**: Final slide only. Decision request, approval needed, dark background.

Layout assignment rules:
- COVER and CLOSING are mandatory and unique (one each).
- If the slide has more than 5 bullets, split into two slides or use THREE-COLUMN or FOUR-CARD if the bullets cluster naturally.
- If the slide has a comparison structure (Option A vs B), use TABLE.
- If the slide has a clear sequence (step 1, step 2, step 3), use PROCESS.
- Otherwise default to TITLE+BULLETS.

### Step 2: Write exact build instructions per slide

For each slide, produce an instruction block with:
- Layout type
- Exact color hex codes filled in (no placeholders)
- Font sizes
- Element placement (title at top center, bullets in left column, callout in right column, etc.)
- The literal title text and bullet text from the approved content

### Step 3: Output the briefing

Single copy-pasteable block:

```
Open your presentation template and build the following [N] slides.

DESIGN SYSTEM
Primary color: #1A3A5C (titles, highlights)
Accent color: #E07A2B (callouts, emphasis)
Body color: #333333 (body text, subtitles)
Dark background: #0F1E2E (closing slide)
Logo placement: footer
Font sizes: 48 pt titles, 20 pt body

SLIDE 1 - COVER
Background: white
Title (centered, 60 pt, primary color): [deck title]
Subtitle (centered, 24 pt, body color): [deck subtitle or audience]
Presenter line (bottom center, 16 pt, body color): [name, date]
Logo: footer center

SLIDE 2 - TITLE+BULLETS
Title (top, full-width, 48 pt, primary color): [action title text]
Bullets (left column, 60% width, 20 pt, body color):
- [bullet 1]
- [bullet 2]
- [bullet 3]
Callout box (right column, 35% width, accent color background, white text, 18 pt):
[callout text]
Logo: footer right

SLIDE 3 - TABLE
Title (top, 48 pt, primary color): [action title text]
Table (full width, 18 pt body):
[Header row in primary color, white text]
[Body rows alternating white and #F5F5F5]
| Header 1 | Header 2 | Header 3 |
| ... | ... | ... |
Callout (below table, 18 pt accent color italic): [callout text]

[continue for every slide...]

SLIDE [N] - CLOSING
Background: dark background color
Title (centered, 48 pt, white): [decision request]
Subtitle (centered, 24 pt, accent color): [approver and timing]
Logo: bottom center, white version

INSTRUCTIONS
Build slide by slide. After each slide, wait for feedback before proceeding to the next. Do not batch.
```

### Step 4: Confirm and hand off

Show the user the complete briefing block and ask:
- Confirm the layout assignments (any slide where the user wants a different layout)
- Confirm the brand spec interpretation
- Then provide the final briefing for paste into Claude in PowerPoint, Gamma, or another slide-building tool

## Layout selection examples

**TITLE+BULLETS**: "Two of three bottlenecks can be resolved within 30 days at 45K"
- Three to five bullets of evidence proving the title
- Callout: "These two have already been scoped internally"

**TABLE**: "Bottlenecks A and C share a root cause; Bottleneck B is external"
- Three rows comparing Bottleneck, Root Cause, Status, Owner
- Callout: "A and C are within management control"

**THREE-COLUMN**: "The recovery plan has three parallel workstreams"
- Column 1: Procurement (dual-source transition)
- Column 2: Operations (queue rebalancing)
- Column 3: Finance (cost monitoring)

**FOUR-CARD**: "Four scenarios were modeled across cost and timeline"
- Card 1: Status quo (no action)
- Card 2: Quick fix (30 days, 45K)
- Card 3: Full overhaul (90 days, 200K)
- Card 4: Hybrid (60 days, 95K)

**PROCESS**: "The dual-source transition completes in five phases over 30 days"
- Phase 1 -> Phase 2 -> Phase 3 -> Phase 4 -> Phase 5
- Each phase: name, duration, owner, deliverable

**CLOSING**: "Approve 45K dual-source investment by Friday"
- Specific decision, approver, deadline, dark background

## Style rules

Applied to titles and callouts in the briefing:
- No em dashes
- No buzzwords
- No hedging
- Specific numbers preserved exactly as in the approved content
- Consistent terminology with the approved deck

## Tool compatibility

The output briefing works with:
- **Claude in PowerPoint**: Paste directly into the prompt. Claude will execute slide by slide.
- **Gamma (gamma.app)**: The briefing can be adapted by removing layout-specific instructions; Gamma chooses its own layouts.
- **Manual building**: A human designer can use the briefing as a build spec in PowerPoint, Keynote, or Google Slides.

For Gamma specifically, an alternate output mode strips the layout assignments and dimensions, leaving the content and brand spec only. Ask the user which target they want before producing the briefing.

## Limits

This skill produces build instructions, not finished slides. Even with perfect instructions, the slide tool may produce visual results that need adjustment. The skill works best when the user runs the briefing through Claude in PowerPoint slide-by-slide and iterates on each before moving to the next.
