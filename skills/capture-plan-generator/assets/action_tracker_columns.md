# Action Plan Tracker Column Specification

Layout for the XLSX action plan tracker. Single worksheet with one row per action. Capture managers use this for ongoing tracking through the capture phase.

## Header rows

- Row 1: "Capture Action Plan Tracker" (large font, bold, merged)
- Row 2: Opportunity ID, Customer, Capture Lead, Date
- Row 3: Capture phase status summary

Column headers in row 4. Data starts row 5.

## Columns

| Column | Description | Width |
|---|---|---|
| Action ID | Sequential identifier (A-001, A-002, etc.) | 10 |
| Action Description | Specific action description | 50 |
| Category | Customer engagement / Intelligence gathering / Internal positioning / Proposal preparation | 24 |
| Owner | Single person responsible | 20 |
| Target Date | Target completion date | 14 |
| Status | Not Started / In Progress / Complete / Blocked | 14 |
| Dependencies | Action IDs that must complete first | 20 |
| Output | What deliverable the action produces | 40 |
| Linked Gap or Hot Button | Reference to gap (G-NNN) or hot button (HB-NNN) the action addresses | 24 |
| Risk if Not Completed | What goes wrong if this action is not completed by target date | 40 |
| Last Updated | Date of last status update | 14 |
| Notes | Action notes, blockers, partial-progress observations | 40 |

## Validation rules

Drop-down validation where applicable:
- Category: Customer engagement / Intelligence gathering / Internal positioning / Proposal preparation
- Status: Not Started / In Progress / Complete / Blocked

## Conditional formatting

Status column:
- Not Started: light gray fill (D9D9D9)
- In Progress: yellow fill (FFEB9C)
- Complete: green fill (C6EFCE)
- Blocked: red fill (FFC7CE)

Target Date column:
- Past target date with status Not Started or In Progress: red text, bold (overdue)
- Within 7 days of target with status Not Started: orange text, bold (urgent)

## Header formatting

Row 1 title: 16pt bold.
Row 2 metadata: 11pt regular.
Row 4 column headers: bold, white text, dark blue fill (1F4E78).

## Filtering and sorting

Auto-filter enabled on header row. Capture managers typically:
- Filter to Status = In Progress or Blocked for current focus.
- Filter to Owner for individual accountability views.
- Sort by Target Date to see chronological priority.
- Filter to Category for category-specific reviews (e.g., all Customer engagement actions in one view).

## Summary section

Below the data rows, a summary block:

- Total actions: {{COUNT}}
- By status: Not Started / In Progress / Complete / Blocked
- By category: counts per category
- Overdue actions: count with red highlight if greater than zero
- Critical path actions: count of actions on the capture critical path

## Critical path identification

The skill identifies critical path actions: those whose completion is gating for downstream activity. Critical path actions are flagged in the Notes column. Common critical path actions:
- Customer engagement that validates a hot button (gates theme validation).
- Teaming agreement signature (gates capability gap remediation).
- Gap remediation completion (gates final go/no-go decision).
- Capture review completion (gates RFP-release readiness).

The capture lead reviews critical path status weekly during the active capture phase.

## Versioning

The action tracker is the most actively updated artifact in the capture plan package. Updates happen continuously as actions complete or status changes. Each weekly update should be saved as a new version (e.g., `<opportunity-id>_action_plan_v2.xlsx`) with the prior version archived for change tracking.

## Filename convention

`<opportunity-id>_action_plan.xlsx`
