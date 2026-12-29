# McKinsey 7S Reference

The scoring rubric, the interdependency logic, the pairwise-alignment approach, and the JSON schema.

## Contents
1. The seven elements
2. Alignment scoring rubric (1-5)
3. Computing overall alignment
4. Pairwise alignment (optional)
5. Interdependency, the point of the model
6. JSON spec (complete example)

---

## 1. The seven elements

**Hard elements** (defined by plans and documents, easier to change on paper, slower to change in practice than they look):
- **Strategy**: the plan for building and sustaining advantage over competitors; what the organization is trying to do and how.
- **Structure**: how the organization divides work and coordinates it (reporting lines, divisions, centralization vs. decentralization, spans of control).
- **Systems**: the formal and informal procedures that get work done (budgeting, IT, hiring, performance management, decision rights).

**Soft elements** (defined by people and culture, easy to underweight, usually the reason a well-designed hard-element change fails to stick):
- **Shared Values** (the center of the model): the core beliefs and norms that actually drive behavior, distinct from a values poster. Every other element is judged against whether it is consistent with these.
- **Skills**: the capabilities the organization has today, distinct from the capabilities its strategy assumes it has.
- **Style**: how leadership actually behaves and how decisions actually get made, distinct from the formal governance chart.
- **Staff**: the people (numbers, roles, how they are recruited, developed, deployed, and retained).

Shared Values sits at the center because it is the reference point for judging the other six. A Strategy, Structure, or System that conflicts with what the organization actually believes and rewards will not hold, no matter how well it is designed on paper.

---

## 2. Alignment scoring rubric (1-5)

Alignment rates how well the element, as it currently stands, supports the strategy and the other six elements. It is a fit measure, not a standalone quality score.

- **1, Actively undermines**: the element works against the strategy and the other elements; it needs to change before the strategy can succeed.
- **2, Weak**: the element mostly does not support the strategy; significant rework is needed.
- **3, Mixed**: the element partly supports the strategy and partly works against it; some rework needed, not a rebuild.
- **4, Strong**: the element largely supports the strategy and the other elements, with minor gaps.
- **5, Fully aligned**: the element actively reinforces the strategy and the other six elements; no material gap.

Score after naming the gaps between current and desired state, not before. A score with no supporting gap is not defensible in the memo.

Color coding used throughout the outputs: green (`C6EFCE` fill, `006100` text) for 4-5, amber (`FFEB9C` fill, `9C6500` text) for 3, red (`FFC7CE` fill, `9C0006` text) for 1-2. An element with no score yet renders gray (`F2F2F2` fill) as "Not yet scored," which lets a spec be generated and shared as a template before every score is finalized.

---

## 3. Computing overall alignment

Overall alignment is the simple average of the seven element scores (elements with no score are excluded from the average, not treated as zero). It is reported two ways: as a fraction of 5 (e.g. `3.1/5`) and as a percent (e.g. `63%`).

The script also reports a hard-elements average (Strategy, Structure, Systems) and a soft-elements average (Shared Values, Skills, Style, Staff) separately, since a common failure pattern is a strong hard-element score sitting on a weak soft-element score (a good plan the organization cannot execute) or the reverse (a strong culture with no strategic direction to point it at).

Any element scoring 2 or below is flagged as a priority element. Priority elements are the ones most likely to be actively working against the strategy right now.

---

## 4. Pairwise alignment (optional)

Per-element scoring can miss a conflict between two elements that each look fine on their own. Pairwise alignment scores how well two specific elements reinforce each other, on the same 1-5 scale, with the same 2-or-below-is-flagged rule (labeled "Misaligned" rather than "priority").

Common pairs worth checking: Structure against Systems (a new structure running on old systems), Strategy against Skills (a strategy that assumes capabilities the organization does not have yet), Style against Structure (a collaborative structure run in a command-and-control style), Shared Values against Style (leadership behavior that contradicts the stated values).

Pairwise data is optional. Supply only the pairs worth checking; there is no requirement to score all 21 possible combinations of seven elements.

---

## 5. Interdependency, the point of the model

The 7S model exists to make a single point operational: these seven elements are interdependent, and a change to one puts strain on the rest. A new Strategy changes what Structure, Systems, Skills, and Staff need to look like. A Structure change (a reorg) changes reporting lines that Systems and Style depend on. A new System (an ERP, a new performance-management process) changes what Skills and Staff need day to day.

Practically, this means:
- Do not close a gap in one element without checking what it touches. A Skills gap closed by hiring, without a Systems change to actually use the new skills, tends to leave the gap in place under a different name.
- Treat a misaligned pair as one linked problem, not two separate action items assigned to two different owners.
- Re-run the assessment (or at least re-score the affected elements) after any material change to a hard element; the soft elements rarely stay aligned automatically.

---

## 6. JSON spec

```json
{
  "meta": {
    "company": "Alderbrook Bank",
    "title": "Digital transformation alignment assessment",
    "author": "Strategy and Transformation Office",
    "date": "2026-07-07"
  },
  "elements": {
    "Strategy": {
      "current": "Board approved a three-year digital-first strategy in Q1: shift the majority of retail transactions to digital channels and launch an embedded-finance partnership line.",
      "desired": "Same strategic direction, sharpened with a published 18-month sequencing plan and a named owner for each strategic bet.",
      "alignment": 5,
      "gaps": ["Sequencing across the three-year horizon has not been published to the organization."]
    },
    "Structure": {
      "current": "Retail, digital, and partnerships sit in three separate divisions reporting to three different EVPs.",
      "desired": "A single digital retail division that owns the end-to-end customer journey across channels.",
      "alignment": 3,
      "gaps": ["Digital sits under IT rather than under a business owner accountable for adoption.", "Partnerships has no formal handoff to retail operations."]
    },
    "Systems": {
      "current": "Core banking platform is twenty years old; loan origination and account opening are still largely manual and paper-based.",
      "desired": "API-enabled core banking with straight-through processing for account opening and loan origination.",
      "alignment": 2,
      "gaps": ["No API layer between core banking and the new digital front end.", "Compliance sign-off still requires a physical document flow.", "No shared customer data platform across channels."]
    },
    "Shared Values": {
      "current": "Employees describe the culture as customer-first and risk-disciplined; leadership messaging and an internal survey both reinforce it.",
      "desired": "Same values, extended explicitly to name a digital-first mindset alongside customer-first and risk discipline.",
      "alignment": 4,
      "gaps": ["Digital-first is not yet named as a core value alongside the existing two."]
    },
    "Skills": {
      "current": "Deep skills in credit risk and branch service; limited in-house skills in data engineering, API design, and digital product management.",
      "desired": "A digital product and data engineering bench sufficient to build and run the new platform without full reliance on contractors.",
      "alignment": 2,
      "gaps": ["No formal reskilling program for branch staff moving into digital roles.", "Data engineering roles are roughly 80 percent contracted."]
    },
    "Style": {
      "current": "Leadership style is consensus-driven and risk-averse, with decisions routed through multiple committees.",
      "desired": "Faster, test-and-learn decision-making for digital initiatives while keeping the same rigor for credit and compliance decisions.",
      "alignment": 3,
      "gaps": ["Digital initiatives still go through the same multi-committee approval as core banking changes."]
    },
    "Staff": {
      "current": "Headcount is concentrated in branch operations; digital roles are new and thinly staffed.",
      "desired": "Headcount mix rebalanced toward digital product, data, and engineering roles over the next 18 months.",
      "alignment": 3,
      "gaps": ["No workforce plan shows the target headcount mix by year.", "Attrition risk in the small existing digital team."]
    }
  },
  "alignment_pairs": [
    {"a": "Strategy", "b": "Systems", "score": 2},
    {"a": "Strategy", "b": "Skills", "score": 2},
    {"a": "Structure", "b": "Systems", "score": 2},
    {"a": "Shared Values", "b": "Style", "score": 3}
  ]
}
```

Notes:
- All seven keys under `elements` are expected (`Strategy`, `Structure`, `Systems`, `Shared Values`, `Skills`, `Style`, `Staff`); a missing element is treated as not yet provided rather than causing an error.
- `alignment` is an integer 1-5. Leave it out (or `null`) for a template pass; the element then renders as "Not yet scored" and is excluded from the overall average.
- `gaps` is a list of short strings; keep each one specific enough to turn into an action.
- `alignment_pairs` is optional. Each entry names two element keys exactly as they appear under `elements` and a 1-5 `score`. Pairs scoring 2 or below render as "Misaligned."
- For a **template**, supply `meta` and the seven element keys with `current`/`desired` text but no `alignment`, and omit `alignment_pairs`; the script still runs and produces a workbook, memo, and page ready to be scored.
