# 2x2 Matrix Reference

The quadrant-assignment rule, the JSON schema the build script reads, a table of common 2x2 frameworks, and guidance on writing quadrant actions that hold up.

## Contents
1. What a 2x2 matrix is for
2. Quadrant-assignment rule
3. JSON schema
4. Common axis pairs and quadrant names
5. Writing quadrant actions that hold up
6. Full JSON example

---

## 1. What a 2x2 matrix is for

A 2x2 matrix (also called a quadrant chart) sorts a list of items along two independent dimensions at once, then reads the resulting four buckets as four different responses. It earns its keep whenever "more" or "better" is not one-dimensional: a task is not just important, it is important-and-easy or important-and-hard, and those two combinations deserve different treatment. The matrix forces that second dimension into the conversation instead of letting a single ranked list flatten it away.

The tool is only as good as two things: the axes actually being independent (if x and y move together for every item, the chart collapses to a diagonal line and tells you nothing new), and each quadrant carrying a real action, not just a label. A quadrant chart with four clever names and no next step is a poster, not a decision tool.

---

## 2. Quadrant-assignment rule

Each axis carries a `min`, a `max`, and a `mid` (midpoint, defaulting to `(min + max) / 2`). An item's quadrant is computed from its position against the two midpoints, never assigned by hand:

- `x >= x.mid` puts the item in the right half; `x < x.mid` puts it in the left half.
- `y >= y.mid` puts the item in the top half; `y < y.mid` puts it in the bottom half.

Combine the two halves into one of four quadrant keys:

| | Left (`x < mid`) | Right (`x >= mid`) |
|---|---|---|
| **Top** (`y >= mid`) | `tl` | `tr` |
| **Bottom** (`y < mid`) | `bl` | `br` |

An item sitting exactly on an axis midpoint is not a special case in the code (both comparisons use "at or above," so a tie always resolves to the right and/or top side), but it is worth flagging to whoever scored it, since a nudge of half a point either way could change which quadrant, and which recommended action, the item lands in.

This is also why axis direction matters more than axis naming. With Effort on the x-axis, low effort is on the left, so a "high value, low effort" quadrant is top-left, not top-right. Before writing quadrant labels, sketch which corner is genuinely which: sort by "what does the top-right corner mean for these two axes," not by which label sounds best.

---

## 3. JSON schema

```json
{
  "meta": {
    "title": "string, defaults to \"2x2 Matrix\"",
    "author": "string, defaults to \"\"",
    "date": "string, defaults to today's date"
  },
  "x_axis": {
    "label": "string, defaults to \"Effort\"",
    "low_label": "string, defaults to \"Low Effort\"",
    "high_label": "string, defaults to \"High Effort\"",
    "min": "number, defaults to 0",
    "max": "number, defaults to 10",
    "mid": "number, defaults to (min + max) / 2"
  },
  "y_axis": {
    "label": "string, defaults to \"Impact\"",
    "low_label": "string, defaults to \"Low Impact\"",
    "high_label": "string, defaults to \"High Impact\"",
    "min": "number, defaults to 0",
    "max": "number, defaults to 10",
    "mid": "number, defaults to (min + max) / 2"
  },
  "quadrants": {
    "tr": {"label": "string", "action": "string"},
    "tl": {"label": "string", "action": "string"},
    "br": {"label": "string", "action": "string"},
    "bl": {"label": "string", "action": "string"}
  },
  "items": [
    {"name": "string", "x": "number", "y": "number", "size": "number, optional"}
  ]
}
```

Notes:
- Any of `x_axis`, `y_axis`, or `quadrants` can be omitted entirely, or given only some of their fields; missing fields fall back to the defaults above (an Impact vs Effort framing) individually, field by field.
- If `quadrants` is omitted entirely, all four quadrants fall back to the Impact vs Effort defaults, "Quick Wins" (`tl`), "Major Projects" (`tr`), "Fill-ins" (`bl`), "Thankless Tasks" (`br`).
- `items` has no default; an empty or missing list produces a blank matrix scaffold (axes and quadrant labels/actions render, no bubbles, and each quadrant group shows "No items in this quadrant").
- `size` is optional per item. When present on at least one item, bubble radius scales between a minimum and maximum based on the range of sizes provided; when absent, all bubbles render at a uniform size.

---

## 4. Common axis pairs and quadrant names

Use these as starting points; adapt the labels and actions to the actual decision at hand. All rows follow the tool's convention that both axes run low to high, left to right and bottom to top.

| Framework | X axis (low to high) | Y axis (low to high) | Top-left (`tl`) | Top-right (`tr`) | Bottom-left (`bl`) | Bottom-right (`br`) |
|---|---|---|---|---|---|---|
| Impact vs Effort (default) | Effort | Impact | Quick Wins | Major Projects | Fill-ins | Thankless Tasks |
| Eisenhower (Urgent vs Important) | Urgency | Importance | Schedule (important, not urgent) | Do Now (important and urgent) | Eliminate (neither) | Delegate (urgent, not important) |
| BCG Growth-Share | Relative Market Share | Market Growth Rate | Question Marks (low share, high growth) | Stars (high share, high growth) | Dogs (low share, low growth) | Cash Cows (high share, low growth) |
| Ansoff Matrix | Market Newness | Product Newness | Product Development (new product, existing market) | Diversification (new product, new market) | Market Penetration (existing product, existing market) | Market Development (existing product, new market) |
| Risk vs Reward | Risk | Reward | Best Bets (low risk, high reward) | Calculated Bets (high risk, high reward) | Low Priority (low risk, low reward) | Avoid (high risk, low reward) |
| Reach vs Confidence | Confidence | Reach | Validate First (low confidence, high reach) | Prioritize Now (high confidence, high reach) | Deprioritize (low confidence, low reach) | Cheap Tests (high confidence, low reach) |
| Feasibility vs Desirability | Feasibility | Desirability | Long-Term Bets (low feasibility, high desirability) | Build Now (high feasibility, high desirability) | Discard (low feasibility, low desirability) | Reconsider Value (high feasibility, low desirability) |
| Skill vs Will (coaching matrix) | Skill | Will | Coach and Guide (low skill, high will) | Delegate and Empower (high skill, high will) | Direct Closely (low skill, low will) | Motivate and Re-engage (high skill, low will) |

---

## 5. Writing quadrant actions that hold up

A label names what a quadrant is; an action says what to do about the items that land there. "Quick Wins" is a label. "Schedule these into the next sprint" is an action. A few rules of thumb:

- Write the action as an imperative next step (schedule, greenlight, batch, escalate, defer, cut), not a description of the quadrant's position on the axes. "High impact, low effort" restates information the chart already shows; it is not an action.
- Calibrate the action to how many items are actually expected to land there. A quadrant likely to hold most of the list needs a triage rule (e.g. "batch by owner, review weekly"), not a one-off instruction meant for a single item.
- Make the four actions genuinely different from each other. If "Fill-ins" and "Thankless Tasks" both just say "low priority," the second axis is not adding any decision value; sharpen at least one of them (e.g. "Fill-ins: do when there is spare capacity" vs "Thankless Tasks: actively push back on these").

---

## 6. Full JSON example

```json
{
  "meta": {
    "title": "Q3 Product Initiative Prioritization",
    "author": "Product Strategy Team",
    "date": "2026-07-07"
  },
  "x_axis": {
    "label": "Effort",
    "low_label": "Low Effort",
    "high_label": "High Effort",
    "min": 0,
    "max": 10,
    "mid": 5
  },
  "y_axis": {
    "label": "Impact",
    "low_label": "Low Impact",
    "high_label": "High Impact",
    "min": 0,
    "max": 10,
    "mid": 5
  },
  "quadrants": {
    "tl": {"label": "Quick Wins", "action": "Do these first. High impact for low effort."},
    "tr": {"label": "Major Projects", "action": "Plan and resource carefully. High impact, but high effort."},
    "bl": {"label": "Fill-ins", "action": "Pick these up when there is spare capacity."},
    "br": {"label": "Thankless Tasks", "action": "Avoid or deprioritize. Low impact for the effort required."}
  },
  "items": [
    {"name": "Fix critical checkout bug", "x": 2, "y": 9, "size": 8},
    {"name": "Add live chat support", "x": 3, "y": 8, "size": 6},
    {"name": "Personalized product recommendations", "x": 8, "y": 8, "size": 9},
    {"name": "Migrate to microservices architecture", "x": 9, "y": 7, "size": 7},
    {"name": "Update footer legal links", "x": 1, "y": 2, "size": 2},
    {"name": "Refresh brand color palette", "x": 3, "y": 3, "size": 3},
    {"name": "Rebuild legacy reporting engine", "x": 9, "y": 3, "size": 4},
    {"name": "Build custom internal admin theme", "x": 7, "y": 2, "size": 3}
  ]
}
```

This is the same spec shipped as `assets/example_spec.json`. Run it through the build script to see the full output set on a realistic, evenly spread example.
