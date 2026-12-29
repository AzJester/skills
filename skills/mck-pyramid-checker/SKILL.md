---
name: mck-pyramid-checker
description: Audit any prose document, memo, executive summary, or one-pager against Pyramid Principle and Barbara Minto standards. Use this skill whenever the user asks to "check this against Pyramid Principle," "audit my memo for executive structure," "is this written like a McKinsey document," "review this for SCR structure," "check my one-pager logic," "edit this to land for executives," or anything similar involving structural review of business prose. Also trigger when the user shares a memo, briefing note, executive email, or one-pager and asks if it lands for a senior audience. This skill is broader than the deck-specific reviewers - it works on any business writing where a clear answer-first, evidence-supported structure is required. It tests whether the document leads with the answer, supports it with grouped arguments, follows Situation, Complication, Resolution, and avoids buzzwords, hedging, and structural flaws.
---

# Pyramid Principle Checker

Audits prose documents against the Pyramid Principle. Works on memos, executive summaries, one-pagers, briefing notes, board emails, decision papers, and any other business writing where the audience is senior, time-constrained, and reading for a decision. Tests the same structural standards the deck-specific skills enforce, applied to flowing text rather than slides.

This skill is the general-purpose complement to the mck-deck-builder pipeline. The deck pipeline checks slide titles and bullets. This skill checks paragraphs, sentences, and section flow.

## Operating principles

1. **Answer first.** The first sentence (and ideally the first paragraph) must state the conclusion. If the reader stops after one paragraph, they know what the document recommends and why.

2. **Evidence supports the answer in groups.** Below the answer, a small set (typically two to four) of major arguments. Below each argument, the specific evidence proving it. The hierarchy is non-negotiable.

3. **SCR governs the macro arc.** Even in flowing prose, the macro structure follows Situation, Complication, Resolution. Memos that buried the recommendation past page two have failed.

4. **Every claim is grounded.** Specific data, specific quotes, specific observations. Vague phrases ("the team has been working on this") signal weak content.

5. **Sentence-level discipline applies.** Active voice, short sentences where possible, no buzzwords, no hedging, no em dashes, consistent terminology.

## Required inputs

- **The document.** Memo, summary, one-pager, email, briefing note. Pasted in or attached.
- **Optional - Audience.** CEO, board, regulator, sales prospect. Shifts the bar for "executive cares."
- **Optional - The question the document is supposed to answer.** Drives the answer-first check.

If the document is over five pages, ask whether the user wants a full audit or just the first two pages plus the closing. Pyramid Principle audits are most useful on documents an executive would actually read in five to ten minutes.

## The Pyramid Principle in prose

The Pyramid Principle from Barbara Minto requires:

**The top: one answer.** A single conclusion that captures the document's point. In a memo, this is the lead sentence or the first paragraph. In an executive summary, this is the headline.

**Level two: two to four supporting arguments.** Each argument is a complete claim, grouped logically. The arguments together cover the case for the answer. They do not overlap (MECE: mutually exclusive, collectively exhaustive).

**Level three: evidence for each argument.** Specific data, observations, examples, or analysis. Each piece of evidence demonstrates one of the level-two arguments.

The structure is recursive: each level-two argument can itself be the top of a smaller pyramid, with its own supporting arguments and evidence below.

The tests for valid pyramid structure:
- **Answer first.** Top of the pyramid is at the start, not the end.
- **MECE grouping.** Level-two arguments do not overlap and together cover the answer.
- **Evidence proves arguments.** Level-three content supports level two, not the other way around.
- **No orphan content.** Every piece of content connects upward to a parent argument.

## Workflow

### Step 1: Map the document to a pyramid

Read the full document. Extract:
- **Top**: The one-sentence answer the document delivers (whether or not it appears in the lead position).
- **Level two**: The major arguments that support the answer.
- **Level three**: The specific evidence supporting each argument.

If the document does not have a clear top, that is the first failure. Note it.

### Step 2: Test the structure

Run these tests:

**Answer-first test.** Is the top of the pyramid in the first paragraph (memo) or first section (longer document)? If the answer appears only in the conclusion, score the document as failing this test.

**MECE test.** Are the level-two arguments non-overlapping and collectively complete? If two arguments say the same thing in different words, mark as overlap. If a critical argument is missing, mark as gap.

**Evidence-proves-argument test.** Does each piece of evidence actually support the argument it is grouped under? Or is it loosely related but not proving? Flag bullets and paragraphs that relate without proving.

**SCR test.** Does the macro arc follow Situation -> Complication -> Resolution? If the document opens with Resolution and never establishes Complication, the recommendation lacks justification.

**Closing test.** Does the closing reinforce the answer and name the decision required? Generic closings ("happy to discuss") fail this test.

### Step 3: Sentence and paragraph audit

Pass through the document looking for:

- **Buzzwords**: leverage, harness, transformative, synergy, paradigm, unlock, empower, foster, garner, multifaceted, nuanced, comprehensive, landscape, tapestry, interplay, pivotal, showcase, underscore, delve, intricate. Flag every instance with a suggested replacement.

- **Em dashes**: Flag every instance. Suggest commas, colons, periods, or semicolons.

- **Hedging**: "perhaps," "potentially," "may," "could be argued," "it seems," "arguably." Flag every instance. In most cases, the hedge can be cut without changing meaning.

- **Passive voice**: Flag passive constructions where the active form would be stronger ("a 23% decline was observed" -> "revenue fell 23%").

- **Inconsistent terminology**: If the document uses two terms for the same thing (procurement / sourcing, customer / client / user), flag and suggest one canonical term.

- **Vague claims**: "The team has been working on this," "significant progress has been made," "various stakeholders have been engaged." Flag and ask for specifics.

### Step 4: Output the audit

```
PYRAMID STRUCTURE

Top (answer): "[the one-sentence answer]"
Position in document: First paragraph / Buried in middle / Conclusion only / Missing

Level two (arguments):
1. [Argument 1]
2. [Argument 2]
3. [Argument 3]

MECE check: PASS / FAIL [with notes on overlaps or gaps]

Evidence: For each argument, list the specific evidence supporting it

SCR ALIGNMENT
Situation: [paragraphs covering current state]
Complication: [paragraphs covering the problem or change]
Resolution: [paragraphs covering the recommendation]

Verdict: ALIGNED / IMBALANCED / WRONG ARC

SENTENCE-LEVEL ISSUES

Buzzwords found: [count and specific instances]
Em dashes found: [count and locations]
Hedging found: [count and instances]
Passive voice (where active would be stronger): [count and instances]
Inconsistent terminology: [pairs of terms used for the same thing]
Vague claims: [list with specific instances]

OVERALL VERDICT: PASS / REVISE

If REVISE, top three priorities:
1. [Most important fix]
2. [Second]
3. [Third]
```

### Step 5: Optional rewrite

If the user asks for a rewrite, produce one that:
- Moves the answer to the first paragraph
- Restructures into MECE arguments
- Cuts buzzwords, em dashes, hedging, passive voice
- Replaces vague claims with specific ones (or flags them as needing data)
- Names the decision required in the closing

Do not invent facts. If the original lacked specificity, the rewrite will reflect that.

## What this skill is and is not for

**Use it on:**
- Executive memos
- One-pagers
- Briefing notes
- Board emails
- Decision papers
- Executive summaries (standalone, not deck cover)
- Strategy documents
- Investment recommendations
- Internal proposals to senior leaders

**Do not use it on:**
- Marketing copy (different rules apply)
- Technical specifications (precision matters more than narrative arc)
- Code documentation (structure follows the code)
- Creative writing (the rules suppress voice)
- Casual emails (Pyramid Principle is overkill)
- Legal documents (legal structure governs)

## Common failures

**The buried answer.** Recommendation appears in the final paragraph after pages of context. The reader stopped reading three paragraphs in.

**The unsupported recommendation.** Answer is stated up front but the supporting arguments are missing or weak. Reads as assertion, not analysis.

**The overlapping arguments.** Level two has three arguments but two of them say the same thing. Adds page weight, weakens the structure.

**The wandering middle.** Three or four paragraphs of background that do not connect to either the problem or the recommendation. Cut.

**The closing without an ask.** Document ends with "I look forward to your thoughts." No decision required, no timeline, no specific next step. Reads as a status update.

**The buzzword cascade.** Document opens with "leveraging our transformative platform to unlock synergies" and never recovers. Flag every instance.

## Style rules

Applied to all rewrite suggestions and to the audit output itself:
- No em dashes
- No buzzwords (full list above)
- No hedging
- Active voice
- Specific over general
- Consistent terminology
- Vary sentence length

## Limits

This skill audits structure and language. It does not audit:
- Factual accuracy (the user verifies claims against source data)
- Strategic correctness (the user judges whether the answer is right)
- Audience appropriateness (the user judges whether this lands for this specific reader)
