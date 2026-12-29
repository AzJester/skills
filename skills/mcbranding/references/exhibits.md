# MCBranding Exhibits and Data Visualization

Charts are treated as brand assets. Every chart in a formal deliverable is framed as a numbered exhibit. The frame is as important as the chart.

## Exhibit Anatomy (top to bottom)

1. Kicker: `EXHIBIT N` in Arial, all caps, tracked, `#2251FF`, small.
2. Title: a full sentence stating the finding, Georgia Bold, `#051C2C`. "Segment A drives nearly three quarters of demand", never "Demand by segment".
3. Unit line: Arial, `#757575`, e.g. "Share of respondents, %" or "$ millions".
4. The chart itself.
5. Source line: Arial, small, `#757575`. "Source: [origin]. Figures may not sum to 100% because of rounding." Every exhibit gets one.

In HTML, wrap the whole unit in a 1px `#D0D0D0` border with the source line separated by a 1px `#F0F0F0` rule. In DOCX and PPTX, keep the same vertical order without the box.

## Series Color Order

On white fields, series take color in brand priority:

1. `#051C2C` Deep Blue
2. `#2251FF` Electric Blue
3. `#00A9F4` Cyan
4. `#B3B3B3` gray
5. `#7F7F7F` gray (fifth and beyond; consider whether the chart has too many series)

On Deep Blue fields: `#00A9F4`, then `#2251FF` at large element sizes, then `#FFFFFF`, then `#9FB2C0`.

Highlight logic: when one series is the story, give it Electric Blue and mute everything else to grays. Color is meaning, not decoration.

## Labeling

- Label values directly at the data (bar ends, line endpoints, slice callouts). Arial, 10-12, bold for the values.
- Legends only when direct labeling genuinely fails (many crossing lines).
- Axis text minimal: a single baseline rule in `#051C2C` or `#333333`, category labels, nothing else where direct labels carry the values.
- Gridlines: none by default. If the chart truly needs them, at most 2-3 light lines in `#F0F0F0`.

## Chart Type Guidance

- Default to horizontal bars for categorical comparisons. They read fastest and label cleanly.
- Vertical bars for time series with few periods, lines for longer time series.
- Waterfalls for bridges and variance stories: increases Electric Blue, decreases `#B3B3B3` or a muted tone, totals Deep Blue.
- Stacked bars only up to 3-4 segments, keyed to the series order above.
- Avoid pies beyond 3-4 slices. Prefer a bar.

## Prohibitions

- No 3D, shadows, bevels, or decorative effects
- No gradients in data fills
- No dual axes unless the user insists, and then label both loudly
- No legend when direct labels are possible
- No Cyan text on white anywhere in a chart (fills only)
- No rainbow palettes; if the data needs more than five series, rethink the chart

## Worked Example (horizontal bars, HTML values)

- Bar height 26px, 12px vertical gap, single 1px left baseline
- Category labels right-aligned in a 110px column, Arial 13 `#333333`
- Values at bar ends, Arial 12.5 bold `#051C2C`, 8px offset
- Bars in series order: 72% `#051C2C`, 54% `#2251FF`, 38% `#00A9F4`, 21% `#B3B3B3`

The same proportions translate to PPTX at roughly 0.3" bar height and to DOCX charts at similar visual density.
