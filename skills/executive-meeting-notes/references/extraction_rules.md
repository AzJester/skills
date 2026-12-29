# Extraction Rules

The rules that govern what becomes a decision versus a discussion versus an open question, how to handle ambiguity, and how to flag gaps. Read this before extracting. The output template tells you the shape of the artifact; this file tells you how to populate it.

Every person, company and pursuit named in the examples is invented.

## Decision vs. discussion vs. open question

A statement becomes a **decision** only when both of these are true:

1. The outcome is clear (a course of action, a yes or no, a selection between options).
2. The decision-maker is identifiable (a named person with the authority to decide, or a named body acting through a vote or stated consensus).

If only one is true, it is not a decision. Common patterns and where they go:

| Pattern | Where it goes |
|---|---|
| "We decided to fund the pilot through Q3." | Section 5 (decision) |
| "Morgan approved the FY26 budget walk." | Section 5 (decision) |
| "The board voted 7 to 2 to authorize the LANTERN pursuit." | Section 5 (decision, with vote count and dissent) |
| "We should look into a partnership with Acme Modeling." | Section 9 (open question) or Section 6 if a named owner committed to investigate |
| "Maybe we sole-source through the SBIR vehicle." | Section 7 (discussion thread) and Section 9 if unresolved |
| "I'd be open to that if Dana supports it." | Section 8 (conditional commitment) |
| "Let's talk about that next week." | Section 9 (parked item) |

When in doubt, route the item to discussion (section 7) or open questions (section 9). Inflating an aspiration into a decision is a worse error than under-recording one.

## Action item rules

An action item must have:

1. A named owner (a single person, not "the team" or "we"). If the source identified a team without a name, move the item to section 9 with a note that ownership needs assignment.
2. A specific deliverable (a document, a meeting, a decision, an answer).
3. A due date or stated cadence. If the source did not specify, write "no due date stated" in the table and surface in section 14.

Action language is imperative and specific. Compress to one line. Examples:

- Good: "Dana to deliver the charter draft to Morgan by 14 May."
- Good: "Sam to schedule the LANTERN black hat for the week of 19 May."
- Bad: "Dana to follow up on the charter."
- Bad: "Team to investigate the new opportunity."

If a single discussion produced multiple actions, list each as a separate row. Do not bundle.

## Ambiguity handling

When the source is unclear about who said what, who owns what, or what was decided, the rule is: **extract what is clear, flag what is not, do not invent**.

Specific patterns:

**Speaker uncertain**. If the transcript labels a line "Speaker 3" and you cannot map it to a named attendee, write "speaker not identified" in the attribution and add an entry to section 14 noting the unmapped speaker and the line(s) attributed to them.

**Inaudible or cut**. Mark "[inaudible]" or "[cut]" in the discussion thread. Do not guess at the missing words. Note the gap in section 14 if the cut occurred during a decision or commitment.

**Two speakers said different things and the resolution is unclear**. Capture both positions in section 7 with named attribution, then add an entry to section 9 noting the unresolved conflict.

**A senior leader's intent is unclear**. Capture what they said verbatim in section 12. Do not paraphrase senior-leader statements where the wording carries weight.

**The transcript contradicts the AI summary**. The transcript wins. Capture from the transcript. Note in section 14 that the AI summary diverged.

## Dissent preservation

If a senior leader disagreed on the record, that goes in the record with attribution. Suppressed dissent surfaces later as a problem (the leader's later objection looks like a reversal rather than a continuation).

Format dissent as a discussion thread entry (section 7) with the dissenter named and their stated reasoning. If the dissent occurred during a vote or formal decision, also record it in section 5 alongside the decision.

If the dissenter explicitly asked for their objection to be noted in the record, capture the request verbatim in section 12 in addition to recording the dissent.

## Off-record and pre-meeting handling

If a speaker said "this is off the record," "before we start the formal meeting," "after this drops off the recording," or similar, treat that segment as context, not commitment.

Note in section 13 that an off-record exchange occurred and what topic it covered. Do not extract the substance into the record. The reader needs to know the conversation happened, not what was said.

If a senior leader made what would otherwise be a decision off-record, capture that the off-record exchange occurred in section 13 and add an entry to section 14 recommending the user verify the decision through an on-record channel.

## Verbatim quotation rules

Use verbatim quotation when the wording carries weight. Categories:

- Motion language and formal commitments
- Direction-setting statements from senior leaders
- Customer or partner commitments that could be cited later
- Statements that anchor a dissent or objection
- Anything the speaker explicitly asked to be recorded verbatim

Format: quotation marks, named attribution, timestamp if available. Voice rules from the `ai-fingerprint` skill do not apply to verbatim quotation. If a speaker used a banned word ("we should leverage our position to garner support"), that is what they said and it goes in verbatim. Do not edit the speaker into Shane's voice.

## Sensitive content handling

Some content does not belong in the extracted record regardless of what was said. Read `sensitive_content.md` for the categories and the flagging procedure. The short version: if the meeting touched classified material, ITAR/EAR-controlled technical data, attorney-client privileged segments, source selection sensitive information, or customer-confidential disclosures, flag it in section 14 and surface to the user. Do not amplify sensitive content into the artifact.

## Acronym and program code handling

Capture acronyms and program codes exactly as spoken or written. Do not expand them in section 5, 6, or 7. Add an acronym list to section 11 if the meeting used more than five program-specific terms, or note unfamiliar acronyms in section 14 with a recommendation to expand.

Examples that get captured exactly: NGC2, MGUE, IL5/IL6.

## Cadence and recurring meetings

If the meeting is part of a recurring cadence (weekly capture review, biweekly executive committee, monthly board), check whether prior meeting outputs are referenced in the source. Capture the references in section 11 even if the prior output is not provided.

If the same action item slipped from a prior meeting, flag it in section 6 with a "carry-over" note and surface in section 14 as a pattern worth attention.
