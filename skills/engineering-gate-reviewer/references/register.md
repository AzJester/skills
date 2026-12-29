# The findings register

One file follows the product from the first gate to the last. It is a CSV, so it opens in Excel and can be uploaded to any chat. Start from `assets/register-template.csv`.

At each gate: load the last register, give every open item a status, add the new findings and hand the whole file back. Closed items stay in it. Never delete a row.

## Columns

| Column | What goes in it |
| --- | --- |
| ID | Gate and number, such as `PDR-004`. It never changes and is never reused |
| Gate | Where the item was raised: SRR, PDR, CDR, TRR, PRR, Sustainment or Drift |
| Date | When it was raised |
| Specialist | Which reviewer raised it: Software, Hardware, AI model, Embedded AI, LLM and agents. Use General for anything else |
| Severity | Major, Minor or Editorial |
| Item | What is wrong, in one sentence |
| Where | Page, section, line, drawing, file or test ID. For something missing, where it should have been |
| Closure criterion | What will be true when this is done |
| Disposition | The team's answer: Accept, Defer or Reject. Blank until they answer |
| Owner | One person, by name |
| Due | A date |
| Revisit gate | For deferred items. Keep the history: `CDR > TRR` means deferred twice |
| Status | Open or Closed |
| Evidence | For closed items: the document, test or measurement that shows it |
| Signed by | Who confirmed the closure, accepted the deferral or agreed to the rejection. Never the owner |
| Notes | Reasons: why it was rejected, why the severity changed, why the date moved |

Extra columns are fine and are left alone.

## Rules for carrying items forward

1. **Nothing disappears.** Every ID in the last register is in this one.
2. **The reviewer sets severity.** The team can argue it. Changing it takes a reason in Notes.
3. **The closure criterion does not move** without a reason in Notes. Easing the criterion is the quiet way to close an item that is not done.
4. **Closed means shown and signed.** Evidence that someone could go and look at, confirmed by someone other than the owner. "Fixed" is not evidence.
5. **Rejecting is allowed, and so is accepting the risk.** Rejecting takes a written reason and a signature. Accepting the risk closes the item, with the signed acceptance as its evidence.
6. **Deferring takes a named later gate.** A deferred Major also needs the gate owner's signature.
7. **Three deferrals is a decision nobody made.** Fix it, accept the risk by name or reject it with a reason.

## Checking it by script

```
python scripts/register_check.py register.csv --gate CDR --previous register-pdr.csv
```

It lists problems and the best decision the open items support. Add `--closeout` once the team has answered, so that new items must have owners and dates too. Add `--decision "conditional"` to test the decision you plan to give.

It checks the bookkeeping. It cannot tell whether evidence is any good. That is still your job.

## Checking it by hand

Use this when you cannot run code.

- [ ] Count the open items in the last register. Find each one here, by ID
- [ ] Every carried item that is still open has a disposition, an owner and a due date that has not passed
- [ ] Every item closed since the last gate has evidence you could go and look at, and a signature that is not the owner's
- [ ] No severity or closure criterion changed without a reason in Notes
- [ ] Every item deferred to this gate is closed, or is back in front of the gate owner
- [ ] Nothing has been deferred three times
- [ ] If any Major is open and has not been signed over to a later gate, the decision is Conditional at best
