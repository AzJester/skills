# RACI and SIPOC Reference

Variant codes, the RACI validation rules the script enforces, SIPOC guidance, and the JSON schema.

## Contents
1. RACI variants and codes
2. Validation rules
3. SIPOC guidance
4. JSON spec (complete example)

---

## 1. RACI variants and codes

A cell holds one or more codes for a role on an activity. Multiple codes are allowed (a role can be both Accountable and Responsible, written `A,R` or `AR`).

**RACI** codes:
- **R** Responsible - performs the work.
- **A** Accountable - answerable for the outcome; exactly one per activity.
- **C** Consulted - gives two-way input.
- **I** Informed - kept updated one-way.

**RASCI** adds:
- **S** Support - assists the Responsible in doing the work (distinct from the doer).

**RACI-VS** adds:
- **V** Verify - checks the output against acceptance criteria.
- **S** Sign-off - authorizes release/closure. (In RACI-VS, S means Sign-off, not Support.)

Set the variant on the `raci` block; use only that variant's codes. Cell fill priority when several codes share a cell: A > R > V > S > C > I.

---

## 2. Validation rules

The script computes these per activity and per role, and marks each activity ok / warning / error.

**Per activity (errors):**
- **Accountable count != 1**: zero A means no owner; more than one A means split accountability. Both are errors. This is the core RACI discipline.
- **No Responsible (R count = 0)**: an activity with an owner but no doer.
- **No assignments at all**: the activity row is empty.

**Per activity (warnings):**
- **Too many Consulted** (C count > 4, configurable): consulting a crowd slows the activity; decide who truly needs two-way input.
- **RACI-VS only: more than one Sign-off (S)**: sign-off should be a single authorizing gate.

**Per role (warnings):**
- **Unused role**: a role column with no assignment anywhere; remove it or give it real work.
- **Accountability overload**: a role holds A on more than the overload threshold (default 60%) of activities; redistribute to avoid a bottleneck.

Severity: an activity is an **error** if it hits any error rule, a **warning** if only warning rules, otherwise **ok**. Fix errors before the matrix ships.

---

## 3. SIPOC guidance

Keep it high level. The purpose is to agree scope and boundaries, not to map every step.

- **Suppliers**: who provides the inputs (internal teams or external vendors).
- **Inputs**: the materials, data, or resources the process consumes.
- **Process**: 5 to 7 high-level steps from start to end. These often become the activities in the RACI.
- **Outputs**: what the process produces.
- **Customers**: who receives the outputs (internal or external).

Also capture the process `start` and `end` so scope is unambiguous. The build script renders the process steps as a left-to-right flow diagram.

Pair with RACI: SIPOC says what the process is and where it starts and stops; the RACI assigns ownership to each step. Expanding the SIPOC process steps into RACI activities keeps the two tables consistent.

---

## 4. JSON spec

A spec may include `sipoc`, `raci`, or both.

```json
{
  "meta": {
    "title": "Vendor onboarding",
    "owner": "Procurement Ops",
    "date": "2026-07-07"
  },
  "sipoc": {
    "process_name": "Vendor onboarding",
    "start": "Signed contract received",
    "end": "Vendor active in ERP and able to invoice",
    "suppliers": ["Sales", "Vendor", "Legal"],
    "inputs": ["Signed contract", "W-9 / tax forms", "Bank details"],
    "process": ["Intake request", "Validate documents", "Risk & compliance check", "Create vendor record", "Activate in ERP"],
    "outputs": ["Active vendor record", "Payment terms set"],
    "customers": ["Accounts Payable", "Requesting business unit"]
  },
  "raci": {
    "variant": "raci",
    "overload_threshold": 0.6,
    "roles": ["Procurement", "Finance", "Legal", "IT", "Business Unit"],
    "activities": [
      {"name": "Intake request", "priority": "High",
       "assignments": {"Procurement": "A,R", "Business Unit": "C", "Finance": "I"}},
      {"name": "Validate documents", "priority": "Medium",
       "assignments": {"Procurement": "R", "Finance": "A", "Legal": "C"}},
      {"name": "Risk & compliance check", "priority": "High",
       "assignments": {"Legal": "A,R", "Procurement": "C", "Finance": "I"}},
      {"name": "Create vendor record", "priority": "Medium",
       "assignments": {"Finance": "A", "IT": "R", "Procurement": "I"}},
      {"name": "Activate in ERP", "priority": "High",
       "assignments": {"IT": "A,R", "Finance": "C", "Business Unit": "I"}}
    ]
  }
}
```

Notes:
- `variant` is `raci` | `rasci` | `racivs`; use only that variant's codes.
- Cell values are codes as a string; separate multiple codes with a comma or run them together (`A,R` or `AR`). Invalid codes for the variant are ignored and noted.
- `overload_threshold` (0-1) sets when a role's Accountable share is flagged; default 0.6.
- Leave `assignments` sparse; unassigned role/activity pairs are blank.
- For a **template**, provide roles and activities with empty or partial assignments; validation still runs and shows what is missing.
- SIPOC `process` steps drive the flow diagram; keep to 5-7 for readability.
