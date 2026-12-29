# Executive Summary QC Report: {{SOLICITATION_NUMBER}}

**Customer:** {{CUSTOMER}}
**Draft Version:** {{VERSION}}
**Date of QC:** {{DATE}}

## Summary

| Check | Result |
|---|---|
| Customer name in first sentence | {{CUSTOMER_FIRST_SENTENCE}} |
| Theme coverage | {{THEME_COVERAGE_RESULT}} |
| No proposed pricing | {{PRICING_RESULT}} |
| No internal jargon | {{JARGON_RESULT}} |
| Customer-focused opening | {{OPENING_RESULT}} |
| Page limit compliance | {{PAGE_LIMIT_RESULT}} |
| Ghost language density | {{GHOST_DENSITY_RESULT}} |

**Overall**: {{OVERALL_RESULT}} (PASS / FAIL with N findings)

---

## Detailed findings

### Check 1: Customer name in first sentence

{{CUSTOMER_FIRST_SENTENCE_DETAIL}}

[If passed: confirm the customer name appears in the first sentence with the customer's challenge.]
[If failed: identify what appears instead. Recommend rewriting per the customer-focused-language reference.]

### Check 2: Theme coverage

{{THEME_COVERAGE_DETAIL}}

[Per-theme coverage:]
| Theme | Found in draft | Box |
|---|---|---|
| {{T_001}} | {{T1_FOUND}} | {{T1_BOX}} |
| {{T_002}} | {{T2_FOUND}} | {{T2_BOX}} |
| {{T_003}} | {{T3_FOUND}} | {{T3_BOX}} |

[If any theme is missing, note the omission and recommend integration point.]

### Check 3: No proposed pricing

{{PRICING_DETAIL}}

[Pattern matches found:]
- {{PRICING_PATTERN_1}}: line {{LINE}} - "{{TEXT}}"

[If clean: confirm no pricing language detected.]
[If failed: list each pattern match with line number and recommend rewrite or removal.]

### Check 4: No internal jargon

{{JARGON_DETAIL}}

[Patterns flagged:]
- {{JARGON_PATTERN_1}}: line {{LINE}} - "{{TEXT}}"
  - Recommendation: {{REPLACEMENT}}

[Categories checked: undefined acronyms, internal program codes, internal team names, BD vocabulary.]

### Check 5: Customer-focused opening

{{OPENING_DETAIL}}

[First-paragraph analysis:]
- First word: {{FIRST_WORD}}
- First sentence subject: {{FIRST_SUBJECT}}
- Customer named in first paragraph: {{CUSTOMER_NAMED}}
- Company named before customer: {{COMPANY_BEFORE_CUSTOMER}}

[If passed: confirm customer-focused opening.]
[If failed: rewrite recommendation per the customer-focused-language reference.]

### Check 6: Page limit compliance

{{PAGE_LIMIT_DETAIL}}

[Word count and page estimate:]
- Total words: {{WORD_COUNT}}
- Estimated pages: {{ESTIMATED_PAGES}} (assuming Times New Roman 12, 1-inch margins, single-spaced, ~400 words/page)
- Page limit: {{PAGE_LIMIT}}
- Status: {{PAGE_STATUS}} (Within / Over / Under)

[If over: recommend trim per the trim heuristics in the four-box-structure reference.]
[If under: note that under-budget executive summaries may be missing content; review for completeness.]

### Check 7: Ghost language density

{{GHOST_DENSITY_DETAIL}}

[Ghost language placements found:]
- {{GHOST_1_LOCATION}}: "{{GHOST_1_TEXT}}"
- {{GHOST_2_LOCATION}}: "{{GHOST_2_TEXT}}"

[Density assessment:]
- Total ghost placements: {{GHOST_COUNT}}
- Recommended for {{PAGE_LIMIT}}-page exec sum: {{GHOST_RECOMMENDED}}
- Status: {{GHOST_STATUS}} (Appropriate / Over-ghosted / Under-ghosted)

[If over-ghosted: identify which ghost placements to consolidate or remove.]
[If under-ghosted: identify discriminator themes that should have ghost support.]

---

## Recommended actions

[Ordered list of remediation actions, in priority order. Most critical findings first.]

1. {{ACTION_1}}
2. {{ACTION_2}}
3. {{ACTION_3}}

---

## Re-QC trigger

After remediation, run QC again. The draft cannot be approved for submission until all checks pass or the failures are explicitly waived with rationale.

Waivers must be documented with:
- The check that failed
- Rationale for waiver
- Capture manager approval

[Waivers should be rare. They typically apply only when a check is materially mis-tuned for the specific opportunity, e.g., a Closing-only update where a full re-check is unnecessary.]

---

## Sign-off

Writer (post-remediation): ____________________ Date: ____________________
Capture Manager: ____________________ Date: ____________________
Proposal Manager: ____________________ Date: ____________________
