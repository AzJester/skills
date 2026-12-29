# Voice Rules for the AI Weekly Intelligence Brief

These rules are mandatory. The generator scans every text field in the input config and refuses to build the document if any rule is violated.

## Hard rules (enforced by scanner)

### No em dashes

Em dashes (U+2014, the long dash) are banned. Use periods, commas, colons, or parentheses.

- Wrong: "The threat is real, persistent, and underestimated, hardware-level interference makes it worse."
- Right: "The threat is real, persistent, and underestimated. Hardware-level interference makes it worse."

Hyphens are fine. En dashes (U+2013) are tolerated in numeric ranges only.

### Banned word list

These words are banned entirely. The scanner is case-insensitive and matches whole words.

```
delve, intricate, tapestry, interplay, foster, garner, underscore,
pivotal, showcase, multifaceted, nuanced, landscape, realm, crucial,
cornerstone, seamless, transformative, robust, groundbreaking,
synergy, holistic, vibrant, bustling, renowned, esteemed, unwavering,
testament, cutting-edge, game-changing, noteworthy, comprehensive
```

If a banned word truly cannot be replaced, the writer must restructure the sentence rather than override the scanner.

### "Leverage" as a verb

The verb form of "leverage" is banned. The noun form ("financial leverage") is acceptable, but rare in this brief.

- Wrong: "Contractors should leverage CDAO frameworks."
- Right: "Contractors should use CDAO frameworks." or "Contractors should adopt CDAO frameworks."

### "Not just X, but Y" constructions

Banned. Pick one side and commit.

- Wrong: "This is not just an integration problem, but a procurement problem."
- Right: "This is a procurement problem, not an integration problem."

### Banned paragraph openers

Do not start any paragraph with: Moreover, Furthermore, Additionally, That said, Indeed, Notably.

If the next idea genuinely needs a connector, write a sentence that introduces it rather than reaching for a transition word.

## Soft rules (writer enforced)

### Active voice

Subject performs the action. The DoD is accelerating procurement, not "procurement is being accelerated by the DoD."

### Vary sentence length

Mix short, medium, and long. Three medium-length sentences in a row reads like a checklist. Two long sentences followed by one short sentence creates rhythm.

### "Is", "are", "has" instead of "serves as", "functions as", "stands as"

- Wrong: "The contract serves as a baseline for future awards."
- Right: "The contract is the baseline for future awards."

### No promotional tone

The brief is for internal Astrion strategic use. It is not marketing copy. Avoid:

- Superlatives ("the most advanced," "the only solution")
- Vague capability claims ("world-class," "best-in-class")
- Self-congratulation ("Astrion's proven excellence")

### Prose over bullets

Body content in BLUF, cards, and the So What block is plain prose. The structure of the document carries the visual hierarchy. Bullets inside a card body fight that hierarchy.

The only place bullets are appropriate is the Section 3 action list, which is structured as titled action items with prose bodies. The action items are separate cards, not bullets.

### Specific over generic

When facts are available, name them. "Q3 2026 procurement" beats "recent procurement." "$1.2B" beats "significant investment."

### Don't open paragraphs with the date or program name

Open with the strategic point. Move the program reference into the second sentence.

- Wrong: "Replicator 2 is the Pentagon's autonomous platform initiative. It signals a shift toward..."
- Right: "Maritime autonomy is moving from concept to procurement. Replicator 2 is the lead vehicle..."

### No classification markings

Do not insert UNCLASSIFIED, CUI, FOUO, or any control marking unless Shane explicitly requests it. The brief is unclassified by default and the markings are visual noise that complicate distribution.
