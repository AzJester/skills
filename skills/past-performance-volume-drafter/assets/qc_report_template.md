# Past Performance QC Report: {{SOLICITATION_NUMBER}}

**Customer:** {{CUSTOMER}}
**Past Performance Lead:** {{PP_LEAD}}
**Date:** {{DATE}}

## Summary

| Check | Result |
|---|---|
| Attribution completeness | {{ATTRIBUTION_RESULT}} |
| Quantitative claim sourcing | {{SOURCING_RESULT}} |
| CPARS rating discipline | {{RATING_DISCIPLINE_RESULT}} |
| Section L compliance | {{SECTION_L_RESULT}} |
| Recency compliance | {{RECENCY_RESULT}} |
| CPARS reform transition flagging | {{REFORM_FLAG_RESULT}} |
| Customer reference completeness | {{REFERENCE_COMPLETENESS_RESULT}} |

**Overall**: {{OVERALL_RESULT}} (PASS / FAIL with N findings)

---

## Detailed findings

### Check 1: Attribution completeness

{{ATTRIBUTION_DETAIL}}

[Per-contract attribution status:]
| Contract | Status | Issue |
|---|---|---|
| {{C_001}} | {{STATUS}} | {{ISSUE}} |

[Issues to resolve:]
- Contracts with subcontractor role lacking documented customer-awareness evidence.
- Contracts with ambiguous attribution requiring legal review.
- Contracts with personnel-based attribution claims (these cannot be cited as offeror past performance).

### Check 2: Quantitative claim sourcing

{{SOURCING_DETAIL}}

[Unsourced claims found:]
- Contract {{CONTRACT_ID}}: "{{CLAIM_TEXT}}" - no source citation
- Contract {{CONTRACT_ID}}: "{{CLAIM_TEXT}}" - source citation incomplete

[Resolution: each unsourced claim either gets a documented source or is removed from the narrative.]

### Check 3: CPARS rating discipline

{{RATING_DISCIPLINE_DETAIL}}

[Rating discipline issues:]
- Contract {{CONTRACT_ID}}: rating asserted without documented CPARS record - "{{TEXT}}"
- Contract {{CONTRACT_ID}}: CPARS narrative paraphrased too closely - "{{TEXT}}"
- Contract {{CONTRACT_ID}}: subcontractor citing prime's CPARS rating as own rating

[Resolution: ratings claimed must be documented; close paraphrases of CPARS narratives must be rewritten or attributed; subcontractor narratives must distinguish between prime ratings and offeror role.]

### Check 4: Section L compliance

{{SECTION_L_DETAIL}}

- Contract count: {{CONTRACT_COUNT}} (Section L limit: {{COUNT_LIMIT}})
- Page count per contract: {{PAGE_COUNTS}} (Section L limit: {{PAGE_LIMIT}} per contract)
- Total volume page count: {{TOTAL_PAGES}}

[Resolution: trim or expand per Section L. If contract count exceeds limit, demote less-relevant contracts to supporting references or omit.]

### Check 5: Recency compliance

{{RECENCY_DETAIL}}

- RFP recency window: {{WINDOW_YEARS}} years
- Contracts within window: {{IN_WINDOW_COUNT}}
- Contracts outside window: {{OUTSIDE_WINDOW_COUNT}} - {{OUTSIDE_LIST}}
- Older contracts cited with rationale: {{RATIONALE_LIST}}

[Resolution: contracts outside the recency window need explicit rationale (typically scope match strength or active operational continuity from older work).]

### Check 6: CPARS reform transition flagging

{{REFORM_FLAG_DETAIL}}

[Status of FY26 NDAA reform applicability:]
- Agency: {{AGENCY}} ({{DOD_OR_CIVILIAN}})
- Award expected: {{AWARD_DATE_ESTIMATE}}
- Pre/Post April 1, 2026: {{TRANSITION_STATUS}}
- Reform applicability: {{APPLICABILITY}}
- Drafting adjustments applied: {{ADJUSTMENTS}}

[For DoD opportunities in transition zone (post-April 2026), capture/legal should verify operative framework. The skill defaults to legacy framework drafting; reform-specific drafting adjustments per `references/cpars-reform-transition.md` should be applied if reform applicability is confirmed.]

### Check 7: Customer reference completeness

{{REFERENCE_COMPLETENESS_DETAIL}}

[Per-contract customer reference status:]
| Contract | Reference Name | Title | Contact Info | Authorized | Notified |
|---|---|---|---|---|---|
| {{C_001}} | {{NAME}} | {{TITLE}} | {{INFO}} | {{AUTH}} | {{NOTIFIED}} |

[Resolution: every cited contract needs a current customer reference with contact information, customer authorization to be cited, and notification that the customer may be contacted by source selection.]

---

## Recommended actions

[Ordered list of remediation actions, in priority order.]

1. {{ACTION_1}}
2. {{ACTION_2}}
3. {{ACTION_3}}

---

## Verification status

The skill's QC checks are computational. They do not substitute for human verification. Before submission, the attribution checklist must be completed for every cited contract, and the volume-level sign-offs must be recorded.

This QC report identifies issues for the past performance lead, contracts, and (where applicable) legal to address. Submission can proceed only after all issues are resolved and the verification gate is closed.

---

## Sign-off

Writer (post-remediation): ____________________ Date: ____________________
Past Performance Lead: ____________________ Date: ____________________
Capture Manager: ____________________ Date: ____________________
