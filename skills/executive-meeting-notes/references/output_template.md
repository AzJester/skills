# Output Template

The 14-section structure for an executive meeting record. The BLUF block from Step 4 of the workflow sits above section 1 and is not numbered.

## Field requirements

Every section has a heading. If a section has no content, keep the heading and write "None recorded" or "Not applicable" beneath it. Do not delete sections. The reader needs to know the section was considered, not skipped.

Tables for action items, attendees, and decisions. Numbered lists for sequenced items. Prose for discussion threads. Verbatim quotes use quotation marks with attribution.

## The 14 sections

### 1. Header metadata

A compact block, not prose. Fields:

- **Meeting title or subject**
- **Meeting type** (board, executive committee, capture review, gate review, status, strategy offsite, all-hands, one-on-one, customer, partner)
- **Date and time** (with time zone)
- **Location or platform** (room, Zoom, Teams, Webex, hybrid)
- **Duration**
- **Recorded** (yes or no, and where the recording lives if known)
- **Source materials** (transcript platform, AI summary, manual notes, agenda, pre-reads)
- **Prepared by** (the person who produced the artifact, not Claude)

### 2. Attendees

A table with three columns: Name, Role and organization, Attendance status (present, partial, joined late, dropped early, dialed in, observer). If the source identifies the senior-most attendee or the meeting chair, mark them.

If speaker labels are generic (Speaker 1, Speaker 2), list what is known and flag the gap in section 14.

### 3. Stated agenda or purpose

What the meeting was called to accomplish. If no agenda was stated, write "No agenda stated. Topics covered are listed in section 4."

### 4. Topics covered

A simple ordered list of the topics actually discussed, in the order they came up. This is the table of contents for sections 5 through 9. Keep each item to one line.

### 5. Decisions

The most important section. A table or numbered list with these fields per decision:

- **Decision** (what was decided, in one sentence)
- **Decision-maker** (named person or named body)
- **Vote or consensus** (if applicable: motion language verbatim, vote count, dissent recorded)
- **Effective date** (when the decision takes effect, if stated)
- **Source reference** (transcript timestamp or note location)

A decision has an outcome and a decision-maker. "We should look at that next quarter" is not a decision. If there were no decisions, write "No decisions reached. Discussion only." Do not pad.

### 6. Action items

A table with these columns: Action, Owner, Due date, Source reference, Status (open by default).

Rules:

- Every action has a named owner. "Team to follow up" is not an action item; either name the person or move it to section 9 as an open question.
- Every action has a due date or a stated cadence. If the meeting did not specify, write "no due date stated" and surface the gap in section 14.
- Action language is imperative and specific. "Dana to deliver the charter draft to Morgan by 14 May" not "charter follow-up."

### 7. Discussion threads

Prose, organized by topic from section 4. Each thread covers what was raised, who said what, where the conversation went, and how it ended (decided, deferred, parked, escalated).

This section preserves dissent, side comments that mattered, and the back-and-forth that the BLUF and decisions sections compress out. Use named attribution. Use verbatim quotes for the lines that carry weight.

If a topic was raised and dropped without resolution, say so. The reader needs to know whether the silence was agreement, deferral, or avoidance.

### 8. Commitments and dependencies

Statements of intent that are not action items but that the record needs to capture. A senior leader saying "we will fund this in FY27 if the Phase 1 results hold" is a conditional commitment, not an action. A cross-functional dependency surfaced during the meeting belongs here too.

Format: short prose paragraphs or a bulleted list, with named attribution and any conditions.

### 9. Open questions and parked items

Questions raised but not answered. Items explicitly parked for a later meeting. Issues surfaced but deferred. Each entry names the person who raised it (if known), states the question, and notes any commitment to revisit.

### 10. Risks, blockers, and concerns raised

Anything that could derail a decision or commitment, in the speakers' own framing. Include the named source. Distinguish between risks the group accepted, risks assigned for mitigation (those go to section 6 as actions), and risks left unresolved.

### 11. References to prior decisions, prior meetings, or pre-read materials

The chain of context. If the meeting referenced "the decision we made in March" or "the memo from last week," capture the reference so a future reader can find the upstream artifact. Include document names, dates, or meeting names exactly as cited.

### 12. Verbatim quotations of consequence

Lines that carry legal, contractual, or strategic weight, preserved verbatim with attribution and timestamp. Examples: motion language, formal commitments, on-the-record statements that could be cited later, statements made under attorney-client privilege that the user needs to flag (but see section 14 and the sensitive content rules).

If there are none, write "None recorded."

### 13. Off-record exchanges noted

Exchanges that the meeting explicitly designated as off-record or pre-meeting (before formal start, after formal close, hallway-style asides captured in the transcript). Note that the content occurred and what topic it covered. Do not extract the substance into the record. The reader needs to know the conversation happened, not what was said.

If the source contains nothing off-record, write "None noted."

### 14. Quality and completeness assessment

Not a summary. A working assessment of the artifact itself. Cover:

- **Source quality**: transcript fidelity, attribution coverage, gaps, inaudible markers, mid-sentence cuts
- **Speaker attribution coverage**: percentage attributed, which generic labels carried weight, what mapping is needed
- **Sections that were unclear or partially captured**
- **Items referenced but not explained** (acronyms, program codes, prior decisions cited but not described)
- **Sensitivity flags** (classification, ITAR/EAR, attorney-client, procurement integrity, customer-confidential; see `sensitive_content.md`)
- **Recommended follow-up to close gaps** (who to ask, what to look up, what to verify)

This section is what makes the artifact survive scrutiny. Do not skip it. Do not soften it.

## Formatting rules

- Headers in standard markdown when delivered inline; in Word styles when delivered as .docx
- Tables for sections 2, 5, 6 (and 8 if list form is awkward)
- Verbatim quotes in quotation marks with named attribution and timestamp where available
- Timestamps formatted as `[HH:MM:SS]` if the source provides them
- No ASCII art, no monospaced "boxes," no decorative dividers
- No emoji, no symbol bullets beyond standard markdown
