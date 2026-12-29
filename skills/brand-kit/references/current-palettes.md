# Palette specifications

Six approved palettes. Each keeps the shared neutral spine below. Use the palette Shane names;
default to Deep Harbor. State which palette was applied to any output.

Updated November 2026 after a color vision and contrast check: Deep Harbor's Teal is now `#0C737C`
(was `#0E7C86`) and Violet Sharp's Violet is now `#6454D6` (was `#6D5DE0`), so both pass AA as text
for colorblind readers. The text-use rules below apply to every output.

## Shared neutrals (all palettes)

| Role | Hex |
|------|-----|
| Ink (body text) | `#1F2023` |
| Slate (secondary text, captions) | `#6B6F76` |
| Ash (hairlines, dividers, borders) | `#D7D8D5` |
| Fog (section fills, quiet zones) | `#F4F5F3` |
| Paper (background) | `#FFFFFF` |

## Usage roles (every palette)

- Primary: page headers, dark bands, H1–H2, table header fills, body links on light surfaces.
- Secondary: H3–H4, section labels and tags, but only at the sizes the text-use table allows. Otherwise set them in primary.
- Accent: rules, small fills, callout borders, and key figures set on the primary color or another dark surface. Never accent-colored text or numbers on Paper or white. Use on 10% of a surface at most.
- Primary-light: large text, icons and rules on dark or primary-colored surfaces. Running text on dark surfaces is white or Paper.
- Status: always an icon shape plus a word (Complete, Warning, Critical, Failed). Color is optional and never the only signal. Status icons are in `assets/icons/`.
- Charts: never use two palette colors as separate series when the palette's color vision note says they merge.

"Large" means 18 pt regular or 14 pt bold and up (WCAG). Small text needs 4.5:1; large text needs 3:1.

## Text-use table

Ratios are normal vision, then the worst case across red-blind, green-blind and blue-blind simulation.

| Palette | Secondary text on Paper | White text on Secondary fill | Accent text on Primary | Primary-light on Primary | Accent on white |
|---|---|---|---|---|---|
| Deep Harbor | Any size (5.3 / 4.8) | Any size (5.6 / 5.1) | Any size (6.9 / 6.0) | Large only (4.3 / 4.2) | Never (2.1) |
| Slate & Copper | Large only (4.1 / 3.8) | Large only (4.4 / 4.0) | Large only (4.2 / 3.8) | Large only (4.2 / 4.2) | Never (2.5) |
| Signal | Never (3.0 / 2.7) | Never; put Ink on Sky (5.0) | Never as text (3.3 / 2.8) | Icons and rules only (3.1 / 2.6) | Never (2.6) |
| Forest & Gold | Large only (3.3 / 3.2) | Large only (3.6 / 3.5) | Large only (4.2 / 3.7) | Large only (4.2 / 4.2) | Never (2.4) |
| Oxblood & Ink | Any size (8.3 / 8.0) | Any size (9.0 / 8.7) | Large only (3.5 / 3.3) | Large only (3.9 / 3.8) | Large only (3.2) |
| Violet Sharp | Any size (5.1 / 4.6) | Any size (5.6 / 5.0) | Large only (3.7 / 3.4) | Large only (4.0 / 3.7) | Never (2.9) |

---

## 1. Deep Harbor (default): trustworthy, professional

| Role | Hex |
|------|-----|
| Primary (Harbor Navy) | `#14284B` |
| Secondary (Teal) | `#0C737C` |
| Accent (Amber) | `#E0A83D` |
| Primary-light (on dark) | `#6E8CB8` |
| Ink | `#0F1115` |
| Paper | `#F7F8FA` |

Color vision: holds up. Navy, Teal and Amber stay distinct for every type. Amber numbers go on the navy band, never on white.

## 2. Slate & Copper: editorial, warm

| Role | Hex |
|------|-----|
| Primary (Slate) | `#37414D` |
| Secondary (Copper) | `#B5623A` |
| Accent (Sand) | `#C99B6E` |
| Primary-light (on dark) | `#9AA6B4` |
| Ink | `#1B1E22` |
| Paper | `#FAF7F3` |

Color vision: colors stay distinct for every type. Copper is too light for small text, so labels and tags go in Slate.

## 3. Signal: tech-forward, sharp

| Role | Hex |
|------|-----|
| Primary (Cobalt) | `#1B39C4` |
| Secondary (Sky) | `#5B8DEF` |
| Accent (Teal) | `#12B3A6` |
| Primary-light (on dark) | `#7C97F2` |
| Ink | `#0B0E14` |
| Paper | `#F5F7FB` |

Color vision: Sky and Teal merge for blue-blind readers and in grayscale. Never use them as two chart series, and never as text. Use them as fills with Ink text on top. Headings and labels go in Cobalt.

## 4. Forest & Gold: established, premium

| Role | Hex |
|------|-----|
| Primary (Forest) | `#1C4A3A` |
| Secondary (Sage) | `#6E8F7D` |
| Accent (Gold) | `#C9A227` |
| Primary-light (on dark) | `#7FB39E` |
| Ink | `#14201B` |
| Paper | `#F6F5EF` |

Color vision: Forest and Gold stay distinct for every type. Sage is too light for small text, so labels and tags go in Forest. Gold numbers go on Forest, never on white.

## 5. Oxblood & Ink: academic, authoritative

| Role | Hex |
|------|-----|
| Primary (Oxblood) | `#6E1F2E` |
| Secondary (Slate Blue) | `#3A4A63` |
| Accent (Brass) | `#B08A46` |
| Primary-light (on dark) | `#C98795` |
| Ink | `#171316` |
| Paper | `#F8F5F4` |

Color vision: Oxblood and Slate Blue move close together for green-blind readers and turn the same gray in black-and-white print. Keep them out of the same chart or legend; heading size already separates them in documents.

## 6. Violet Sharp: intellectual, modern

| Role | Hex |
|------|-----|
| Primary (Indigo) | `#3B2E8C` |
| Secondary (Violet) | `#6454D6` |
| Accent (Cyan) | `#16A5C0` |
| Primary-light (on dark) | `#9E92E8` |
| Ink | `#12101C` |
| Paper | `#F6F5FB` |

Color vision: holds up. Violet reads as blue to red-green colorblind readers but stays distinct. Cyan is for fills and large text only.
