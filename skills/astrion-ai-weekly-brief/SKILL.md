---
name: astrion-ai-weekly-brief
description: Generate the Astrion AI Weekly Intelligence Brief as a branded DOCX document. Use this skill whenever Shane asks for the weekly AI intelligence brief, the AI Weekly Intelligence Brief, the weekly AI brief, this week's AI brief, or any request to package curated AI defense intelligence into the standard Astrion-branded format. Also trigger on phrases like "/astrion-ai-weekly-brief", "build the AI brief", "generate the AI brief", or any request to produce the recurring Astrion AI intelligence document. The skill produces a structured Word document with masthead, BLUF, three numbered sections (AI Development and Tactical Use, AI Security and Threat Landscape, Strategic Adaptation for Contractors), a So What block, and a three-column footer crediting Shane Turner, D.B.A. as curator.
license: Proprietary - S&L Milestone Consulting / Astrion internal use
---

# Astrion AI Weekly Intelligence Brief

Produce the recurring AI Weekly Intelligence Brief as a branded DOCX. Enforce the Astrion visual identity, Shane's writing voice, and the fixed brief structure so output is consistent week to week.

## When to use

Trigger this skill when Shane asks for any of the following:

- "Build this week's AI Weekly Intelligence Brief"
- "Generate the AI brief"
- "/astrion-ai-weekly-brief"
- "Package this content as the weekly brief"
- Any request to produce the AI Weekly Intelligence Brief in DOCX form

Do not trigger this skill for general AI research, market scans, or one-off intelligence summaries. It is reserved for the recurring weekly brief.

## Inputs required

Before generating the document, confirm with Shane:

1. **Brief date** (default: current date in DD Mon YYYY format)
2. **Headline** for the masthead (one line, sets the strategic theme)
3. **BLUF paragraph** (3 to 5 sentences, plain prose, no bullets)
4. **Section 1 cards** (AI Development and Tactical Use): 2 cards, each with eyebrow, title, and 2 to 3 sentence body
5. **Section 2 cards** (AI Security and Threat Landscape): 2 cards, each with eyebrow, title, body, and severity rating (HIGH or ELEVATED)
6. **Section 3 actions** (Strategic Adaptation): 3 action items, each with title and 2 to 3 sentence body
7. **So What block**: bold short statement plus 2 to 3 sentence supporting paragraph

If any input is missing, ask Shane for it before running the generator. Do not invent content.

## Voice and writing rules

Apply Shane's standing voice rules to all generated text. Full reference lives in `references/voice_rules.md`. The hard rules:

- No em dashes. Use periods, commas, colons, or parentheses instead.
- Banned words: delve, intricate, tapestry, interplay, foster, garner, underscore, pivotal, showcase, multifaceted, nuanced, landscape, realm, crucial, cornerstone, seamless, transformative, robust, groundbreaking, synergy, holistic, vibrant, bustling, renowned, esteemed, unwavering, testament, cutting-edge, game-changing, noteworthy, comprehensive
- Never use "leverage" as a verb
- No "not just X, but Y" constructions
- Do not open paragraphs with Moreover, Furthermore, Additionally, That said, Indeed, or Notably
- Prose over bullets in body content
- Active voice
- No promotional tone
- Vary sentence length deliberately
- Use "is", "are", "has" rather than "serves as", "functions as", "stands as"
- No classification markings unless explicitly requested

## Structure (do not deviate)

The brief has a fixed structure. Do not add, remove, or reorder sections.

1. **Masthead** with brand line "ASTRION INTEL", brief title "AI Weekly Intelligence Brief", date, subtitle "Defense AI Intelligence", and headline
2. **BLUF block** with orange accent and 3 to 5 sentence body
3. **Section 1: AI Development and Tactical Use** with 2 cards
4. **Section 2: AI Security and Threat Landscape** with 2 cards including severity meters
5. **Visual block** (optional): Attack Path or capability diagram. Skip if no diagram fits the week's content.
6. **Section 3: Strategic Adaptation for Contractors** with 3 action items
7. **So What for Astrion** block with bold statement and supporting paragraph
8. **Footer** with three equal columns: Curated By Shane Turner D.B.A. on the left, Brief Date in the center, MISSION-DRIVEN | INNOVATION-LED tagline with brief title sub-line on the right

## Brand specifications

Quick reference. Full color and typography reference lives in `references/brand_spec.md`.

Colors:

- Force purple: `#442C81` (primary headers, brand mark)
- Sky blue: `#29AAE1` (accents, eyebrows, dividers)
- Refraction green: `#1ED872` (success indicators, gradient stops)
- Midnight: `#222230` (dark backgrounds, masthead base)
- Platinum: `#DDDDDD` (light borders, subtle dividers)
- Silver: `#BDBDBD` (secondary footer text)
- Supernova orange: `#FFAF2E` (BLUF accent, tagline)
- Twilight red: `#FC5442` (high-severity threats, alerts)
- Paper: `#F7F7FA` (card backgrounds)
- Ink: `#1A1A24` (body text)

Typography:

- Body font: Verdana
- Headings: Verdana Bold
- All caps treatment for section labels and footer labels with letter spacing

## Generator

Run the included `scripts/generate_brief.py` script to produce the DOCX. The script accepts a JSON config file with the inputs listed above. See `assets/example_config.json` for the expected structure.

Usage:

```
python scripts/generate_brief.py --config week_input.json --output Astrion_AI_Brief_2026-05-01.docx
```

If `--output` is omitted, the script auto-names the file using the brief date.

## Output naming

Save the file as `Astrion_AI_Weekly_Intelligence_Brief_YYYY-MM-DD.docx` using the brief date.

## Quality checks before delivery

Before returning the DOCX to Shane, verify:

1. No banned words appear in any generated copy
2. No em dashes anywhere in the document
3. Footer reads: Curated By | Shane Turner, D.B.A. on the left
4. Tagline reads: MISSION-DRIVEN | INNOVATION-LED on the right footer line
5. Brief title in masthead reads: AI Weekly Intelligence Brief
6. All three sections have the exact card or action counts specified above
7. Severity ratings on Section 2 cards are HIGH or ELEVATED only

The generator runs an automated banned-word and em-dash scan against the config before producing the file. It will refuse to build if a violation is found.

## Files in this skill

- `SKILL.md` (this file)
- `README.md` (human-readable overview)
- `scripts/generate_brief.py` (python-docx generator)
- `assets/example_config.json` (sample input structure)
- `references/brand_spec.md` (full brand reference)
- `references/voice_rules.md` (full voice rules with examples)
