---
name: mck-action-title-reviewer
description: Score slide action titles 0 to 100 against McKinsey, BCG, and Bain standards and iterate revisions until every title hits 90 or above. Use this skill whenever the user asks to "review my slide titles," "score these titles," "check if my titles are McKinsey-quality," "fix my deck titles," "are these action titles strong," or anything similar involving title quality assessment. Also trigger when the user provides a list of slide titles or a ghost deck and asks for feedback, regardless of whether they used the word "review." Apply this skill any time the conversation is about whether action titles pass the Pyramid Principle quality bar. The five must-pass checks are complete sentence with so-what, executive-relevant, active voice, under 15 words, and specific numbers where available. This skill iterates revisions, re-scores them, and outputs a clean approved title list. It is for managers and consultants who need to validate their deck structure before writing content.
---

# Action Title Reviewer

Scores slide action titles against the five McKinsey, BCG, and Bain quality criteria and iterates revisions until every title passes. The skill catches the failures that survive a self-review: vague labels, passive voice, buzzwords, missing numbers, hedging, and titles that sound like they say something but actually say nothing.

This skill operates on individual title quality (vertical check on each title). It does not check whether the titles tell a coherent story across the deck. For that, run the mck-storyline-reviewer skill afterward.

## Operating principles

1. **Score every title against all five criteria.** No title is exempt. The criteria are objective enough to apply consistently.

2. **Below 90 means rewrite.** Anything below 90 has a fixable problem. The skill writes the rewrite, scores it, and repeats until the score is 90 or above.

3. **The rewrite must use only information from the original context.** No invented numbers, no speculative claims. If the original title was vague because the data was missing, the rewrite remains qualitative and the skill flags the missing data.

4. **Cap iteration at three rounds per title.** If a title cannot reach 90 in three rounds, the underlying logic is broken. Flag it for the user with a note about why.

5. **Output is a clean approved list.** After scoring and rewriting, the skill produces the final approved titles ready to drop back into the deck.

## The five must-pass checks

Every title must pass all five:

1. **Complete sentence with a clear so-what.** Subject, verb, point. Not a label ("Revenue Update"). Not a category header ("Q3 Findings"). The reader should be able to understand the slide's conclusion from the title alone.

2. **A busy executive would care.** The title earns 30 seconds of attention from a CFO who has 47 other slides to read today. If the title is bland, generic, or describes a process rather than a finding, it fails this check.

3. **Active voice.** Subject does the verb. "Revenue fell 23%," not "A 23% decline in revenue was observed." Passive voice hides agency and weakens the claim.

4. **Under 15 words.** If the title needs more than 15 words, the logic is not yet clear. Compression forces precision. Hard cap at 15.

5. **Specific numbers where the context provides them.** "Revenue is down" fails. "Revenue is down 23%" passes. If no numbers are available in the source context, the title can be qualitative, but it must still be a finding rather than a label.

## Disqualifiers

Any of these forces a rewrite regardless of other scores:

- Em dashes (use commas, colons, or periods)
- Buzzwords: leverage, harness, transformative, synergy, paradigm, unlock, empower, foster, garner, multifaceted, nuanced, comprehensive, landscape, tapestry, interplay, pivotal, showcase, underscore, delve, intricate
- Hedging: "it could be argued," "perhaps," "it seems," "arguably," "potentially," "may"
- Acronyms not previously expanded for the audience
- Inconsistent terminology with other titles in the deck

## Required inputs

- **The titles to review.** Paste them numbered, one per line, or as a table.
- **Optional - Source context.** If available, the skill verifies that numbers in titles match the source data. Without source context, the skill takes numbers at face value.
- **Optional - Audience.** Drives the "executive cares" check. A title that lands for a board may fail for a working group.

If the titles are part of a larger deck and the user has not run the mck-storyline-reviewer, mention it after this skill finishes. Title-by-title quality does not guarantee a coherent deck.

## Workflow

### Step 1: Score every title

For each title, score 0 to 100 against the five criteria. Calculate the score by penalizing each failed criterion:
- Failed criterion 1 (not a sentence with so-what): -40 to -60
- Failed criterion 2 (executive does not care): -20 to -40
- Failed criterion 3 (passive voice): -10 to -20
- Failed criterion 4 (over 15 words): -5 to -15 depending on overage
- Failed criterion 5 (missing numbers when available): -10 to -20
- Disqualifiers (em dashes, buzzwords, hedging): -10 to -20 each

A title can earn 100 only if it passes all five and avoids all disqualifiers.

### Step 2: Output the scoring table

```
| # | Title | Score | Issues | Suggested Fix |
|---|---|---|---|---|
| 1 | Revenue Update (Q3) | 42 | Label not sentence. No so-what. No specific number. | Revenue is down 23% since Q3 and has not recovered |
| 2 | Three bottlenecks introduced in Q3 created a 120K monthly gap | 96 | Passes all criteria | No change required |
| 3 | We need to leverage synergies across procurement | 18 | Buzzwords (leverage, synergies). Passive framing. No specifics. | Procurement delays added 12 days to the order cycle |
```

Below the table, give an overall verdict:
- All titles 90+: PASS
- One or more titles below 90: REVISE, with specific titles named

### Step 3: Iterate revisions

For every title below 90:
1. Write the revised title using only information available in the original context.
2. Score the revision against the same five criteria.
3. If the revision is still below 90, write another version. Cap at three iterations.
4. If three iterations cannot reach 90, flag the title with a note explaining why (typically: missing data, no clear so-what in the source, or two ideas conflated in one slide).

### Step 4: Present the approved list

```
APPROVED TITLES

1. Revenue is down 23% since Q3 and has not recovered
2. Three bottlenecks introduced in Q3 created a 120K monthly gap
3. Procurement delays added 12 days to the order cycle
...

FLAGGED FOR USER ATTENTION
- Slide 7: Could not reach 90 in three iterations. Source context lacks the supporting number for the claim. Recommend either pulling the specific figure or rewriting the slide as qualitative.
```

## Score reference examples

**Low scores:**

| Title | Score | Why |
|---|---|---|
| Revenue Update (Q3) | 42 | Label, not sentence. No so-what. No number. |
| Looking at the Numbers | 15 | Pure label. No content. No so-what. |
| We Need to Leverage Synergies | 18 | Buzzwords. Passive framing. No specifics. |
| The Path Forward | 22 | Vague. No finding. No actionable content. |
| Going Deeper into the Data | 12 | Process description. Not a finding. |

**Mid scores:**

| Title | Score | Why |
|---|---|---|
| Revenue declined in Q3 due to procurement issues | 68 | Sentence and so-what, but no specific number. |
| The team identified three operational bottlenecks | 60 | Sentence, but generic and missing numbers. |
| Production volume has not recovered since Q3 | 75 | Strong direction, missing the specific delta. |

**High scores:**

| Title | Score | Why |
|---|---|---|
| Revenue is down 23% since Q3 and has not recovered | 96 | Passes all five. Specific. Active. Under 15 words. |
| Two of three bottlenecks can be resolved within 30 days at 45K | 98 | Specific. Decision-relevant. Active. |
| The 45K investment pays back within three weeks at current rates | 96 | Specific. Active. Direct so-what. |

## Style rules

Same rules apply to all rewrites the skill produces:

- No em dashes
- No buzzwords (full list above)
- No hedging
- Active voice
- Specific numbers where available
- Under 15 words
- Consistent terminology

## Handoff to other skills

After producing the approved title list, suggest:
- **mck-storyline-reviewer**: Verifies the approved titles tell a coherent SCR story across the deck (horizontal logic check)
- **mck-slide-content-reviewer**: After bullets are written, verifies each bullet proves its title (vertical logic check)

If the user is running the full quality pipeline, the **mck-workflow** skill chains these in order.

## Common failure modes

- **Title scores 95 but the underlying claim is wrong.** The skill checks structure, not factual accuracy. If source context is provided, the skill flags numerical mismatches; without source context, factual review is the user's job.
- **Two ideas in one title.** A title with "and" connecting two distinct claims usually needs to be split into two slides. Score it 70 to 80 and flag for splitting.
- **Forced numbers.** If the source context does not contain a specific figure, do not invent one to pass the "specific numbers" check. A qualitative title that is otherwise strong can score 88 to 92 without a numbe