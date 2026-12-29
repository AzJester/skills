# Frameworks Reference

Detailed logic for scoring, classification, and allocation. Read this when populating scores or when the user questions how a placement was derived.

## Contents
1. GE-McKinsey Nine-Box: axes, criteria, 1-10 rubric, zone boundaries
2. BCG Growth-Share: axes, thresholds, quadrants
3. Investment-allocation heuristic
4. Converting raw metrics into 1-10 scores
5. JSON spec (complete example)

---

## 1. GE-McKinsey Nine-Box Matrix

Two composite axes, each a weighted average of criteria scored 1-10.

**Industry Attractiveness (external, "how good is this market to be in")** default criteria and weights:
- Market growth rate — 25%
- Market size / absolute profit pool — 15%
- Profitability / structural margins — 20%
- Competitive intensity (score inversely: a brutal market scores LOW) — 15%
- Regulatory & macro environment — 10%
- Strategic fit with corporate direction — 15%

**Competitive Strength (internal, "how well can we win here")** default criteria and weights:
- Relative market share — 25%
- Brand & reputation — 15%
- Cost position — 20%
- Product / technology capability — 20%
- Distribution & channel access — 10%
- Management & execution capacity — 10%

Weights within each axis must sum to 1.0. If the user supplies weights that don't, normalize (divide each by the sum) and tell them.

**Composite score** for an axis = Σ (criterion_score × criterion_weight). Result is on the 1-10 scale.

**1-10 scoring rubric** (apply consistently across units):
- 1-2: Very weak / very unattractive — bottom decile, structural disadvantage.
- 3-4: Below average — trailing, subscale, or eroding.
- 5-6: Average / at par — competitive but not differentiated.
- 7-8: Strong / attractive — clear advantage or favorable structure.
- 9-10: Dominant / exceptional — best-in-class, defensible, high-growth.

**Zone boundaries** (equal thirds unless the user sets custom cut points):
- Low = 1.0 to 4.0, Medium = 4.0 to 7.0, High = 7.0 to 10.0 on each axis.

Map the (Strength, Attractiveness) cell to a strategic zone:

| Attractiveness \ Strength | Low strength | Medium strength | High strength |
|---|---|---|---|
| **High attractiveness** | Selective (build selectively) | Invest/Grow | Invest/Grow |
| **Medium attractiveness** | Harvest/Divest | Selective | Invest/Grow |
| **Low attractiveness** | Harvest/Divest | Harvest/Divest | Selective (manage for cash) |

So: the top-right band of three cells is **Invest/Grow**, the anti-diagonal three cells are **Selective/Earnings**, and the bottom-left band of three cells is **Harvest/Divest**. (Intuitively: high on both = pour money in; low on both = pull money out; mixed = be selective.)

Recommended posture by zone:
- **Invest/Grow**: prioritize capital, protect and extend the lead, fund organic and M&A growth.
- **Selective/Earnings**: invest only where a path to leadership exists; otherwise manage for earnings.
- **Harvest/Divest**: minimize new investment, extract cash, or exit / sell.

---

## 2. BCG Growth-Share Matrix

Two axes:
- **Y — Market Growth Rate (%)**: the annual growth of the unit's market. Default High/Low threshold = 10% (configurable per case; use the client's cost of capital or a market benchmark if given).
- **X — Relative Market Share (×)**: the unit's market share ÷ the largest competitor's share. Threshold = 1.0×. Above 1.0 means the unit is the market leader. (Plot this axis reversed in classic BCG, high share on the left, but numeric comparison is what classifies.)

Four quadrants:
- **Star** — high growth, high relative share (≥1.0×). Leaders in growing markets; fund to hold the lead.
- **Cash Cow** — low growth, high relative share. Mature leaders; harvest cash to fund Stars and Question Marks.
- **Question Mark** (Problem Child) — high growth, low relative share (<1.0×). Need cash; decide to double-down or exit.
- **Dog** — low growth, low relative share. Little cash generation or potential; divest or reposition.

Bubble size in the chart = unit revenue, so the reader sees where the money actually is.

---

## 3. Investment-allocation heuristic

Goal: split a fixed budget across units in a way a board will accept as rational.

For each unit compute a raw weight:

```
weight_i = zone_factor(unit_i) × composite_i
composite_i = (attractiveness_i + strength_i) / 2      # 0-10 scale
```

Default `zone_factor` by Nine-Box zone:
- Invest/Grow = 1.0
- Selective/Earnings = 0.5
- Harvest/Divest = 0.15

Then allocate:

```
allocation_i = total_budget × weight_i / Σ weights
```

This sends most capital to strong units in attractive markets, a moderate amount to selective bets, and a maintenance sliver to harvest units. It is monotonic (a higher composite or better zone always gets more) and fully explainable. The memo states the zone factors and shows each unit's weight.

When the user gives explicit allocation instructions (floors, caps, mandatory divestments), honor those and note the override.

---

## 4. Converting raw metrics into 1-10 scores

When the user supplies real numbers instead of scores, map them consistently. Guidance, not rigid rules:

- **Relative market share** → strength score: <0.3× ≈ 2, ~0.5× ≈ 4, ~1.0× ≈ 6, ~1.5× ≈ 8, ≥2.0× ≈ 9-10.
- **Market growth rate** → attractiveness (growth criterion): <0% ≈ 1-2, 0-3% ≈ 3-4, 4-8% ≈ 5-6, 9-15% ≈ 7-8, >15% ≈ 9-10.
- **Margin / profitability** → score against the sector: bottom-quartile ≈ 3, median ≈ 5-6, top-quartile ≈ 8, best-in-class ≈ 9-10.

Keep the mapping identical across units so the grid is internally comparable, and record the conversion in the memo methodology section.

---

## 5. JSON spec

The build script reads this structure. Complete example:

```json
{
  "meta": {
    "company": "Meridian Industries",
    "prepared_by": "Strategy Office",
    "date": "2026-07-07",
    "currency": "USD",
    "total_budget": 100000000
  },
  "settings": {
    "growth_threshold_pct": 10.0,
    "relative_share_threshold": 1.0,
    "zone_low_cut": 4.0,
    "zone_high_cut": 7.0,
    "zone_factors": {"Invest/Grow": 1.0, "Selective/Earnings": 0.5, "Harvest/Divest": 0.15}
  },
  "attractiveness_criteria": [
    {"name": "Market growth rate", "weight": 0.25},
    {"name": "Market size", "weight": 0.15},
    {"name": "Profitability", "weight": 0.20},
    {"name": "Competitive intensity", "weight": 0.15},
    {"name": "Regulatory & macro", "weight": 0.10},
    {"name": "Strategic fit", "weight": 0.15}
  ],
  "strength_criteria": [
    {"name": "Relative market share", "weight": 0.25},
    {"name": "Brand & reputation", "weight": 0.15},
    {"name": "Cost position", "weight": 0.20},
    {"name": "Product / technology", "weight": 0.20},
    {"name": "Distribution & channels", "weight": 0.10},
    {"name": "Management & execution", "weight": 0.10}
  ],
  "units": [
    {
      "name": "Industrial Coatings",
      "revenue": 42000000,
      "market_growth_pct": 6.0,
      "relative_market_share": 1.8,
      "attractiveness_scores": {"Market growth rate": 5, "Market size": 8, "Profitability": 7, "Competitive intensity": 6, "Regulatory & macro": 7, "Strategic fit": 8},
      "strength_scores": {"Relative market share": 9, "Brand & reputation": 8, "Cost position": 8, "Product / technology": 7, "Distribution & channels": 8, "Management & execution": 7}
    },
    {
      "name": "Smart Sensors",
      "revenue": 18000000,
      "market_growth_pct": 22.0,
      "relative_market_share": 0.6,
      "attractiveness_scores": {"Market growth rate": 9, "Market size": 6, "Profitability": 6, "Competitive intensity": 4, "Regulatory & macro": 6, "Strategic fit": 9},
      "strength_scores": {"Relative market share": 4, "Brand & reputation": 5, "Cost position": 5, "Product / technology": 8, "Distribution & channels": 4, "Management & execution": 6}
    }
  ]
}
```

Notes for the script author / user:
- Every unit must have a score for every criterion named in the criteria arrays. The script errors clearly if one is missing.
- `revenue` is optional but strongly recommended (bubble size + allocation). If omitted, bubble size defaults to uniform and allocation weights ignore revenue.
- `settings` is optional; omit it to use defaults.
