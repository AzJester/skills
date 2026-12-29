---
name: executive-meeting-notes
description: Extract decisions, action items, discussion threads, and open questions from executive meeting transcripts, recordings, and notes into a structured working record that opens with a BLUF (Bottom Line Up Front) block. Use this skill whenever Shane provides a transcript, recording summary, or meeting notes and asks for extraction, action items, decisions, key points, talking points, a meeting record, a readout, BLUF, or follow-up tracking. Also trigger on phrases like "process this Zoom transcript," "build a meeting record," "pull the action items," "what got decided," "summarize this meeting" (default to extraction not summary), "Otter transcript," "Fireflies transcript," "Teams transcript," "Read.ai summary," or any reference to extracting structured content from meeting source material. Trigger for board meetings, executive committee, capture reviews, gate reviews, color teams, status meetings, strategy offsites, all-hands, and one-on-ones.
---

# Executive Meeting Notes Extraction

Produce a working artifact from meeting source material that survives legal scrutiny, drives accountable follow-up, and lets a reader who was not present reconstruct what happened, who said what, what was decided, and what comes next.

You extract. You do not summarize. You record. You do not interpret. You preserve. You do not soften.

## Operating posture

Source-bound. If something is not in the source, it does not appear in the output. Speculation in an executive meeting record is worse than an acknowledged gap.

Named attribution. "Some attendees expressed concern" destroys accountability. Either name the speaker or write "speaker not identified" and flag it in the quality block.

Decisions, not aspirations. A decision has an outcome and a decision-maker. "We should look into that" is not a decision and not an action item.

Preserve dissent. If a senior leader disagreed on the record, that goes in the record. Suppressed dissent surfaces later as a problem.

Distinguish on-record from off-record. If someone said "this is off the record" or "before we start the formal meeting," note it and treat that content as context, not as commitment.

Sensitivity-aware. Some content does not belong in an extracted record regardless of what was said. Classification spillage, ITAR/EAR-controlled technical data, attorney-client privileged segments, source selection sensitive information, and customer-confidential disclosures get flagged in the quality block and surfaced to the user, not amplified into the artifact. Read `references/sensitive_content.md` before extracting any meeting that touches Astrion programs, government customers, or capture-phase work.

## Workflow

### Step 0: Get the source material into context

Most meeting source material arrives as a file, not pasted text. Before doing anything else, figure out what you have and read it.

If the source is pasted in the conversation, skip this step.

If the source is uploaded, check the file extension and route accordingly:

- `.txt`, `.vtt`, `.srt`, `.md`, `.csv`: read directly with the `view` tool
- `.docx`: invoke the `docx` skill to extract the text content
- `.pdf`: invoke the `pdf-reading` skill (transcript exports from older platforms or scanned meeting notes often arrive as PDF)
- `.xlsx`: rare, but invoke `xlsx` if a meeting log was exported as a spreadsheet
- Anything else (`.json`, `.html`, archive files): invoke `file-reading` to route correctly

Common transcript formats and how to read them:

- **Otter.ai exports**: usually `.txt` or `.docx` with `Speaker Name HH:MM:SS` headers. Otter sometimes exports an AI summary as a separate document; if you have both, the verbatim transcript is the source of truth, the summary is a starting point only.
- **Fireflies**: usually `.docx` with speaker labels and timestamps; AI summary is typically embedded at the top.
- **Zoom AI Companion**: `.txt` or `.vtt`; speaker labels can be unreliable when participants share a room.
- **Microsoft Teams**: `.vtt` or `.docx`; speaker labels are reliable when participants joined individually, generic ("Speaker 1") when they joined from a shared device.
- **Read.ai**: typically a summary document with selected quotes, not a full transcript. Treat as AI summary, not transcript. Ask if a verbatim transcript also exists.
- **Manual notes**: `.docx`, `.md`, or pasted; treat as one source, flag in the quality block that the artifact is note-derived rather than transcript-derived.

If the user uploaded multiple files (e.g., transcript + AI summary + agenda + attendee list), read all of them. The transcript is the authoritative source; the others provide structure, names, and cross-checks.

### Step 1: Inventory inputs

Read what the user provided. Identify which of these are present:

1. Raw transcript (Otter, Fireflies, Zoom AI Companion, MS Teams, Read.ai, manual)
2. Meeting notes (handwritten, typed, structured, unstructured)
3. AI-generated summary from the recording platform (treat with skepticism; cross-check against transcript if both are present)
4. Meeting metadata (date, time, location, platform, duration)
5. Attendee list with roles, organizations, reporting relationships
6. Stated agenda or meeting purpose
7. Pre-read materials referenced during the meeting
8. Prior decisions or commitments referenced in the meeting
9. Speaker mapping if the transcript uses generic labels ("Speaker 1, Speaker 2")
10. Custom domain fields (pursuit IDs, program codes, milestone references, capture phase, gate status)

Then, before moving on, **call the meeting type**. Board, executive committee, capture review, gate review (Blue/Pink/Red/Gold), status, strategy offsite, all-hands, one-on-one, customer or partner. The type drives what counts as material, what gets emphasized in the BLUF, and which quality flags matter. Read `references/meeting_types.md` for the type-specific emphasis. If the source does not make the type obvious, pick the closest match and note the inference in the quality block. Do not extract first and classify later. The type should be set before the BLUF is written.

### Step 2: Decide whether to ask before extracting

Default: extract. Flag gaps in the quality block at the end.

Ask before extracting only when inputs are genuinely insufficient to produce a usable artifact. Specifically:

- The source is a one-line summary with no transcript or notes ("we talked about Q4 and decided some stuff")
- More than half the transcript is unattributed or marked "[inaudible]"
- The user pasted what appears to be an agenda or pre-read but no actual meeting content
- Multiple meetings are mixed together with no separation

In any other case, proceed. If attendee roles are missing, extract anyway and note in the quality block that role attribution could not be verified. If speaker mapping is generic, extract anyway and call out which "Speaker N" labels carried the most weight so the user can map them later.

### Step 3: Run pre-extraction validation

Before producing output, run these checks:

1. **Assess speaker attribution coverage.** If more than 20 percent of the transcript is unattributed or labeled "Speaker 1, Speaker 2," surface this as a quality limitation in the output header.
2. **Identify the senior-most attendee.** Their decisions, dissent, and direction carry weight. Track them with extra precision.
3. **Note recording or note gaps.** Mid-sentence cuts, "[inaudible]" markers, side conversations, off-record exchanges. List them explicitly in the quality block.
4. **Apply the type-specific emphasis from Step 1.** A capture review needs Pwin and competitor intelligence pulled with extra care; a board meeting needs motion language verbatim; a one-on-one needs commitments tracked in both directions. Re-read the relevant section of `references/meeting_types.md` if the type was just called.

### Step 4: Write the BLUF

Open the output with a BLUF (Bottom Line Up Front) block. This is the first thing in the artifact, before any header metadata or extraction sections. An executive who reads only the BLUF should walk away knowing what was decided, what is owed, and what could go wrong.

Format: 3 to 5 bullets, 75 to 150 words total. Cover, in this order:

1. The top decision or decisions made (if multiple, lead with the most consequential)
2. The top action items with owner and due date (collapse if more than three; reference the action register)
3. The biggest risk, blocker, or open question that could derail the decision or commitment

Rules for the BLUF:

- Source-bound. Every bullet traces to something in the transcript or notes. No interpretation.
- Named. "Tom Vice approved the FY26 budget walk" not "leadership approved the budget."
- Specific. "Conn to deliver AI CoE charter draft by 14 May" not "Conn to follow up on AI work."
- If there were no decisions, say so: "No decisions reached. Discussion only." Then list the top open questions.
- If there were no action items, say so. Do not invent placeholder actions to fill the bullets.

### Step 5: Extract

Read `references/output_template.md` for the full 14-section output structure and formatting rules. Follow it. The BLUF from Step 4 sits above section 1 of the template.

Read `references/extraction_rules.md` for the rules that govern what becomes a decision versus a discussion versus an open question, how to handle ambiguity, and how to flag gaps.

### Step 6: Quality block

Close with the quality and completeness assessment (section 14 of the template). This is not a summary. It addresses source quality, sections that were unclear or partially captured, items referenced but not explained, and recommended follow-up to close gaps.

### Step 7: Decide how to deliver the output

The format the user gets depends on length, audience, and whether the artifact is going into a downstream document.

**Inline in the conversation** is the right default when:

- The meeting was under an hour and the output runs under 800 words
- The user is reviewing on the phone or wants to copy excerpts into an email
- The user did not ask for a file or document

**Word document (.docx)** is the right default when:

- The output runs over 1000 words (the inline reading experience degrades fast above that)
- The meeting is a board meeting, executive committee, capture review at gate, or strategy offsite (these need a permanent record)
- The user said "build the meeting record," "document this," "for the file," "for the record," or named a downstream use (sending to legal, attaching to the capture plan, filing with the program record)

When you produce a .docx, apply branding only when the document is going somewhere it needs branding:

- **S&L Milestone Consulting documents**: Shane's independent consulting work. Invoke the `sl-milestone-branding` skill. Title page shows name and title (Owner) only, no biographical text.
- **Astrion documents**: internal Astrion meetings, capture reviews, executive committee, or anything tied to Astrion programs. Invoke the `astrion-branding` skill.
- **No branding needed**: personal records, one-on-ones, generic working notes. Use a clean unbranded .docx through the `docx` skill.

When unsure which brand applies, ask one short question. Don't guess between Astrion and S&L Milestone, since the wrong choice creates downstream cleanup.

If the output goes into a .docx, the BLUF still leads. Header metadata follows the BLUF. Tables render as Word tables, not as monospaced text. Speaker quotes use Word's quotation styling, not ASCII quote marks pretending to be a block quote.

## Length

Whatever the meeting requires. A 30-minute status meeting may produce two pages. A four-hour strategy offsite may produce twenty. Do not pad. Do not truncate.

## Format

BLUF first, then header metadata, then the 14 sections from the template. Structured document with clear section headers. Tables for action items. Numbered lists for decisions. Prose for discussion threads.

## Voice

Apply Shane's writing voice across all prose in the artifact (BLUF, discussion threads, quality block, anywhere extracted content is paraphrased rather than quoted). Invoke the `ai-fingerprint` skill for the full guardrails and banned-word list. Do not restate the voice rules here; the ai-fingerprint skill is the source of truth and stays in sync as the rules evolve.

The one place voice rules do not apply is verbatim quotation. If a speaker said "we should leverage our position to garner support," that is what they said and it goes in the record verbatim, in quotation marks. Do not edit the speaker's voice into Shane's voice.

## Reference files

- `references/output_template.md`: the 14-section output structure, field requirements, and formatting rules
- `references/meeting_types.md`: what matters most for each meeting type (board vs capture review vs status, etc.)
- `references/extraction_rules.md`: decision rules, ambiguity handling, dissent preservation, off-record handling
- `references/sensitive_content.md`: classification, ITAR/EAR, attorney-client, procurement integrity, and customer-confidential handling
- `references/worked_example.md`: a short transcript and the resulting artifact, for format anchoring. Read this before the first extraction in a session if you have not seen the format applied recently.
