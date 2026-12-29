# Owner Assignment Patterns

How to map a team responsibility list to the Owner column. Responsibility lists arrive in many formats; this reference covers the common ones.

## By volume (most common)

The team is structured around proposal volumes. The responsibility list names a lead per volume.

**Example responsibility list:**
> Volume I (Technical): Sarah Chen
> Volume II (Management): Marcus Williams
> Volume III (Past Performance): Priya Sharma
> Volume IV (Cost): David Okafor

**Mapping logic**: Owner = the volume lead for the row's Volume Assignment.

This is the most common pattern in mid-size and large proposals. Volume leads then assign sub-section authors during outline development; that secondary assignment lives in the Section and Page columns or in a separate writing assignment matrix.

## By domain

The team is structured around technical domains rather than volumes. Common in proposals where a single volume covers multiple distinct technical areas.

**Example responsibility list:**
> Systems Engineering: Sarah Chen
> Cybersecurity: Marcus Williams
> Logistics: Priya Sharma
> Program Management: David Okafor

**Mapping logic**: Read the row's verbatim text and the cross-referenced Section M language. Identify which domain the requirement falls under. Assign the corresponding lead.

Where a row spans multiple domains, assign the primary domain lead and add a Notes column entry: "Coordinate with [secondary lead] on [topic]."

## By section

The team is structured by RFP section. A specific lead owns Section L compliance, another owns Section M responsiveness, another owns Section C scope coverage.

**Example responsibility list:**
> Section L compliance: Sarah Chen
> Section M responsiveness: Marcus Williams
> Section C scope: Priya Sharma
> Section J attachments: David Okafor

**Mapping logic**: Owner = the section lead for the row's Source Section.

Less common as a primary structure; more common as a secondary review structure layered on top of volume assignments.

## By role

The team is structured by proposal role rather than content area.

**Example responsibility list:**
> Proposal Manager: Sarah Chen
> Solutions Architect: Marcus Williams
> Capture Lead: Priya Sharma
> Pricing Lead: David Okafor

**Mapping logic**: Less direct. Map by the type of work the row demands:
- Process and compliance items → Proposal Manager
- Technical solution descriptions → Solutions Architect
- Strength callouts and discriminators → Capture Lead
- Cost narrative items → Pricing Lead

This pattern works for small proposals (3-5 person teams) where everyone wears multiple hats.

## Hybrid patterns

Most real teams combine these. A common hybrid:
- Volume leads own primary writing.
- Domain leads contribute to specific sections within volumes.
- The proposal manager reviews compliance across all rows.

When the responsibility list is hybrid, primary ownership goes in the Owner column. Secondary contributors get noted in the Notes column.

## When the responsibility list is missing or ambiguous

Ask the user. Do not guess.

If the user provides a partial list ("Sarah owns Volume I, we have not assigned Volumes II-IV yet"):
- Populate Owner for Volume I rows.
- Mark other Volume rows as `UNASSIGNED - Pending team confirmation`.
- Note in the matrix's analysis section that owner assignments are partial.

If the user provides a list with missing roles ("we need to find a cost lead"):
- Populate the rows you can.
- Mark the affected rows as `UNASSIGNED - [role] role open`.

## What not to do

- Do not assign owners by guessing role-to-section mappings without confirmation.
- Do not assign multiple owners to a single row in the Owner column. The Owner column is single-name. Use the Notes column for secondary contributors.
- Do not assign a row to "Team" or "All." Every row needs an accountable individual.
- Do not assign rows to the user themselves unless they have stated they are taking ownership of those rows.

## Updating owners after kickoff

The Owner column is a working column. After kickoff, owners may change for many reasons: someone leaves the company, a key SME becomes available, a volume reorganizes. The matrix should be updated whenever this happens. The skill is run once at kickoff to populate the column; the proposal manager maintains it from there.
