# VRIO Framework Reference

This reference covers the theory in brief, the exact decision logic the script applies, the JSON schema, and a full worked example. Read this before hand-building a spec so the calls you make line up with what the script computes.

## 1. What VRIO is

VRIO comes from the resource-based view of the firm (RBV), the idea that sustained competitive advantage comes from a firm's internal resources and capabilities, not just its market position. A resource is anything the firm owns or controls that lets it conceive of and implement strategies, tangible (plant, cash, patents), intangible (brand, reputation, culture, know-how), or organizational (structure, systems, processes, incentives).

VRIO asks four questions about a resource or capability, in a fixed order. Each question is a yes/no gate. Where the analysis stops, and how many gates it clears, determines the competitive implication.

- **Valuable.** Does the resource let the firm exploit an external opportunity or neutralize an external threat, in a way that shows up as higher revenue, lower cost, or a better customer outcome than would otherwise be achievable. A resource with no effect on the firm's ability to compete is not valuable, no matter how rare or hard to copy it is.
- **Rare.** Do few current or potential competitors also possess the resource. A resource that every competitor has, even if it is valuable, cannot be a source of advantage because everyone can do the same thing with it.
- **Inimitable (costly to imitate).** Is it costly or slow for competitors to obtain or develop the resource, whether by direct imitation or by substituting something equivalent. Common sources of cost to imitate: unique historical conditions (path dependence), causal ambiguity (competitors cannot tell exactly why the resource works), social complexity (culture, relationships, reputation, trust, built over years), and legal protection (patents, exclusive contracts).
- **Organized.** Is the firm organized, meaning its formal reporting structure, management systems, policies, and incentive schemes, to actually exploit the full competitive potential of the resource. This question is about the firm as a whole, not the resource in isolation. A firm can own a valuable, rare, hard-to-copy resource and still fail to capture its value if it is poorly organized around it.

## 2. Decision logic (apply in this exact order)

Evaluate the four questions in sequence for each resource. Stop at the first "no" and assign the implication shown. Do not skip ahead or reorder.

| Step | Question | If NO | If YES, continue to |
|---|---|---|---|
| 1 | Valuable? | Competitive Disadvantage | Step 2 |
| 2 | Rare? | Competitive Parity | Step 3 |
| 3 | Inimitable (costly to imitate)? | Temporary Competitive Advantage | Step 4 |
| 4 | Organized to exploit? | Unexploited Competitive Advantage | Sustained Competitive Advantage |

Spelled out, the five possible implications are:

1. **Not Valuable -> Competitive Disadvantage.** The firm is worse off using this resource than not. Economic consequence, below-normal returns. This resource is a liability or, at best, dead weight, and is a candidate for divestment, retirement, or fundamental rework.
2. **Valuable, not Rare -> Competitive Parity.** The resource is table stakes. Economic consequence, normal (average) returns. Competitors with the same resource compete on equal footing. Necessary to stay in the game, insufficient to win it.
3. **Valuable, Rare, not Inimitable -> Temporary Competitive Advantage.** The firm currently benefits, but competitors can catch up. Economic consequence, above-normal returns, temporarily. Expect margin compression as imitation occurs, and plan the next move before it does.
4. **Valuable, Rare, Inimitable, not Organized -> Unexploited Competitive Advantage.** The ingredients for a durable edge are present but the firm is not capturing them. Economic consequence, potential above-normal returns not realized. This is the most actionable finding in a VRIO analysis, the fix is internal (structure, incentives, process, management attention), not external.
5. **Valuable, Rare, Inimitable, Organized (all four true) -> Sustained Competitive Advantage.** Economic consequence, above-normal returns, durable. This is a genuine moat. Protect it, invest in it, and do not assume it lasts forever, conditions can still change (see Section 5).

## 3. Color key

Used consistently across the Excel workbook and HTML report.

| Implication | Fill color | Hex |
|---|---|---|
| Sustained Competitive Advantage | green | C6EFCE |
| Temporary Competitive Advantage | light green | E2EFDA |
| Competitive Parity | amber | FFEB9C |
| Unexploited Competitive Advantage | amber | FFEB9C |
| Competitive Disadvantage | red | FFC7CE |

Parity and Unexploited Competitive Advantage share the amber color because both represent a resource that is not currently contributing above-normal returns, for different reasons (one lacks rarity, the other lacks organization). Notes and labels distinguish them clearly in every output.

## 4. JSON schema

```json
{
  "meta": {
    "company": "string, required",
    "title": "string, optional, defaults to '<company> VRIO Analysis'",
    "author": "string, optional",
    "date": "string, optional, e.g. 2026-07-07"
  },
  "resources": [
    {
      "name": "string, required",
      "valuable": true,
      "rare": true,
      "inimitable": false,
      "organized": true,
      "notes": "string, optional"
    }
  ]
}
```

Field notes:

- `valuable`, `rare`, `inimitable`, `organized` accept a JSON boolean (`true`/`false`), or a string such as `"yes"`, `"no"`, `"Yes"`, `"NO"`, `"true"`, `"false"`. Case-insensitive.
- A missing or blank attribute (the template case) is treated as unknown. The script leaves the corresponding cell blank and cannot compute an implication for that resource, it is reported separately in the summary as "Incomplete" rather than guessed. Fill in all four attributes for a real analysis.
- `notes` is optional and may be an empty string.
- If `meta.title` is omitted, the script builds one from `meta.company`.

## 5. Worked example (full spec)

A mid-size specialty coffee roaster and retailer, five resources spanning all five implications.

```json
{
  "meta": {
    "company": "Alta Vista Coffee Roasters",
    "title": "Alta Vista Coffee Roasters VRIO Analysis",
    "author": "Strategy Team",
    "date": "2026-07-07"
  },
  "resources": [
    {
      "name": "Patented low-oxidation roasting process",
      "valuable": true,
      "rare": true,
      "inimitable": true,
      "organized": true,
      "notes": "Utility patent filed 2021, extends shelf life and preserves flavor notes competitors cannot replicate. Process is fully integrated into production planning, QA, and marketing claims. All four gates clear, this is a genuine moat."
    },
    {
      "name": "Regional brand recognition and loyalty",
      "valuable": true,
      "rare": true,
      "inimitable": true,
      "organized": false,
      "notes": "Strong 30-year local reputation and social complexity make it hard to copy quickly, but the firm has no formal loyalty program, no CRM data capture, and no cross-sell process. The brand equity is not being converted into repeat-purchase revenue or premium pricing systematically. Fix, organize a loyalty and data program to capture the value already present."
    },
    {
      "name": "Point-of-sale and inventory software",
      "valuable": true,
      "rare": false,
      "inimitable": false,
      "organized": true,
      "notes": "Off-the-shelf SaaS platform used by most competitors of similar size. Necessary for operations, well implemented internally, but it is table stakes and confers no edge."
    },
    {
      "name": "Direct-trade relationships with three origin farms",
      "valuable": true,
      "rare": true,
      "inimitable": false,
      "organized": true,
      "notes": "Differentiated sourcing story and consistent quality, but competitors are actively signing similar direct-trade contracts with other farms this year. Advantage is real today but imitable within 12 to 18 months."
    },
    {
      "name": "Legacy retail lease portfolio (above-market rent)",
      "valuable": false,
      "rare": true,
      "inimitable": true,
      "organized": true,
      "notes": "Rare (few competitors have these old lease terms) and hard to renegotiate out of, but the locations underperform and the above-market rent actively erodes margin. Not valuable, a drag on returns regardless of the other three attributes."
    }
  ]
}
```

Expected implications for this spec, in order: Sustained Competitive Advantage, Unexploited Competitive Advantage, Competitive Parity, Temporary Competitive Advantage, Competitive Disadvantage.

## 6. Edge cases and judgment calls

- **"Organized" is genuinely unknown.** If the user cannot say whether the firm is organized to exploit a resource that is otherwise valuable, rare, and inimitable, do not default to true or false. Ask a concrete follow-up (does a team own this, is it in anyone's incentive plan, is there a budget behind it). If it truly cannot be resolved, leave it blank and flag it as incomplete rather than guessing, a false "true" here overstates the firm's position.
- **Borderline rarity.** "A few competitors have something similar" is a judgment call. Default to treating it as not rare unless the user can name a real point of differentiation versus every close competitor, not just the obvious ones.
- **Capabilities versus resources.** VRIO applies equally to capabilities (a repeatable process, like a sales methodology or a supply chain) and to static resources (a patent, a building). Score capabilities the same way, valuable, rare, inimitable, organized.
- **Time sensitivity.** VRIO is a snapshot. A Temporary Competitive Advantage can decay into Parity as competitors imitate, and a Sustained Competitive Advantage can erode if a patent expires or key people leave. When relevant, note in the memo what would move a resource to a different box and roughly how much time the firm likely has.
