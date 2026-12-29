---
name: two-by-two-matrix
description: Builds a 2x2 matrix (two-by-two matrix) from a JSON spec, doing full quadrant analysis and turning any list into a working prioritization matrix or priority matrix. Defaults to impact vs effort (impact effort) prioritization with Quick Wins, Major Projects, Fill-ins, and Thankless Tasks, but axes, labels, and quadrant actions are fully configurable for any two dimensions (reach vs confidence, risk vs reward, urgency vs importance, and more). Use this whenever someone asks to plot these on a 2x2, build a quadrant chart, sort items into four quadrants, or otherwise compare items along two axes. Outputs an interactive HTML scatter with hover tooltips and tinted quadrants, a matplotlib PNG, an Excel workbook, and a Word document, each grouping items by quadrant with a recommended action. Produces a working matrix, not an explanation of the framework.
---

# 2x2 Matrix (Quadrant Chart) Builder

Turns a list of items and two axes into a working prioritization tool, not a slideware description of the technique. Give it names, an x/y score for each item, and (optionally) custom axis labels and quadrant names, and it renders every item as a bubble on a tinted four-quadrant chart, with each item's quadrant computed automatically from where it falls relative to the axis midpoints.

The classic use is Impact vs Effort prioritization (Quick Wins, Major Projects, Fill-ins, Thankless Tasks), which is the default when no axes are specified. The same mechanism works for any two-dimensional sort: Reach vs Confidence, Risk vs Reward, Urgency vs Importance (Eisenhower), Growth vs Market Share (BCG), Feasibility vs Desirability, Skill vs Will, and more. See `references/frameworks.md` for a table of common axis pairs and their quadrant names.

## What it produces

Running the build script generates four files from one JSON spec:

- **An interactive HTML file** (the centerpiece). A self-contained page with an SVG scatter plot: a square plot area, both axes labeled with their low/high anchor points, crosshair lines at the two midpoints splitting the plot into four tinted quadrants, each quadrant labeled with its name and recommended action, and every item plotted as a bubble (sized by an optional `size` field) with hover tooltips showing name, x, y, and quadrant. Items are also listed in groups below the plot.
- **A matplotlib PNG** mirroring the same chart, for embedding in decks or docs.
- **An Excel workbook** (`.xlsx`) with a Read Me sheet, an Items table (name, x, y, size, computed and color-coded quadrant, recommended action), a Quadrants sheet, and the PNG embedded on a Chart sheet.
- **A Word document** (`.docx`) with the items grouped by quadrant, their recommended actions, and the embedded PNG.

## Required inputs

Confirm before building, but do not stall on the optional ones:

- **The items to plot.** A name for each, plus an x and y score. Ask what scale makes sense (0 to 10 works well) and score items consistently; relative ranking matters more than precision.
- **The two axes (optional).** What do x and y represent? Defaults to Effort (x) and Impact (y) if not specified. Confirm the low/high anchor meaning of each axis so "high" always means the same direction for every item.
- **Quadrant names and actions (optional).** Defaults to the Impact vs Effort quadrant set (Quick Wins, Major Projects, Fill-ins, Thankless Tasks). Offer the alternatives in `references/frameworks.md` if the axes are something else, and always give each quadrant an action, not just a label. A quadrant with a name but no recommended action is only half a tool.
- **Bubble size (optional).** A third dimension (revenue, reach, team size) to size the bubbles by. Leave it off and every bubble renders the same size.

## Quadrant assignment (computed, not asserted)

Every axis has a `mid` value (defaults to the midpoint of `min`/`max`). An item's quadrant is computed, never hand-assigned: at or above the x midpoint is the right half, below it is the left half; at or above the y midpoint is the top half, below it is the bottom half. The four combinations map to the four quadrant keys, `tl` (top-left), `tr` (top-right), `bl` (bottom-left), `br` (bottom-right). Note that with Effort on the x-axis, low effort sits on the left, so "Quick Wins" (high impact, low effort) is the top-left quadrant, not top-right. Double-check which corner each quadrant label actually belongs to before writing the spec.

## Workflow

### Step 1: Pin the axes
Decide what x and y measure and which direction counts as "high" for each. If the user has not said, default to Effort vs Impact. Note the axis scale (default 0 to 10) if they want something else.

### Step 2: Score the items
Get a name and an x, y score for every item. A size value is optional. Consistency across items matters more than precision on any single score.

### Step 3: Name the quadrants and write their actions
Use the defaults, or pick from the alternatives in `references/frameworks.md`, matched to the chosen axes. Every quadrant needs both a label and an action, the actual next step for items that land there.

### Step 4: Write the JSON spec
Assemble into the schema below (a full example lives in `references/frameworks.md` and `assets/example_spec.json`), then save it, for example `matrix_spec.json`.

```json
{
  "meta": {"title": "Q3 Prioritization", "author": "", "date": "2026-07-07"},
  "x_axis": {"label": "Effort", "low_label": "Low Effort", "high_label": "High Effort", "min": 0, "max": 10, "mid": 5},
  "y_axis": {"label": "Impact", "low_label": "Low Impact", "high_label": "High Impact", "min": 0, "max": 10, "mid": 5},
  "quadrants": {
    "tl": {"label": "Quick Wins", "action": "Do these first."},
    "tr": {"label": "Major Projects", "action": "Plan and resource carefully."},
    "bl": {"label": "Fill-ins", "action": "Pick up when there is spare capacity."},
    "br": {"label": "Thankless Tasks", "action": "Avoid or deprioritize."}
  },
  "items": [{"name": "Item A", "x": 2, "y": 9, "size": 5}]
}
```

Every field has a default except `items`. Omit `x_axis`, `y_axis`, or `quadrants` entirely to fall back to the Effort/Impact defaults shown above.

### Step 5: Generate the outputs
```bash
pip install openpyxl python-docx matplotlib pillow --break-system-packages
python3 scripts/build_2x2.py matrix_spec.json --outdir <output_folder>
```
The script prints how many items landed in each quadrant. If matplotlib or Pillow are not installed, it still produces the HTML output and the Excel workbook with its full items table, with a short note in place of the chart image.

### Step 6: Review
Open the HTML file first; it is the primary deliverable. Check that no item sits exactly on a crosshair (nudge the score if so) and that every quadrant's action is genuinely something someone would do next, not just a restatement of the label.

## Edge cases

- **No items yet.** Build the spec with just axes and quadrants; the script produces a blank scaffold (empty plot, quadrant labels and actions still shown, "No items in this quadrant" in each group) so the structure is ready the moment items get scored.
- **An item exactly on a midpoint.** Ties round to the right/top quadrant (both comparisons use "at or above"); flag this to the user rather than letting it land silently on a boundary.
- **Non-default scales.** If the team scores 1 to 5 or 0 to 100, set `min`/`max` per axis; `mid` still defaults to the midpoint unless overridden.
- **Many items, cluttered labels.** The chart still renders every bubble and label. For 20 or more items, consider splitting into two matrices (by team, or by initiative type) rather than cramming one chart.

See `references/frameworks.md` for the full JSON schema, the quadrant-assignment rule spelled out with examples, and a table of common 2x2 frameworks (Eisenhower, BCG Growth-Share, Ansoff, Risk vs Reward, Reach vs Confidence, Feasibility vs Desirability, Skill vs Will) with their standard axis pairs and quadrant names.
