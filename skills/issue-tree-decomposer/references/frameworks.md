# MECE and Issue-Tree Reference

How to build a clean tree, the prioritization math, standard decomposition templates, and the JSON schema the build script reads.

## Contents
1. The MECE test
2. Choosing the top-level split (bases)
3. Standard decomposition templates
4. ICE prioritization
5. Structural checks the script runs
6. JSON spec (why-tree and how-tree examples)

---

## 1. The MECE test

At every split, the children must be:
- **Mutually Exclusive**: no item belongs in two branches. Test by asking whether any real driver could be filed under two children. If yes, the branches overlap and you will double-count.
- **Collectively Exhaustive**: the branches together cover the entire parent. Test by asking whether there is any driver of the parent that none of the children capture. If yes, there is a blind spot.

The usual cause of a failed split is **mixing two bases**. "Costs = marketing + production + fixed + variable" fails because {marketing, production} is a function basis and {fixed, variable} is a behavior basis, so a marketing salary sits in two branches. Fix by picking one basis per split.

A split does not have to be a neat 50/50. "Domestic vs. international" is MECE even if one dominates. What matters is no overlap and no gap.

---

## 2. Choosing the top-level split (bases)

The first split sets the quality of the whole tree. Common bases:

- **Equation / algebraic**: decompose the metric into its formula. Profit = Revenue - Cost. Revenue = Volume x Price. This is the strongest basis when the root is a number, because an equation is MECE by construction.
- **Process / value chain**: split by sequential stage (source -> make -> move -> sell -> serve). Good for operational problems.
- **Segment**: by customer, product, geography, channel. Pick ONE segmentation per split.
- **Internal vs. external**: for cause-finding, split drivers we control from those we do not.
- **Stakeholder / actor**: by who is involved (customers, employees, suppliers, regulators).

When in doubt for a quantitative problem, start algebraic; it forces MECE and makes each branch measurable.

---

## 3. Standard decomposition templates

Reusable skeletons. Adapt labels to the client's situation; do not paste generically.

**Profitability (why-tree, algebraic):**
```
Profit down
├─ Revenue down            (basis: P&L)
│  ├─ Volume down          (basis: Rev = Vol x Price)
│  │  ├─ Fewer customers
│  │  └─ Lower usage per customer
│  └─ Price down
│     ├─ List price cuts
│     └─ Higher discounts/mix shift
└─ Cost up
   ├─ COGS up              (basis: cost type)
   └─ Operating expense up
```

**Revenue growth (how-tree):**
```
Grow revenue
├─ Acquire more customers      (basis: customer lifecycle)
├─ Increase revenue per customer
│  ├─ Cross-sell / up-sell
│  └─ Raise usage/frequency
├─ Raise price / improve mix
└─ Reduce churn / retain longer
```

**Cost reduction (how-tree):** split by the cost structure (COGS vs. SG&A), then by lever (volume of activity x unit cost) within each.

**Customer churn (why-tree):** split by internal vs. external — product/experience issues (we control) vs. competition/market changes (we do not) — then within product by stage of the customer journey.

**Market entry feasibility (why/how hybrid):** demand attractiveness, competitive intensity, our right to win, economics/return. (For a full scored entry decision, use the market-entry-assessment skill instead.)

Each template's top split has a single named basis. Keep that discipline when you adapt.

---

## 4. ICE prioritization

Score the branches worth testing on three dimensions, each 1-5:
- **Impact**: if this branch is the driver, how much does it move the problem. 5 = explains most of it; 1 = marginal.
- **Confidence**: how likely this is a real driver given what we already know. 5 = strong prior evidence; 1 = a long shot.
- **Ease**: how quickly and cheaply we can test it. 5 = data already in hand, hours; 1 = weeks of new collection.

```
ICE = Impact x Confidence x Ease            # range 1 .. 125
priority (0-100) = ICE / 125 * 100
```

Rank descending. The team starts at the top: high-impact, high-confidence, easy-to-check branches. A high-impact branch with low ease still ranks if impact and confidence are strong, but it will not be first. Only score branches you actually intend to test (usually leaves and a few key mid-branches); structural parent nodes do not need scores.

Why multiply rather than add: a branch that scores 1 on any dimension should fall sharply. A zero-impact branch is not worth testing however easy it is, and multiplication punishes that harder than a sum.

---

## 5. Structural checks the script runs

The script cannot judge semantics, but it flags structure that usually signals a MECE problem:
- **Single-child node**: a "split" into one branch is not a split; either add the missing sibling or collapse the level.
- **Over-wide node (>6 children)**: usually two bases got mixed; consider grouping into an intermediate level.
- **Missing basis on a parent**: parents without a stated `mece_basis` are listed so you can add one.

These are warnings, not errors; you decide. The semantic MECE check (overlap and gaps) is yours to make.

---

## 6. JSON spec

Nodes are recursive. A node has a `label` and optional `children`. Parents may carry `mece_basis`. Testable branches may carry `hypothesis`, `impact`, `confidence`, `ease` (1-5 each), `data_needed`, and `owner`.

Why-tree example:

```json
{
  "meta": {
    "title": "SaaS operating profit decline",
    "problem": "Why has operating profit fallen 12% since FY24?",
    "tree_type": "why",
    "author": "Strategy team",
    "date": "2026-07-07"
  },
  "root": {
    "label": "Operating profit down 12% since FY24",
    "mece_basis": "P&L: profit = revenue - cost",
    "children": [
      {
        "label": "Revenue down",
        "mece_basis": "Revenue = volume x price",
        "children": [
          {
            "label": "Volume down",
            "mece_basis": "customers x usage",
            "children": [
              {"label": "Fewer new customers", "hypothesis": "Top-of-funnel leads fell after paid-search cuts", "impact": 4, "confidence": 4, "ease": 5, "data_needed": "CRM lead and conversion data", "owner": "Growth"},
              {"label": "Higher churn", "hypothesis": "Enterprise churn rose after the price change", "impact": 5, "confidence": 4, "ease": 4, "data_needed": "Cohort retention by segment", "owner": "CS"}
            ]
          },
          {
            "label": "Price/mix down",
            "children": [
              {"label": "Deeper discounting", "hypothesis": "Sales discounting widened to hit quota", "impact": 3, "confidence": 3, "ease": 4, "data_needed": "Realized ASP vs list", "owner": "RevOps"}
            ]
          }
        ]
      },
      {
        "label": "Cost up",
        "mece_basis": "cost type: COGS vs operating expense",
        "children": [
          {"label": "Cloud/COGS up", "hypothesis": "Infra cost per customer rose faster than usage", "impact": 4, "confidence": 3, "ease": 4, "data_needed": "Unit cost of hosting", "owner": "Infra"},
          {"label": "Operating expense up", "hypothesis": "Headcount grew ahead of revenue", "impact": 3, "confidence": 4, "ease": 5, "data_needed": "Opex vs revenue trend", "owner": "Finance"}
        ]
      }
    ]
  }
}
```

How-tree: set `tree_type` to `how` and phrase the root as a goal ("How do we grow net revenue 20% in 2 years?"), with children as levers. Same scoring fields apply.

Notes:
- `impact`, `confidence`, `ease` are optional per node; a node needs all three to appear in the prioritized workplan.
- `mece_basis` is optional but recommended on every parent; parents without one are flagged in the MECE audit.
- Trees can be asymmetric; expand high-leverage branches deeper than minor ones.
- Keep labels short (they render in the diagram); put detail in `hypothesis`.
