# Recommendation Thresholds and Gates

How total scores translate into recommendations, and what gates and flags modify the translation. This is the rule layer that turns numeric scoring into executive guidance.

## Threshold rationale

Bid/no-bid thresholds reflect Shipley and industry guidance on what scores actually correlate with wins. The thresholds are not arbitrary; they reflect observed win-rate distributions across federal proposal data.

### Threshold map

| Score range | Default recommendation |
|---|---|
| 80-100 | Strong bid |
| 70-79 | Bid |
| 60-69 | Bid with conditions |
| 50-59 | No-bid (unless executive override) |
| Below 50 | No-bid |

Below 50 reflects an opportunity where capture position, capability, or both are too weak to justify B&P investment. Above 80 reflects an opportunity where multiple factors are strong and win probability is meaningful.

### Why 70 is the bid threshold

Industry data suggests federal pursuit win rates correlate with weighted scores. Opportunities scoring below 70 on rigorous five-factor evaluation win at rates that often do not justify B&P investment cost. Above 70, win rates climb materially.

The Lohfeld and Complex2Clear methodologies use similar thresholds with minor variations. Shipley training emphasizes the principle that bid decisions should be conservative and that no-bid is the right answer more often than BD optimism allows.

## Gates

Gates are hard rules that modify the recommendation regardless of score.

### Gate 1: 65-without-incumbency

If total score is above 65 AND the opportunity does not have either:
- Documented incumbent status, OR
- Documented customer relationship evidence (named past contracts with this customer in the last 5 years, or named senior relationships with capture documentation)

then the recommendation is demoted to "Bid only with executive override."

**Why this gate exists**: Capability, strategic fit, and price viability can produce high scores from internal evidence (the company knows its own capabilities, costs, and strategy). What the company cannot manufacture is customer position. Pwin and competitive position must be evidenced from the customer side. When capability and strategic fit drive a score above 65 but customer-side evidence is thin, the score reflects optimism more than position.

The gate forces explicit executive acknowledgment that the bid is being made on capability faith rather than customer evidence. Some bids of this type win; many do not. The gate makes the choice deliberate.

**Override evidence**: Executive override requires capture lead documentation of (a) the planned customer-engagement activity to develop relationship before submission, and (b) the rationale for proceeding without existing relationship.

### Gate 2: All-factors-must-score (effective floor)

If two or more factors score 0 (Cannot score - evidence needed), the recommendation is "Cannot recommend - evidence needed" regardless of other factor scores. The reasoning: too many unknowns to make a defensible recommendation.

**Why this gate exists**: A scorecard with one missing factor can still produce a defensible recommendation by noting the gap and capturing it on the missing-data list. Two or more missing factors means the qualification work is incomplete, not the scoring.

### Gate 3: Critical capability gap

If the Capability factor scores below 4 AND the scope requires capability the company does not have, the recommendation defaults to "No-bid" regardless of other factor scores.

**Why this gate exists**: Bidding work the company cannot actually execute creates contract performance risk and reputational risk that exceeds the value of any individual win. Capability gaps that cannot be addressed through teaming or hiring before submission are bid-killers.

**Override evidence**: This gate can be overridden if the user documents a teaming arrangement or hiring plan that closes the gap with named partners or named hires.

## Flags

Flags are warnings that travel with the recommendation. Unlike gates, flags do not modify the recommendation directly; they surface risks for executive consideration.

### Flag 1: 90-day capture lead time

If capture lead time is below 90 days, flag automatically. The flag captures:
- Days remaining
- Capture activities that cannot be completed in the remaining time (typically: building new customer relationships, validating discriminators with customer, executing capture call sequence, conducting Black Hat analysis)
- Recommended remediation if bid is pursued

**Why 90 days**: industry experience suggests capture timelines below 90 days correlate strongly with reduced Pwin. Capture activities that develop customer position take time; compressing them reduces effectiveness.

**Why flag rather than gate**: Some opportunities below 90 days are worth pursuing despite the timeline (incumbents on recompetes, opportunities where capture has been ongoing under a different solicitation, strategic priorities that justify aggressive pursuit). The flag surfaces the risk; executives decide.

### Flag 2: Recompete after performance issues

If the opportunity is a recompete AND the incumbent is the company AND CPARS or customer feedback shows performance issues, flag. Pursuing a recompete the company has performed poorly on requires explicit remediation.

### Flag 3: Customer budget decline

If public sources (USAspending.gov, agency budget documents, news) show declining budget for the customer or program, flag. The award may be smaller than advertised or the contract may be cancelled mid-performance.

### Flag 4: Vehicle constraint mismatch

If the opportunity is on a contract vehicle the company is not on (e.g., a task order under an IDIQ where the company does not hold the prime contract), flag. The company can compete only as a sub. Subbing changes everything: the prime takes the lead, the company supports, B&P investment is shared.

### Flag 5: Set-aside mismatch

If the opportunity is a small business set-aside, 8(a), HUBZone, SDVOSB, or WOSB set-aside, and the company does not qualify, flag. The opportunity is unbiddable. Move to no-bid.

This flag often combines with a gate (it produces an automatic no-bid). The flag captures the rationale.

### Flag 6: OCI risk

If the company has potential organizational conflict of interest (e.g., the company is supporting the customer's program office through a separate contract that creates impaired objectivity, biased ground rules, or unequal access concerns under FAR 9.5), flag. OCI can disqualify the bid.

OCI determination requires legal review. The flag surfaces the concern for legal disposition before the bid commitment.

### Flag 7: Teaming dependency

If the recommendation depends on a teaming arrangement that has not been finalized, flag. Teaming agreements can fall through; the bid strategy needs a backup plan or a confirmed teaming agreement.

## Recommendation logic

The skill computes the recommendation as follows:

1. Compute total weighted score.
2. Apply the gates in order. The first gate failure determines the recommendation modification.
3. Apply flags. Flags do not modify the recommendation but appear in the output.
4. Map the score to the threshold table to get the default recommendation.
5. If gates modified the recommendation, override the default.

### Recommendation values

- **Strong bid**: Score 80+, all gates passed, no critical flags.
- **Bid**: Score 70-79, all gates passed.
- **Bid with conditions**: Score 60-69, all gates passed. Conditions captured (which flags require attention, which missing data needs to be addressed).
- **Bid only with executive override**: Gate failure or critical flag combination. Pursuit possible only with executive sign-off.
- **No-bid**: Score below 60, OR Gate 3 failure (capability gap), OR set-aside mismatch.
- **Cannot recommend - evidence needed**: Two or more factors at Tier 0, or missing required inputs.

## Threshold customization

Some organizations adjust thresholds based on portfolio strategy. A company aggressively expanding into new markets may lower the bid threshold to 65; a company protecting margin may raise to 75. The skill defaults to 70 unless the user requests adjustment.

When customizing, the skill captures the customization in the recommendation deliverable so future readers know the thresholds applied.

## Sensitivity analysis

When the user requests sensitivity analysis ("what would change the decision?"), the skill identifies:
- Factors closest to a tier boundary (a 1-point change would shift the recommendation).
- Factors at Tier 0 (scoring would either confirm bid or shift to no-bid).
- Gates and flags that are close to triggering (e.g., capture lead time at 95 days is close to the 90-day flag).

Sensitivity output captures the actionable intelligence-gathering priorities.
