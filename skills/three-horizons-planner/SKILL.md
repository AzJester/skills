---
name: three-horizons-planner
description: Build a Three Horizons of Growth plan (McKinsey 3 horizons, H1/H2/H3) sorting initiatives into defend-the-core, build-the-emerging, and create-future-options buckets, producing an Excel workbook, an interactive HTML view, a Word memo, and the classic Three Horizons chart. Use whenever the user mentions Three Horizons, McKinsey 3 horizons, H1 H2 H3, growth portfolio, innovation portfolio, core vs emerging vs future, growth pipeline, where to invest for the future, or balancing near and long term investment. Also trigger when the user hands over initiatives, bets, or roadmap items with investment and expected-value figures and asks how to split them across time horizons, even without naming the framework. Computes investment and expected-value totals plus share percent per horizon, flags imbalance against a benchmark split (starving the future, over-indexed on the core, gap in the pipeline), colors initiatives by horizon. Produces a working plan, not an explanation of the framework.
---

# Three Horizons Planner

Turns a list of growth initiatives into a Three Horizons of Growth plan a leadership team can act on. The value is the discipline of sorting real initiatives into H1, H2, and H3, totaling the money behind each horizon, and flagging when the portfolio is out of balance, not a slide explaining what the three horizons are.

The three horizons, in one line each:

- **H1, Core.** Defend and extend the current business. Near term, lower risk.
- **H2, Emerging.** Build adjacent or emerging businesses. Medium term, moderate risk.
- **H3, Future.** Create viable options for the future. Long dated, higher risk, often small bets.

A healthy company runs all three at once, continuously. The most common failure mode is a portfolio that is almost entirely H1, with nothing meaningful funding H2 or H3, so the business has no engine for what comes after the core matures.

## Operating principles

1. **Every initiative gets real numbers.** Investment, expected value, time to impact in months, and a 1-5 risk score. A Three Horizons plan without numbers is a diagram, not a plan. Push for at least rough figures rather than accepting a bare list of initiative names.

2. **The horizon assignment is a judgment call, confirm it.** H1 vs H2 vs H3 is not always obvious from a name alone. When in doubt, ask whether the initiative defends what exists today (H1), builds something adjacent that does not fully exist yet (H2), or creates an option on something that may not exist for years (H3).

3. **The balance check is the point.** Always run the benchmark comparison and surface the flags plainly. If H3 is empty or tiny, say so directly and ask whether that is a deliberate choice or an oversight nobody owns.

4. **Do not silently fix an unbalanced portfolio.** Flag the imbalance and let the user decide whether to rebalance, add initiatives, or accept the risk with eyes open.

## Required inputs

Confirm these before generating, adapting to how the user shows up:

- **Data-supplied mode**: the user pastes or attaches a list of initiatives, bets, or roadmap items, often with some numbers already. Extract what is there and ask only for what is missing.
- **Guided mode**: the user describes the business and growth ideas in conversation with no structured list yet. Walk through the current core, then adjacent bets, then longer-range options, capturing each as an initiative.

Per initiative, you need: name, horizon (1, 2, or 3), a one or two sentence description, investment, expected value, time to impact in months, and risk (1-5). At the portfolio level: company name, plan title, author, date, and optionally a custom benchmark split (defaults to H1 70%, H2 20%, H3 10%).

## Workflow

### Step 1: Gather and sort initiatives
Collect the initiative list and sort each into H1, H2, or H3. Confirm ambiguous calls with the user rather than guessing silently.

### Step 2: Get the numbers
For every initiative, get investment, expected value, time to impact in months, and risk. If the user only has rough estimates, use them and note they are estimates.

### Step 3: Write the JSON spec
Assemble everything into a JSON file matching the schema in `references/frameworks.md` (see `assets/example_spec.json` for a complete, realistic example). Save it to the working directory, for example `three_horizons_spec.json`.

### Step 4: Generate the outputs
Run the bundled script. It computes horizon totals and shares, runs the balance check, builds the chart, and writes all four files:

```bash
python3 scripts/build_three_horizons.py three_horizons_spec.json --outdir <output_folder>
```

If a dependency is missing, install it first:

```bash
pip install openpyxl python-docx matplotlib pillow --break-system-packages
```

The chart uses matplotlib with a non-interactive backend and is guarded so the rest of the outputs still generate if matplotlib or pillow are unavailable in the environment.

### Step 5: Review and present
Open the outputs, sanity-check that horizon totals and flags match the input numbers, and present the files to the user. Lead your message with the balance-check verdict (is the portfolio starving the future, over-indexed on the core, or reasonably balanced) rather than describing the file structure.

## What the script produces

1. **Excel workbook** (`<company>_three_horizons.xlsx`): a Read Me sheet, an Initiatives sheet grouped and color-coded by horizon, a Horizon Summary sheet with investment and expected-value totals plus share percent per horizon, a Balance Check sheet comparing actual shares to the benchmark and listing flags, and a Three Horizons Chart sheet with the embedded chart image.

2. **Interactive HTML** (`<company>_three_horizons.html`): a self-contained file with three horizon columns of initiative cards, an investment-share bar summary with the benchmark marked, the balance-check flags, and the embedded chart. No external dependencies; opens directly in a browser.

3. **Word memo** (`<company>_three_horizons.docx`): a bottom-line-up-front verdict, methodology, a horizon summary table, the balance-check flags, initiatives by horizon, the embedded chart, and next steps.

4. **Chart** (`<company>_three_horizons.png`): the classic Three Horizons picture, time on the x-axis and value/impact on the y-axis, with H1 high now and declining, H2 rising to a peak in the medium term, and H3 rising later from a low base. Each initiative is plotted as a labeled, horizon-colored point positioned by its time to impact and expected value.

## Notes on the balance check

- Default benchmark split: H1 70%, H2 20%, H3 10% of total investment, configurable per plan through the `benchmark` field.
- **Starving the future**: fires when H3 investment share is below 5%.
- **Over-indexed on the core**: fires when H1 investment share is above 90%.
- **Gap in the pipeline**: fires when H2 investment share is below 3% or there are zero H2 initiatives.
- If none fire, the check reports the portfolio as broadly balanced. Full logic and rationale are in `references/frameworks.md`.
- Colors: H1 navy (`#1F3864`), H2 green (`#2E7D32`), H3 amber/brown (`#7A4F01`), white font on all three fills.
