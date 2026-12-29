---
name: kpi-scorecard-builder
description: Build a metrics hierarchy as an Excel dashboard (plus an interactive HTML dashboard) using a KPI tree and a Kaplan-Norton Balanced Scorecard. The KPI tree cascades a north-star metric (EBITDA, revenue, NPS) into driver metrics with automatic rollup formulas; the Balanced Scorecard organizes KPIs across the four perspectives (Financial, Customer, Internal Process, Learning & Growth) with targets, RAG status, and owners. Use whenever the user wants to structure, cascade, or track metrics, whether a KPI tree, driver tree, metrics hierarchy, KPI dashboard, Balanced Scorecard, OKR/KPI cascade, or north-star breakdown. Trigger on KPI tree, balanced scorecard, BSC, metrics dashboard, scorecard, KPI cascade, driver tree, "break EBITDA into drivers," "track our KPIs," or "how do our metrics ladder up." Works populated (actuals vs targets with RAG) or as a structured template. Produces a working dashboard, not an explanation of the frameworks.
---

# KPI-Tree and Balanced-Scorecard Builder

Builds two complementary metric structures and renders them as a working dashboard. The KPI tree answers "how do our metrics connect" by cascading a top metric into its drivers with real rollup math. The Balanced Scorecard answers "are we balanced across what matters" by spreading objectives and KPIs across four perspectives so the business is not managed on financials alone. Most engagements want both: the tree shows the mechanics, the scorecard shows the coverage.

The skill produces an Excel dashboard where the KPI tree rolls up with live formulas (change a leaf, the parent updates) and the scorecard color-codes every KPI red/amber/green against target, plus a self-contained interactive HTML dashboard for sharing and presenting.

## The two structures

**KPI tree (metrics hierarchy).** A north-star metric decomposed level by level into the drivers beneath it, ideally by real arithmetic so the linkage is explicit and computable. EBITDA = Revenue - Cost; Revenue = Volume x Price; and so on. Each node can declare how it rolls up from its children (sum, difference, product, ratio), and the workbook writes the matching Excel formula. This is what makes the tree a model, not a picture: the numbers actually tie.

**Balanced Scorecard.** Kaplan and Norton's four perspectives, each holding objectives and the KPIs that measure them:
- **Financial**: revenue, profitability, cost efficiency.
- **Customer**: satisfaction, retention, brand.
- **Internal Process**: operational efficiency, quality, innovation cycle time.
- **Learning & Growth**: skills, culture, systems.
The discipline is that Learning & Growth drives Internal Process, which drives Customer outcomes, which drive Financial results. A scorecard heavy on financial lagging metrics and empty on the leading perspectives is out of balance, and the skill should say so.

## Operating principles

1. **The tree must tie.** Prefer decompositions where the parent equals a real function of its children (sum, difference, product, ratio). A tree whose numbers do not roll up is just an org chart of metrics. Where a link is genuinely non-arithmetic (a qualitative driver), mark the node's rollup as `none` and set its value manually rather than faking a formula.

2. **Every KPI has a target and a direction.** A metric with no target cannot have a status. Capture the target and whether higher or lower is better (revenue: higher; churn and cost: lower). RAG status is meaningless without direction.

3. **Balance leading and lagging.** Financial metrics are lagging: they report what already happened. The other three perspectives hold the leading indicators that predict it. Flag each KPI as lead or lag, and if a scorecard is all lag, note the gap.

4. **Fewer, truer metrics.** Resist vanity metrics. A perspective with five KPIs that genuinely move the objective beats fifteen that are merely countable. The book's point stands: pick metrics that drive value, not metrics that are easy to measure.

5. **Populated or template, gracefully.** If the user has actuals and targets, compute variance and RAG and roll the tree up. If not, build the structure with targets and owners as a scaffold; the formulas still work the moment values are entered.

## Required inputs

Confirm before building. You do not need everything; build what the user has.

- **What to track**: the north-star metric for the tree and/or the strategy the scorecard should measure.
- **The hierarchy or perspectives**: the drivers under the north-star, and/or objectives per perspective. Offer the standard decompositions and perspectives from `references/frameworks.md`; refine with the user's specifics.
- **Values (optional)**: actuals and targets per metric. Without them you build a template.
- **Owners, initiatives, lead/lag (optional)**: enrich the scorecard where known.

## Workflow

### Step 1: Frame the north-star and/or strategy
Pin the top metric of the tree and the strategic objectives the scorecard measures. One sharp north-star ("EBITDA", "Net revenue retention") disciplines the cascade.

### Step 2: Build the KPI tree with rollup rules
Cascade the north-star into drivers. For each parent, set the rollup rule that ties it to its children (`sum`, `diff`, `product`, `ratio`, or `none`). Keep `references/frameworks.md` open for standard cascades (EBITDA, revenue, NPS, sales funnel). Set targets on nodes; set actuals on leaves (parents compute).

### Step 3: Build the Balanced Scorecard
For each of the four perspectives, write 2-5 objectives and the KPIs that measure them, each with target, direction, lead/lag, owner, and initiative where known.

### Step 4: Write the JSON spec and generate
Assemble into the JSON structure in `references/frameworks.md` (a spec may contain `kpi_tree`, `balanced_scorecard`, or both), save it (e.g. `kpi_spec.json`), then run:

```bash
python3 scripts/build_kpi_dashboard.py kpi_spec.json --outdir <output_folder>
```

It computes rollups, attainment, and RAG status, and writes `<slug>_kpi_dashboard.xlsx` and `<slug>_kpi_dashboard.html`. Install `openpyxl` (always), and `graphviz` + `Pillow` if you want the tree diagram embedded in the workbook (it degrades gracefully without them).

### Step 5: Review and present
Confirm the tree ties (parents equal the right function of children) and the RAG picture looks right, then present both files. Lead with the headline: which north-star is on/off track and which perspective is weakest.

## RAG and rollup (detail in references/frameworks.md)

- **Attainment** = actual / target for higher-is-better metrics; target / actual for lower-is-better. **RAG**: Green >= 95% attainment, Amber 80-95%, Red < 80% (thresholds configurable).
- **Rollup rules**: `sum` (parent = sum of children), `diff` (first child minus the rest, e.g. Revenue - Cost), `product` (e.g. Volume x Price), `ratio` (first / second), `none` (manual value). The workbook writes these as Excel formulas so the model recomputes live.

## What the script produces

- **Excel dashboard** (`*_kpi_dashboard.xlsx`): a Read Me; a KPI Tree sheet with the indented hierarchy, live rollup formulas, attainment, and RAG coloring (and an embedded tree diagram when graphviz/Pillow are present); a Balanced Scorecard sheet laid out by the four perspectives with RAG-coded KPIs, owners, initiatives, and lead/lag; and a Summary with RAG counts and an attainment-by-perspective chart.
- **Interactive HTML dashboard** (`*_kpi_dashboard.html`): a collapsible KPI tree with value/target/RAG chips and the four-perspective scorecard as cards, with a RAG summary header. Self-contained, good for sharing.
