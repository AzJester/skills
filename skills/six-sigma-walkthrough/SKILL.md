---
name: six-sigma-walkthrough
description: Run a structured process-improvement walkthrough using Root Cause Analysis, DMAIC, or DMADV, producing a phase-by-phase Word document, an Excel toolkit (SIPOC, fishbone, FMEA with RPN, Pareto, control plan), and an interactive HTML walkthrough. Use whenever the user wants to diagnose why something keeps going wrong, fix a broken or high-defect process, cut cycle time or waste, or design a new process to a quality standard. Trigger on root cause analysis, RCA, 5 Whys, fishbone or Ishikawa, Pareto, DMAIC, DMADV, Six Sigma, Lean, process improvement, defect reduction, quality problem, FMEA, SIPOC, control plan, "why does this keep failing," "reduce errors/defects/delays," or "design a new process." The skill routes to RCA for fast cause diagnosis, DMAIC to improve an existing process, and DMADV to design a new one, and confirms the choice. Works with data (Pareto counts, FMEA scores) or as a structured template. Produces a working walkthrough and toolkit, not an explanation of the frameworks.
---

# Six Sigma and Root-Cause Walkthrough

Walks a problem through a disciplined improvement method and hands back the working artifacts a black belt would produce. The value is the structure and the tools, filled in for the specific problem, with tollgates between phases so nothing advances on a hunch.

## Choosing the method (route first, then confirm)

The three methods solve different problems. Pick by what the user is actually facing:

- **RCA (Root Cause Analysis)** when a specific problem recurs and the job is to find and kill the cause fast. Lightweight: define the problem, drill with 5 Whys and a fishbone, prioritize with Pareto, verify, and set countermeasures. Use when there is no need for a full Six Sigma project.
- **DMAIC** (Define, Measure, Analyze, Improve, Control) when an existing process underperforms and you want a data-driven improvement that sticks. RCA usually lives inside its Analyze phase.
- **DMADV** (Define, Measure, Analyze, Design, Verify) when the process, product, or service does not exist yet or needs a ground-up redesign, and incremental fixes will not do. Built around customer CTQs and validated by pilot.

State your read of which fits and why in one line, and confirm with the user before building. When unsure between DMAIC and DMADV, the test is simple: improving something that exists is DMAIC; creating something new is DMADV.

## Operating principles

1. **Symptom is not cause.** The point of RCA is to get past the first plausible explanation. Push 5 Whys until the answer is something the organization controls (a policy, a design, a missing check), not another symptom. A "root cause" that is really a restatement of the problem has not gone deep enough.

2. **Verify causes before fixing.** A cause is a hypothesis until evidence confirms it drives the problem. Mark each candidate cause verified or unverified, and do not attach a countermeasure to an unverified cause.

3. **Prioritize with Pareto, act on the vital few.** Most of the problem usually comes from a few causes. When defect or frequency counts exist, rank them and focus effort on the causes that clear ~80% of the pain.

4. **Score risk, do not eyeball it.** In FMEA, rate Severity, Occurrence, and Detection 1-10; the RPN (their product) ranks what to fix first. High RPN with low detection is the dangerous combination: a severe failure you would not catch.

5. **No phase advances without a tollgate.** Each phase states what it must prove to move on. Define needs a crisp problem statement and scope; Measure needs a trustworthy baseline; Analyze needs verified causes; and so on. Name the gate criteria; flag the phase if they are not met.

6. **Control is where projects die.** An improvement with no control plan reverts. Every DMAIC ends with what will be monitored, by whom, how often, and the reaction if it drifts.

## Required inputs

Confirm before building; gather by research or by asking. You do not need everything.

- **The problem or goal**, stated measurably (a defect rate, delay, cost, or a new capability to design).
- **The method** (or let the skill route and confirm).
- **Context and any data**: process description, defect/frequency counts (for Pareto), failure modes (for FMEA), current baseline, customer requirements (CTQs for DMADV). Without data, the skill builds a populated-where-possible template.

## Workflow

### Step 1: Route and frame
Choose RCA / DMAIC / DMADV, confirm, and write the problem statement and (for DMAIC/DMADV) a short project charter.

### Step 2: Work the phases with their tools
Populate each phase for the chosen method using the phase-and-tool map in `references/frameworks.md`. Attach the right tool to the right phase: 5 Whys and fishbone in RCA/Analyze; SIPOC and CTQs in Define; a measurement plan and baseline in Measure; Pareto and FMEA in Analyze; solutions and a pilot in Improve/Design; a control plan in Control/Verify.

### Step 3: Score and verify
Compute or assign FMEA Severity/Occurrence/Detection, mark root causes verified or not, and rank Pareto causes. State each phase's tollgate criteria and whether they are met.

### Step 4: Write the JSON spec and generate
Assemble into the JSON structure in `references/frameworks.md` (method plus an ordered list of phases, each carrying activities, findings, gate, and any tool blocks), save it (e.g. `improvement_spec.json`), then run:

```bash
python3 scripts/build_process_improvement.py improvement_spec.json --outdir <output_folder>
```

It computes FMEA RPNs, sorts and cumulates the Pareto, renders the fishbone, and writes four files: the Word walkthrough, the Excel toolkit, the fishbone PNG, and the interactive HTML. Install `openpyxl`, `python-docx`, and `graphviz` + `Pillow` (the fishbone degrades gracefully without the last two).

### Step 5: Review and present
Check that the root causes are true causes (not symptoms), the RPN ranking makes sense, and every phase has a gate. Present all four files, leading with the diagnosed root cause and the top countermeasure (RCA) or the headline improvement and its control (DMAIC/DMADV).

## Scoring (detail in references/frameworks.md)

- **FMEA RPN** = Severity x Occurrence x Detection (each 1-10), 1-1000. Flag High >= 200, Medium 100-199, Low < 100 (configurable). Prioritize high-severity, low-detection modes.
- **Pareto**: rank causes by count descending, compute cumulative %, and mark the causes that clear the 80% line as the vital few.

## What the script produces

- **Word walkthrough** (`*_walkthrough.docx`): problem and charter, then each phase with objective, activities, embedded tools (5 Whys chain, fishbone image, SIPOC, Pareto, FMEA table, control plan), findings, and a tollgate callout; ends with root causes, countermeasures, and next steps.
- **Excel toolkit** (`*_toolkit.xlsx`): a Read Me and a sheet per tool present (Charter, SIPOC, Fishbone, FMEA with RPN coloring, Pareto with a bar-plus-cumulative chart, Control Plan, Measurement Plan) and a Phase Summary with gate status.
- **Fishbone diagram** (`*_fishbone.png`): the Ishikawa cause diagram, embedded in the Word and HTML outputs.
- **Interactive HTML** (`*_walkthrough.html`): the phases as navigable sections with the tools rendered inline and tollgate badges. Self-contained.
