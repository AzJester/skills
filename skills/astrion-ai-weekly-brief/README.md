# astrion-ai-weekly-brief

Skill for producing the recurring Astrion AI Weekly Intelligence Brief as a branded DOCX.

## What this is

A reusable packaging step that takes curated weekly AI defense intelligence and produces the standard Astrion-branded Word document. The skill enforces the document structure, the visual identity, and the writing voice so the brief looks and reads the same week to week.

## Folder layout

```
astrion-ai-weekly-brief/
├── SKILL.md                       # Skill definition Claude reads
├── README.md                      # This file
├── scripts/
│   └── generate_brief.py          # python-docx generator
├── assets/
│   └── example_config.json        # Sample input config
└── references/
    ├── brand_spec.md              # Full brand color and type reference
    └── voice_rules.md             # Full voice rules with examples
```

## Manual usage

The generator runs standalone if needed:

```
pip install python-docx
python scripts/generate_brief.py --config week_input.json
```

The script will write `Astrion_AI_Weekly_Intelligence_Brief_YYYY-MM-DD.docx` next to the config file by default.

## Input config

See `assets/example_config.json` for the full structure. Required fields:

- `date`: brief date as `DD Mon YYYY`
- `headline`: masthead headline
- `bluf`: BLUF paragraph (3 to 5 sentences)
- `section1_cards`: list of exactly 2 card objects
- `section2_cards`: list of exactly 2 card objects with severity HIGH or ELEVATED
- `section3_actions`: list of exactly 3 action objects
- `so_what`: object with `statement` and `body`

## Voice enforcement

Before building, the generator scans every text field for:

- The banned word list in `references/voice_rules.md`
- Em dashes (U+2014)
- The verb form of "leverage"

If any are found, it prints the violations and exits without writing the file.

## Curator credit

Footer is hard-coded:

- Left: Curated By | Shane Turner, D.B.A.
- Center: Brief date
- Right: MISSION-DRIVEN | INNOVATION-LED, with the brief title on the line below

## License

Proprietary. S&L Milestone Consulting / Astrion internal use.
