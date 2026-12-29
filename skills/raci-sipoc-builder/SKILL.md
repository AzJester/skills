---
name: raci-sipoc-builder
description: Build responsibility and process-mapping tables. A validated RACI matrix (also RASCI or RACI-VS) that assigns who is Responsible, Accountable, Consulted, and Informed for each activity, and a SIPOC map (Suppliers, Inputs, Process, Outputs, Customers) with a process-flow diagram. Outputs a color-coded Excel workbook, a Word operations document, and an interactive HTML view. Use whenever the user needs to clarify who owns what, remove role confusion, document a process, define handoffs, or scope a workflow. Trigger on RACI, RASCI, RACI-VS, responsibility matrix, roles and responsibilities, "who owns this," "who signs off," accountability matrix, SIPOC, process map, process scoping, handoff map, or assigning owners across tasks. The RACI is validated automatically (exactly one Accountable per activity, at least one Responsible, no unused roles, no accountability overload) and violations are flagged. Works populated or as a structured template. Produces working tables, not an explanation of the frameworks.
---

# RACI and SIPOC Builder

Produces the two tables operations work runs on: a RACI matrix that says who does what, and a SIPOC map that scopes the process end to end. The differentiator is that the RACI is not just drawn, it is validated against the rules that make a RACI useful, and every violation is surfaced so the matrix that ships is actually clean.

## The two tables

**RACI matrix** assigns each activity a role for each person or team:
- **R - Responsible**: does the work. At least one per activity.
- **A - Accountable**: answerable for the outcome. Exactly one per activity, no more, no less. This is the rule most matrices break.
- **C - Consulted**: two-way input before or during. Keep few; each C is a conversation.
- **I - Informed**: one-way update after. Cheap, but noise if overused.

Variants (pick per project):
- **RACI**: the four above.
- **RASCI**: adds **S - Support** (helps the Responsible do the work), useful when execution needs helpers distinct from the doer.
- **RACI-VS**: adds **V - Verify** (checks the output against criteria) and **S - Sign-off** (authorizes release). Use for regulated, QA-heavy, or compliance processes where verification and authorization are distinct gated steps.

**SIPOC** scopes the process at a high level before anyone optimizes it: Suppliers feed Inputs into a short Process that yields Outputs for Customers. It sets boundaries and agreement on scope, and pairs naturally with the RACI (SIPOC says what the process is; RACI says who runs each step).

## Operating principles

1. **Exactly one Accountable.** The single most common RACI failure is zero or multiple A's on an activity. Zero means no one owns the outcome; two means no one does, because accountability splits. The skill flags both as errors, not warnings.

2. **At least one Responsible.** An activity with an A but no R has an owner and no doer. Flag it.

3. **Accountability is not a hoarding contest.** If one role is Accountable for most activities, that is a bottleneck, not leadership. The skill flags a role that holds A on more than the overload threshold of activities so you can redistribute.

4. **Every role earns its column.** A role listed but never assigned anything is clutter or an oversight. Flag unused roles so they are removed or given real work.

5. **Consult sparingly.** Each C is a two-way commitment. Activities with many C's slow down. The skill notes activities that pull in a crowd so you can decide who truly needs consulting versus merely informing.

6. **SIPOC stays high level.** Five to seven process steps, not a detailed flowchart. SIPOC agrees scope; detailed mapping comes later. Resist the urge to over-decompose here.

## Required inputs

Confirm before building; gather by asking or from context.

- **The process or project** and, for SIPOC, its start and end points.
- **RACI**: the list of activities and the roles/people involved. You can propose the RACI assignments from the process and let the user correct them; you do not need the user to hand you a filled grid.
- **SIPOC**: suppliers, inputs, the high-level process steps, outputs, customers.
- **Variant** (RACI / RASCI / RACI-VS) if not obvious. Default to RACI unless the work implies support roles or formal verification and sign-off.

## Workflow

### Step 1: Scope with SIPOC
Name the process, its start and end, and fill the five columns. Keep the process to a handful of steps. This frames what the RACI will assign.

### Step 2: Draft the RACI
List activities (often the SIPOC process steps expanded into tasks) and the roles. Assign codes, holding the one-A rule as you go. See `references/frameworks.md` for the variant codes and the validation rules.

### Step 3: Write the JSON spec and generate
Assemble into the JSON structure in `references/frameworks.md` (a spec may contain `sipoc`, `raci`, or both), save it (e.g. `ops_spec.json`), then run:

```bash
python3 scripts/build_raci_sipoc.py ops_spec.json --outdir <output_folder>
```

It validates the RACI, renders the SIPOC process-flow diagram, and writes the Excel workbook, the Word document, and the interactive HTML. Install `openpyxl`, `python-docx`, and `graphviz` + `Pillow` (the process diagram degrades gracefully without the last two).

### Step 4: Review the validation and present
Read the validation output first. Fix any errors (missing or duplicate Accountable, no Responsible) before presenting, or present with the flags visible and call them out. Lead your message with whether the matrix is clean and which activities need attention.

## Validation rules (detail in references/frameworks.md)

Per activity: exactly one A (else error), at least one R (else error), no assignments at all (error), too many Consulted (warning), more than one Sign-off in RACI-VS (warning). Per role: never assigned (warning), Accountable on more than the overload threshold of activities (warning, default 60%). The workbook color-codes each activity's status and lists every issue on a Validation sheet.

## What the script produces

- **Excel workbook** (`*_raci_sipoc.xlsx`): a Read Me; a SIPOC sheet with the five columns and the embedded process-flow diagram; a RACI Matrix sheet, color-coded by code with a legend and a per-activity status column; and a Validation sheet listing every issue by severity.
- **Word document** (`*_operations.docx`): the SIPOC table and diagram, the RACI matrix, the legend, and the validation findings, with next steps.
- **Interactive HTML** (`*_raci_sipoc.html`): the SIPOC columns with the process flow, the color-coded RACI grid, a legend, and a validation panel. Self-contained.
