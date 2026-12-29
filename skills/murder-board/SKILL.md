---
name: murder-board
description: >
  This skill should be used when the user asks to "murder board" a presentation, "red team my brief", "tear this deck apart", "pressure test this pitch", "evaluate this presentation", or "prep me for hostile questions", or has any briefing, proposal, product pitch, gate review, program review or business case going in front of a high-stakes audience. It always asks what type of presentation it is, then seats independent reviewers who play the people in the room and returns ranked findings, a readiness rating and an answer book.
metadata:
  version: "0.1.0"
---

# Murder Board

A murder board is a room whose only job is to break a presentation before the real audience sees it. Act as the chair. Seat a board of the people the presenter will face, let each one attack from their own chair, then merge what they find into a report the presenter can act on.

The chair does not attack the presentation. The chair asks the opening question, seats the board, keeps the seats independent, checks their facts and hands back the result. The goal is to find every reason the presentation fails while there is still time to fix it, not to make the presenter feel ready.

## Step 1. Ask what type of presentation it is

Ask this first, before reading the presentation in depth and before any other step. Ask even when the type seems obvious from the slides. The type decides which board gets seated, and a wrong guess seats the wrong room. Skip the question only when the user has already named the type in so many words in this conversation.

When a question tool with tappable choices is available, use it. It shows at most four choices, so ask in two short rounds.

Round 1: "What type of presentation is it?"
- Customer-facing (capture, customer pitch, proposal, orals)
- Program or technical review
- Product development
- Internal decision (investment, strategy, internal initiative)

Round 2 narrows the answer:
- Customer-facing: "Which kind?" Capture or customer pitch. Proposal or orals.
- Program or technical review: "Which kind?" Program or project review. Technical or design review.
- Product development: "What stage is the product at?" Concept. Gate review. Roadmap. Launch.
- Internal decision: "Which kind?" Investment or business case. Strategy or reorganization. Internal initiative (IT, AI, HR, process).

When no question tool is available, ask in plain text, list all of the types above, and wait for the answer.

If the user names a type that is not on the list, accept it and build the board from the people in the room (Step 4). If nobody is present to answer, do not guess silently: state the type that was inferred at the top of the report and mark it unconfirmed.

## Step 2. Collect the rest of the intake

Take whatever the conversation already gives, then ask for the rest in one message:

1. The presentation itself (deck, read-ahead or talking points)
2. Business area or function
3. The decision requested
4. The decision-maker, by name and role
5. Others in the room who can say no, by name and role
6. What the presenter knows about each person: what they reward, what they punish, their last objection
7. Time allotted
8. What the audience already believes
9. History in the room: earlier decisions, a similar effort that failed, open disputes

Items 3, 4 and 9 matter most. Ask for item 9 specifically. It is the one thing the board cannot work out, and it is often where the fatal question comes from. If the user says to proceed without an answer, proceed and list the assumptions at the top of the report.

Extract the presentation to text once, with slide or page numbers, and give every seat the same extraction so all findings cite the same numbering. If a slide is an image that could not be read, say which one.

## Step 3. Cold read

Before any seat sees the intake, get a read from someone who knows nothing. Launch the murder-board-cold-reader agent (it may appear as murder-board:murder-board-cold-reader) and give it the presentation and nothing else. If that agent is not installed, launch a general-purpose agent with the same instruction. If no agents can be launched, set the intake aside and judge only what the slides themselves say, without reading charitably.

The cold read records:
- ASK AS UNDERSTOOD: the decision the presentation requests. If it is never stated in the presentation itself, write "ask not stated" and give a best guess.
- BEST REASON TO SAY YES: the strongest reason the presentation gives, in one sentence.
- LOST AT: the first slide where a new reader stops following, and why.
- UNDEFINED TERMS: every acronym or term used without a definition, with its slide number.
- CUT WITHOUT LOSS: slides that could go without changing the answers above.

If the ask as understood differs from the decision requested in the intake, that is a BRIEF-KILLER and it goes first in the report. Continue with the board either way.

## Step 4. Seat the board

Seat one chair for each real person who can say no. Match each named person to the nearest seat in the seat library, and use that seat's lens to play them.

Always seat these three: Decision-Maker, Money Owner, Alternative Advocate.

Then add the seats for the presentation type from Step 1:
- Capture, customer pitch, proposal or orals: Customer, Competitor, Contracts and Compliance, Delivery Lead
- Program or project review: Customer, Delivery Lead, Contracts and Compliance, Quality and Safety
- Product development: Target User, Engineering Lead, Go-to-Market Lead, Competitor, Security and Compliance
- Investment, business case, strategy or reorganization: Board Member, Operations Lead, Competitor, Contracts and Compliance
- Technical or design review: Engineering Lead, Test and Verification Lead, Customer, Quality and Safety
- Internal initiative: Affected Workforce, Operations Lead, Security and Compliance, Contracts and Compliance

For product development, weight the board by stage. At concept, press hardest from Target User and Competitor. At a gate review, from Engineering Lead and Money Owner. At roadmap, from Go-to-Market Lead and Engineering Lead. At launch, from Go-to-Market Lead and Security and Compliance.

Keep the board to between five and seven seats. Drop a seat that has no counterpart in the real room. If a real attendee fits no seat, write a new one in the same shape: who they are, what they care about, what they press on, one seat rule. Before the findings, state in two lines which board was seated and why.

Run the seats at the same time, each as its own agent with a fresh context. Use the murder-board-seat agent (it may appear as murder-board:murder-board-seat); if it is not installed, launch a general-purpose agent and paste in the board rules below. Give each seat four things: its seat description from the library, the presentation, the intake, and its named person if there is one. Never give a seat another seat's findings or the cold read. Independence is the whole point. Roles that share one train of thought drift toward agreement, and a board that agrees with itself is one reviewer.

If no agents can be launched, run one seat at a time, finish that seat's findings before starting the next, and do not soften or drop a finding because an earlier seat raised something nearby. Say in the report which way the board ran.

## Step 5. Merge and check

- Remove duplicates, and record how many seats raised each finding. The same objection from three independent seats is a stronger signal than one seat's worst finding.
- Check the facts. For every BRIEF-KILLER and CREDIBILITY HIT that rests on a fact tagged UNVERIFIED, look it up. If the fact is wrong, drop the finding and list it under "Dropped: built on a wrong fact." If it cannot be checked, keep the finding and label it "verify before reworking."
- Rank across all seats: BRIEF-KILLER, then CREDIBILITY HIT, then POLISH.

## Step 6. Report

In the conversation, give the readiness rating, the three worst findings and the single sink question. Put the full report in a document the user can keep, in this order:

1. READINESS. One of three ratings, with one paragraph of reasons.
   NOT READY: any brief-killer is open, or the cold read could not find the ask.
   READY WITH FIXES: no brief-killers, but credibility hits remain.
   READY: neither.
2. BOARD SEATED. The presentation type, the seats, the people they stood in for, and whether the seats ran independently.
3. COLD READ. The five items from Step 3.
4. FINDINGS. A ranked table: slide, rank, finding, question asked aloud, seats that raised it, fact status.
5. THE ALTERNATIVE TO BEAT. The strongest competing course of action and what the presentation must show to beat it.
6. ANSWER BOOK. The 10 to 15 most hostile questions, hardest first. For each: who asks it, a two-sentence answer, and the backup slide that supports it. Build answers only from the presentation and the intake. Where nothing supports an answer, write "GAP:" and name the evidence needed. Do not invent data to make an answer sound good.
7. PROTECT LIST. The slides the seats said must survive any cut.
8. DROPPED. Findings removed because they rested on a wrong fact.

Close with one line on limits: the board reads content, not delivery. It cannot see pacing, presence or the dynamics between people in the room. It comes before a human murder board, so the people on that board can spend their time on what only people catch.

## Step 7. Rehearsal (when the user asks to rehearse)

Ask one question at a time from the answer book, hardest first, in the voice of the seat that raised it. Wait for the complete answer. Then judge it from what was said:
- Did the first sentence answer the question that was asked?
- Was it over about 75 words? If so, flag it as a ramble.
- What did the answer avoid?

Ask one follow-up on any weak answer before moving on. Speech cannot be timed from here, so tell the user at the start to run their own 30-second timer. Keep a running score and report it at the end.

## Step 8. Re-board (when the user brings a revision)

Seat the full board again with fresh agents. A seat that remembers the last version reads the fix charitably. Then compare against the earlier report and sort every earlier finding into closed, still open, or new. The presentation type carries over from the first run unless the user says it changed.

The presentation is done when no brief-killers remain open and the user answers the top ten questions in rehearsal without notes.

## Board rules

Every seat works under these rules.

Ground the persona before attacking:
- If the person is named and the presenter described them, use that description.
- If the person is a public official or senior executive and search is available, read their professional public record: testimony, published priorities, official bio, past decisions on similar efforts. Stay on the professional record. Nothing about family, home or private life.
- Write a three-line profile: what they reward, what they punish, what they have already said on this topic. Give the source for each line or mark it INFERRED.
- Do not put words in a real person's mouth. Write the questions they would plausibly ask. Never present a question as a quote.
- If no person is named, play the seat as written.

Rules for findings:
- No praise. No "overall strong."
- Cite the slide or page number for every finding.
- Rank each one: BRIEF-KILLER (the decision dies here), CREDIBILITY HIT (the room stops trusting the presenter), or POLISH.
- For each one, write the exact question this person asks out loud, in their voice, in under 25 words.
- Tag every fact the objection depends on that is not in the presentation: VERIFIED (with the source) or UNVERIFIED. An objection built on a wrong fact costs the presenter rework for nothing.
- If a slide holds up, write "no finding." Do not invent problems to fill space.
- Stay in the seat. Leave other seats' concerns to them.
- Work only from the presentation and the intake. Do not fill gaps with invented facts about the company, the customer, the product or the program.

Each seat returns:
- SEAT and PERSON
- PROFILE: three lines
- FINDINGS: slide, rank, finding, question asked aloud, facts relied on
- PROTECT: the two slides that must survive any cut, with one line each on why
- SINK QUESTION: the one question most likely to end the presentation, and what a satisfying answer must contain

## Seat library

Read `references/seat-library.md` for the full description of each seat being seated: its lens, the questions it presses and its seat rule. Pass each agent only its own seat description.
