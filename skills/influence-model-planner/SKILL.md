---
name: influence-model-planner
description: Builds a working change management plan on the McKinsey Influence Model, the four levers research shows must ALL be present for behavior change and mindset change to stick. Trigger on influence model, McKinsey Influence Model, four levers, role modeling, understanding and conviction, reinforcement mechanisms, skills, adoption plan, change management, or drive lasting change. Scores each lever 1 to 5, computes a readiness verdict, and flags any lever at 2 or below as a gap that can sink the effort even where the others are strong. Generates a color-coded Excel workbook, a self-contained interactive HTML view with four lever cards around the stated change, a Word memo with the change, verdict, interventions, owners, and next steps, and a diagram of the four levers around the change. Use it whenever a change needs an actual adoption plan, not a slide about the framework. Produces a working plan, not an explanation of the framework.
---

# Influence Model Planner

Turns the McKinsey Influence Model into a working adoption plan, not a slide that explains the framework. The model's finding is blunt: lasting behavior change and mindset change happen only when four levers move together. Miss one lever and the change tends to fail even when the other three are done well. This skill scores the four levers, computes a readiness verdict, and calls out any lever that is missing before it derails the effort.

## The framework (detail in references/frameworks.md)

Four levers, all required:

1. **Role modeling.** Leaders and peers visibly act the new way ("I see others, especially people I respect, behaving like this").
2. **Understanding and conviction.** People understand the change and believe in it ("this makes sense to me and I buy in").
3. **Reinforcement mechanisms.** Formal structures, processes, incentives, and systems reward and support the new behavior, not the old one.
4. **Skills.** People actually have the capability and confidence to do what the change requires.

Each lever gets a score from 1 (absent) to 5 (fully in place), a short list of interventions, an owner, and notes.

## Readiness computation

Overall readiness is the average of the four lever scores.

- Average 4.0 or above: **Strong**
- Average 3.0 to 3.99: **Moderate**
- Average below 3.0: **At risk**

Any lever scoring 2 or below is flagged as a **gap**, named explicitly, regardless of the overall average. A single gap can undermine the entire change even when the other three levers are strong, so a high average should never be used to wave off a low score on one lever. Say this plainly in the output; do not let a comfortable overall number bury a real weak point.

## Required inputs

Confirm before building, by asking or from context:

- **The change itself**, stated as a clear "from" state and "to" state.
- **A score (1 to 5) for each of the four levers**, or leave scores out to produce a blank planning template.
- **Interventions per lever**, concrete actions, not aspirations ("leaders open every review with the data" rather than "improve leadership behavior").
- **An owner per lever**, a named role or person accountable for closing that lever's gap.
- Optional notes explaining the current state of each lever.

## Workflow

### Step 1: Name the change
Write the change as a "from" and "to" pair. Vague changes produce vague plans; push for something concrete enough that someone could describe what they would see differently on a Tuesday.

### Step 2: Score the four levers honestly
Score role modeling, understanding and conviction, reinforcement, and skills from 1 to 5. Push back on a rosy self-assessment, reinforcement in particular is the lever organizations most often skip, because it is the hardest to change (it usually means touching incentives, processes, or systems).

### Step 3: Write the JSON spec and generate
Assemble the JSON structure described in `references/frameworks.md` (meta, change, and the four levers under `levers`), save it (for example `plan_spec.json`), then run:

```bash
python3 scripts/build_influence_model.py plan_spec.json --outdir <output_folder>
```

Install dependencies first if needed:

```bash
pip install openpyxl python-docx graphviz pillow --break-system-packages
```

The diagram step needs the Graphviz `dot` binary on the system; the script degrades gracefully (skips the diagram, keeps everything else) if Graphviz or Pillow are missing.

### Step 4: Lead with the verdict
Open with the readiness band and, if there is one, the named gap. If reinforcement (or any lever) scored 2 or below, say so before anything else, that is the finding that changes what the team does next, not a footnote at the end.

## What the script produces

- **Excel workbook** (`*_influence_model.xlsx`): a Read Me explaining the model and the readiness rule, a Levers sheet (lever, current score color-coded 1 to 5, interventions, owner, notes), and a Readiness Summary sheet with the average, the band, the named gaps, and the diagram embedded.
- **Word memo** (`*_plan.docx`): the change (from, to), the readiness verdict, the diagram, each lever with its interventions and owner, and next steps.
- **Interactive HTML** (`*_influence_model.html`): a readiness header, four color-coded lever cards arranged around the stated change, and the diagram embedded. Self-contained, opens in any browser.
- **Diagram** (`*_diagram.png`): a central "Change" node with the four lever nodes around it, colored green (4 to 5), amber (3), or red (1 to 2) by score. Embedded in all three files above.

Works populated with real scores or as a blank template (omit `score` on any lever) to hand to a team before a workshop.
