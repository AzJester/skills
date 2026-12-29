---
name: mck-ghost-deck
description: Generate a ghost deck (action-title outline plus 3-sentence narrative) from raw meeting notes, transcripts, or interview write-ups in under five minutes. Use this skill whenever the user asks to "turn these notes into a deck outline," "give me a quick ghost deck from this meeting," "what would a deck on this conversation look like," "extract a story from these notes," "build a discovery outline from this transcript," or anything similar involving fast outline generation from conversational source material. Also trigger when the user pastes a meeting transcript, interview notes, or unstructured workshop output and asks for a presentation framing. This skill produces only the outline (no full slide content) and is the fast variant of mck-deck-builder optimized for the discovery phase. Use mck-deck-builder when the user wants the full deck; use this when they want the outline only.
---

# Ghost Deck from Meeting Notes

Fast variant of mck-deck-builder. Takes raw conversational source material (meeting notes, interview transcripts, workshop output, customer interviews, sales call transcripts) and produces only the ghost deck outline. No full slide content, no callouts, no speaker notes. The output is the action-title list plus a 3-sentence narrative.

This skill is for the discovery phase. The user has notes from a conversation and wants to know what the deck would look like before committing to building it. The output answers: "what story is in these notes, and how many slides would it take to tell?"

If the user wants the full deck, route to mck-deck-builder instead. If the user wants just the structural decision (does this notes file contain a deck-worthy story?), this skill is the right tool.

## Operating principles

1. **Speed over completeness.** The output is an outline, not a deck. Two to three minutes of generation, three to five minutes of user review. Total cycle under ten minutes.

2. **Same title quality bar.** Even though no full content is being produced, the action titles must pass the five must-pass checks (complete sentence with so-what, executive cares, active voice, under 15 words, specific numbers where available).

3. **Honest about gaps.** Meeting notes are inconsistent. Some sections will have rich detail; others will have one passing reference. The outline reflects this. Slides backed by thin source material are flagged so the user knows where to dig deeper before committing.

4. **No content invention.** The outline uses only what is in the notes. If a slide title implies a number, the number must be in the source. Otherwise the title is qualitative and the gap is flagged.

5. **Ready for handoff.** The output is structured so the user can hand it directly to mck-deck-builder for full content generation, or to mck-action-title-reviewer for an independent quality pass.

## Required inputs

- **The notes or transcript.** Pasted in or attached. Can be raw (unstructured), semi-structured (bulleted notes), or fully structured (formatted meeting minutes).
- **The deck purpose.** What is this outline going to become? Sales follow-up, internal recap, recommendation deck, status update. Drives the framing.
- **Optional - Audience.** Drives the closing.

If the user only provides notes without a deck purpose, ask. The same conversation can support multiple decks (a sales follow-up vs. an internal status update vs. a recommendation memo) with very different framings.

## Workflow

### Step 1: Scan for SCR material

Read through the notes once. Identify:
- **Situation**: What is true today? (current state described in the conversation)
- **Complication**: What is changing or broken? (problems raised, opportunities mentioned)
- **Resolution**: What was discussed as next steps? (recommendations, decisions, action items)

Notes are usually rich in Situation and Complication content but thin on Resolution. If Resolution is missing entirely, the outline will reflect this. Flag it for the user.

### Step 2: Pull specific facts

From the notes, pull:
- Numbers (anything quantitative)
- Quotes (anyone said something specific that could anchor a slide)
- Named entities (companies, products, programs, people)
- Decisions or action items (anything explicitly stated as a next step)

These become the specifics that populate the action titles.

### Step 3: Determine slide count

Notes-driven decks tend to be tight. Default targets:
- Sales follow-up: 4 to 6 slides
- Internal recap: 5 to 8 slides
- Recommendation deck: 6 to 10 slides
- Discovery readout: 5 to 7 slides

Adjust if the notes are unusually rich or thin.

### Step 4: Write the action titles

One title per slide. Each must pass the five must-pass checks. Use specific numbers and quotes from the notes wherever they support the title.

For slides where the notes are thin, write a qualitative title and tag it as "[needs data]" so the user knows to fill in before building the full deck.

### Step 5: Internal title review

Score every title 0 to 100 against the five criteria. For any below 90, rewrite. Cap at two iterations (this skill is fast; if a title cannot reach 90 in two passes, the source material is the constraint and the user needs to know).

### Step 6: Internal storyline check

Read titles in order. Confirm SCR flow. If the storyline breaks, fix the sequence before showing output.

### Step 7: Output

```
GHOST DECK OUTLINE - [purpose] for [audience]
Source: [notes file or description]

Narrative (titles only):
[3-sentence summary of what the title sequence tells]

| # | Action Title | Section | Source Strength |
|---|---|---|---|
| 1 | ... | Situation | Strong (direct quote on p. 2) |
| 2 | ... | Situation | Moderate (general context) |
| 3 | ... | Complication | Strong (specific number cited) |
| 4 | ... | Complication | Thin [needs data] |
| 5 | ... | Resolution | Strong (action item from p. 4) |
| 6 | ... | Resolution | Moderate (recommendation discussed) |

Coverage assessment:
- Situation: well-covered / partial / missing
- Complication: well-covered / partial / missing
- Resolution: well-covered / partial / missing

Gaps to address before building full deck:
- [list of specific gaps with what would close them]

Recommended next step:
- If outline is sound: hand to mck-deck-builder for full content generation
- If outline has gaps: gather missing data first
- If outline reveals the notes do not support a deck: reconsider the deck idea
```

## When to flag a deck-worthiness problem

Sometimes the outline reveals that the notes do not actually contain a deck-worthy story. Common signals:

- **All Situation, no Complication.** Notes describe a current state but no problem or opportunity. The conversation was informational, not decisional. A deck is not the right output; a memo or email is.

- **All Complication, no Resolution.** Notes describe problems but no recommended next steps. The conversation surfaced issues but did not propose actions. The deck would have no ask.

- **No specifics.** Notes are entirely qualitative with no numbers, quotes, or named entities. The titles will all score 70 to 80 because they lack the specifics that drive 90+ scores. The deck would land as generic.

- **Conflicting threads.** Notes cover three or four unrelated topics. Cannot be one deck without artificially connecting unrelated points. Suggest splitting into multiple deliverables.

When any of these signals appear, surface them in the output. The user is better off knowing now than discovering it after committing to a full deck build.

## Style rules

Applied to titles:
- No em dashes
- No buzzwords: leverage, harness, transformative, synergy, paradigm, unlock, empower, foster, garner, multifaceted, nuanced, comprehensive, landscape, tapestry, interplay, pivotal, showcase, underscore, delve, intricate
- No hedging
- Active voice
- Specific numbers where the notes support them
- Consistent terminology with the source notes (use the same terms the conversation used)
- Under 15 words

## Handoff to other skills

After the outline is approved:
- **mck-deck-builder**: Hand off the approved titles to mck-deck-builder Step 7 (skip the structure-determination phase since it is already done) for full content generation
- **mck-action-title-reviewer**: Independent quality check on the titles
- **mck-storyline-reviewer**: Independent flow check on the sequence

The most common workflow is: mck-ghost-deck -> user fills gaps -> mck-deck-builder for full content -> mck-pptx-briefing-generator.

## Limits

This skill produces an outline only. It does not produce slide content, callouts, or speaker notes. For full deck generation from notes, route to mck-deck-builder. The skill also does not extract action items as a structured to-do list; for that, use the meeting-notes skill in the broader skill set.
