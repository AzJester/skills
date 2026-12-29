# KPI-Tree and Balanced-Scorecard Reference

The rollup algebra, RAG logic, standard metric cascades, the four perspectives, and the JSON schema the build script reads.

## Contents
1. KPI-tree rollup rules
2. RAG status and attainment
3. Standard KPI cascades
4. Balanced Scorecard: the four perspectives
5. JSON spec (complete example)

---

## 1. KPI-tree rollup rules

Each parent node declares how its value derives from its children. The workbook writes the matching Excel formula against the children's actual cells, so the model recomputes when any leaf changes.

- **sum**: parent = child1 + child2 + ... (e.g. Total revenue = segment A + segment B + segment C).
- **diff**: parent = child1 - (child2 + ... + childN). Order matters; put the positive term first (e.g. EBITDA = Revenue - Total cost, with children [Revenue, Total cost]).
- **product**: parent = child1 x child2 x ... (e.g. Revenue = Volume x Price; Gross profit = Revenue x Margin%).
- **ratio**: parent = child1 / child2 (e.g. Conversion = Wins / Leads; Revenue per rep = Revenue / Reps).
- **none**: no formula; the parent's value is entered manually. Use for qualitative or non-arithmetic links so you never fake a tie.

Guidance: reach for arithmetic rollups first, because a tree that ties is a model you can pull levers on. Use `product` for rate-times-base relationships and `ratio` for efficiency metrics. If children units do not combine cleanly (mixing % and $), the rollup is probably wrong; re-cut the level.

Targets are entered per node (including parents such as an EBITDA target); only actuals roll up. Leaves carry the entered actuals; parents with a rollup rule compute from them.

---

## 2. RAG status and attainment

Each metric needs a **target** and a **direction**:
- `higher_better` (default): more is better (revenue, NPS, retention).
- `lower_better`: less is better (cost, churn, cycle time, defect rate).

```
attainment = actual / target          (higher_better)
attainment = target / actual          (lower_better)
```

RAG bands on attainment (defaults, configurable via settings.rag_green / rag_amber):
- **Green**: attainment >= 0.95 (at or near target or better).
- **Amber**: 0.80 <= attainment < 0.95 (behind but close).
- **Red**: attainment < 0.80 (materially off track).

Variance is also shown: `actual - target`, and as a percentage. Metrics without both actual and target render with blank status (template mode).

Classify each KPI as **lead** or **lag**. Lagging metrics report outcomes already realized (mostly Financial). Leading metrics predict them (mostly the other three perspectives). A healthy scorecard has leading indicators, not just lagging ones.

---

## 3. Standard KPI cascades

Reusable skeletons; adapt to the client. Each shows the rollup rule in parentheses.

**EBITDA (diff at top, then sum/product):**
```
EBITDA                         (diff: Revenue - Total cost)
├─ Revenue                     (product: Volume x Price)  or (sum of segments)
│  ├─ Volume
│  └─ Average price
└─ Total cost                  (sum)
   ├─ COGS
   └─ Operating expense
```

**Revenue (product then sum):**
```
Revenue                        (product: Customers x ARPU)
├─ Customers                   (sum: new + retained)
│  ├─ New customers
│  └─ Retained customers
└─ ARPU (avg revenue/customer)
```

**Sales funnel (ratio and product):**
```
New bookings                   (product: Leads x Conversion x Deal size)
├─ Leads
├─ Conversion rate             (ratio: Wins / Leads)
└─ Average deal size
```

**Customer satisfaction / NPS (none/manual or weighted):**
```
NPS                            (none: survey-derived)
├─ Onboarding CSAT
├─ Support resolution rate
└─ Product reliability (uptime %)
```
Use `none` at the NPS root since NPS is not the arithmetic sum of the drivers; the children are leading indicators tracked alongside it.

---

## 4. Balanced Scorecard: the four perspectives

Kaplan and Norton. Each perspective holds objectives; each objective holds KPIs.

- **Financial** (lagging outcomes): revenue growth, operating margin, cash flow, cost-to-serve. Answers "how do we look to shareholders."
- **Customer**: NPS/CSAT, retention/churn, market share, win rate. Answers "how do customers see us."
- **Internal Process**: cycle time, quality/defect rate, on-time delivery, automation rate, innovation throughput. Answers "what must we excel at."
- **Learning & Growth**: employee engagement, skills coverage, key-role retention, systems maturity. Answers "how do we sustain the ability to improve."

The causal chain runs upward: Learning & Growth -> Internal Process -> Customer -> Financial. Build objectives that respect it, and prefer 2-4 objectives and a handful of KPIs per perspective over long lists.

---

## 5. JSON spec

A spec may include `kpi_tree`, `balanced_scorecard`, or both. Nodes and KPIs carry values only if known (else template mode).

```json
{
  "meta": {
    "company": "Helios Manufacturing",
    "title": "FY26 Performance Dashboard",
    "period": "Q2 FY26",
    "author": "Strategy & Performance",
    "date": "2026-07-07"
  },
  "settings": {"rag_green": 0.95, "rag_amber": 0.80},
  "kpi_tree": {
    "root": {
      "name": "EBITDA", "unit": "USD M", "format": "number", "target": 120, "rollup": "diff",
      "children": [
        {
          "name": "Revenue", "format": "number", "target": 500, "rollup": "sum",
          "children": [
            {"name": "New business", "actual": 118, "target": 130, "format": "number"},
            {"name": "Recurring", "actual": 372, "target": 370, "format": "number"}
          ]
        },
        {
          "name": "Total cost", "format": "number", "target": 380, "rollup": "sum",
          "direction": "lower_better",
          "children": [
            {"name": "COGS", "actual": 262, "target": 240, "format": "number", "direction": "lower_better"},
            {"name": "Operating expense", "actual": 140, "target": 140, "format": "number", "direction": "lower_better"}
          ]
        }
      ]
    }
  },
  "balanced_scorecard": {
    "perspectives": [
      {
        "name": "Financial",
        "objectives": [
          {"objective": "Grow profitable revenue", "kpis": [
            {"metric": "Revenue growth %", "actual": 8, "target": 12, "unit": "%", "direction": "higher_better", "type": "lag", "owner": "CFO", "initiative": "Expand enterprise segment"},
            {"metric": "Operating margin %", "actual": 17, "target": 18, "unit": "%", "direction": "higher_better", "type": "lag", "owner": "CFO", "initiative": "Procurement savings program"}
          ]}
        ]
      },
      {
        "name": "Customer",
        "objectives": [
          {"objective": "Deepen customer loyalty", "kpis": [
            {"metric": "Net Promoter Score", "actual": 42, "target": 50, "unit": "pts", "direction": "higher_better", "type": "lead", "owner": "CCO", "initiative": "Onboarding redesign"},
            {"metric": "Logo churn %", "actual": 9, "target": 7, "unit": "%", "direction": "lower_better", "type": "lead", "owner": "Head of CS", "initiative": "Health-score early warning"}
          ]}
        ]
      },
      {
        "name": "Internal Process",
        "objectives": [
          {"objective": "Improve delivery reliability", "kpis": [
            {"metric": "On-time delivery %", "actual": 91, "target": 95, "unit": "%", "direction": "higher_better", "type": "lead", "owner": "COO", "initiative": "Scheduling automation"},
            {"metric": "Defect rate %", "actual": 2.1, "target": 1.5, "unit": "%", "direction": "lower_better", "type": "lead", "owner": "Head of Quality", "initiative": "Six Sigma line audit"}
          ]}
        ]
      },
      {
        "name": "Learning & Growth",
        "objectives": [
          {"objective": "Build critical capabilities", "kpis": [
            {"metric": "Employee engagement", "actual": 74, "target": 80, "unit": "%", "direction": "higher_better", "type": "lead", "owner": "CHRO", "initiative": "Manager coaching"},
            {"metric": "Key-role retention %", "actual": 88, "target": 90, "unit": "%", "direction": "higher_better", "type": "lead", "owner": "CHRO", "initiative": "Succession planning"}
          ]}
        ]
      }
    ]
  }
}
```

Notes:
- Tree node fields: `name` (required), `rollup` (parents), `children`, `target`, `actual` (leaves or manual parents), `unit`, `format` (`number` | `currency` | `percent`), `direction`.
- Scorecard KPI fields: `metric` (required), `actual`, `target`, `unit`, `direction`, `type` (`lead`|`lag`), `owner`, `initiative`.
- Omit `actual`/`target` to build a template; formulas and RAG activate as values are filled.
- `format: percent` expects values already in percent points (17 means 17%); the sheet formats accordingly.
