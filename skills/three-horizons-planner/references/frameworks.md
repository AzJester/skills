# Three Horizons of Growth, Reference

## The framework

The Three Horizons of Growth model sorts a company's growth initiatives into three time horizons so leadership can see, at a glance, whether investment is balanced between defending today's business and building tomorrow's.

- **Horizon 1 (H1), Core.** Defend and extend the current core business. Near-term payback, lower risk, well-understood economics. Examples: product refreshes, retention programs, cost and margin initiatives, key-account defense.
- **Horizon 2 (H2), Emerging.** Build emerging or adjacent businesses that will become tomorrow's core. Medium-term payback, moderate risk. Examples: new channels, adjacent categories, geographic expansion, new business models built on existing capabilities.
- **Horizon 3 (H3), Future.** Create viable options for the future. Long-dated, high uncertainty, often small initial bets. Examples: venture-style seed investments, exploratory R&D, new platforms or materials, options on markets that do not exist yet.

The three horizons are not sequential phases a company moves through once. A healthy company runs all three at the same time, continuously, with H3 options graduating into H2 businesses and H2 businesses graduating into the H1 core as they mature and prove out.

## Per-initiative fields

Each initiative in the plan needs:

- **name**: short initiative title.
- **horizon**: 1, 2, or 3.
- **description**: one or two sentences on what it is and why it matters.
- **investment**: planned spend, in whatever currency unit the company uses (numbers only, no symbols).
- **expected_value**: expected return or value created (same currency unit), used both for prioritization and for the chart's y-axis.
- **time_to_impact_months**: months until the initiative is expected to show impact, used for the chart's x-axis.
- **risk**: 1 (low) to 5 (high).

## Computations

For each horizon, the tool totals investment and expected value across its initiatives, then computes each horizon's share of the portfolio total:

```
investment_share(h) = investment(h) / total_investment
value_share(h)      = expected_value(h) / total_expected_value
```

## Balance-check logic

Actual investment shares are compared to a benchmark split. The default benchmark, widely used as a starting reference point, is H1 70%, H2 20%, H3 10%. The benchmark is configurable per plan through the `benchmark` object in the spec (values should sum to 1.0; the tool re-normalizes if they do not).

Three flags fire automatically when the actual split drifts too far from a healthy pattern:

- **Starving the future**: H3 investment share is below 5%. Options for tomorrow are underfunded, which is the single most common failure mode in mature companies.
- **Over-indexed on the core**: H1 investment share is above 90%. Almost the entire budget defends today's business, leaving little room to build what comes next.
- **Gap in the pipeline**: H2 investment share is below 3%, or there are zero H2 initiatives. There is nothing in the pipeline to replace the core as it matures, which is the "missing middle" problem between defend-today and bet-on-someday.

If none of these trip, the check reports the portfolio as broadly balanced. Flags are directional prompts for a conversation about capital allocation, not a hard pass/fail test. A company entering a turnaround might deliberately run H1 above 90% for a year; the tool still surfaces that as a flag worth discussing.

## Reading the classic Three Horizons chart

The chart plots value/impact (y-axis) against time (x-axis) as three overlapping curves:

- H1 starts high (it is the current business) and declines over time as the core matures and faces competitive erosion.
- H2 rises from a lower starting point to a peak in the medium term, then itself begins to flatten or decline as it too matures.
- H3 starts near zero and rises later and more slowly, reflecting the long gestation period of genuinely new options.

Each initiative is plotted as a labeled point, positioned by its `time_to_impact_months` (x) and `expected_value` (y, scaled to the chart), and colored by its horizon. An initiative that lands far to the right with a large expected value but sits in H1 is worth a second look, since it behaves more like an H2 or H3 bet than a core-defense initiative.

## Color coding

| Horizon | Hex color | Meaning |
|---|---|---|
| H1, Core | `#1F3864` (navy) | Defend and extend |
| H2, Emerging | `#2E7D32` (green) | Build the adjacent |
| H3, Future | `#7A4F01` (amber/brown) | Create options |

All three use white font on the fill color for legibility in Excel and HTML.

## JSON schema

```json
{
  "meta": {
    "company": "string",
    "title": "string",
    "author": "string",
    "date": "string"
  },
  "benchmark": {
    "h1": 0.7,
    "h2": 0.2,
    "h3": 0.1
  },
  "initiatives": [
    {
      "name": "string",
      "horizon": 1,
      "description": "string",
      "investment": 0,
      "expected_value": 0,
      "time_to_impact_months": 0,
      "risk": 1
    }
  ]
}
```

`benchmark` is optional; if omitted, the tool uses the 70/20/10 default. `horizon` must be 1, 2, or 3. See `assets/example_spec.json` for a complete, realistic example where Horizon 3 is deliberately under-funded to demonstrate the "starving the future" flag.

## Good practice when building a plan with a user

1. Ask for the current growth initiatives (or roadmap items, or investment requests) before asking about horizons. Most people describe initiatives in plain language first; sort them into horizons afterward and confirm the sort with the user.
2. Push for real investment and expected-value numbers, even rough ones. A Three Horizons plan without numbers is a diagram, not a plan.
3. When H3 is empty, say so plainly and ask whether that is deliberate (a real choice) or an oversight (nobody owns the future-options conversation).
4. Treat the benchmark split as a discussion starter, not a target to hit mechanically. A capital-intensive industry with long asset lives may run more H1-heavy than a software company by design.
