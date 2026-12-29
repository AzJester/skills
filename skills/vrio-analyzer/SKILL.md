---
name: vrio-analyzer
description: Runs a VRIO analysis (Valuable, Rare, Inimitable, Organized) on a company's resources and capabilities, the core resource-based view tool from competitive strategy, and produces a color-coded Excel workbook, a self-contained interactive HTML report, and a Word memo stating which resources are true sources of sustained competitive advantage. Use this skill whenever the user mentions VRIO, the resource-based view, competitive advantage, economic moats, asks "is this a real moat," wants to separate sustained from temporary advantage, needs a capability assessment, or lists resources, assets, brands, patents, or capabilities and wants to know if they create a durable edge over competitors. Also trigger for "does our brand count as an advantage," "why isn't our lead lasting," or "are we organized to capture this." Produces a working analysis, not an explanation of the framework.
---

# VRIO Analyzer

Turns a list of a company's resources and capabilities into a defensible verdict on competitive advantage. VRIO (Valuable, Rare, Inimitable, Organized) is the standard resource-based view tool for answering one question, does this resource actually produce an edge over competitors, and if so, will it last. The value this skill delivers is the disciplined, in-order application of the decision logic and the color-coded, board-ready output, not a lecture on what VRIO stands for.

## Operating principles

1. **Evaluate the four attributes in order, every time.** Valuable, then Rare, then Inimitable, then Organized. Skipping straight to "is it rare" without first confirming value produces wrong answers. The decision logic in `references/frameworks.md` is not optional and must not be reordered.

2. **Organized is the attribute people forget.** A resource can be valuable, rare, and hard to imitate and still fail to produce results if the firm is not structured, incentivized, or managed to exploit it. Flag every "Unexploited Competitive Advantage" resource explicitly. This is usually the most actionable finding in the whole analysis.

3. **Do not soften the verdict.** If a resource is not valuable, it is a competitive disadvantage, full stop. Boards and executives ask for this analysis precisely because they want an honest read, not a validation of what they already believe about their own capabilities.

4. **Distinguish temporary from sustained advantage clearly.** A resource that is valuable and rare but easy to copy will not protect margins for long. Say so plainly. This is often the difference between a real moat and a head start.

5. **Missing inputs are named, not invented.** If the user has not said whether a resource is rare or hard to imitate, ask, or make a reasoned, stated assumption and flag it as an assumption in the notes and in the memo. Never fabricate a "yes" or "no" to complete the grid.

## Required inputs

Confirm these before generating, adapting to whichever mode the user is in.

- **Data-supplied mode**: the user lists resources and capabilities, possibly with an opinion on each attribute already. Extract what is there and ask only for what is missing.
- **Guided mode**: the user has a company or business unit in mind but has not itemized resources. Help them brainstorm 4 to 8 candidates spanning tangible assets (patents, plants, cash), intangible assets (brand, reputation, culture), capabilities (a sales process, a supply chain, an R&D pipeline), and people or relationships (management team, key partnerships). Then walk through each of the four VRIO questions per resource.

For each resource you need:

- **Name** of the resource or capability.
- **Valuable**: does it let the firm exploit an opportunity or neutralize a threat, in a way that shows up in revenue, cost, or customer terms.
- **Rare**: do few or no competitors also possess it.
- **Inimitable**: is it costly or slow for competitors to imitate or substitute (patents, causal ambiguity, social complexity, path dependence, scale economies).
- **Organized**: does the firm have the structure, systems, processes, and incentives to actually capture the value (this is about the firm, not the resource).
- **Notes** (optional): the reasoning or evidence behind the calls, useful for a skeptical reader.

Accept true/false, yes/no, or a clear qualitative statement you convert into a boolean and state the conversion.

## Workflow

### Step 1: Establish the resource list
Confirm the company, the scope of the analysis, and 4 to 8 resources or capabilities to assess. More than about 10 tends to dilute the memo's argument, if the user has more, help them prioritize the ones most plausibly tied to competitive position.

### Step 2: Score every resource on the four attributes
Work through Valuable, Rare, Inimitable, Organized for each resource, in that order. Capture a short justification in notes. Read `references/frameworks.md` for the full decision table and edge cases (for example, what to do when "organized" is genuinely unknown).

### Step 3: Write the JSON spec
Assemble the resources and metadata into a single JSON file matching the schema in `references/frameworks.md`. Save it to the working directory, for example `vrio_spec.json`.

### Step 4: Generate the outputs
Run the bundled script. It applies the decision logic, counts resources per implication, and writes all three deliverables.

```bash
python3 scripts/build_vrio.py vrio_spec.json --outdir <output_folder>
```

Before the first run, install dependencies:

```bash
pip install openpyxl python-docx --break-system-packages
```

The script produces `<company>_vrio_analysis.xlsx`, `<company>_vrio_report.html`, and `<company>_vrio_memo.docx`. It is deterministic, it applies the same in-order logic by hand would, so you do not have to compute implications yourself. It handles missing fields (template case) without crashing, blank cells are left blank rather than guessed.

### Step 5: Review and present
Open the outputs, confirm the implications match the inputs, and present the files to the user. Lead your message with the verdict, which resources are sustained advantages, which are unexploited and need an organizational fix, and which are parity or disadvantage, rather than describing the file structure.

## What the script produces

Excel workbook (`.xlsx`, openpyxl), color-coded and bordered:
- **Read Me** sheet, explains the four attributes, the decision logic in order, and the color key.
- **VRIO Table** sheet, one row per resource, columns for the four boolean attributes, the resulting implication (color-coded), and notes.

Self-contained interactive HTML report (inline CSS and JS, no external dependencies):
- A summary bar with the count of resources per implication.
- A color-coded card or table view of every resource with its four attributes and implication, filterable by implication in the browser.

Word memo (`.docx`, python-docx, neutral professional styling, navy headers):
- Title and methodology (what VRIO is, in one paragraph, and how the calls were made).
- The full VRIO table.
- Findings, leading with which resources are genuine sources of sustained competitive advantage, then which are flagged Unexploited (a direct call to fix organization, incentives, or process before a competitor catches up), then parity, temporary advantage, and disadvantage items.

## Notes on rigor

- The five implications and their order of evaluation are fixed and defined in `references/frameworks.md`, do not invent a sixth category or reorder the checks.
- Color key used throughout, sustained advantage green (C6EFCE), temporary advantage light green (E2EFDA), parity and unexploited advantage amber (FFEB9C), disadvantage red (FFC7CE).
- VRIO is a point-in-time read. If the user describes a resource that is losing rarity (a competitor is closing in) or gaining protection (a new patent just issued), note that the classification can shift, and say what would move it to a different box.
