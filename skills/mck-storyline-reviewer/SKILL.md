---
name: mck-storyline-reviewer
description: Review the horizontal logic of a deck by reading action titles in sequence and checking whether they tell a complete Situation, Complication, Resolution story. Use this skill whenever the user asks to "check my storyline," "review the flow of my deck," "does this deck hold together," "review my title sequence," "check the narrative arc," "is the SCR flow right," or anything similar involving narrative coherence across slides. Also trigger when the user shares a numbered list of slide titles and asks if the sequence works, or when the mck-deck-builder skill has produced a ghost deck and the user wants an independent flow check. This skill writes the 3-sentence narrative the titles produce, audits each transition, checks SCR alignment, and gives a PASS or REVISE verdict. It is for managers and consultants who need to verify their deck tells a coherent story before content drafting.
---

# Storyline Reviewer

Reviews horizontal logic across a deck. Reads only the titles, in order, and tests whether a busy executive who reads only those titles understands the situation, the problem, the evidence, the recommendation, and the decision needed. Catches gaps, redundancy, SCR violations, and weak transitions.

This skill is the complement to the mck-action-title-reviewer. The mck-action-title-reviewer checks individual title quality (vertical). This skill checks how the titles work together (horizontal). Both are required for a sound deck. Strong individual titles do not guarantee a coherent sequence.

## Operating principles

1. **Read titles only. Ignore content, callouts, speaker notes.** The horizontal logic test is whether the title sequence works on its own. If the deck only makes sense once you read the bullets, the storyline has failed.

2. **The narrative test.** Write the 3-sentence summary the titles tell. If that summary does not include situation, problem, and recommendation, the deck has gaps.

3. **The transition test.** Each title should follow naturally from the previous. If a reader has to bridge two adjacent titles with their own assumptions, the transition is broken.

4. **The SCR test.** The full sequence must follow Situation, Complication, Resolution. Sections may have internal substructure, but the macro arc holds.

5. **The decision test.** The closing slides must set up a specific decision. If the final title is generic ("Conclusion" or "Q&A"), the deck has no ask.

## Required inputs

- **The numbered list of action titles.** In order.
- **Optional - Deck type.** MT update, board, sales, discovery, investor. Affects expectations for arc length and emphasis.
- **Optional - Audience.** Who reads this and what decision they make. Drives the closing test.

If only a partial title list is provided (some slides marked TBD), flag and ask for completion before reviewing. A storyline review on an incomplete deck produces unreliable output.

## Workflow

### Step 1: Write the narrative

Read the titles in order. Produce a 3-sentence summary in this form:

> Sentence 1 (Situation): "[What is true today]"
> Sentence 2 (Complication): "[What changed or what problem opened]"
> Sentence 3 (Resolution): "[What should happen and why]"

If any of the three sentences cannot be written from the titles alone, the deck has a gap there. Note which sentence failed and why.

### Step 2: Map titles to SCR sections

```
| # | Title | Section | Notes |
|---|---|---|---|
| 1 | ... | Situation | Opens with current state |
| 2 | ... | Situation | Establishes baseline |
| 3 | ... | Complication | Introduces the problem |
| ... | ... | ... | ... |
```

Check the proportions:
- Situation: 20 to 30 percent of slides
- Complication: 30 to 40 percent
- Resolution: 30 to 50 percent

Out-of-balance proportions are flags but not always failures. A deck that opens with one Situation slide and spends 90 percent on Resolution may be appropriate if the audience already knows the situation. A deck that spends 60 percent on Situation usually has buried the lede.

### Step 3: Audit transitions

For every adjacent pair of titles, test whether the second follows naturally from the first. Use this table:

```
| From | To | Transition Quality | Issue |
|---|---|---|---|
| Slide 1 -> 2 | Strong | None |
| Slide 2 -> 3 | Weak | Jumps from baseline to recommendation without establishing the problem |
| Slide 3 -> 4 | Strong | None |
| ... | ... | ... |
```

Transition quality scores:
- **Strong**: The second title follows logically. A reader does not need to fill in a missing step.
- **Adequate**: The connection is implicit but recoverable. Could be stronger but does not break the story.
- **Weak**: The reader has to guess at the connection. A bridge slide or rewrite is needed.
- **Broken**: The two titles do not connect at all. One of them is in the wrong place.

### Step 4: Check the closing

The final two or three slides must:
- Name the recommendation specifically
- Provide the cost, timeline, and resource implications
- State the decision required and from whom

If the final title is "Next Steps," "Conclusion," "Q&A," or "Thank You," the deck has no ask. Flag for revision.

### Step 5: Verdict and recommendations

Output:

```
NARRATIVE FROM TITLES:
[3-sentence summary]

SCR ALIGNMENT:
- Situation: N slides (X%)
- Complication: N slides (X%)
- Resolution: N slides (X%)
Status: ALIGNED / IMBALANCED

TRANSITIONS:
[Table of every adjacent pair with quality score]

CLOSING:
[Pass or fail on decision setup, with specific issue if fail]

OVERALL VERDICT: PASS / REVISE

If REVISE, specific recommendations:
1. [Issue]: [Recommended fix]
2. ...
```

## Common storyline failures

**The buried problem.** Six slides of Situation before the Complication appears. The reader has lost interest by the time the actual point lands. Fix: collapse Situation to two or three slides.

**The missing complication.** Deck goes Situation -> Resolution with no problem statement. Reads as a recommendation without justification. Fix: add Complication slides between Situation and Resolution.

**The wandering middle.** Three or four slides in the middle do not connect to either the problem or the recommendation. Usually background research that did not make the cut. Fix: cut or move to appendix.

**The redundant pair.** Two adjacent slides say the same thing in different words. Adds page count without adding evidence. Fix: merge.

**The conflated slide.** One title makes two claims (often joined by "and"). Should be two slides. Fix: split.

**The buried decision.** Recommendation appears on slide 8 of 12 with no follow-through. The decision request gets lost. Fix: dedicated closing slide that names the decision, the cost, the timeline, and the approver.

**The wrong arc.** Deck follows a chronological or organizational structure instead of SCR. Reads as a project status report when it should read as a recommendation. Fix: restructure to SCR, treat the chronology or org as content within sections.

## Style note

Apply the same language rules from the mck-action-title-reviewer when suggesting fixes:
- No em dashes
- No buzzwords (leverage, harness, synergy, paradigm, foster, garner, multifaceted, nuanced, comprehensive, landscape, tapestry, interplay, pivotal, showcase, underscore, delve, intricate)
- No hedging
- Active voice
- Specific numbers where context provides them

## Handoff to other skills

After this skill finishes, suggest:
- **mck-action-title-reviewer**: If individual title quality has not been validated, run it on the revised list
- **mck-slide-content-reviewer**: After bullets are written, run the vertical-logic check
- **mck-deck-builder**: If the storyline is broken enough that targeted fixes will not work, regenerate from context

## Limits

This skill cannot diagnose factual issues. If the storyline is logically coherent but the underlying claims are wrong, the user will need to verify against source data. The skill checks structure, not truth.
