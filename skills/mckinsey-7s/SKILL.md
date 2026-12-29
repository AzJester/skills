---
name: mckinsey-7s
description: Use for a McKinsey 7S organizational alignment assessment covering Strategy, Structure, Systems, Shared Values, Skills, Style, and Staff. Trigger on McKinsey 7S, 7-S model, organizational alignment, hard and soft elements, org assessment, reorg readiness, or a question like are we aligned. Scores each element current vs desired state, computes an overall alignment score, flags weak elements and misaligned pairs, and produces an Excel workbook, an interactive HTML page, a Word memo, and a 7S web diagram. Produces a working assessment, not an explanation of the framework.
---

# McKinsey 7S

Turns the 7S model into a scored assessment, not a poster. Every element gets a current state, a desired state, a 1-5 alignment score, and named gaps; the script rolls those into an overall alignment score, flags the weakest elements, and (when pairwise data is supplied) flags which pairs of elements actively work against each other. The output is something a leadership team can act on this quarter, not a diagram explaining what the seven letters stand for.

## The seven elements

**Hard elements** (easier to define and point to; plans, charts, and documents capture them):
- **Strategy**: the plan for building and sustaining an advantage over competitors.
- **Structure**: how the organization is divided and coordinated (reporting lines, divisions, hierarchy).
- **Systems**: the processes and procedures that get work done day to day (IT, finance, operations, decision rights).

**Soft elements** (harder to define; culture and capability carry them):
- **Shared Values**: the center of the model. The core beliefs and norms the organization actually operates by, as opposed to the ones on the wall. Every other element has to align around this one.
- **Skills**: the capabilities the organization and its people actually have.
- **Style**: how leadership behaves and how decisions really get made, not how the org chart says they should.
- **Staff**: the people, their numbers, their roles, and how they are developed and deployed.

The model's claim is interdependence, not a checklist. A strong Strategy sitting on a Structure and Systems built for a different plan is not aligned just because Strategy scored well. The assessment has to look at all seven together and at how they interact.

## Operating principles

1. **Every element needs current and desired state, not just a score.** A number without the underlying description cannot be acted on. Current state describes what actually happens today; desired state describes what would need to be true to support the strategy.

2. **Alignment measures fit, not quality in isolation.** A 1-5 score rates how well the element, as it stands, supports the strategy and the other six elements, not whether the element is "good" on some absolute scale. A well-run Structure built for the wrong strategy still scores low.

3. **Shared Values is not optional and not decorative.** It sits at the center for a reason: it is the element the other six have to stay consistent with. Skipping it, or filling it with generic values-statement language, breaks the assessment.

4. **Name the gaps, do not just score them.** Each element's score should be traceable to specific gaps between current and desired state. A score with no gaps listed is not verifiable.

5. **Interdependence is the finding, not a caveat.** When Strategy changes, or a reorg happens, or a new system is introduced, expect the other elements to need rework too. The memo should say this explicitly, and pairwise misalignments (when scored) should be called out as a linked problem, not two separate ones.

## Required inputs

Confirm before generating; ask for what's missing rather than inventing it.

- **Meta**: company or organization name, assessment title, author, date.
- **Per element** (all seven: Strategy, Structure, Systems, Shared Values, Skills, Style, Staff): current state (a sentence or two), desired state, an alignment score (1-5), and a short list of gaps. If the user has not scored an element yet, leave the score out rather than guessing; the script handles missing scores as "not yet scored" (template mode).
- **Alignment pairs (optional)**: which pairs of elements actively support or work against each other, each rated 1-5. Useful when two elements look fine individually but conflict in practice (e.g., a Structure and a Systems that were never designed to work together). Not required; the assessment still runs without it.

## Workflow

### Step 1: Establish the seven elements
Work through Strategy, Structure, Systems, Shared Values, Skills, Style, Staff in turn. For each, get the current state, the desired state, and the gaps between them. Score alignment (1-5) once the gaps are named, not before; the score should follow from the gaps, not the other way around. See `references/frameworks.md` for the scoring rubric.

### Step 2: Check pairwise fit (optional but recommended)
Ask whether any two elements are known to conflict (a common one: Systems built for the old Structure, or Skills that do not match what the new Strategy requires). Score those pairs 1-5. This step surfaces misalignments that per-element scoring alone misses.

### Step 3: Write the JSON spec and generate
Assemble into the schema in `references/frameworks.md`, save it (e.g. `assessment_spec.json`), then run:

```bash
python3 scripts/build_7s.py assessment_spec.json --outdir <output_folder>
```

Install dependencies first: `pip install openpyxl python-docx graphviz pillow --break-system-packages` (a system `graphviz` package with the `dot` binary is also required for the diagram; the rest of the outputs still generate without it).

This computes overall alignment (the average of the seven scores), flags priority elements at 2 or below, renders the 7S web diagram, and writes the Excel workbook, the Word memo, and the interactive HTML.

### Step 4: Lead with the finding, not the framework
Open with the overall alignment score and which elements are dragging it down. State the interdependency explicitly: any fix to a priority element has to account for what it touches. Do not open by explaining what the seven letters mean.

## What the script produces

- **Excel workbook** (`*_7s_assessment.xlsx`): a Read Me; an Elements sheet (Element, Type hard/soft, current state, desired state, color-coded alignment, gaps) with the overall alignment and priority elements below it; a 7S Web sheet with the embedded diagram; and a Misaligned Pairs sheet when pairwise data is supplied.
- **Word memo** (`*_alignment_memo.docx`): an executive summary with the overall score and priority elements, the elements table, the 7S web diagram, the pairwise table if present, and next steps built around interdependency.
- **Interactive HTML** (`*_7s_assessment.html`): the same content, self-contained, with color-coded alignment badges.
- **7S web diagram** (`*_7s_web.png`): Shared Values at the center, connected to the other six elements, each node colored green (4-5), amber (3), or red (1-2) by its alignment score.

Diagram rendering is guarded: if `graphviz` (the system binary or the Python package) or `Pillow` is missing, the script still produces all three documents, with a note in place of the image instead of failing.

Produces a working assessment, not an explanation of the framework.
