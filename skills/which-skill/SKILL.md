---
name: which-skill
description: Find the right skill in this collection for the task at hand. Use when unsure which skill applies, when several look like they overlap, when a search of the skill list came back ambiguous, or when asked what is available for a kind of work. Routes across the whole repository rather than any one family.
disable-model-invocation: true
argument-hint: "[what you are trying to do]"
---

# Which skill

A router over this collection. `ask-matt` covers only the engineering-workflow family it shipped with; this one covers everything.

## How to route

Do not pattern-match on nouns. "Diagram" appears in five skills that do different jobs. Route on **what stage of work the user is in**, which is usually recoverable from their verb.

Read `README.md` for the current list before answering — it is maintained alongside the skills and this file is not. Use the map below to narrow to a section, then read that section's table.

| They are trying to… | Look under | Notable |
| --- | --- | --- |
| Decide whether an idea is worth building | Systems engineering | `concept-dev` for the lifecycle; `grilling` to stress-test |
| Turn an idea into requirements | Systems engineering | `requirements-dev`, `system-dev` for INCOSE rigor |
| Build a system model | Test, evaluation & digital engineering | `mbse-sysml` for SysML practice; `digital-engineering` for the strategy around it |
| Choose between options | Systems engineering | `trade-study-analysis` (DAU 9-step) |
| Choose when the outcomes are uncertain | Strategy & business analysis | `decision-tree-ev` works from probabilities and payoffs; `trade-study-analysis` works from weighted criteria |
| Structure a messy business problem | Strategy & business analysis | `issue-tree-decomposer`; `two-by-two-matrix` to sort a list quickly |
| Assess a market, portfolio or organization | Strategy & business analysis | `market-entry-assessment`, `portfolio-analyzer`, `mckinsey-7s`, `vrio-analyzer`, `value-chain-analyzer` |
| Sharpen thinking before committing | Productivity | `grilling` (model-invocable), `grill-me` (user-only), `grill-with-docs` (also writes ADRs) |
| Turn a conversation into work items | Engineering workflow | `to-spec` then `to-tickets`; `wayfinder` when it exceeds one session |
| Build the thing | Engineering workflow | `implement` drives `tdd`; `prototype` when the question is still open |
| Review a diff against your standards | Engineering workflow | `code-review` |
| Find out whether code you did not write is safe to run | Reviewers | `code-checker` |
| Find out why a notebook's numbers are wrong | Reviewers | `data-notebook-reviewer` for Databricks, Fabric, Spark and SQL |
| Find out how an AI product breaks | Reviewers | `ai-red-team` attacks it; `ai-evaluation` measures whether it is good enough |
| Find out whether a design is ready for its gate | Reviewers | `engineering-gate-reviewer` tries to fail it; `technical-reviews` plans and runs the gate |
| Get a paper or its citations checked | Reviewers | `research-referee` before a journal does it |
| Get a pitch or briefing attacked before the real room | Reviewers | `pitch-deck-reviewer` for one skeptic; `murder-board` for a whole room |
| Fix something broken | Engineering workflow / Operations & security | `diagnosing-bugs` if it can wait; `incident-response` if users are affected now |
| Find out why something failed | Root cause & quality analysis (RCCA) | `rcca-master` routes the eight; use after the incident is closed, not during |
| Secure a design | Operations & security | `threat-modeling` |
| Draw a picture of a system | Architecture diagrams | `diagram-picker` if unsure what to draw; `architecture-diagrams` to render |
| Show a 3D model or CAD part as a sketch that draws itself | 3D & video | `sketch-to-3d`; it draws an object, where the diagram skills draw a system |
| Design or fix an interface | UI & UX | `ui-ux-pro-max`; `vercel-react-best-practices` for React performance |
| Research a question a decision depends on | Documentation, research & tooling | `deep-research-analyst`; `research-referee` when only peer-reviewed work counts |
| Write documentation | Documentation, research & tooling | `documentation-architect` |
| Write prose or an article | In progress (beta) | `writing-fragments` → `writing-shape` → `writing-beats` |
| Present analysis to people | Analytics communication | `data-storytelling` |
| Turn delivered work into proposal material | Proposal bridge | `engineering-to-proposal` |
| Work an opportunity before the RFP | Program & contract | `capture-management`; `teaming-and-subcontracts` for the team |
| Score an opportunity or draft the capture plan | Federal capture & proposals | `bid-no-bid-scorecard`, `capture-plan-generator` |
| Break down an RFP | Federal capture & proposals | `rfp-shredder` then `compliance-matrix-builder` |
| Respond to an RFP | Executive & professional practice / Technical writing | `solution-shaping` decides the offer, `proposal-writing` writes it |
| Estimate what something costs | Program & contract / Artificial intelligence | `cost-estimating-and-boe`; `ai-cost-modeling` for AI workloads |
| Plan and schedule the work | Program & contract | `wbs-and-scheduling` builds what `earned-value-management` reads |
| Stand up a program after award | Program & contract | `program-startup` |
| Run agile under a government contract | Program & contract | `agile-on-a-government-contract` — the contract layer, not the team's practice |
| Rescue a program in trouble | Program & contract | `program-recovery`; `earned-value-management` diagnoses it first |
| Capture what a program learned | Program & contract | `lessons-learned` — push it into the template, not a repository |
| Staff several programs at once | Executive & professional practice | `resource-and-capacity-management` |
| Plan capability across business units | Executive & professional practice | `technology-roadmapping`; `trl-assessment` for maturity |
| Design a cloud solution | Networks | `cloud-architecture`; `rmf-ato` for the authorization |
| Develop a physical product | Hardware product development | `hardware-product-development` for the lifecycle |
| Run a product, not a contract | Hardware product development | `product-management`; the contract skills assume a customer SOW |
| Meet an open architecture requirement | Hardware product development | `mosa-and-open-standards` |
| Make it survive the environment | Hardware product development | `ruggedization-and-environmental-qual` — 810 is a tailoring framework |
| Fit a size, weight and power envelope | Hardware product development | `swap-and-thermal-budgeting` |
| Pass the EMC chamber | Hardware product development | `emi-emc-and-tempest` — start in the first weeks, not at DVT |
| Keep parts available for twenty years | Hardware product development | `component-selection-and-obsolescence` |
| Get it built repeatably | Hardware product development | `manufacturing-and-npi` |
| Write the software on the device | Hardware product development | `embedded-firmware-and-secure-boot`; `devsecops-pipeline` builds it |
| Build a delivery pipeline | Networks | `devsecops-pipeline` |
| Replace a system already running | Networks | `modernization-and-migration` |
| Write the company's AI rules or train staff on them | Artificial intelligence | `ai-policy-and-training`; `ai-governance` for one system |
| Decide whether an AI tool may be used at work | Artificial intelligence | `ai-vendor-vetter` |
| Make data trustworthy enough to use | Artificial intelligence | `data-strategy-and-governance` — before the AI skills |
| Run AI on a device, not in a cloud | Artificial intelligence | `edge-ai-deployment` |
| Build a system that takes actions | Artificial intelligence | `agentic-system-design`; a pipeline is usually better |
| Prove something with a customer | Test, evaluation & digital engineering | `technical-pilot` — transition plan before the pilot |
| Negotiate anything | Executive & professional practice | `negotiation` |
| Read the business unit's numbers | Executive & professional practice | `business-unit-finance` |
| Design for availability and support | Test, evaluation & digital engineering | `reliability-and-sustainment` |
| Manage hazards to accepted risk | Test, evaluation & digital engineering | `system-safety`; FTA and FMEA are its techniques |
| Design around the operator | Test, evaluation & digital engineering | `human-systems-integration` |
| Run a session that must decide | Executive & professional practice | `technical-workshop-facilitation` |
| Get a delivered system used | Executive & professional practice | `organizational-change` |
| Run or certify a quality system | Executive & professional practice | `quality-management-system` |
| Handle classified work | Defense cyber & accreditation | `industrial-security`; `export-control-and-markings` for markings |
| Meet federal accessibility rules | UI & UX | `section-508-conformance`; `ui-ux-pro-max` to build it |
| Chase research or prototyping money | Technical writing | `white-paper-and-baa` for BAA, CSO, SBIR and STTR |
| Define the work in a contract | Technical writing | `sow-and-pws`; `contract-vehicles-and-clauses` for what it commits you to |
| Edit someone else's document | Technical writing | `technical-editing` — agree the level of edit first |
| Write instructions someone follows | Technical writing | `procedural-documentation` |
| Report what a test found | Technical writing | `test-report` |
| Brief leadership | Technical writing | `briefing-deck`; `executive-decision-memo` when a deck is wrong |
| Build a consulting-style deck from notes | Decks & storylines | `mck-workflow` runs all five steps; `mck-ghost-deck` for a fast outline |
| Turn a meeting into a record | Writing & notes | `executive-meeting-notes` for the full record; `meeting-notes` for actions only |
| Package the weekly AI brief | Writing & notes | `astrion-ai-weekly-brief` |
| Make prose sound like a person wrote it | Writing & notes | `ai-fingerprint` |
| Apply a brand | Brands & images | `brand-kit` for the personal palettes; `sl-advanced-systems` for S&L; `astrion-2026-brand` for Astrion, then `brand-check` on the result |
| Protect an idea before publishing | Technical writing | `invention-disclosure` — before submission, not after |
| Build or test a skill | Documentation, research & tooling | `plugin-creator`, `skill-tester`, `writing-for-agents` |
| Hand off to another session | Productivity / In progress (beta) | `handoff` writes a document; `claude-handoff` spawns an agent |

## Distinctions worth stating

These are the overlaps people actually get wrong.

**Incident versus root cause.** `incident-response` is for a live problem — mitigate first, understand later. The RCCA family is for unhurried investigation. Reaching for `five-whys-analysis` while a service is down is the classic error; reaching for it in the postmortem is correct.

**Bug versus incident.** `diagnosing-bugs` assumes you have time to build a reproduction. `incident-response` assumes you do not. The test is whether users are affected right now.

**The diagram skills.** `diagram-picker` interviews you and picks; `architecture-diagrams` renders a spec into draw.io, SVG, PNG and HTML across 36 styles; `omm-scan` extracts architecture from a codebase into `.omm/` docs and needs the `omm` CLI installed. Different jobs despite the shared noun.

**The three modeling skills.** `mbse-sysml` is the modeling practice — which diagram answers which question, how deep to decompose, parametrics for budgets. `digital-engineering` is the strategy around it — what is authoritative, what the digital thread links, whether a twin earns its cost. `system-dev` is this repository's own Design Registry implementation, with typed slots and commands. Reaching for `system-dev` when the question is which SysML diagram to draw is the usual mistake.

**Requirements versus spec.** `requirements-dev` produces formal, verifiable, traceable requirements for a system. `to-spec` produces a spec for a piece of software work and publishes it to a tracker. The first is INCOSE; the second is a ticket.

**The proposal chain.** Three skills in sequence, and using the wrong one wastes the work. `solution-shaping` decides what to offer and stops before writing. `engineering-to-proposal` harvests evidence from delivered work. `proposal-writing` builds the response around Section M. For a BAA, CSO or SBIR the chain is different — `white-paper-and-baa`, because a white paper sells an idea where a proposal demonstrates compliance.

**The pursuit chain, end to end.** `capture-management` runs the pursuit before the RFP and decides bid or no-bid. `solution-shaping` decides what to offer. `engineering-to-proposal` harvests the evidence. `cost-estimating-and-boe` prices it. `proposal-writing` writes it. `program-startup` stands it up after award. Reaching for `proposal-writing` when the RFP has not dropped yet means the pursuit is already a year behind.

**The AI skills, in order of use.** `data-strategy-and-governance` comes first — the rest assume data whose provenance is known. `ai-solution-architecture` picks the approach; `agentic-system-design` designs it if the answer was agentic; `edge-ai-deployment` if it runs on constrained or disconnected hardware. `ai-evaluation` proves it works, `ai-governance` governs it, `ai-cost-modeling` prices it, and `technical-pilot` puts it in front of a customer.

**There is no general project management skill, deliberately.** Scope, schedule, cost, quality, risk, procurement, stakeholders and governance are each covered by a specific skill — `sow-and-pws`, `wbs-and-scheduling`, `cost-estimating-and-boe`, `earned-value-management`, `quality-management-system`, `risk-management`, `teaming-and-subcontracts`, `organizational-change`, `technical-reviews`. A generic overview would be redundant against all of them and worse than any.

**Learning from what happened.** Three skills, different scope. `incident-response` runs a postmortem on a live operational incident. The RCCA family, routed by `rcca-master`, finds root cause on one failure. `lessons-learned` covers what a program learned across its life, and its whole difficulty is retrieval rather than capture.

**Product versus program.** The contract skills — `requirements-dev`, `sow-and-pws`, `program-startup`, `earned-value-management` — assume a customer who specified the work and is funding it. `product-management` inverts that: you decide, you fund it, you recover across units. Running a product like a program produces something built to one customer's specification and sold once.

**Surviving versus fitting.** `ruggedization-and-environmental-qual` is about surviving the environment — shock, vibration, temperature, ingress. `swap-and-thermal-budgeting` is about fitting the envelope — size, weight, power, cooling. Thermal appears in both: thermal *design* is a budgeting problem and lives in SWaP; thermal *testing* is a qualification method and lives in ruggedization.

**The reviewers versus the builders.** `engineering-gate-reviewer`, `research-referee`, `pitch-deck-reviewer` and `murder-board` judge finished work and change nothing. If the work does not exist yet, use the skill that builds it: `technical-reviews` for the gate package, `manuscript-submission` for the paper, `mck-workflow` or `briefing-deck` for the deck. `code-review` stays the choice for a diff; `engineering-gate-reviewer` looks at the whole package behind it.

**Code: a diff, a file or a notebook.** `code-review` compares a diff with your standards and the spec behind it. `code-checker` takes code you may not have written and asks whether it is safe to rely on. `data-notebook-reviewer` does that for notebooks and pipelines, where the usual failure is a wrong number rather than a crash.

**AI: govern it, write the rules, vet it, measure it, attack it.** `ai-governance` manages the risk of one system. `ai-policy-and-training` writes the rules for everyone in the company and teaches them. `ai-vendor-vetter` decides whether a bought tool may be used and with what information. `ai-evaluation` measures whether a system is good enough, and `ai-red-team` attacks it. A system that passes its evaluation can still fail the attack.

**One skeptic or a whole room.** `pitch-deck-reviewer` reads a pitch as the single person who has to say yes, and redoes the numbers. `murder-board` takes any presentation, seats several independent reviewers who play the people attending, and ends with an answer book to rehearse from. Pitch first, board second, if there is time for both.

**Capture: judgment versus artifact.** `capture-management` is how to run a pursuit. `bid-no-bid-scorecard`, `capture-plan-generator`, `rfp-shredder`, `compliance-matrix-builder`, `win-theme-discriminator-generator`, `executive-summary-builder` and `past-performance-volume-drafter` each produce one document in it.

**Skills that overlap on purpose.** Install one from each pair: `ai-fingerprint` over `anti-ai-writing`, `mck-action-title-reviewer` over `action-title-reviewer`, `sl-advanced-systems` over `sl-milestone-branding`, `brand-kit` over `shane-turner-branding`, `astrion-2026-brand` over `astrion-branding`. `ieee-writing` formats citations and text; `ieee-publishing` enforces the format through LaTeX. `six-sigma-walkthrough` runs an improvement project; the RCCA family investigates one failure.

**The three planning skills.** `wbs-and-scheduling` builds the WBS and the schedule. `cost-estimating-and-boe` prices them. `earned-value-management` measures performance against the resulting baseline. They run in that order and each depends on the one before.

**Writing versus formatting.** The technical writing skills cover documents you produce — proposals, procedures, test reports, work statements, briefings. The technical publishing skills (`ieee-publishing`, `acm-paper`, `apa-7`, `chicago-turabian`, `dod-technical-report`, `nasa-sti`, `latex-authoring`) cover formatting for a venue that has published requirements. `technical-editing` applies to all of them.

**The grilling trio.** `grilling` is model-invocable and can be reached automatically; `grill-me` and `grill-with-docs` are user-invoked only, and the latter writes ADRs and glossary entries as it goes. Pick by whether you want documentation to fall out of the session.

## When nothing fits

Say so rather than routing to the nearest thing. A skill applied to the wrong task costs more than no skill, because its structure will be followed anyway.

If the gap looks recurring rather than one-off, `plugin-creator` builds a new skill and `writing-for-agents` covers how to write one that triggers reliably.
