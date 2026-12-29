---
name: bid-no-bid-scorecard
description: Score federal opportunities for bid/no-bid decisions using the Shipley five-factor weighted model and produce executive-ready recommendations with flags and missing-data lists. Use this skill whenever the user asks to "run a bid/no-bid," "qualify this opportunity," "score this for pursuit," "assess Pwin," "build a bid decision," "evaluate this RFI," or anything similar involving opportunity qualification. Also trigger when the user provides opportunity facts (customer, vehicle, dollar value, competitors, incumbent status) and asks for a pursuit recommendation, when they want to compare multiple opportunities, when they need to brief leadership on a pipeline decision, or when the conversation is about whether to invest B&P resources in pursuing a specific deal. Apply this skill any time the question is "should we bid this?" rather than "how do we win this?" This skill is for capture managers and executive BD running pursuit decisions.
---

# Bid/No-Bid Scorecard

Scores federal opportunities against the Shipley five-factor weighted model and produces an executive recommendation with flagged risks and a missing-data list. The skill applies strict evidence requirements: every factor score requires at least one piece of evidence, and high scores require strong evidence types. The output is a defensible decision artifact, not a rubber stamp.

This skill is the front of the pursuit funnel. It runs before win theme development, before RFP shredding, before compliance matrices. A no-bid here saves significant downstream B&P investment. A bid here commits the organization to a pursuit; the recommendation needs to hold up under leadership scrutiny.

## Operating principles

1. **Evidence is required, not optional.** Every factor score requires at least one piece of evidence. Scores without evidence get rejected at QC. The skill produces "Cannot score - evidence needed" rather than guessing when inputs are thin.

2. **High scores need strong evidence.** Scoring a factor 8/10 or higher requires evidence of a specific type: Pwin requires named past performance or relationship evidence; Capability requires named contract experience; Price viability requires actual rate data or competitor cost intelligence. Asserting high scores from generic claims is a common BD failure mode the skill blocks.

3. **The 65-without-incumbency rule.** Total scores above 65 (out of 100) require either incumbent status or documented customer relationship evidence. Without one of those, a high score reflects optimism rather than position. The skill enforces this as a hard gate and demotes the recommendation when violated.

4. **Capture lead time below 90 days flags automatically.** Opportunities with less than 90 days from current date to proposal due date are flagged regardless of score. Short capture timelines correlate strongly with low Pwin even when other factors look good. The flag does not block the recommendation; it surfaces the timeline risk for executive consideration.

5. **Public sources only.** Opportunity facts come from publicly released solicitations, SAM.gov, USAspending.gov, agency announcements, and public capture intelligence. Procurement-sensitive information, source-selection-sensitive information, and unverified market intelligence cannot drive scores.

## Required inputs

Confirm before scoring. Missing inputs degrade the score's defensibility.

- **Customer**: Agency, command, program office, contracting office. Specific, not generic.
- **Vehicle**: Contract type (IDIQ, BPA, single-award, OTA, GSA Schedule task order). Affects capture approach and Pwin.
- **Scope summary**: One-paragraph description of the work. Drives capability fit assessment.
- **Incumbent**: Named incumbent contractor or "new requirement, no incumbent." Among the strongest predictors of Pwin.
- **Dollar value**: Total contract value (TCV) or estimated value. Drives B&P investment justification.
- **Period of performance**: Base period plus options. Affects strategic fit.
- **Competitor list**: Most likely competitors with public-source intelligence. Drives competitive position scoring.
- **Internal capability fit**: Honest assessment of how well the company's capabilities match the scope. Drives capability factor.
- **Capture lead time**: Days from now to proposal due date. Drives the 90-day flag.
- **Optional - Customer relationship evidence**: Past contracts with this customer, named relationships, capture activities to date. Drives Pwin.
- **Optional - Strategic fit context**: How this opportunity aligns with company strategy. Affects strategic fit factor.

If any of the eight required inputs is missing, ask. Do not score with incomplete data.

## The Shipley five-factor model

The skill applies five factors with weights totaling 100 points. The weights are the Shipley defaults and can be adjusted by the user for specific organizational priorities, but the default applies unless the user requests change.

| Factor | Weight | What it measures |
|---|---|---|
| Pwin (Probability of Win) | 25 | Likelihood of award based on customer relationship, incumbency, capture activity |
| Capability / Past Performance | 25 | How well the company can execute the scope, evidenced by named past contracts |
| Competitive Position | 20 | How the company stacks against named competitors |
| Price Viability | 15 | Whether the company can compete at the likely winning price |
| Strategic Fit | 15 | How the opportunity advances company strategy |

Each factor scores 0-10. The factor score multiplies by the weight (divided by 10) to produce the factor's contribution. Total maximum: 100 points.

See `references/five-factor-scoring-rubric.md` for the detailed scoring criteria per factor.

## Workflow

### Step 1: Validate inputs

Confirm all eight required inputs are present. For each, confirm the source is public. Reject any claim sourced from procurement-sensitive, NDA-restricted, or unverified material.

If capture lead time is below 90 days, capture the flag immediately. The flag travels with the scorecard regardless of subsequent factor scores.

### Step 2: Score each factor against the rubric

Apply the rubric in `references/five-factor-scoring-rubric.md`. Each factor:

- Read the rubric tier definitions.
- Match the opportunity facts to the appropriate tier.
- Cite the specific evidence supporting the tier choice.
- Score within the tier's range (e.g., a "Strong" tier covers 7-8; choose 7 or 8 based on evidence strength).

Evidence requirements are tier-specific. Higher tiers require stronger evidence types. The rubric specifies what evidence type is required for each tier.

If evidence is insufficient for any tier above 4, default to scoring at the highest tier the evidence supports. Do not stretch evidence to justify higher tiers.

If no evidence supports any tier, score 0 and flag "Cannot score - evidence needed" on that factor.

### Step 3: Apply the 65-without-incumbency gate

Compute the weighted total. If the total is above 65 AND the opportunity does not have either:
- Documented incumbent status, OR
- Documented customer relationship evidence (named past contracts with this customer in the last 5 years, or named senior relationships with capture documentation)

then the recommendation cannot be "Bid" regardless of score. The skill demotes the recommendation to "Bid only with executive override" and surfaces the gate failure in the output.

This rule prevents the common failure mode of high scores driven by capability and strategic fit (which can be true) without the customer-side evidence that actually drives wins.

### Step 4: Apply the 90-day capture lead time flag

If capture lead time is below 90 days, apply the flag regardless of score. The flag is a finding, not a gate. The recommendation can still be "Bid" but the executive sees the timeline risk explicitly.

The flag captures:
- Days remaining
- What capture activities cannot be completed in the remaining time
- Recommended remediation if bid is pursued (e.g., aggressive customer engagement, leveraging relationships, accepting lower Pwin)

### Step 5: Generate the recommendation

The recommendation is one of:
- **Bid** (total score 70+, all gates passed, no critical flags)
- **Bid with conditions** (total score 60-69, gates passed, flags require executive attention)
- **Bid only with executive override** (gate failure or critical flag)
- **No-bid** (total score below 60, or executive override declined)
- **Cannot recommend - evidence needed** (factor scores cannot be computed due to missing inputs)

The recommendation includes:
- Total weighted score
- Factor breakdown with evidence citations
- Active flags
- Missing-data list (anything that should be known before final decision)
- Executive summary (one paragraph)

See `references/recommendation-thresholds.md` for the threshold rationale and exceptions.

### Step 6: Build the missing-data list

Even when the score supports a recommendation, the skill captures what additional data would strengthen the decision. Examples:
- Competitor pricing intelligence (if Price Viability scored on weak evidence)
- Customer relationship deepening (if Pwin scored 5-6 with thin relationship evidence)
- Past performance validation (if Capability scored on contracts that may not be current)
- Additional Section M intelligence (if available)

The missing-data list drives capture activities for the next pursuit cycle, even if the current decision is to bid.

### Step 7: QC checks

Run before delivering.

1. **Evidence completeness**: Every factor has at least one piece of evidence cited. Scores without evidence are rejected. Use `scripts/check_evidence.py` against the scorecard JSON.

2. **Public source compliance**: Every piece of evidence traces to a public source. No procurement-sensitive content.

3. **Gate enforcement**: If total score is above 65, confirm incumbency or relationship evidence is documented. If not, recommendation is demoted.

4. **Flag completeness**: 90-day flag is captured if applicable. Other automatic flags (declining customer budget, recompete after performance issues, etc.) are reviewed.

5. **Recommendation alignment**: Recommendation matches the score, the gates, and the flags. Recommendations that contradict scores are rejected.

## Output deliverables

Save to `/mnt/user-data/outputs/` and present with `present_files`.

### 1. Scorecard XLSX

Filename: `<opportunity-id>_bid_no_bid_scorecard.xlsx`

The five-factor matrix with weights, scores, evidence, and the weighted total. Color-coded by recommendation outcome.

### 2. Executive recommendation Markdown

Filename: `<opportunity-id>_bid_recommendation.md`

The decision artifact. Executive summary, recommendation, factor breakdown, active flags, missing-data list, and rationale. The document leadership reads to decide.

### 3. Flag and missing-data report

Filename: `<opportunity-id>_flags_and_gaps.md`

Standalone document listing all active flags and the missing-data list. Used by capture leads to drive the next pursuit cycle.

## Reference materials

- `references/five-factor-scoring-rubric.md`: Detailed scoring criteria for each of the five factors. Tier definitions, evidence requirements, scoring guidance.
- `references/recommendation-thresholds.md`: Threshold rationale, gate rules (65-without-incumbency), flag rules (90-day lead time), exception handling.
- `references/evidence-types-and-sources.md`: Acceptable evidence types per factor, public-source requirements, evidence strength ranking.
- `references/source-citations.md`: Citations to Shipley bid-decisions blog, Lohfeld bid-decision tools, Complex2Clear methodology, with notes on what each contributes.

## Scripts

- `scripts/check_evidence.py`: Validates a scorecard JSON for evidence completeness, public source compliance, gate enforcement, and recommendation alignment.
- `scripts/build_scorecard.py`: Builds the XLSX scorecard from a structured input JSON. Computes weighted total, applies gates and flags, generates color-coded output.

## Templates

- `assets/scorecard_columns.md`: Column-by-column specification for the XLSX.
- `assets/recommendation_template.md`: Markdown structure for the executive recommendation.
- `assets/flag_report_template.md`: Markdown structure for flags and missing-data report.

## Example prompts and how to handle them

**"Score this opportunity for bid/no-bid."**
Standard run. Confirm all eight required inputs. Apply the rubric. Compute total. Apply gates and flags. Generate recommendation. Produce all three deliverables.

**"Identify what we need to know before bidding."**
Subset run. Skip the recommendation. Run the scoring exercise to identify which factors lack evidence. Build the missing-data list. Output the flag and missing-data report only. The user comes back with additional information to complete the scoring later.

**"Compare these three opportunities and tell us which to pursue."**
Multi-opportunity run. Score each opportunity individually using the standard workflow. Produce one scorecard per opportunity. Add a comparison section to the recommendation deliverable that ranks the opportunities by total score, capture lead time, and strategic fit. Note that comparing scores assumes consistent rubric application; flag any factors where evidence types differ across opportunities.

**"Score this and tell me what would change the decision."**
Standard run plus sensitivity analysis. After the recommendation, identify which factor changes would flip the recommendation from no-bid to bid (or vice versa). Captures actionable intelligence-gathering priorities for capture.

**"This opportunity is due in 45 days. Should we bid?"**
The 90-day flag fires automatically. Run the standard scoring. The flag travels with the recommendation. Even a high-score opportunity with 45-day lead time gets the flag explicitly. The recommendation surfaces the timeline risk for executive consideration.

## Anti-patterns

- Do not score factors without evidence. Generic capability claims and unsupported relationship assertions produce indefensible scorecards.
- Do not bypass the 65-without-incumbency gate. Capability and strategic fit do not win deals; customer position does.
- Do not ignore the 90-day flag. Short capture timelines correlate with low win rates regardless of other factors.
- Do not use procurement-sensitive or NDA-restricted information. Public sources only.
- Do not produce recommendations that contradict the score. If the score is 55 and the recommendation is "Bid," QC rejects.
- Do not stretch evidence across tiers. If the evidence supports a 6, score 6, not 8.
- Do not omit the missing-data list when the recommendation is "Bid." Even strong opportunities benefit from continued capture activity.
- Do not aggregate factor scores without showing the breakdown. Executives need to see which factors drove the recommendation.
