---
name: mck-slide-content-reviewer
description: Review the vertical logic of slide content by checking whether every bullet proves its title rather than just relating to it. Use this skill whenever the user asks to "review my slide content," "check if my bullets prove the title," "audit my deck content," "fact-check my slide numbers," "review my speaker notes," "do my bullets support the slide," or anything similar involving slide-body quality. Also trigger when the user provides slide titles plus their bullets and asks for feedback, or when the mck-deck-builder skill has produced full content and the user wants an independent vertical-logic check. This skill scores each slide, flags bullets that summarize or relate without proving, fact-checks numbers against source documents, and confirms speaker notes and source tags exist. It is for managers and consultants who need to validate their deck content before color review or final delivery.
---

# Slide Content Reviewer

Reviews vertical logic on every slide. Tests whether each bullet proves its title rather than describing the topic, restating the title, or commenting on adjacent bullets. Catches the most common deck failure: content that sounds related to the title but does not actually support it.

This skill is the third quality gate after mck-action-title-reviewer (vertical title quality) and mck-storyline-reviewer (horizontal title flow). Together the three cover the full Pyramid Principle quality bar.

## Operating principles

1. **Every bullet must prove the title.** Not relate to it. Not describe the topic of the title. Prove it. Each bullet is a piece of evidence, a data point, or a causal link that, combined with the other bullets, demonstrates the title is true.

2. **Repetition is failure.** A bullet that restates the title in different words adds page weight without adding evidence. The user did not need to read the bullet to know the claim. Cut.

3. **Commentary is failure.** "This shows the importance of..." or "The key takeaway is..." is the slide commenting on itself. Either the title is wrong or the bullet is empty.

4. **Numbers must match source.** If source context is provided, every number in the slide is checked. Mismatches are flagged with the discrepancy and the source reference.

5. **Speaker notes and source tags are required.** A slide without speaker notes is incomplete. A data claim without a source tag is unverifiable. Both fail vertical-logic review even if the bullets are otherwise strong.

## Required inputs

- **The completed slide content.** Title plus bullets plus callout plus speaker notes for each slide. The full output from the mck-deck-builder skill or equivalent.
- **Optional - Source documents.** If provided, the skill verifies every number against the source. Without source documents, numerical accuracy is taken at face value and flagged in the output.
- **Optional - Audience.** Drives the executive-relevance check on bullets.

If the slides are missing speaker notes or callouts, flag immediately and ask whether the user wants to proceed with the review on incomplete slides or add the missing components first.

## Workflow

### Step 1: Score every slide

For each slide, score 0 to 100 against vertical-logic criteria:

- **Bullet proving (40 points).** Does each bullet add evidence? Bullets that summarize or relate without proving lose 10 points each.
- **Numerical accuracy (20 points).** If source provided, every number matches. If source not provided, claim plausibility is judged. Each mismatch loses 10 points.
- **Source tags (15 points).** Every data claim has a source reference. Missing tags lose 5 points each.
- **Speaker notes (10 points).** Two to three sentences telling the presenter how to handle the slide. Missing notes lose 10 points. Generic notes lose 5.
- **Callout (10 points).** One sentence stating the most important insight. Missing or weak callout loses 5 to 10 points.
- **Language discipline (5 points).** No buzzwords, no em dashes, no hedging, consistent terminology. Each violation loses 1 to 2 points.

### Step 2: Per-slide table

```
| # | Title | Score | Vertical Logic | Issues |
|---|---|---|---|---|
| 1 | Three bottlenecks created a 120K monthly gap | 92 | Strong | Source tag missing on bullet 3 |
| 2 | Procurement delays added 12 days to the order cycle | 68 | Weak | Bullets 2 and 4 restate the title without evidence; bullet 3 is commentary |
| 3 | The 45K investment pays back within three weeks | 95 | Strong | Minor: bullet 1 wording could be tighter |
| ... | ... | ... | ... | ... |
```

### Step 3: Fact-check results

If source documents are provided:

```
FACT-CHECK RESULTS

Verified:
- Slide 1: 120K monthly gap (matches Q3 ops report, p. 4)
- Slide 1: three bottlenecks (matches root cause analysis, p. 12)
- Slide 8: 45K cost (matches procurement scoping doc, p. 2)

Discrepancies:
- Slide 2: claim of 12-day delay; source shows 14-day delay (ops dashboard, week 38)
- Slide 6: claim of "Q2" persistence; source projects through Q3 (forecast model)

Unsourced:
- Slide 4: claim of "shared root cause"; no analysis document referenced
- Slide 7: claim of "October scoping"; no procurement memo provided
```

### Step 4: Bullet-level issues

For any slide scoring below 90, list specific bullets that fail and explain why:

```
SLIDE 2 - Procurement delays added 12 days to the order cycle

Bullet 1: "Procurement is taking longer than before." 
ISSUE: Restates the title without adding evidence. CUT.

Bullet 2: "This is causing delays in production."
ISSUE: Commentary on bullet 1. Adds nothing. CUT.

Bullet 3: "Lead times have increased from 5 to 17 days since Q3."
STATUS: Strong. Specific. Quantified.

Bullet 4: "We need to address this issue."
ISSUE: Recommendation language belongs in Resolution slides, not Complication. MOVE OR CUT.

REPLACEMENT BULLETS NEEDED:
- A bullet showing the operational impact (orders delayed, customer escalations)
- A bullet showing the financial impact (revenue at risk, penalty exposure)
- A bullet showing the trend (whether delays are stabilizing or worsening)
```

### Step 5: Verdict

```
OVERALL VERDICT: PASS / REVISE

Slides passing (score 90+): [list]
Slides requiring revision (below 90): [list with primary issue]

Numerical issues: [count of discrepancies, count of unsourced]
Structural issues: [count of bullets to cut, count of bullets to add]

Recommended next step:
- If 1 to 3 slides require revision: targeted edits, then re-run this skill
- If 4 or more slides require revision: revisit the action titles and storyline; the underlying logic may be off
```

## Bullet quality patterns

**Bullets that prove (good):**
- "Lead times have increased from 5 to 17 days since Q3"
- "The Q3 shift to single-source procurement coincided with the spike"
- "Bottleneck A and C share a root cause; Bottleneck B is regulatory"
- "At current production rates, the 120K monthly gap will persist through Q2"
- "Procurement scoped a dual-source transition in October but has not actioned it"

**Bullets that fail (cut):**
- "Procurement is a critical function for the company" (general statement, not evidence)
- "This shows the importance of dual sourcing" (commentary, not evidence)
- "We have a procurement problem" (restates the title)
- "The team should consider all options" (recommendation language without specifics)
- "There are several factors at play" (vague, no content)

## Style rules

Apply throughout review and any rewrite suggestions:

- No em dashes; use commas, colons, periods
- No buzzwords: leverage, harness, transformative, synergy, paradigm, unlock, empower, foster, garner, multifaceted, nuanced, comprehensive, landscape, tapestry, interplay, pivotal, showcase, underscore, delve, intricate
- No hedging: "perhaps," "potentially," "may," "could be argued"
- Consistent terminology across slides
- Active voice
- Specific numbers wherever the source supports them

## Handoff to other skills

After this skill finishes:
- **mck-deck-builder**: If a slide needs full reconstruction, regenerate it with corrected source context
- **mck-pptx-briefing-generator**: If the deck passes review, convert to Claude-in-PowerPoint build instructions
- **mck-action-title-reviewer**: If bullet review reveals a title is actually wrong (the bullets prove a different point), revisit the title

## Limits

This skill catches structural and logical failures in the slide body. It does not catch:
- Strategic errors (the deck answers the wrong question)
- Audience mismatches (the deck is technically correct but lands wrong for this room)
- Visual design issues (this is content review, not design review)

For strategic review, run a Red Team or color review with subject-matter experts. Visual design happens after the content passes this gate.
