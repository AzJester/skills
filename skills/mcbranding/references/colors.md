# MCBranding Colors

Full specifications for the palette. CMYK values are conversions from the digital hex spec; confirm against press proofs before offset printing.

## Primary Palette

| Name | Hex | RGB | CMYK (conv.) | Role |
|------|-----|-----|--------------|------|
| Deep Blue | `#051C2C` | 5, 28, 44 | 89, 36, 0, 83 | Anchor. Backgrounds, display type, table headers, lead chart series, covers. |
| White | `#FFFFFF` | 255, 255, 255 | 0, 0, 0, 0 | Equal partner. Page fields, reversed type, breathing room. |
| Electric Blue | `#2251FF` | 34, 81, 255 | 87, 68, 0, 0 | Emphasis and interaction. Links, CTAs, kickers, callout borders, second chart series. |
| Cyan | `#00A9F4` | 0, 169, 244 | 100, 31, 0, 4 | Data accent. Third chart series, highlights on Deep Blue grounds. Never text on white. |

## Functional Neutrals

| Hex | Role |
|-----|------|
| `#F0F0F0` | Light field: surface fills, alternating table rows, gridlines when unavoidable |
| `#D0D0D0` | Rules, borders, dividers |
| `#B3B3B3` | Muted support, fourth chart series |
| `#7F7F7F` | Large or decorative gray elements only (4.0:1 on white, fails AA for body text) |
| `#757575` | Captions, footnotes, source lines on white (4.6:1, passes AA) |
| `#333333` | Body text on white |

## Weighting

Deep Blue and white together cover roughly 85% of any surface. Electric Blue takes about 10% as accents and interaction. Cyan takes the remainder. These are working proportions, not a hard ratio, but if an accent color starts reading as a field color, pull it back.

## Contrast Table (WCAG 2.1, computed)

AA requires 4.5:1 for body text and 3:1 for large text (18pt+, or 14pt bold) and UI graphics.

| Pairing | Ratio | Permitted use |
|---------|-------|---------------|
| Deep Blue on White (either direction) | 17.4:1 | All text |
| Electric Blue on White | 5.7:1 | Body text, links |
| Cyan on Deep Blue | 6.6:1 | Body text, accents |
| `#333333` on White | 12.6:1 | All text |
| `#757575` on White | 4.6:1 | Captions, small text (AA pass) |
| Electric Blue on Deep Blue | 3.1:1 | Large text and graphics only |
| `#7F7F7F` on White | 4.0:1 | Large text and graphics only |
| Cyan on White | 2.6:1 | Chart fills only, never text |

## Gradient Recipe

Permitted only on dark fields (covers, dividers, hero bands, closing slides):

- CSS: `linear-gradient(160deg, #051C2C 0%, #082A42 100%)`
- Office: gradient fill from `#051C2C` to `#082A42`, angle roughly 160 degrees

Never apply gradients to data fills, table cells, or body-text backgrounds.

## Dark-Ground Companion Values

For type and elements sitting on Deep Blue:

- Primary text: `#FFFFFF`
- Secondary text: `#9FB2C0`
- Soft body tone: `#DCE6EE`
- Accent: `#00A9F4` (Cyan reads well here), Electric Blue at large sizes only
