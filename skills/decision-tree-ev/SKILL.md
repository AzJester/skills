---
name: decision-tree-ev
description: Use this skill for decision tree, expected value, EV analysis, decision under uncertainty, probabilities and payoffs, should we launch, should we invest, should we bid, decision analysis, expected monetary value, or choosing between options. Give it a JSON spec of decisions, chances, and payoffs and it computes expected value bottom up, finds the optimal path, and produces a diagram, an Excel workbook, an interactive HTML page, and a Word memo with a clear recommendation. Trigger it whenever a choice must be made under uncertainty with numeric probabilities and payoffs. Produces a working analysis, not an explanation of the framework.
---

# Decision Tree with Expected Value

Turns a choice under uncertainty into a scored decision tree. Every decision point, every chance event, and every payoff gets a number, and the tree tells you which first move has the highest expected value (EV), not which one feels safest or most exciting.

Use this whenever someone is weighing options that have uncertain payoffs, for example "should we launch now or pilot first," "should we invest in this project," "should we bid on this contract," "should we build or buy," or any question where probabilities and dollar (or other currency) outcomes can be estimated.

## When to use this skill

Trigger on any of these, or close variants:

- "decision tree" or "build a decision tree"
- "expected value" or "EV analysis" or "expected monetary value"
- "decision under uncertainty" or "decision analysis"
- "probabilities and payoffs"
- "should we launch," "should we invest," "should we bid," "should we build or buy"
- "help me choose between these options" when the options have uncertain outcomes
- "what's the EV of this" or "what's the right call here, numerically"

Do not use this for choices with no meaningful probability or payoff structure (for that, a pros and cons list or a simple scoring matrix is a better fit). This skill is for cases where you can put a number on "how likely" and "how much."

## Required inputs

Before building the spec, get from the user (or make explicit, reasonable assumptions and flag them):

1. **The decision to be made** and the discrete options available at that decision (2 to 5 options is typical).
2. **What happens after each option**, chained as far out as matters: another decision, a chance event with a small number of mutually exclusive outcomes, or a final payoff.
3. **Probabilities** for every chance outcome. They must be given (or estimated) so that the outcomes under a single chance node sum to 1.0.
4. **Payoffs** (in a stated currency) at every terminal node, and any **costs** attached to taking a particular option or entering a particular chance branch (for example, the cost of running a pilot, or a cleanup cost on a bad outcome).

If the user has not thought through probabilities or payoffs precisely, help them make reasonable estimates and say so plainly in the assumptions rather than silently guessing.

## Workflow

1. **Gather the structure.** Sketch the tree in plain language first: decision, then what follows each option (chance or terminal, possibly another decision). Confirm it with the user if the structure is non-obvious.
2. **Write the JSON spec** following the schema below. See `assets/example_spec.json` for a complete, realistic worked example (a launch-now vs. pilot-first vs. do-not-launch decision).
3. **Install dependencies once per environment**, if not already present:
   ```
   pip install openpyxl python-docx graphviz pillow --break-system-packages
   ```
   The `dot` binary (graphviz) must also be on PATH. If either graphviz or Pillow is missing, the script still produces the xlsx, html, and docx; it just skips the PNG diagram and says so.
4. **Run the script**:
   ```
   python3 scripts/build_decision_tree.py spec.json --outdir OUT
   ```
   To see a blank spec skeleton instead of writing one from scratch, run `python3 scripts/build_decision_tree.py --template` and redirect the output to a file.
5. **Read the printed recommendation and root EV** from stdout, then open the four output files in OUT: a PNG diagram, an xlsx workbook, an html page, and a docx memo.
6. **Report back** the recommended first move, its expected value, and any probability sum warnings. If a chance node's probabilities do not sum to 1.0, the script flags it; fix the spec and rerun rather than trusting a flagged result.

## JSON schema (recursive)

```
{
  "meta": {"title": "...", "author": "...", "date": "YYYY-MM-DD", "currency": "USD"},
  "root": <node>
}
```

A node is one of three types:

- **Decision node.** A square in the diagram. Has a list of options; each option has a label, an optional cost, and a child node. Its EV is the maximum, over its options, of (option's node EV minus that option's cost). The option that produces this maximum is recorded as the chosen option.
  ```
  {"type": "decision", "label": "...", "options": [
    {"label": "...", "cost": 0, "node": <node>}
  ]}
  ```
- **Chance node.** A circle or ellipse in the diagram. Has a list of outcomes; each outcome has a label, a probability, an optional cost, and a child node. Its EV is the sum, over its outcomes, of probability times (outcome's node EV minus that outcome's cost). Outcome probabilities under one chance node should sum to 1.0 (within 0.01); if they do not, the script raises a warning rather than silently normalizing them.
  ```
  {"type": "chance", "label": "...", "outcomes": [
    {"label": "...", "prob": 0.6, "cost": 0, "node": <node>}
  ]}
  ```
- **Terminal node.** A triangle in the diagram. Has a payoff value. Its EV is that value.
  ```
  {"type": "terminal", "label": "...", "value": 1000000}
  ```

EV is computed bottom up (backward induction), starting at the terminal nodes and working back to the root. See `references/frameworks.md` for the full method, worked arithmetic, and common pitfalls.

## Outputs

Running the script on a spec produces, in the chosen output directory:

- `<slug>_diagram.png`, a graphviz tree with decision nodes as squares, chance nodes as ellipses, terminal nodes as triangles, every node annotated with its EV, and the optimal branch drawn in bold green.
- `<slug>.xlsx`, with a Read Me sheet, a Node Table sheet (path, type, probability, cost, EV, chosen-at-decision flag for every node), a Recommendation sheet (the best first-level option and its EV, plus any warnings), and a Diagram sheet with the embedded PNG.
- `<slug>.html`, a self-contained page with the tree shown as a nested, indented structure, EVs on every node, the optimal path highlighted in green, the diagram embedded inline, and the recommendation stated up top.
- `<slug>.docx`, a short memo with the recommendation, the assumptions behind the EV math, the embedded diagram, and the full node table.

The script also prints the recommendation and the root EV to stdout so it can be read without opening a file.

## Notes

- Costs are always subtracted, never added; a "cost" field should be a positive number representing money spent.
- Negative payoffs represent losses; there is no need to flag them specially, the EV math handles them directly.
- If the root is itself a chance or terminal node (unusual, but the schema allows it), the "recommendation" is just the root's own label and EV, since there is no first-level choice to make.
- Re-run the script after any edit to the spec; nothing is cached.

Produces a working analysis, not an explanation of the framework.
