---
name: mck-workflow
description: Run the full McKinsey-style deck pipeline end to end - context to ghost deck to title review to storyline review to content review to PowerPoint briefing. Use this skill whenever the user asks to "run the full deck workflow," "build a McKinsey-quality deck end to end," "do the complete deck pipeline," "run all the deck reviews," "give me a finished deck-ready briefing," or anything similar requesting orchestrated execution of all deck skills. Also trigger when the user provides project context and asks for a complete reviewed deck without specifying intermediate steps. This skill chains mck-deck-builder, mck-action-title-reviewer, mck-storyline-reviewer, mck-slide-content-reviewer, and mck-pptx-briefing-generator in sequence with a checkpoint between each. It is for managers and consultants who want the full Pyramid Principle pipeline run on one set of inputs without manually invoking each skill.
---

# McKinsey Deck Workflow

Orchestrates the full deck pipeline: context to ghost deck to three review passes to PowerPoint briefing. Runs mck-deck-builder, mck-action-title-reviewer, mck-storyline-reviewer, mck-slide-content-reviewer, and mck-pptx-briefing-generator in sequence. The user provides context once at the start and approves between phases.

This is the highest-leverage entry point in the McKinsey deck skill set. Most users running this for the first time should start here rather than invoking the underlying skills individually.

## When to use this skill versus the underlying skills

**Use this orchestration skill when:**
- You have project context and want a full reviewed deck
- You are running the full pipeline for the first time
- You want the structured handoff between phases without managing it manually

**Use the underlying skills directly when:**
- You only need one phase (just title review, just briefing generation)
- You are iterating on a deck that has already been through one full pass
- You have non-standard inputs that do not fit the orchestrated flow

## Operating principles

1. **One context, full pipeline.** The user provides context, deck type, and audience once at the start. The skill carries those inputs through every phase.

2. **Checkpoints between phases.** After each phase, the skill summarizes what was done and asks for approval before proceeding. The user can revise, repeat, or skip ahead.

3. **Three review gates, not one.** Title quality, storyline flow, and content vertical logic are separate gates. A deck must pass all three before reaching the PowerPoint briefing.

4. **Stop on hard failure.** If a phase produces output that cannot be salvaged with revision (typically: source context too thin to support the deck type), stop and ask the user what to do rather than producing low-quality downstream output.

5. **Final output is a Claude-in-PowerPoint briefing.** The pipeline ends with paste-ready build instructions, not finished slides. Building the actual PPTX is downstream.

## Required inputs

Collected once at the start, then carried through every phase.

- **Context**: Project documents, notes, transcripts, or descriptions. The richer, the better.
- **Deck type**: MT update, board, sales, discovery, investor, steering committee.
- **Audience**: Who reads this and what decision they make.
- **Optional - Slide count target**: If the user has a hard cap.
- **Optional - Brand spec**: Primary, accent, body, dark colors; logo placement; font sizes. Collected at Phase 5 if not provided up front.

If any required input is missing, ask before starting Phase 1. Half the value of the workflow is the consistency of inputs across phases.

## Workflow

### Phase 1: Build (mck-deck-builder skill)

Invoke mck-deck-builder with the collected inputs. Output is the ghost deck (action titles only) with internal review already applied.

Checkpoint: Show the user the ghost deck and 3-sentence narrative. Ask:
- Approve and proceed to title review?
- Or revise specific titles?
- Or restart with adjusted context?

### Phase 2: Independent title review (mck-action-title-reviewer skill)

Invoke mck-action-title-reviewer on the approved ghost deck. This is an independent score (the mck-deck-builder ran an internal review; this is a fresh pass that catches what the internal review missed).

Checkpoint: Show the scoring table and any rewrites. Ask:
- Accept revised titles?
- Reject specific revisions?
- Or restart from Phase 1 if titles cannot be salvaged?

### Phase 3: Storyline review (mck-storyline-reviewer skill)

Invoke mck-storyline-reviewer on the approved title list. Tests horizontal logic, SCR balance, transitions, and closing.

Checkpoint: Show the narrative test, transition table, SCR alignment, and verdict. Ask:
- Accept the storyline as-is?
- Reorder, merge, or split specific slides?
- Or restart from Phase 1 if the storyline is fundamentally off?

### Phase 4: Content draft and review (mck-deck-builder Step 7 + mck-slide-content-reviewer)

After storyline approval, invoke mck-deck-builder Step 7 to produce full slide content (bullets, callouts, speaker notes, source tags) for each approved title. Then invoke mck-slide-content-reviewer on the result.

Checkpoint: Show the per-slide vertical-logic scores and any flagged bullets. Ask:
- Accept the content as-is?
- Revise specific slides?
- Or restart from Phase 3 if multiple slides require full rewrites (suggests title issues)?

### Phase 5: PowerPoint briefing (mck-pptx-briefing-generator skill)

Invoke mck-pptx-briefing-generator on the approved content. Run brand intake first if not collected up front. Output is the copy-pasteable Claude-in-PowerPoint briefing.

Final checkpoint: Show the briefing. Ask:
- Use as-is for Claude in PowerPoint?
- Adapt for Gamma (strips layout-specific instructions)?
- Adapt for manual building (titles and content only)?

## Hard-stop conditions

The pipeline stops mid-flow and asks the user how to proceed if any of these happen:

- **Phase 1: Context too thin.** The mck-deck-builder cannot extract Situation, Complication, or Resolution from the provided context. The skill produces a list of specific gaps and asks the user to fill them.
- **Phase 2: More than half of titles fail to reach 90 in three iterations.** Suggests the underlying logic is broken, not just the wording. Recommend revisiting context.
- **Phase 3: Storyline verdict is REVISE with structural issues (missing Complication, wrong arc).** Targeted edits will not fix it. Recommend regenerating the ghost deck with adjusted framing.
- **Phase 4: More than three slides have score below 80.** Suggests the titles are wrong. The bullets prove different points than the titles claim. Recommend revisiting Phase 1 or Phase 2.

## Output at each phase

Phase 1 output: Ghost deck table + 3-sentence narrative + review summary.
Phase 2 output: Title scoring table + rewrites + final approved title list.
Phase 3 output: Narrative + transition table + SCR alignment + verdict.
Phase 4 output: Full slide content (titles, bullets, callouts, speaker notes, source tags) + per-slide vertical-logic scores.
Phase 5 output: Single copy-pasteable PowerPoint briefing block.

## Style rules

Applied throughout every phase:
- No em dashes
- No buzzwords: leverage, harness, transformative, synergy, paradigm, unlock, empower, foster, garner, multifaceted, nuanced, comprehensive, landscape, tapestry, interplay, pivotal, showcase, underscore, delve, intricate
- No hedging
- Active voice
- Specific numbers where context supports them
- Consistent terminology across phases (do not introduce new vocabulary mid-pipeline)

## Re-entry points

The pipeline can be re-entered at any phase. Common patterns:

- **Re-run title review only**: After the user manually edits some titles, run Phase 2 on the new list.
- **Re-run storyline review only**: After reordering slides, run Phase 3 on the new sequence.
- **Re-run content for one slide**: After a title change, regenerate content for that slide and run Phase 4 on it alone.
- **Re-run briefing only**: After a brand color change, regenerate the Phase 5 briefing.

## Time budget

A full pipeline run typically takes 15 to 25 minutes for an 8 to 12 slide deck, assuming the context is rich enough that no hard-stops trigger. Most of that is the user reviewing checkpoints, not Claude generating output.

For comparison: building the same deck manually from notes typically takes two to four hours and produces lower title quality.

## Limits

This skill orchestrates the deck pipeline. It does not produce finished PowerPoint files. After Phase 5, the user runs the briefing through Claude in PowerPoint, Gamma, or builds manually. It also does not check strategic correctness (whether the deck answers the right question for the right audience). Strategic review is upstream of this pipeline and is the user's responsibility.
