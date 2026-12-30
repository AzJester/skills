# Writing the policy

`assets/policy-template.md` is a full draft. Cut it down to this company. A short policy people follow beats a long one they do not.

## Turning a rule into a clause

Work rule by rule, before writing anything:

1. **What does it make somebody do or stop doing?** If the answer is nothing, it does not belong in the policy.
2. **Who?** Everyone, or the few who buy, build, hire or run security. Most rules reach only a few people.
3. **At what moment?** Pasting, sending, hiring, buying, reporting. Write the clause for that moment.
4. **How would anyone know it was followed?** If nobody could tell, rewrite it.

Example. DFARS 252.204-7012 says a cloud provider handling covered defense information must meet security equal to the FedRAMP Moderate baseline. For everyone that becomes: never put CUI into an AI tool unless the approved list says that tool is cleared for CUI. For the policy owner it becomes: the list shows how each tool was cleared. The clause number, the baseline and the legal history stay in the Sources table.

## Format

The checker reads this layout, so keep it:

- Clauses look like `**3.2** Everyone. The rule in one to three short sentences. [Source: DFARS-7012]`
- The first word or two is who it is for: Everyone, Managers, HR, IT, Builders, Buyers, Security, Policy owner.
- Source is a rule ID from the Sources table, or `Company choice`, or both. Company choice is honest. It tells the reader that nobody outside required this, so it can change. Cite a rule only if it says what the clause says. Illinois makes an employer give notice. It does not say a person has to decide, so that clause is a company choice.
- `[No slide: reason]` on an Everyone clause means the training skips it on purpose.
- The Sources table has ID, Rule, Status, Link and Checked. For the company's own files, Link can be `Internal: where to find it`.
- Checked is the date somebody last read the rule. If you saw only part of it, such as a search result from the issuer's own site, write `2026-12-29 excerpt`. For the company's own papers that nobody has opened, write `Not read`.
- Change the version number every time a clause changes.

## Working from a policy that already exists

People have slides, emails and contracts that point at the old numbers, so change as few as you can.

- Same meaning, better words: keep the number.
- A new rule: next free number in the section where people would look for it. Do not shuffle the others to match the template's order.
- A rule that should go: keep the number and write `**3.2** Retired December 29, 2026. See 3.4.` The checker skips it, and complains if a slide still teaches it.
- An old clause with no source: find the rule, or mark it Company choice and tell the owner nobody outside requires it.
- An old clause that cites a dead rule, such as Executive Order 14110: take the citation out and say so.

## What goes wrong

- **Banning AI.** People use it anyway, on their phones, where nobody can see.
- **Naming tools in the policy.** The list changes monthly. Point to the list.
- **Rules nobody can follow.** "Use AI responsibly" tells people nothing. Say what to do.
- **"Restricted" with no owner.** Somebody has to answer when a person asks what kind of information this is. If there is no name, that is the first gap to report.
- **No way to ask for a tool.** Without one, the approved list becomes the list people go around.
- **Promises the company has not made.** Monitoring, discipline and "nobody is punished" need leadership, HR and counsel to agree first. Leave them out, in brackets, and ask. That goes for the slides and the speaker notes too.
- **A draft rule written up as law.** If a source is a draft, proposed or suspended, the clause has to stand as a company choice or be softened to should.
- **Writing for the last headline.** Tie each clause to work people do here.

## Before it goes out

Counsel reads every clause that cites a law. HR reads section 5 and anything about discipline. Security confirms the reporting contact works, at night too. The policy owner approves it by name and date. Until then it says draft.
