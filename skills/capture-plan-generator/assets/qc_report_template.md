# Capture Plan QC Report: {{OPPORTUNITY_ID}}

**Customer:** {{CUSTOMER}}
**Capture Lead:** {{CAPTURE_LEAD}}
**Plan Version:** {{VERSION}}
**Date of QC:** {{DATE}}

## Summary

| Check | Result |
|---|---|
| Evidence completeness | {{EVIDENCE_RESULT}} |
| Source compliance (public sources only) | {{SOURCE_COMPLIANCE_RESULT}} |
| Theme-to-hot-button traceability | {{THEME_TRACE_RESULT}} |
| Gap-to-action coverage | {{GAP_COVERAGE_RESULT}} |
| Action plan completeness | {{ACTION_COMPLETENESS_RESULT}} |
| No source-selection-sensitive content | {{SS_SENSITIVE_RESULT}} |

**Overall**: {{OVERALL_RESULT}} (PASS / FAIL with N findings)

---

## Detailed findings

### Check 1: Evidence completeness

{{EVIDENCE_DETAIL}}

[Per-section evidence status:]
| Section | Elements with sources | Elements marked OPEN | Elements without source or OPEN flag |
|---|---|---|---|
| Customer Profile | {{CP_SOURCED}} | {{CP_OPEN}} | {{CP_UNSOURCED}} |
| Competitive Analysis | {{CA_SOURCED}} | {{CA_OPEN}} | {{CA_UNSOURCED}} |
| Gap Analysis | {{GA_SOURCED}} | {{GA_OPEN}} | {{GA_UNSOURCED}} |
| Win Themes | {{WT_SOURCED}} | {{WT_OPEN}} | {{WT_UNSOURCED}} |
| Teaming Approach | {{TA_SOURCED}} | {{TA_OPEN}} | {{TA_UNSOURCED}} |
| Action Plan | {{AP_SOURCED}} | {{AP_OPEN}} | {{AP_UNSOURCED}} |

[Resolution: every plan element either cites a documented source or carries an OPEN flag with an action to close. Elements with neither must be flagged for the capture lead to address.]

### Check 2: Source compliance

{{SOURCE_COMPLIANCE_DETAIL}}

[Patterns flagged:]
- Competitor claims without public source citations: {{UNSOURCED_COMPETITOR_COUNT}}
- Citations that may indicate procurement-sensitive content: {{SS_SENSITIVE_COUNT}}
- Citations that may indicate NDA-restricted information: {{NDA_RISK_COUNT}}
- Generic source language ("industry research," "we heard"): {{GENERIC_COUNT}}

[Resolution: each unsourced or improperly sourced claim either gets a public-source citation, gets reclassified as inferred (with explicit labeling), or is removed.]

### Check 3: Theme-to-hot-button traceability

{{THEME_TRACE_DETAIL}}

[Per-theme traceability:]
| Theme | Hot button cited | Hot button source | Validation status |
|---|---|---|---|
| {{T_001}} | {{HB_REF}} | {{HB_SOURCE}} | {{VALIDATION}} |

[Themes flagged:]
- Themes without hot button reference: {{NO_HB_COUNT}}
- Themes anchored to inferred (not documented) hot buttons: {{INFERRED_HB_COUNT}}
- Themes anchored to speculative hot buttons: {{SPECULATIVE_COUNT}}

[Resolution: themes without documented hot buttons either get reclassified as speculative (with validation actions in the action plan) or are removed.]

### Check 4: Gap-to-action coverage

{{GAP_COVERAGE_DETAIL}}

[Per-gap coverage:]
| Gap | Remediation | Owner | Target Date | Action in plan |
|---|---|---|---|---|
| {{G_001}} | {{REMEDIATION}} | {{OWNER}} | {{DATE}} | {{ACTION_REF}} |

[Gaps flagged:]
- Gaps without remediation: {{NO_REMEDIATION_COUNT}}
- Gaps without owner: {{NO_OWNER_COUNT}}
- Gaps without target date: {{NO_DATE_COUNT}}
- Gaps with TBD remediation: {{TBD_COUNT}}

[Resolution: every gap requires a documented remediation, owner, and target date. Gaps with TBD remediation need resolution before the next capture review.]

### Check 5: Action plan completeness

{{ACTION_COMPLETENESS_DETAIL}}

- Total actions: {{ACTION_COUNT}}
- Actions with owner: {{WITH_OWNER}}
- Actions with target date: {{WITH_DATE}}
- Actions with status: {{WITH_STATUS}}
- Actions missing required fields: {{INCOMPLETE_ACTIONS}}

[Resolution: every action in the plan needs owner, target date, and status. Actions missing fields are flagged for the capture lead.]

### Check 6: Source-selection-sensitive content flag

{{SS_SENSITIVE_DETAIL}}

[Patterns flagged:]
- References to evaluation criteria not yet released: {{EVAL_CRITERIA_COUNT}}
- References to source selection plans: {{SSP_COUNT}}
- Confident claims about competitor proposal contents: {{COMPETITOR_PROPOSAL_COUNT}}
- Information that would only be known via NDA: {{NDA_PATTERN_COUNT}}

[Resolution: source-selection-sensitive content cannot remain in the plan. Each flagged item needs review and either reclassification (if the content is actually public) or removal.]

---

## Recommended actions

[Ordered list of remediation actions, in priority order.]

1. {{ACTION_1}}
2. {{ACTION_2}}
3. {{ACTION_3}}

---

## Re-QC trigger

After remediation, run QC again. The capture plan should pass all six checks before it goes to capture review. Plans that fail QC checks should not be presented to executives in capture review meetings; the capture lead is responsible for getting the plan to QC-pass status before the review.

---

## Sign-off

Capture Lead (post-remediation): ____________________ Date: ____________________
BD Director: ____________________ Date: ____________________
