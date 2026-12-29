# The McKinsey Influence Model (Chapter 17)

## Why it exists

Most change efforts fail not because the strategy was wrong but because the organization's mindsets and behaviors never actually moved. The Influence Model is a research-backed answer to a narrow question, what makes people change how they think and act at work, and it holds up across large-scale transformations. The core finding is not "do these four things a little" but "do all four together, at real strength, or the change does not stick." Programs that invest heavily in one or two levers (a communication campaign, a training rollout) while ignoring the others are the most common way change efforts stall.

## The four levers

### 1. Role modeling
People copy behavior they see modeled by others they respect, especially leaders and peers, not by people who merely announce a change from a podium.

- The test question: "Do I see people I respect, especially leaders, behaving in the new way?"
- Typical interventions: leaders visibly change their own behavior first and talk about it, identify and elevate informal peer role models (not just the official champions), retire visible symbols of the old way (old dashboards, old rituals, old approval chains).
- Common failure mode: leadership says the words but keeps behaving the old way in the rooms that matter (budget meetings, promotion decisions, how they spend their calendar).

### 2. Understanding and conviction
People need to understand what the change actually requires of them day to day, and believe it is worth the effort, not just receive an announcement.

- The test question: "Do I understand what is being asked of me, and do I believe in it?"
- Typical interventions: two-way forums (not one-way town halls), a clear and honest story of why the change matters and what happens without it, space for skeptics to raise real objections and get real answers, concrete before-and-after examples.
- Common failure mode: leadership explains the change once, treats questions as resistance, and mistakes broadcast for understanding.

### 3. Reinforcement mechanisms
Structures, processes, incentives, metrics, and systems need to reward the new behavior and stop rewarding the old one. This is the lever organizations most often skip, because it usually means touching compensation, performance reviews, org design, or legacy systems, all of which are harder to change than a slide deck.

- The test question: "Do the structures around me, performance reviews, incentives, systems, processes, actually support this behavior, or still reward the old one?"
- Typical interventions: rewrite job descriptions and scorecards to reflect the new behavior, tie a portion of recognition or compensation to the new behavior, retire the legacy process or template that still rewards the old way, add the new behavior to onboarding and standard templates so it cannot be quietly skipped.
- Common failure mode: leaders ask for new behavior while performance reviews, incentives, and legacy templates still reward the old one. This is the single most common gap, and the most dangerous, because it actively works against the other three levers.

### 4. Skills
People need the actual capability and confidence to perform the new behavior, not just the desire to do it.

- The test question: "Do I have the skills, and the confidence in those skills, to behave in the new way?"
- Typical interventions: hands-on training rather than a slide deck, coaching or pairing during the first real attempts, self-serve tools that remove the need to already be an expert, time and space carved out to practice before it counts.
- Common failure mode: a single training session is treated as capability built, with no follow-up or practice, so skill decays before the new behavior becomes habit.

## Scoring

Score each lever from 1 to 5:

- **1 to 2 (red):** the lever is essentially absent. This is a gap.
- **3 (amber):** the lever is partially present, present in some places or for some people but not consistently.
- **4 to 5 (green):** the lever is genuinely and consistently in place.

Score honestly against the test question for that lever, not against effort spent. A lever with a lot of activity but little visible effect (a training program nobody uses, a townhall nobody believed) still scores low.

## Readiness computation

Overall readiness is the simple average of the four lever scores:

```
readiness_average = (role_modeling + understanding_conviction + reinforcement + skills) / 4
```

Bands:

| Average | Band |
|---|---|
| 4.0 and above | Strong |
| 3.0 to 3.99 | Moderate |
| below 3.0 | At risk |

## The gap rule (the point of the whole exercise)

Any lever scoring 2 or below is flagged as a **gap**, named explicitly by lever, independent of the overall average.

This rule exists because averaging can hide the exact failure mode the research warns about. Four levers at 5, 5, 5, and 2 average out to 4.25, a "Strong" band on paper, but the lever at 2 is very likely to sink the change anyway. People will see leaders modeling the behavior, understand it, believe in it, and have the skills to do it, and still revert, because nothing in the system reinforces the new way and everything in the system still rewards the old one. A high average must never be used to wave off a low score on a single lever. Name the gap, and treat closing it as a blocking risk to the whole change, not a minor follow-up item.

## Working as a template

Every lever can be left unscored (omit the `score` field) to hand out as a blank planning template before a workshop, or scored on some levers and not others while the assessment is still in progress. The build script handles all three cases (fully scored, partially scored, unscored template) without failing; it reports "not yet scored" where scores are missing and only computes the readiness average and gaps once all four levers have a score.

## JSON schema

```json
{
  "meta": {
    "title": "Plan title",
    "author": "Who prepared this",
    "date": "YYYY-MM-DD"
  },
  "change": {
    "from": "The current state, written plainly",
    "to": "The target state, written plainly"
  },
  "levers": {
    "role_modeling": {
      "score": 3,
      "interventions": ["Concrete action one", "Concrete action two"],
      "owner": "Name or role accountable for this lever",
      "notes": "Current state, context, or caveats"
    },
    "understanding_conviction": {
      "score": 3,
      "interventions": ["..."],
      "owner": "...",
      "notes": "..."
    },
    "reinforcement": {
      "score": 2,
      "interventions": ["..."],
      "owner": "...",
      "notes": "..."
    },
    "skills": {
      "score": 3,
      "interventions": ["..."],
      "owner": "...",
      "notes": "..."
    }
  }
}
```

`score` is an integer 1 to 5, or omitted for a template. `interventions` is a list of short, concrete actions, not aspirations. `owner` should be a specific role or name, not a department. See `assets/example_spec.json` for a filled example (a shift to a data-driven decision culture where reinforcement is the flagged gap).

## Running the build script

```bash
python3 scripts/build_influence_model.py spec.json --outdir <output_folder>
```

Produces an Excel workbook, a Word memo, a self-contained interactive HTML view, and a diagram PNG embedded in all three. Dependencies:

```bash
pip install openpyxl python-docx graphviz pillow --break-system-packages
```

Graphviz's `dot` binary must be installed on the system for the diagram step; the script skips the diagram (and keeps everything else) if Graphviz or Pillow are unavailable.
