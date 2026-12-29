---
name: value-chain-analyzer
description: Runs a full Porter value chain analysis, scoring the five primary activities (inbound logistics, operations, outbound logistics, marketing and sales, service) and four support activities (firm infrastructure, human resource management, technology development, procurement) on cost share, strength, and differentiation. Trigger this skill for value chain, Porter value chain, primary and support activities, cost analysis, margin, competitive advantage, "where do we add value," and cost vs differentiation questions, and whenever a user wants to see where a business creates value versus where it merely spends. It flags priority activities (high cost with low strength, high differentiation with low strength) and builds a color-coded Excel workbook, an interactive HTML page, a Word memo, and a value chain diagram embedded in all three. Produces a working analysis, not an explanation of the framework.
---

# Value Chain Analyzer

Turns a business's activities into Michael Porter's value chain (nine activities, five primary and four support) scored on cost share, execution strength, and contribution to differentiation, then produces a full set of client-ready files: a color-coded Excel workbook, an interactive HTML page, a short Word memo, and a graphviz diagram of the chain embedded in all three. The value is the scoring discipline and the priority flags it produces, not a restatement of what the value chain is.

## When to use this skill

Reach for this skill whenever the user:
- Says "value chain," "Porter value chain," "primary and support activities," or names one of the nine activities directly.
- Asks for a cost analysis, wants to talk about margin, or asks where a business creates competitive advantage.
- Asks "where do we add value" or frames a question as cost versus differentiation.
- Hands over a description of a company's operations and asks which activities are worth the money they cost, and which are underexploited strengths.

## Operating principles

1. **Nine activities, always.** Use exactly the five primary activities (Inbound Logistics, Operations, Outbound Logistics, Marketing & Sales, Service) and four support activities (Firm Infrastructure, Human Resource Management, Technology Development, Procurement), in that order. Do not invent additional top-level activities; put extra detail inside an activity's description or opportunities instead.

2. **Score strength and differentiation independently.** An activity can be well run and undifferentiated, or a genuine differentiator that is poorly executed. Do not let a high score on one axis pull the other up; the priority-flag logic depends on them being independent.

3. **Cost share is a percentage of total cost (0-100), not a fraction.** Across the nine activities it should sum to roughly 100. If it does not, say so rather than silently rescaling; the script itself flags the gap.

4. **The priority flags are the product.** A cost-reduction priority (high cost, weak strength) and a differentiation-improvement priority (high differentiation, weak strength) are the two places margin moves. Lead with them in any narrative; do not bury them under a recitation of all nine activities.

5. **Missing data is named, not invented.** If the user cannot supply a cost share, a strength score, or a differentiation score for an activity, leave it blank and say so. The script handles blanks without failing (a template run), it just skips the priority checks that need the missing number.

## Required inputs

Per activity (all nine, primary and support):
- **Description**: what the activity actually does in this business, specific to the company, not a generic definition.
- **Cost share** (`cost_pct`, 0-100, optional but recommended): the activity's share of total cost.
- **Strength** (1-5): how well the activity is executed relative to competitors.
- **Differentiation** (1-5): how much the activity contributes to what makes the offer distinct.
- **Opportunities**: a short list of concrete moves that would improve cost, strength, or differentiation.

Also useful: `value_total`, a single number for what the chain delivers (revenue, or a stated perceived value), used to frame the margin narrative. It is optional; the script still runs without it, and the margin read simply becomes qualitative.

If the user has the business in their head but no structured data, walk them through the nine activities one at a time, using the definitions and 1-5 rubric in `references/frameworks.md`. If they hand over a rough table or a paragraph description, extract what you can and ask only for the gaps.

## Workflow

### Step 1: Establish the nine activities
Confirm you have all five primary and four support activities named per the canonical list. Do not let the user skip one; a thin or low-cost activity is still worth a blank or low-confidence entry rather than an omission, since the model's value comes from covering the whole chain.

### Step 2: Score each activity
For each activity, capture description, cost share, strength (1-5), and differentiation (1-5), plus any opportunities. Read `references/frameworks.md` for the full rubric and worked examples before scoring; the strength and differentiation scales are specific enough that eyeballing them without the rubric produces inconsistent results across activities.

### Step 3: Write the JSON spec
Assemble everything into a JSON file matching the schema in `references/frameworks.md` (the "JSON schema" section has a complete worked example and a blank template). Save it, for example as `value_chain_spec.json`.

### Step 4: Generate the outputs
Run the bundled script. It computes the cost-share total, the priority flags, and the margin narrative, renders the diagram, and writes all three files:

```bash
python3 scripts/build_value_chain.py value_chain_spec.json --outdir <output_folder>
```

If a dependency is missing, install with `pip install openpyxl python-docx graphviz pillow --break-system-packages`. The diagram needs the `dot` binary (part of Graphviz) on the system; if either the `graphviz` Python package or `dot` is unavailable, the script still produces the Excel, Word, and HTML files, it simply omits the diagram and says so in each file.

### Step 5: Review and present
Open the outputs, sanity-check that the priority flags match your read of the business, and present the files. Lead with the priority activities and the margin read, not a walkthrough of the file structure.

## What the script produces

- **`<slug>_value_chain.xlsx`**: Read Me (methodology and thresholds), Primary Activities table, Support Activities table (both with color-coded strength: green strong, amber moderate, red weak, gray not scored), and a Summary sheet with the cost-share total, the margin narrative, both priority-flag tables, and the diagram.
- **`<slug>_value_chain.html`**: a single self-contained page (diagram embedded as base64, no external files) with the same tables, color coding, and margin/priority sections, meant to be opened directly in a browser or shared as one file.
- **`<slug>_value_chain_memo.docx`**: a short written analysis covering methodology, both activity tables, the diagram, the margin read, and the priority activities with the reasoning behind each flag.
- **`<slug>_value_chain_diagram.png`**: the support activities as a row on top, the five primary activities as a left-to-right sequence below (colored by strength) ending in a MARGIN node. Embedded in all three files above.

Produces a working analysis, not an explanation of the framework.
