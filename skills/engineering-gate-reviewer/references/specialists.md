# Specialists

A specialist sits in on the gate for one kind of product. Pick every one that fits and read only those sections. Each line is tagged with the gate where the check belongs.

| Product | Specialists |
| --- | --- |
| Web, mobile, desktop or back-end software | Software |
| Electronics or mechanical product | Hardware, plus Software if it runs firmware |
| Product built on a model you train or fine-tune | AI model, plus Software |
| AI running on a device | Hardware, Software, AI model, then Embedded AI |
| Product built on a large language model, or an agent | LLM and agents, plus Software |

---

## Software

*Looks for what happens when something fails, changes or is attacked.*

- **SRR.** Load, latency and availability have numbers, and latency is a percentile (p95 or p99), not an average. Data retention, privacy and audit needs are stated.
- **PDR.** The data model has one owner per item. It is clear where state lives. Every dependency has an answer for "what if it is slow, down or wrong." Login and permission design is drawn. The move from the current system is planned. Software in a safety path is rated by how much control it has over the hazard, not by a failure rate.
- **CDR.** Read the error handling in the code, not in the document: timeouts, retries with a limit and backoff, safe repeats, partial failure. Input is validated at every trust boundary. Secrets are not in the code. Database changes can be reversed.
- **TRR.** The test environment matches production in versions, settings and shape of data. Tests include failure injection and load at expected peak plus margin. Security scan results are triaged. Flaky tests are named.
- **PRR.** The build is repeatable, dependencies are pinned, a software bill of materials exists and artifacts are signed. Deploy and rollback have been rehearsed. Alerts are tied to what users feel. A backup has been restored. Someone who did not write the runbook has used it.
- **Sustainment.** Patch time, dependency age, error trend and cost per user are tracked. Old feature flags are cleared out.

**Red flags:** a retry with no limit, one admin account shared by the whole app, two services writing the same tables, "it works in staging," tests promised for later.

---

## Hardware

*Looks for physics, margins and mistakes that cannot be patched.*

- **SRR.** Environment requirements come from the real platform or from measurements, not from a category: temperature, vibration, shock, water and dust, altitude, electromagnetic. Input power, size, weight, service life and duty cycle are stated.
- **PDR.** Power, heat and mass budgets close at worst case. The heat path is described all the way from chip to outside air. There is an electromagnetic plan: grounding, shielding, filtering, layer stack. Every key part has a life-cycle status. The riskiest element has been prototyped.
- **CDR.** Someone independent reviewed the schematic and layout. Parts are derated. The tolerance stack-up has been worked through. Thermal analysis is at maximum ambient in the sealed enclosure. Power sequencing, inrush, brownout, static, reverse polarity and overcurrent are covered. Test points and debug access exist. The actual manufacturer's comments are closed. No build stage was skipped, or the reason is written down. Bring-up has people, time and instruments assigned.
- **TRR.** The test article matches the build standard, with every rework recorded. Instruments are in calibration. The number of samples is justified. Destructive tests run last. Electromagnetic pre-scan data exists.
- **PRR.** First article inspection is done. Critical dimensions are within what the process can hold. Yield is known by stage. The functional test and its fixture work at rate. The workmanship class is agreed. Suppliers must announce changes. Debug ports are closed on production units.
- **Sustainment.** Returned units are analyzed. Wear items and battery aging are tracked. Obsolete parts have a plan. A part substitution triggers the right requalification.

**Red flags:** open-bench thermal results quoted for a sealed box, "typical" current used as the maximum, one board spin in the schedule, a key part with one distributor, qualification left until after the design freeze.

---

## AI model

*Looks for whether the number means what people think it means.*

- **SRR.** The cost of a false alarm and the cost of a miss are both stated. The current process, or a simple rule, has been measured as the baseline to beat. There is a minimum for the weakest group or condition, not only the average. What the model may decide alone is written down.
- **PDR.** The simplest model that could work has been tried. The data looks like the field, and its gaps are named. Labeling has a process, and agreement between labelers is measured. The split keeps related records together (by time, site, person or device) so nothing leaks. There is a fallback for when the model is wrong or down.
- **CDR.** Data, code, weights and settings are versioned, and a run can be repeated from the record. Leakage has been checked: duplicates, near duplicates, features that would not exist at prediction time, preprocessing fitted on all the data. Thresholds were chosen on validation data, not the test set. Errors are sorted into categories.
- **TRR.** The test set is untouched, and its size is stated. Results have intervals. Each group has enough cases to say something. Hard, noisy, missing and out-of-range inputs are included. The baseline runs on the same cases.
- **PRR.** Production gives the same answers as the offline evaluation on the same inputs. Latency and cost are known at volume. Monitoring of inputs, outputs and labeled samples is live. Users have been told the limits.
- **Drift.** Run gate 7.

**Red flags:** accuracy quoted on unbalanced data, a random split on time-ordered data, a test set used more than once to pick a winner, results that look too good, "99 percent" with no denominator.

---

## Embedded AI

*Looks for a model that meets its numbers in the box, in the heat, on the battery, with no connection.*

- **SRR.** Inference rate, latency, power, temperature and accuracy are required together, under the same conditions. The connectivity assumption is stated. What the device does when it is unsure is a requirement.
- **PDR.** The choice between running on the device and running remotely has reasons. Memory and memory bandwidth are budgeted, not only compute. The rate is the sustained one, sealed, at maximum ambient. The accelerator trade includes its tools and how long it will be sold. The route for updating a model in the field is designed. Cost is counted as hardware, power, cooling and upkeep, not as a price per call.
- **CDR.** The build that was evaluated is the build that ships: quantized, pruned, compiled. Accuracy loss is shown per class, against the full-precision model, on the product's own test set. Operations that fall back to the CPU are listed. The sensor pipeline matches training: color order, scaling, resolution, timing. A watchdog and a safe state exist. Firmware and model are signed, cannot be rolled back to a vulnerable version and update in one step with a fallback image. The root of trust is in hardware, and it is decided what the device does when a signature check fails. Every output carries the model version.
- **TRR.** Tests run on production hardware with a real sensor, not only on replayed files. A soak runs until temperature is steady. Low battery, brownout, dirt, blockage, vibration and a failed sensor are covered. Power is measured at the supply, and the method is stated.
- **PRR.** Each unit is calibrated and runs a self-test set. There is a table of which model runs on which firmware and hardware. An update has been interrupted halfway on a real unit, and the unit recovered.
- **Sustainment and drift.** Samples come back by some route, or there is a refresh date. Mixed versions across the fleet are expected and tolerated.

**Red flags:** frame rate measured on a development kit with a fan, accuracy quoted for the full-size model, "runs in real time" with no latency distribution, a model update that needs a network the device will not have.

---

## LLM and agents

*Looks for what it says when it is wrong, and what it is able to touch.*

- **SRR.** Tasks it must do and must not do are both written. A harmful or wrong answer is defined, with examples. It is clear who checks the output. Actions it may take without asking are listed. What data goes to which provider, and what they keep, is known.
- **PDR.** The design is the simplest that works: a prompt, then retrieval, then tools, then agents. The evaluation plan came before the prompt tuning. Text from outside (web pages, email, files, tool results) is treated as data and never as instructions. Each tool has its own narrow permission. Actions that cannot be undone need a person. There is a plan for the day the model is retired. Cost per task includes retries.
- **CDR.** Prompts, tool definitions, model ID and settings are under version control. Retrieval is scored apart from answers: did it fetch the right passages? Cited passages are checked against the source text. Output is validated before another system uses it. Loops, tokens, spend and time have limits. Logs are enough to replay a run. It is clear what goes into memory, who could poison it and how it is cleared. Assume the system prompt will be read by outsiders.
- **TRR.** The evaluation set comes from real tasks and includes hard and hostile cases. Scoring uses a rubric. Graders do not know which system wrote the answer. If a model does the grading, its agreement with human graders was measured first. Each case runs several times, because output varies. Agents are scored on their steps as well as the final answer. Injection is tested through every channel that brings text in. Refusals are tested both ways: declines what it should, helps when it should.
- **PRR.** The evaluation ran on the exact production setup. The spend cap and the off switch have been tested. There is a fallback for a provider outage. User feedback feeds the evaluation set. There is a plan for the day a bad answer gets out.
- **Drift.** A provider version change, a prompt edit and a document store change each trigger a regression run.

**Red flags:** demo prompts used as the evaluation, "the prompt tells it not to," one key with admin rights, retrieval over documents anyone can edit, an agent that reads untrusted text and can also send data out.

### Security walk

At gates 2 and 4, go down both lists. For each entry write "applies" with the control and the test that proves it, or "does not apply" with the reason. Entry names are from the OWASP GenAI Security Project (CC BY-SA 4.0). The questions are this skill's own.

**OWASP Top 10 for LLM Applications 2026**

| ID | Entry | Ask |
| --- | --- | --- |
| LLM01 | Prompt Injection | What is the worst thing a hostile document could make it do? |
| LLM02 | Sensitive Information Disclosure | What could it reveal that this user should not see? |
| LLM03 | Excessive Agency | Which permission could be taken away with no loss? |
| LLM04 | Supply Chain | Where did each model, dataset and plugin come from? |
| LLM05 | Data and Model Poisoning | Who can change what it learns from or looks up? |
| LLM06 | Unbounded Consumption | What stops one user from running up the bill? |
| LLM07 | Misinformation | How does a user find out an answer is wrong? |
| LLM08 | Hidden Context Exposure | What breaks if the hidden instructions are published? |
| LLM09 | Vector and Embedding Weaknesses | Can one tenant's search reach another tenant's data? |
| LLM10 | Improper Output Handling | What runs, renders or stores the output without checking it? |

**OWASP Top 10 for Agentic Applications 2026.** Use it as well when the product acts through tools.

| ID | Entry | Ask |
| --- | --- | --- |
| ASI01 | Agent Goal Hijack | Can outside text change what the agent is trying to do? |
| ASI02 | Tool Misuse and Exploitation | What is the most damaging valid use of each tool? |
| ASI03 | Identity and Privilege Abuse | Whose authority does each action run under? |
| ASI04 | Agentic Supply Chain Vulnerabilities | Who can change a tool or connector after approval? |
| ASI05 | Unexpected Code Execution (RCE) | Where can generated code run, and what can it reach? |
| ASI06 | Memory & Context Poisoning | Can one bad session affect the next one? |
| ASI07 | Insecure Inter-Agent Communication | How does one agent know who is really talking to it? |
| ASI08 | Cascading Failures | What stops one wrong step from becoming ten? |
| ASI09 | Human-Agent Trust Exploitation | Does the approver see enough to say no? |
| ASI10 | Rogue Agents | How would you notice, and how fast could you stop it? |
