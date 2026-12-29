# Frameworks Reference

The scoring model that turns the three-framework chain into one verdict, plus the JSON spec the build script reads.

## Contents
1. PESTEL scoring
2. Porter's Five Forces scoring
3. SWOT scoring and strategic options
4. Composite score and verdict
5. Scoring rubrics (1-5)
6. JSON spec (complete example)

---

## 1. PESTEL scoring

Six macro dimensions: Political, Economic, Social, Technological, Environmental, Legal. PESTEL is purely external.

Each dimension gets a **favorability score 1-5**: how much the macro environment on that dimension favors entering this market (5 = strongly favorable, 1 = strongly hostile). Under each dimension, list the factors driving the score, tagging each as `opportunity` or `risk`, with an optional `impact` (1-5).

```
pestel_score (0-100) = (mean(favorability over 6 dimensions) - 1) / 4 * 100
```

The material opportunities and threats identified here should be carried into the SWOT (Steps 2 to 4 of the workflow). PESTEL frames context; it does not by itself decide entry.

---

## 2. Porter's Five Forces scoring

Five structural forces: Competitive rivalry, Threat of new entrants, Threat of substitutes, Buyer power, Supplier power.

Each force gets an **intensity score 1-5**: how strong/hostile the force is to a newcomer (5 = intense, 1 = benign), with the drivers behind it. Intense forces compress industry profit, so attractiveness is the inverse:

```
force_attractiveness_i = 6 - intensity_i        # intensity 1 -> 5, intensity 5 -> 1
five_forces_score (0-100) = (mean(force_attractiveness) - 1) / 4 * 100
                          = (5 - mean(intensity)) / 4 * 100
```

So a market where every force scores intensity 1 (benign) gets 100; all 5s gets 0.

---

## 3. SWOT scoring and strategic options

Four quadrants. Strengths and Weaknesses are internal to the entrant; Opportunities and Threats are external (fed by PESTEL and Five Forces).

Each item carries an **impact 1-5**. Strengths and Opportunities push the fit up; Weaknesses and Threats pull it down.

```
s = mean(impact of strengths)      # empty quadrant -> neutral 3
o = mean(impact of opportunities)
w = mean(impact of weaknesses)
t = mean(impact of threats)
fit_raw = (s + o) - (w + t)                    # range -8 .. +8
swot_score (0-100) = (fit_raw + 8) / 16 * 100  # balanced position -> 50
```

A balanced entrant (positives equal negatives) scores 50. Strong internal position against a favorable external backdrop pushes toward 100; the reverse toward 0.

**Strategic options** are authored by Claude (not computed) and passed in the spec so the workbook and memo can render them:
- **SO** (Strength-Opportunity): use strengths to capture opportunities. The offensive plays.
- **WO** (Weakness-Opportunity): fix or bridge weaknesses to seize opportunities. Usually partnerships, hiring, or build-vs-buy.
- **ST** (Strength-Threat): use strengths to blunt threats.
- **WT** (Weakness-Threat): defensive moves; where weaknesses meet threats, the biggest risks live.

---

## 4. Composite score and verdict

```
composite (0-100) = w_pestel * pestel_score
                  + w_forces * five_forces_score
                  + w_swot   * swot_score
```

Default weights: PESTEL 0.30, Five Forces 0.40, SWOT 0.30. Five Forces carries the most weight because industry structure is the strongest long-run determinant of whether a newcomer can earn a return. Weights are configurable and are normalized to sum to 1.

Verdict bands (defaults, configurable):
- **GO** — composite >= 65. Attractive market, entrant well positioned. Proceed to detailed entry planning.
- **CONDITIONAL-GO** — 45 to 64. Worth pursuing only if specific conditions are met (named in the memo, usually the WO/WT options). Common when the market is attractive but the entrant's fit is weak, or vice versa.
- **NO-GO** — below 45. The combination of macro headwinds, hostile industry structure, and weak fit does not justify entry now.

When markets are compared, rank by composite descending; the highest is the recommended market, but call out any where the verdict is only CONDITIONAL so the reader sees the caveat.

---

## 5. Scoring rubrics (1-5)

Apply consistently, especially across markets in a comparison.

**PESTEL favorability** (per dimension): 1 = hostile (e.g., unstable politics, contracting economy, adverse regulation); 3 = neutral / mixed; 5 = strongly favorable (stable, growing, supportive policy, strong tailwinds).

**Five Forces intensity**: 1 = benign (fragmented rivals, high entry barriers protecting you once in, weak buyers/suppliers, few substitutes); 3 = moderate; 5 = intense (concentrated aggressive rivals, low barriers, powerful buyers/suppliers, strong substitutes). Remember you are scoring the force's strength, which the script inverts into attractiveness.

**SWOT impact**: 1 = minor; 3 = moderate; 5 = decisive (a strength that wins deals, a threat that could sink entry).

---

## 6. JSON spec

The build script reads this. Complete example (single market shown; add more objects to `markets` for a comparison):

```json
{
  "meta": {
    "entrant": "Nordwind Energy",
    "decision": "Should Nordwind enter the German home-EV-charging market?",
    "analyst": "Corporate Development",
    "date": "2026-07-07"
  },
  "settings": {
    "weights": {"pestel": 0.30, "five_forces": 0.40, "swot": 0.30},
    "verdict_go": 65,
    "verdict_conditional": 45
  },
  "markets": [
    {
      "name": "Germany",
      "pestel": {
        "Political": {"favorability": 4, "factors": [
          {"text": "Federal subsidies for home charging via KfW grants", "tag": "opportunity", "impact": 4},
          {"text": "Coalition instability could pause incentive programs", "tag": "risk", "impact": 3}
        ]},
        "Economic": {"favorability": 3, "factors": [
          {"text": "High electricity prices dampen adoption economics", "tag": "risk", "impact": 4}
        ]},
        "Social": {"favorability": 4, "factors": [
          {"text": "Strong environmental values and EV uptake", "tag": "opportunity", "impact": 4}
        ]},
        "Technological": {"favorability": 4, "factors": [
          {"text": "Mature smart-grid and ISO 15118 standards", "tag": "opportunity", "impact": 3}
        ]},
        "Environmental": {"favorability": 5, "factors": [
          {"text": "Net-zero targets accelerating electrification", "tag": "opportunity", "impact": 4}
        ]},
        "Legal": {"favorability": 3, "factors": [
          {"text": "Complex installation permitting and landlord consent rules", "tag": "risk", "impact": 3}
        ]}
      },
      "five_forces": {
        "Competitive rivalry": {"intensity": 4, "drivers": ["Established players (ABB, Wallbox, local utilities)", "Price competition intensifying"]},
        "Threat of new entrants": {"intensity": 4, "drivers": ["Low capital barriers for hardware resale", "Brand and installer networks are the real moat"]},
        "Threat of substitutes": {"intensity": 2, "drivers": ["Public charging is complementary, not a true substitute for home charging"]},
        "Buyer power": {"intensity": 3, "drivers": ["Fragmented homeowners", "But price-sensitive and comparison-driven"]},
        "Supplier power": {"intensity": 2, "drivers": ["Commoditized hardware components", "Multiple contract manufacturers"]}
      },
      "swot": {
        "strengths": [
          {"text": "Proprietary load-balancing software", "impact": 5},
          {"text": "Existing Nordic installer network transferable to DACH", "impact": 3}
        ],
        "weaknesses": [
          {"text": "No German brand recognition", "impact": 4},
          {"text": "Thin local regulatory/permitting expertise", "impact": 3}
        ],
        "opportunities": [
          {"text": "Subsidy-driven demand spike over next 3 years", "impact": 4},
          {"text": "Utilities seeking white-label home-charging partners", "impact": 4}
        ],
        "threats": [
          {"text": "Incumbents bundling chargers with vehicle sales", "impact": 4},
          {"text": "Electricity-price volatility hitting adoption", "impact": 3}
        ],
        "options": {
          "SO": ["Lead with load-balancing software as the differentiator into subsidy-driven demand"],
          "WO": ["Enter via a utility white-label partnership to borrow brand and permitting reach"],
          "ST": ["Use software edge to counter incumbents' hardware bundling"],
          "WT": ["Stage entry in one region first to limit exposure while building local expertise"]
        }
      }
    }
  ]
}
```

Notes:
- `factors` (PESTEL) and `drivers` (Five Forces) are optional lists but strongly improve the exhibits and memo.
- `options` (SWOT) is optional; include it to populate the strategy section. Each of SO/WO/ST/WT is a list of short strings.
- Every PESTEL dimension needs a `favorability`; every force needs an `intensity`. The script errors clearly if one is missing.
- `impact` on SWOT items is optional per item; missing impacts default to 3 (moderate).
- For a comparison, keep the criteria/weights identical across markets so scores are comparable.
