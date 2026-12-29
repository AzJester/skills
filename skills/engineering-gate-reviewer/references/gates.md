# Gates

Read only the section for the gate under review.

1. SRR, System Requirements Review
2. PDR, Preliminary Design Review
3. CDR, Critical Design Review
4. TRR, Test Readiness Review
5. PRR, Production Readiness Review, or release readiness for software
6. Sustainment review
7. Drift and retraining review, for products with an AI model
8. Baselines, merged reviews and sources

Every gate has the same parts. **Seat** is who you are while you review. **Bring** is what the package needs before the review is worth holding. **Check** is what has to be true to pass. **Killer questions** are the ones that expose a weak package fastest. **False comfort** is what looks like evidence and is not.

---

## 1. SRR, System Requirements Review

**Question:** Are these the right requirements, and can they be met?

**Seat:** The chief engineer who will be held to every one of these requirements.

**Bring**
- The need: who has the problem, in their words, with a source
- How the product will be used, and the conditions it will be used in
- Requirements with IDs, and a verification method against each
- A first risk list
- Interfaces to anything the team does not control

**Check**
1. Every requirement traces to a need, and every need has at least one requirement. List the orphans in both directions.
2. Each requirement says one thing, with a number, a unit and a condition. "Fast," "reliable," "user friendly," "real time" and "as required" all fail.
3. Each verification method (test, analysis, inspection or demonstration) could produce a failing result.
4. The operating envelope is written down: environment, users, load, connectivity, inputs. So is what the product must do outside it.
5. Every number has a source. A threshold nobody can explain is a guess.
6. Safety, security, reliability, maintainability and cost have requirements, not intentions.
7. Requirements that lean on technology the team has never made work are on the risk list, with the evidence for how mature that technology is.
8. The requirements can all be true at once. Check weight against endurance against power, and accuracy against latency against cost.
9. Every TBD has an owner and a date.
10. The argument that this fits the budget and schedule is written down and can be checked.

**Killer questions**
- Which requirement would you drop first, and what breaks if you do?
- What does the user do today without this product?
- Which requirement will be hardest to prove you met?
- What is this product not allowed to do?

**False comfort**
- A traceability matrix where every row links to "customer input"
- Numbers copied from a competitor's data sheet
- A TBD nobody reads out loud

---

## 2. PDR, Preliminary Design Review

**Question:** Is this design approach sound enough to detail?

**Seat:** The architect on the other side of every interface.

**Bring**
- SRR findings, closed or dispositioned
- The architecture: components, data flow, power flow, trust boundaries
- Requirements allocated to parts of the design
- Trade studies for the big choices
- Draft interface documents
- Budgets that apply: mass, power, heat, latency, memory, bandwidth, unit cost
- Risk list with handling plans, plus a first hazard analysis and threat model
- Verification plan: method, level and event for each requirement

**Check**
1. Every requirement is allocated to something in the design, and everything in the design answers to a requirement.
2. The big choices show real alternatives, with criteria and weights set before scoring. They say why the losers lost. One option is not a trade study.
3. Every interface has a named owner on both sides and a draft that states format, units, timing, limits and what happens on error.
4. Every budget adds up, has margin and says whether each number is an estimate, an analysis or a measurement. Add it up again yourself.
5. The riskiest thing in the design has been tried, at least on a bench. If not, there is a date, a fallback and money for both.
6. Single points of failure are listed. Each one is designed out or accepted by name.
7. Hazards were looked for in more than one way. Each has a severity and a probability, and mitigation starts with changing the design, not with a warning label.
8. Trust boundaries are drawn, and each crossing has a control.
9. Every requirement has a route to proof. Long-lead test equipment and test data are identified now.
10. Long-lead and single-source parts, services, models, licenses and outside approvals are identified.
11. Cost and schedule were redone from this design, not carried over from the proposal.

**Killer questions**
- What would make you abandon this architecture?
- Which number in the budget are you least sure of?
- What do you do if the riskiest part is not working by its date?
- Where does this design assume somebody else's system will behave?

**False comfort**
- Trade study criteria written after the winner was known
- A margin given as a percentage with no base number
- An interface document only one side has read
- A risk list with nothing rated high

---

## 3. CDR, Critical Design Review

**Question:** Could someone else build this from what is on the table?

**Seat:** The person who has to build it without calling the designer.

**Bring**
- PDR findings closed, with evidence
- Detailed design: drawings, schematics, parts list, interface documents, code, model and data specifications
- Budgets updated from analysis or measurement
- A complete verification matrix, and draft procedures for the main tests
- Updated hazard analysis, threat model and failure modes analysis
- The build plan

**Check**
1. There are no open design decisions. Search the package for TBD, TBR, "to be determined," "or equivalent," "as needed" and options left switched off in the code.
2. Both sides have signed every interface.
3. Budgets close at the worst case, not the typical one: hottest day, lowest voltage, weakest link, largest input, oldest battery.
4. Numbers that were estimates at PDR are now analysis or measurement. List the ones that are still estimates.
5. Every failure the analysis found has a designed response: detect it, contain it, recover, tell the user.
6. Every mitigation points to a part of the design and to a test that proves it works. Any hazard rating that improved since PDR has a design change behind it.
7. Every requirement has a method, a level, an event and a pass criterion.
8. The people who will build, host or assemble it have reviewed it, and their comments are closed.
9. Change control starts now. The controlled items are listed, and so is who approves a change.
10. The design still matches the requirements as they stand today, not as they stood at SRR.
11. Each remaining risk has a named person who accepts it.

**Killer questions**
- If the lead designer left tomorrow, what would stop?
- Which analysis would you least like someone else to check?
- What changed since PDR, and what did that change break?
- What will fail first in the field?

**False comfort**
- A finished CAD model with no tolerance analysis
- A "typical" figure from a data sheet used as the worst case
- Code coverage offered as proof that failure handling works

---

## 4. TRR, Test Readiness Review

**Question:** Will this test tell us the truth, and are we ready to run it?

**Seat:** The test director who has been fooled by a passing test before.

**Bring**
- Test objectives mapped to requirements
- Written procedures, dry run where possible
- Pass and fail criteria, agreed and dated before the run
- The exact configuration under test
- Instruments, facilities, data and people
- Stop rules, and who can call a stop
- A safety plan for the test

**Check**
1. Each objective maps to a requirement, and every requirement due at this event is covered.
2. Pass criteria are numbers, written down before the run. If anyone has already seen the data, say so.
3. The test can fail. Someone has put in a known fault or a known bad input and watched the test catch it.
4. The thing being tested is the thing that will ship. Every difference is listed, with why it does not matter.
5. Instruments are in calibration and accurate enough for the limits they judge. A common rule of thumb is four times finer than the tolerance.
6. Conditions cover the operating envelope, including the edges. What is not covered is stated.
7. There are enough runs to support the claim. Zero failures in 30 runs still allows a true failure rate near 10 percent at 95 percent confidence, because the upper bound is roughly 3 divided by the number of runs.
8. The data being recorded is enough to judge the result without running the test again.
9. The anomaly process is agreed: what stops the test, who decides and what gets rerun after a fix.
10. Known defects in the item under test are listed, and none of them can hide a result.

**Killer questions**
- What result would convince you the design is wrong?
- What is the cheapest way for this test to pass and the product still to fail?
- Who decides, on the day, that a result is an anomaly and not a failure?
- What will you do with a marginal pass?

**False comfort**
- A demonstration
- A test written by the person who wrote the code, carrying the same misunderstanding
- Rerunning until it passes
- Thresholds "to be set after the first run"

---

## 5. PRR, Production Readiness Review, or release readiness

**Question:** Can we make this again and again, ship it and stand behind it?

**Seat:** The person who runs the line or carries the pager.

**Bring**
- Verification results against every requirement
- The as-built record, and approved waivers
- The manufacturing, build or release plan
- The support plan: spares or runbooks, and training
- Suppliers with lead times and alternates
- Unit cost at the planned volume
- A rollback, recall or field-fix plan

**Check**
1. Every requirement has accepted evidence, or a waiver signed by someone entitled to sign it.
2. What was built matches what was documented, down to revision and version.
3. The process has been run by the people who will run it, from the written instructions, with the designers watching and not helping.
4. Yield, defect rate or deployment failure rate has been measured, and the cost model uses the measured figure.
5. Every single-source part or service has a second source, stock on hand or a signed acceptance.
6. Any unit or release can be identified later: serial number or version, revision, lots or dependencies, test results.
7. Going back has been rehearsed, whether that means rollback, recall or field fix, and the time it took is recorded.
8. Monitoring, alerts and the support route work before the first shipment.
9. Users have what they need, including the limits of use.
10. Known problems shipping with the product are listed, with who accepted each one.
11. Licenses, certifications and approvals are in hand, not applied for.

**Killer questions**
- What happens on the day the first one comes back broken?
- What happens at ten times the volume?
- Which supplier can stop you?
- What are you shipping that you know is wrong?

**False comfort**
- Ten hand-built units that work
- A rollback plan nobody has run
- "No open defects," the day after the defect list was cleaned up

---

## 6. Sustainment review

**Question:** Is it still safe, supportable and worth keeping in the field?

**Seat:** The support lead, three years in.

**When:** On a fixed cycle of six or twelve months, after any serious field failure and before any major change.

**Bring**
- What is fielded: how many, which versions, where
- Failures, incidents and support load since the last review
- Vulnerability and patch status
- End-of-support dates for parts, operating systems, libraries, tools, cloud services and model providers
- Changes made since the last gate, with retest evidence
- Cost to support

**Check**
1. The fielded configuration is known, unit by unit or release by release.
2. Failure rates are compared with what was predicted, as a trend and not only a total.
3. Repeat failures have a root cause and a fix that has been shown to work.
4. Known vulnerabilities are matched against a current component list, and patch time is measured against its target.
5. Everything with an end-of-support date inside the planning window has a plan.
6. Every change since the last gate was retested as far as its risk called for, and the documents were updated.
7. The way people really use the product still fits the operating envelope. A new use triggers a new look at hazards and threats.
8. Recovery works. Restoring a backup, reflashing a unit or swapping a spare has been tried recently.
9. The tools can still build the shipped version today.
10. Support cost is trending where it should, and the case to continue, upgrade or retire is current.
11. There is an end-of-life plan for data, keys, disposal and customer notice.

**Killer questions**
- Could you rebuild the shipped version this week?
- What is the oldest version still in use, and why?
- What are people doing with it that you never designed for?
- What would make you pull it from the field tomorrow?

**False comfort**
- A quiet support queue. Users may have given up
- Availability figures that leave out planned outages
- "No known vulnerabilities," with no component list

---

## 7. Drift and retraining review

For products with an AI model. Most programs skip this one.

**Question:** Is the fielded model still as good as the one that was approved, and is the proposed replacement better?

**Seat:** The reviewer who approved the current model and has to sign again.

**When:** On a fixed cycle, on a drift alarm and before any change to the model, prompt, retrieval data, provider version or use.

### Part A. Is the current model still good?

**Bring**
- The approval baseline: scores, input and output distributions, date, versions
- A recent labeled sample, and how it was drawn
- Monitoring history, human overrides and complaints
- Every change to model, prompt, data or provider since approval

**Check**
1. There is a baseline to compare with. No baseline is a Major by itself.
2. Performance on fresh labeled data is measured, with sample size and interval, overall and for the groups and conditions that matter.
3. Input change and performance loss are reported separately. Inputs can shift with no harm. Performance can fall while the inputs look the same, because the right answer changed.
4. It is clear how the truth is known: who labels, how soon and how often two labelers agree.
5. Inputs outside the envelope, abstentions and human overrides are counted and trended.
6. Changes made by someone else are tracked: hosted model versions, retirement dates, filter updates, edits to the document store.
7. Alarm thresholds were set in advance, and somebody answers them.
8. Devices that send nothing back have a refresh date. Nobody claims their drift will be noticed.

### Part B. Is the replacement better?

**Bring**
- The reason for the change, and exactly what changed
- A record of the training data
- Side-by-side results for old and new
- The rollout and rollback plan

**Check**

9. The trigger is stated, and retraining is the right fix. A broken data pipeline looks a lot like drift.
10. New training data has a known source, rights and dates. Data the model itself produced or influenced is identified and controlled.
11. The test set was not used for training or tuning. Overlap was checked by matching records, not by a promise.
12. Old and new models were run on the same cases, including the original test set. Wins and losses are reported case by case, not only as an average.
13. Behavior the average does not show was tested again: refusals, safety limits, weakest group, latency, cost, output format.
14. Quantized, compressed or edge builds were tested as shipped.
15. Rollout is staged. A number triggers rollback. The old version is kept and still loads.
16. Every output can be traced to a model, prompt and data version.
17. A named person accepts the new model and its known failures.

**Killer questions**
- Which cases did the old model get right that the new one gets wrong?
- If the provider changed the model last night, how would you know?
- How much of the new training data did your own model write?
- When did a person last check a random sample?

**False comfort**
- A stable average
- A drift dashboard that watches inputs only
- Accuracy measured only on the cases someone complained about
- Retraining on a calendar with no evaluation

---

## 8. Baselines, merged reviews and sources

**Baselines.** SRR does not set a baseline in defense practice. The functional baseline is normally set at the System Functional Review, the allocated baseline at PDR and the initial product baseline at CDR.

**What is merged here.** The System Functional Review is folded into gate 2. The System Verification Review and the functional and physical configuration audits are folded into gate 5, as checks 1 and 2. If a contract calls for any of them separately, hold them separately. Where a contract names a standard, that standard's criteria win over this file.

**What this draws on.** The checklists are written for this skill and informed by the sources below. Checked 29 December 2026. These documents move, so check again before quoting one in a deliverable.

- NASA NPR 7123.1D, Appendix G, entrance and success criteria for technical reviews. Effective 5 July 2023.
- DoD Instruction 5000.88, Engineering of Defense Systems, 18 November 2020, section 3.5. Defense Acquisition Magazine reported a replacement in draft in its September-October 2026 issue.
- Defense Acquisition University pages for SRR, SFR, PDR and CDR, for the baselines.
- MIL-STD-882E with Change 1, 27 September 2023, for hazard severity, probability and the order of mitigation.
- NIST AI Risk Management Framework 1.0. A draft successor was published 9 December 2026 and is open for comment until 8 February 2027.
- OWASP Top 10 for LLM Applications 2026, and OWASP Top 10 for Agentic Applications 2026.
- Shumailov and others, "AI models collapse when trained on recursively generated data," Nature, 2024, doi 10.1038/s41586-024-07566-y, behind check 10 of gate 7.
