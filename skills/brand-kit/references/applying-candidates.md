# Applying a candidate system

Use this guide with one option file from `references/options/`. The option file holds the exact colors, fonts and recipes; this file explains how to carry them into each format. `scripts/tokens.json` holds the same values for code. `SKILL_DIR` below means this skill's folder.

## Load the values

```javascript
const fs = require('fs');
const T = JSON.parse(fs.readFileSync(`${SKILL_DIR}/scripts/tokens.json`, 'utf8'));
const o = T.candidates.find(c => c.code === 'A3');           // the chosen option
const R = Object.fromEntries(Object.entries(o.roles).map(([k, v]) => [k, v.replace('#', '')]));
const shared = true;                                           // the file leaves Shane's machine as .docx or .pptx
const F = shared
  ? { head: o.fonts.office.head, body: o.fonts.office.body, mono: o.fonts.office.mono }
  : { head: o.fonts.brand.headings, body: o.fonts.brand.body, mono: o.fonts.brand.mono };
```

Role names in `R`: `bg`, `surface`, `text`, `primary`, `secondary`, `accent`, `accentText`, `darkAccent`, `mid`, `line`, `dark`, `onDark`.

## Word (.docx)

Follow the docx skill, then apply:

- Default run: `F.body`, 11 pt (`size: 22`), color `R.text`. Line spacing 1.15, 6 pt after.
- Heading 1: `F.head`, 20 pt bold, `R.primary`. Heading 2: 14 pt bold, `R.primary`. Heading 3: 12 pt bold, `R.secondary`.
- Captions and footnotes: 9 pt, `R.mid`.
- Tables: header row filled `R.primary` with white bold text; even rows filled `R.surface`; borders `R.line`; numeric columns right-aligned.
- Header and footer: name left, document type right, 9 pt `R.mid`, above a thin `R.primary` rule.
- Cover: follow the option file's Word cover recipe. Place the badge with `ImageRun` (white on the band, black on a light page).
- Accent color as text: only `R.accentText`. Never set `R.accent` as small text on a light page when the option file marks that pair as decoration only.

```javascript
styles: {
  default: { document: { run: { font: F.body, size: 22, color: R.text } } },
  paragraphStyles: [
    { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
      run: { font: F.head, size: 40, bold: true, color: R.primary }, paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 0 } },
    { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
      run: { font: F.head, size: 28, bold: true, color: R.primary }, paragraph: { spacing: { before: 200, after: 100 }, outlineLevel: 1 } },
    { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true,
      run: { font: F.head, size: 24, bold: true, color: R.secondary }, paragraph: { spacing: { before: 160, after: 80 }, outlineLevel: 2 } }
  ]
}
```

## PowerPoint (.pptx)

Follow the pptx skill and the deck rules in `references/personal-brand.md`, then apply:

- `pptx.layout = 'LAYOUT_16x9'` and `pptx.theme = { headFontFace: F.head, bodyFontFace: F.body }`.
- Title and closing slides: background `R.dark`, colors from the option's Title slide recipe, white badge at the lower right (0.6 in).
- Content slides: background `R.bg`, titles in the recipe's title color, body in `R.text`, cards filled `R.surface`.
- Charts: `chartColors: o.chartOrder.map(c => c.hex.slice(1))`. For a single highlighted series, use the recipe's highlight color and a 35% tint of `R.mid` for the rest.
- Icon tiles: export them with `scripts/export_icons.py --style tile` and place them as images.

```javascript
const s = pptx.addSlide(); s.background = { color: R.dark };
s.addText('Fielding AI at Mission Speed', { x: 0.6, y: 2.0, w: 7.5, h: 1.0, fontFace: F.head, fontSize: 40, bold: true, color: R.onDark });
s.addText('What test and evaluation teaches defense AI programs', { x: 0.6, y: 3.0, w: 7.5, h: 0.5, fontFace: F.body, fontSize: 18, color: R.line });
s.addImage({ path: `${SKILL_DIR}/assets/logo/badge-white.png`, x: 8.8, y: 4.65, w: 0.6, h: 0.6 });
```

Use the subtitle color the option file names; `R.line` above is the A3 value.

## Templates built by hand in Word or PowerPoint

Map theme colors the same way for every option, so default charts and tables come out right:

| Theme slot | Role |
|---|---|
| Text/Background Dark 1 | `text` |
| Text/Background Light 1 | `bg` |
| Text/Background Dark 2 | `primary` |
| Text/Background Light 2 | `line` |
| Accent 1 to 6 | chart order colors 1 to 6 |
| Hyperlink | `secondary` |
| Followed hyperlink | `mid` |

Theme fonts: headings and body from the option's Type table. Point every Word style at the theme fonts, so a solicitation's font rule becomes one change (Design, Fonts).

## Web

- Run `python3 scripts/css_tokens.py A3` for a `:root` block of colors and font stacks.
- Load fonts from Google Fonts during drafts; self-host WOFF2 files with `font-display: swap` on the live site, since some government networks block third-party font requests.
- Dark sections use `dark`, `onDark` and `darkAccent`. Body text never uses the accent unless the option's contrast table marks that pair as body text.
- Follow the option's Website hero recipe for the first screen.

## YouTube thumbnails

- 1280 x 720 px. Follow the option's thumbnail recipe: field, headline face and weight, one accent word.
- Four words or fewer at 140 to 180 px. Headshot cut-out in the right third. Keep the bottom-right 200 x 60 px clear for the timestamp.
- Check the result at 168 x 94 px. If the headline doesn't read there, cut words.
- Build as HTML and capture with a headless browser, or set it up in Canva or Figma with the same values.

## Avatar and favicon

Run `python3 scripts/export_marks.py --palette A3 --out <folder>`. It places the exact badge file on the option's thumbnail field (white badge on dark fields, black on light ones) and writes an 800 px channel avatar plus 48, 180 and 512 px favicons. It never draws or recolors the mark. Below 48 px the badge would drop under its 32 px minimum, so it writes no smaller favicon; browsers scale the 48 px file.

## Charts in any tool

- Assign series in the option's chart order, every time, and never cycle colors.
- Keep brand colors out of multi-series charts. Use the brand highlight only for a single highlighted series against gray.
- Colors marked "label directly" fall under 3:1 on the light background: add data labels or a thin outline.
- No dual axes. Text and labels stay in `text` or `mid`, never in a series color.
- Status: use the Status icons (a distinct shape per state) plus a word. Never a colored dot alone.

## Color vision

Each option file has a Color vision section with a verdict and any rule it needs, from a full-strength simulation of red-blind, green-blind and blue-blind vision and grayscale. Follow those rules in every format. Never let color alone carry meaning: pair it with a label, an underline, position or an icon shape.

## Fonts

- Install the Google Fonts families listed in the option file as static TTF files before building templates.
- Embed fonts in Word and PowerPoint (File, Options, Save, Embed fonts) when the file goes to someone else, and send a PDF alongside anything going to a locked-down government machine.
- Formal submissions: switch theme fonts to the option's formal-submission font (Times New Roman for serif-led systems, Arial for sans-led ones) or whatever Section L requires.
