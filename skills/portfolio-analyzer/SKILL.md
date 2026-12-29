---
name: portfolio-analyzer
description: Analyze a multi-business or multi-product portfolio using the GE-McKinsey Nine-Box Matrix and the BCG Growth-Share Matrix, producing a weighted-scoring Excel workbook (with the 3x3 grid and four-quadrant charts and an investment-allocation table) plus a written strategy memo. Use this skill whenever the user wants to classify business units, product lines, brands, or segments for capital-allocation, invest/grow/divest, or portfolio-strategy decisions, and whenever they mention the Nine-Box Matrix, GE-McKinsey Matrix, BCG Matrix, Boston Matrix, growth-share matrix, stars/cash cows/question marks/dogs, portfolio prioritization, or "where should we invest across our businesses." Also trigger when the user provides a table of business units with metrics (revenue, market share, growth) and asks how to rank, prioritize, or allocate budget across them, even if they do not name a framework. Produces client-ready outputs, not an explanation of what the frameworks are.
---

# Portfolio Analyzer

Turns a portfolio of business units (or products, brands, segments) into two things a decision-maker can act on: a weighted-scoring Excel workbook with the Nine-Box grid and BCG matrix laid out visually, and a strategy memo that states where to invest, hold, and divest. The value is the disciplined scoring and the allocation logic behind the placement, not a lecture on the frameworks.

The two frameworks answer different questions and are strongest together:

- **GE-McKinsey Nine-Box** ranks each unit on two composite, weighted axes: Industry Attractiveness (external) and Competitive Strength (internal). It is nuanced and works when a simple share/growth read is too blunt.
- **BCG Growth-Share** plots each unit on Market Growth Rate against Relative Market Share. It is fast, intuitive for a board, and surfaces the cash-generation vs. cash-consumption story.

Run both unless the user asks for one. They cross-check each other: a BCG "Question Mark" that scores as Nine-Box "Invest/Grow" is a genuine bet; a "Question Mark" that scores "Divest" is a trap.

## Operating principles

1. **The scoring is the product.** Placement on a grid is only as credible as the weighted criteria behind it. Always expose the criteria, the weights, and the 1-10 scores so the user can challenge and tune them. Never place a unit on a grid without a defensible score behind it.

2. **Weights sum to 100%.** Attractiveness criteria weights sum to 1.0; strength criteria weights sum to 1.0. If the user's weights do not, normalize them and say so.

3. **Missing data is named, not invented.** If a unit lacks a real metric (e.g., no market-share figure), either ask, or score it qualitatively and flag the assumption in the memo. Do not fabricate precise numbers to fill the grid.

4. **The allocation must be explainable.** Every dollar in the investment-allocation table traces to a rule (zone priority × composite strength). State the rule. A board will ask why Unit C got 40% of the budget.

5. **Cross-check the two frameworks.** Where Nine-Box and BCG disagree on a unit, call it out in the memo. Disagreement is a finding, not an error.

## Required inputs

Confirm these before generating. The skill supports two input modes and should adapt to whichever the user is in:

- **Data-supplied mode**: the user pastes or attaches a table of units with metrics. Extract what is there, map columns to the criteria, and ask only for what is missing.
- **Guided mode**: the user has the business in their head but no clean table. Walk them through it: list the units, agree the criteria and weights (offer the defaults below), then elicit 1-10 scores.

Either way you need, per unit:

- **Unit name** and, ideally, **revenue** (used for bubble size and allocation).
- For Nine-Box: a **1-10 score on each attractiveness criterion** and each **strength criterion**.
- For BCG: **market growth rate (%)** and **relative market share** (the unit's share divided by the largest competitor's share; >1.0 means the unit leads its market).
- **Total investment budget** for the allocation table (ask if not given; the table can be omitted if there is genuinely no budget to split).

If the user supplies raw metrics rather than 1-10 scores (e.g., "market is growing 14%, we have 22% share vs. leader's 30%"), convert them into scores yourself using judgment and state the conversion. Do not force the user to score things they have already described.

### Default criteria (offer these, let the user adjust)

Use these when the user has no preference. They mirror standard McKinsey practice. Full definitions and the scoring rubric are in `references/frameworks.md`.

Industry Attractiveness (weights): Market growth rate 25%, Market size 15%, Profitability / margins 20%, Competitive intensity 15%, Regulatory & macro environment 10%, Strategic fit 15%.

Competitive Strength (weights): Relative market share 25%, Brand & reputation 15%, Cost position 20%, Product / technology 20%, Distribution & channel access 10%, Management & execution 10%.

## Workflow

### Step 1: Establish units, criteria, and weights
Confirm the list of units, the criteria set (defaults or custom), and the weights. Normalize weights to sum to 1.0 within each axis.

### Step 2: Score every unit
Populate 1-10 scores per criterion for both axes, and the two BCG metrics. Read `references/frameworks.md` for the 1-10 rubric and the growth/share thresholds. If converting raw metrics to scores, keep the mapping consistent across units.

### Step 3: Write the JSON spec
Assemble everything into a single JSON file matching the schema in `references/frameworks.md` (the "JSON spec" section shows a complete example). Save it to the working directory, e.g. `portfolio_spec.json`.

### Step 4: Generate the workbook and memo
Run the bundled script. It computes composite scores, Nine-Box zones, BCG quadrants, and the allocation, then writes both files:

```bash
python3 scripts/build_portfolio.py portfolio_spec.json --outdir <output_folder>
```

It produces `<company>_portfolio_analysis.xlsx` and `<company>_portfolio_memo.docx`. The script is deterministic and does the arithmetic and charting so you don't have to reproduce it by hand. If a dependency is missing, install `openpyxl` and `python-docx` (with `--break-system-packages` where required).

### Step 5: Review and present
Open the outputs, sanity-check that zones/quadrants match the scores, and present both files to the user. In your message, lead with the portfolio verdict (which units to invest in, which to divest) rather than describing the file structure.

## What the script produces

Excel workbook (one file, multiple sheets):
- **Read Me** — criteria, weights, thresholds, and how to re-score.
- **Nine-Box Scoring** — attractiveness and strength criteria tables with live weighted-sum formulas per unit, so the user can change a score and watch the composite update.
- **Nine-Box Grid** — the 3x3 grid with units placed in cells, colored by zone (green Invest / amber Selective / red Harvest), plus a scatter of the composite scores.
- **BCG Scoring** — growth %, relative share, and computed quadrant per unit.
- **BCG Matrix** — a four-quadrant bubble chart (bubble size = revenue) with quadrant labels.
- **Investment Allocation** — recommended dollar split with the rule and rationale per unit.

Word memo (neutral, generic styling): a BLUF verdict, methodology, Nine-Box findings, BCG findings, the cross-check where the two disagree, the allocation recommendation, and risks / next steps.

## Notes on rigor

- The Nine-Box zones use equal thirds on each 1-10 axis (Low 1-4, Medium 4-7, High 7-10) unless the user sets custom cut points. The three diagonal-and-above cells are Invest/Grow, the anti-diagonal is Selective/Earnings, the lower-right band is Harvest/Divest. See `references/frameworks.md`.
- BCG defaults: market-growth threshold 10% (configurable), relative-market-share threshold 1.0x. Above both = Star; low growth + high share = Cash Cow; high growth + low share = Question Mark; low both = Dog.
- The allocation heuristic weights each unit by `zone_factor × composite_score` and distributes the budget proportionally. Zone factors default to Invest 1.0, Selective 0.5, Harvest 0.15. This is transparent and defensible; the memo states it explicitly.
