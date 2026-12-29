---
name: issue-tree-decomposer
description: Break an ambiguous business problem into a MECE (mutually exclusive, collectively exhaustive) logic tree, then prioritize the branches by hypothesis so the team knows what to test first. Produces an interactive HTML tree, an Excel outline with a prioritization matrix, and a Word analysis plan. Use whenever the user has a messy, open-ended problem and needs structure, such as "why is X happening," "how do we grow/fix/reduce Y," root-cause analysis, driver trees, hypothesis trees, or breaking a question into workstreams. Trigger on issue tree, logic tree, MECE, decision tree of causes, problem structuring, "help me think through why," "what's driving," "how could we," "decompose this problem," or when the user states a business problem and wants it organized into causes or levers rather than answered in one shot. Builds both diagnostic why-trees (root cause) and solution how-trees (levers), with an ICE-scored workplan. Produces a structured tree and testable plan, not a prose essay.
---

# Issue-Tree Decomposer

Turns a vague, tangled problem into a disciplined tree the way a case team does on day one of an engagement. The tree is the thinking; the prioritization tells you where to point the team first. This skill produces both.

Two tree types, chosen by the question:

- **Why-tree (diagnostic)**: decomposes a problem into its possible causes. "Why is profitability declining?" splits into revenue and cost, then into the drivers beneath each. Used for root-cause work.
- **How-tree (solution/lever)**: decomposes a goal into the levers that could achieve it. "How do we grow revenue?" splits into more customers, more per customer, higher price, each into concrete moves. Used for option generation.

The discipline that makes a tree useful is **MECE**: at every split, the branches must not overlap (mutually exclusive) and must together cover the whole parent (collectively exhaustive). A tree that is not MECE hides drivers or double-counts them, and the analysis built on it inherits the flaw.

## Operating principles

1. **Every split has a basis.** Before listing children, name the axis you are splitting on (by P&L line, by customer segment, by process stage, by internal/external). A stated basis is what makes a split checkable for MECE. Splitting "costs" into "marketing, production, fixed, variable" is not MECE because it mixes two bases. Record the basis on each parent.

2. **MECE beats granular.** A clean two-way split at the top (revenue vs. cost) is worth more than a long unstructured list. Prefer the smallest set of non-overlapping branches that still covers the parent. Two to five children per node is the healthy range; one child is not a split; more than six usually means two bases got mixed.

3. **Trees are hypothesis-driven.** Each branch is a hypothesis that can be tested with data. The point of the tree is not completeness for its own sake but to expose the few branches most likely to matter, so name a hypothesis on the branches worth testing and score them.

4. **Prioritize before you dig.** Not all branches deserve equal effort. Score the testable branches on Impact (if this is the driver, how much does it matter), Confidence (how likely it is a real driver given what we know), and Ease (how quickly we can test it). The workplan attacks high-impact, high-confidence, quick-to-check branches first.

5. **Depth follows leverage.** Expand branches that are high-priority; stop expanding branches that are clearly minor. A tree does not need to be symmetric. Going three levels deep on the branch that matters and one level on the rest is correct, not sloppy.

## Required inputs

Confirm before building:

- **The problem or goal**, stated as a single question. If the user gives a vague topic, sharpen it into a why- or how-question first.
- **Tree type**: why (diagnose a cause) or how (find levers). Infer from the question; confirm if ambiguous.
- **Context**: whatever the user knows about the situation, so the branches are specific to their case, not generic. Research or ask where it helps.
- **Optional**: known hypotheses, data availability, and who owns which analysis (feeds the workplan). You can populate Impact/Confidence/Ease yourself from judgment and let the user adjust.

## Workflow

### Step 1: Frame the root
Write the root as one sharp question. "Profitability is down" becomes "Why has operating profit fallen 12% since FY24?" A precise root disciplines the whole tree.

### Step 2: Build the tree top-down, MECE at each split
Pick the top-level split with the cleanest basis (often the P&L for profit problems, the equation for a metric, the process for operational ones). Name the basis, list 2-5 non-overlapping children, then recurse on the branches that carry weight. Keep `references/frameworks.md` open for standard decomposition templates (profit, revenue, cost, churn, market entry) and the MECE test.

### Step 3: Attach hypotheses and scores to testable branches
On the branches worth investigating, write a one-line hypothesis and score Impact / Confidence / Ease (1-5 each). Note the data needed and an owner if known. These drive the prioritized workplan.

### Step 4: Write the JSON spec and generate
Assemble the tree into the JSON structure in `references/frameworks.md`, save it (e.g. `issue_tree.json`), then run:

```bash
python3 scripts/build_issue_tree.py issue_tree.json --outdir <output_folder>
```

It computes ICE priorities, runs structural MECE checks (flags single-child splits and over-wide nodes), and writes three files: an interactive HTML tree, an Excel workbook (indented outline + ranked workplan + MECE audit), and a Word analysis plan with a rendered tree diagram. Install `openpyxl`, `python-docx`, and the `graphviz` Python package plus the `dot` binary if missing.

### Step 5: Review and present
Check the tree is genuinely MECE (the script checks structure, but you own the semantic check), confirm the top priorities make sense, and present all three files. Lead with the top two or three branches the team should test first.

## The MECE self-check (run it before presenting)

For every split, ask: could any item belong to two branches at once (fails ME)? Is there a driver of the parent that none of the children capture (fails CE)? If either fails, the basis is wrong; re-split. This is the check the script cannot do for you, and it is where the skill earns its keep.

## What the script produces

- **Interactive HTML tree** (`*_tree.html`): a collapsible tree, colored by depth, with priority badges on scored branches and a side panel listing the top branches to test. Good for exploring and presenting.
- **Excel workbook** (`*_issue_tree.xlsx`): a Read Me; the tree as an indented outline with hypotheses and ICE scores; a Prioritized Workplan ranked by ICE with data-needed and owner; and a MECE Audit listing each split's basis and any structural flags.
- **Word plan** (`*_analysis_plan.docx`): the problem, a rendered tree diagram, the MECE audit, and the prioritized workplan table, ending with recommended next steps. Neutral styling.

## Scoring (detail in references/frameworks.md)

ICE priority per scored branch = Impact x Confidence x Ease (each 1-5), normalized to 0-100. Impact = if true, how much it moves the problem. Confidence = how likely it is a real driver now. Ease = how fast/cheap it is to test. Rank descending; the top of the list is where the team 