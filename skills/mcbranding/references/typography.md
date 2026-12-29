# MCBranding Typography

Two system faces carry the whole identity, so files render identically everywhere without embedding fonts.

- Georgia: display and headings. Expressive, high-contrast serif. Never below subhead level, never long body copy.
- Arial: body, labels, tables, captions, interface text. Does the reading work.
- Courier New / Consolas: hex values, code, spec callouts.

The pairing is the typographic version of the high-contrast principle: a characterful serif against a plain-spoken sans.

## Web / HTML Scale (px)

| Role | Face | Size/Line | Weight | Color | Notes |
|------|------|-----------|--------|-------|-------|
| Display / H1 | Georgia | 44/46 | 700 | `#051C2C` | -0.01em letter spacing |
| Section / H2 | Georgia | 28/32 | 700 | `#051C2C` | |
| Subhead / H3 | Georgia | 19-20/27 | 700 or 400 | `#051C2C` | |
| Kicker | Arial | 12/16 | 700 | `#2251FF` | All caps, +0.16em tracking |
| Body | Arial | 15/24 | 400 | `#333333` | Line length near 60-70 characters |
| Caption / source | Arial | 12/18 | 400 | `#757575` | |
| Spec value | Courier New | 13 | 400 | `#2251FF` or `#051C2C` | Hex codes, measurements |

On Deep Blue grounds, swap text colors per the dark-ground values in `colors.md`.

## Document Scale (pt, DOCX)

| Role | Face | Size | Weight | Color |
|------|------|------|--------|-------|
| H1 | Georgia | 20 | Bold | `#051C2C` |
| H2 | Georgia | 15 | Bold | `#051C2C` |
| H3 | Georgia | 13 | Bold | `#051C2C` |
| H4 | Arial | 11 | Bold | `#051C2C` |
| Kicker | Arial | 9 | Bold, caps, tracked | `#2251FF` |
| Body | Arial | 11 | Regular | `#333333` |
| Table text | Arial | 10 | Regular | `#333333` |
| Caption / source | Arial | 9 | Regular | `#757575` |

Body line spacing 1.25, 6pt after paragraphs, 24pt before H2.

## Slide Scale (pt, PPTX 16:9)

| Role | Face | Size | Weight | Color |
|------|------|------|--------|-------|
| Cover title | Georgia | 36-44 | Bold | White on Deep Blue |
| Action title | Georgia | 24-28 | Bold | `#051C2C` |
| Kicker | Arial | 10 | Bold, caps, tracked | `#2251FF` |
| Body / bullets | Arial | 12-14 | Regular | `#333333` |
| Chart labels | Arial | 10-12 | Regular or Bold | `#333333` |
| Source / footer | Arial | 9 | Regular | `#757575` |

## Rules

1. Titles state findings. An H2 or slide title is a full sentence carrying the takeaway, not a topic label. Under 15 words.
2. Serif for headlines only. If Georgia appears in a caption, a table, or a paragraph, it is wrong.
3. Kickers are the wayfinding layer. Practice, series, date, exhibit number. All caps, tracked, Electric Blue, small.
4. One weight jump at a time. Bold body text is rare. If more than a few words per page need bolding, restructure with headings.
5. Line length discipline. Body copy holds near 60-70 characters. Wide pages get columns or wider margins, not longer lines.
