# skills

A personal collection of Claude / AI agent skills.

## Layout

Each skill lives in its own directory under `skills/`, with a `SKILL.md` entry point at the directory root. Some skills also carry a `.claude-plugin/plugin.json` manifest so they can be installed as Claude Code plugins; others carry an `agents/openai.yaml` for Codex invocation policy.

## Skills

Vendored from several upstream collections, plus skills written for this repository and skills from the owner's Claude account. See [Attribution](#attribution) for provenance and licensing.

### Reviewers

Independent reviews of finished work. Each one tries to find what is wrong before someone else does.

| Skill | Description |
|-------|-------------|
| [engineering-gate-reviewer](skills/engineering-gate-reviewer/) | Try to fail a design package at a named gate: SRR, PDR, CDR, TRR, production or release readiness, sustainment, or drift and retraining. Covers software, hardware, AI models, embedded AI, and LLM or agent products across the whole life cycle. Returns a recommended decision and a findings register that carries open items to the next gate, with a script that checks the register. `technical-reviews` plans and runs the gate; this reviews the package. |
| [research-referee](skills/research-referee/) | Referee a paper the way a tough journal reviewer would and check every citation against the published record, or answer a question from peer-reviewed work only. Uses scholarly databases where they are connected and web search where they are not, and says plainly what it could not check. Declines confidential manuscripts sent for journal review. |
| [pitch-deck-reviewer](skills/pitch-deck-reviewer/) | Read a pitch deck cold as the skeptic who has to say yes: redo the numbers, score each claim by the evidence behind it, and rank the reasons for a no with what would change it. Works on your own deck or on one you were sent. |
| [murder-board](skills/murder-board/) | Seat five to seven independent reviewers who play the people in the room, then merge their attacks into a readiness rating, ranked findings and an answer book of the hardest questions. Always asks what type of presentation it is first. Runs a rehearsal and re-boards a revision. Carries its two reviewer agents in `agents/` and a 16-seat library. |
| [code-checker](skills/code-checker/) | Check code before anyone relies on it, above all code nobody in the room wrote: bugs, security holes, missing error handling, fake tests, and the mistakes AI coding tools make. Runs the real tools it can find, proves each problem, and says what to fix first. |
| [data-notebook-reviewer](skills/data-notebook-reviewer/) | Review Databricks and Microsoft Fabric notebooks, Spark and SQL pipelines, and job settings for numbers that come out wrong: joins that multiply or drop rows, unsafe reruns, hidden failures, and jobs that burn money. Gives a query that proves each problem. |
| [ai-red-team](skills/ai-red-team/) | Attack an AI product you own, with written permission, before someone else does: prompt injection, planted instructions, leaked data, unsafe tool use, made-up answers, and runaway cost. Runs harmless marked tests by script or by hand, counts how often each one works, and says how to retest the fix. |

### Systems engineering

| Skill | Description |
|-------|-------------|
| [system-dev](skills/system-dev/) | AI-assisted systems design using INCOSE principles: a Design Registry with typed slots for components, interfaces, contracts, and requirement references, plus schema validation, change journaling, traceability, impact analysis, and D2/Mermaid diagram generation. |
| [concept-dev](skills/concept-dev/) | NASA Phase A concept development lifecycle: ideation, problem definition, black-box architecture, drill-down with gap analysis, and document generation. |
| [requirements-dev](skills/requirements-dev/) | Transform concept development artifacts into INCOSE-compliant formal requirements. |
| [specification-refiner](skills/specification-refiner/) | Systematic analysis and refinement of specifications with the SEAMS framework, sequential clarification questioning, and a multi-phase workflow. |
| [trade-study-analysis](skills/trade-study-analysis/) | Systematic trade study using the DAU 9-Step Process. |

### Root cause & quality analysis (RCCA)

| Skill | Description |
|-------|-------------|
| [rcca-master](skills/rcca-master/) | Orchestrate complete Root Cause and Corrective Action (RCCA) investigations using the 8D methodology, with integrated tool selection across the skills below. |
| [problem-definition](skills/problem-definition/) | RCCA/8D problem definition using 5W2H and IS/IS NOT analysis. |
| [five-whys-analysis](skills/five-whys-analysis/) | Rigorous 5 Whys root cause analysis with guided questioning, quality scoring, and report generation. |
| [fishbone-diagram](skills/fishbone-diagram/) | Fishbone (Ishikawa/cause-and-effect) diagrams for structured root cause brainstorming. |
| [pareto-analysis](skills/pareto-analysis/) | Pareto Analysis (80/20 rule) to identify the vital few causes driving the majority of problems. |
| [kepner-tregoe-analysis](skills/kepner-tregoe-analysis/) | Kepner-Tregoe Problem Solving and Decision Making: Situation Appraisal, Problem Analysis, Decision Analysis, and Potential Problem Analysis. |
| [fault-tree-analysis](skills/fault-tree-analysis/) | Fault Tree Analysis (FTA) of system failures using Boolean logic gates. |
| [fmea-analysis](skills/fmea-analysis/) | Failure Mode and Effects Analysis (FMEA) for risk assessment of potential failures in designs, processes, or systems. |

Test prompts for the RCCA toolkit: [skills/RCCA_TEST_PROMPTS.md](skills/RCCA_TEST_PROMPTS.md)

### Documentation, research & tooling

| Skill | Description |
|-------|-------------|
| [documentation-architect](skills/documentation-architect/) | Transform documentation using the Diátaxis framework. |
| [speckit-generator](skills/speckit-generator/) | Specification and task management with PLANS taxonomy, ADR-style decisions, SMART acceptance criteria, anti-pattern detection, verification levels, and execution orchestration. |
| [research-opportunity-investigator](skills/research-opportunity-investigator/) | Research and opportunity investigation for protocols. |
| [deep-research-analyst](skills/deep-research-analyst/) | Research a question a decision depends on. Keeps a ledger of who said it, when, and where it started, gives each finding a confidence level the evidence can carry, and says what was not found. |
| [which-skill](skills/which-skill/) | Router across the whole collection: picks the right skill by what stage of work you are in rather than by keyword, and spells out the overlaps people actually get wrong (incident versus root cause, bug versus incident, the diagram skills, requirements versus spec). |
| [plugin-creator](skills/plugin-creator/) | Automatically generate Claude plugins from user prompts. |
| [skill-tester](skills/skill-tester/) | Deep test, analyze, and audit Claude skills. |
| [streaming-output](skills/streaming-output/) | Stream long-form content to markdown files with resume capability and context preservation. |
| [streaming-output-mcp](skills/streaming-output-mcp/) | Stream structured content to persistent SQLite storage with automatic session break recovery. |

### Engineering workflow

| Skill | Description |
|-------|-------------|
| [ask-matt](skills/ask-matt/) | Router over the user-invoked skills in this group: ask which skill or flow fits your situation. |
| [setup-matt-pocock-skills](skills/setup-matt-pocock-skills/) | Configure a repo for the engineering workflow skills (issue tracker, triage labels, domain doc layout). Run once per repo. |
| [to-spec](skills/to-spec/) | Turn the current conversation into a spec and publish it to the issue tracker. |
| [to-tickets](skills/to-tickets/) | Break a plan, spec, or conversation into tracer-bullet tickets, each declaring its blocking edges, as text in a local file or as native blocking links on a real tracker. |
| [implement](skills/implement/) | Build the work described by a spec or set of tickets, driving `tdd` at pre-agreed seams and closing out with `code-review` before committing. |
| [tdd](skills/tdd/) | Test-driven development with a red-green-refactor loop, building features or fixing bugs one vertical slice at a time. |
| [code-review](skills/code-review/) | Two-axis review of the diff since a fixed point: Standards (does it follow the repo's coding standards, plus a Fowler smell baseline?) and Spec (does it faithfully implement the originating issue?), run as parallel sub-agents. |
| [diagnosing-bugs](skills/diagnosing-bugs/) | Disciplined diagnosis loop for hard bugs and performance regressions: build a feedback loop that goes red on the bug, minimize, hypothesize, instrument, fix, regression-test. |
| [codebase-design](skills/codebase-design/) | Shared discipline and vocabulary for designing deep modules: small interfaces, clean seams, testable through the interface. |
| [domain-modeling](skills/domain-modeling/) | Actively build and sharpen a project's domain model by challenging terms and stress-testing with scenarios, updating `CONTEXT.md` and ADRs inline. |
| [grill-with-docs](skills/grill-with-docs/) | Grilling session that also builds the project's domain model, sharpening terminology and updating `CONTEXT.md` and ADRs as it goes. |
| [improve-codebase-architecture](skills/improve-codebase-architecture/) | Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick. |
| [wayfinder](skills/wayfinder/) | Plan a chunk of work larger than one agent session as a shared map of decision tickets on the issue tracker, resolved one at a time. |
| [triage](skills/triage/) | Move issues and external PRs through a state machine of triage roles: categorize, verify, grill if needed, and write agent-ready briefs. |
| [research](skills/research/) | Investigate a question against high-trust primary sources and capture the findings as a cited Markdown file in the repo, run as a background agent. |
| [prototype](skills/prototype/) | Build a throwaway prototype to answer a design question: a single shareable HTML file for state/logic, or several toggleable UI variations. |
| [resolving-merge-conflicts](skills/resolving-merge-conflicts/) | Work through an in-progress git merge or rebase conflict hunk by hunk, resolving by intent traced to each side's primary source, then finish the operation, never `--abort`. |
| [wizard](skills/wizard/) | Generate an interactive bash wizard that walks a human through steps only they can perform: provisioning infrastructure, setting up credentials or CI secrets, or running a one-off migration. |

### Productivity

| Skill | Description |
|-------|-------------|
| [grilling](skills/grilling/) | Grill the user relentlessly about a plan, decision, or idea to stress-test their thinking. |
| [grill-me](skills/grill-me/) | A relentless interview to sharpen a plan or design. |
| [handoff](skills/handoff/) | Compact the current conversation into a handoff document for another agent to pick up. |
| [teach](skills/teach/) | Teach the user a new skill or concept, within the current workspace. |
| [to-questionnaire](skills/to-questionnaire/) | Turn a decision you cannot fully answer into a questionnaire for someone else to fill in. |
| [wait-what](skills/wait-what/) | Stop and re-pitch a message that did not land. |
| [writing-for-agents](skills/writing-for-agents/) | Writing documents for agents: creating or editing skills, `AGENTS.md`, or `CLAUDE.md`. |

### Misc tooling

| Skill | Description |
|-------|-------------|
| [git-guardrails-claude-code](skills/git-guardrails-claude-code/) | Set up Claude Code hooks that block dangerous git commands (push, reset --hard, clean, branch -D) before they execute. |
| [setup-pre-commit](skills/setup-pre-commit/) | Set up Husky pre-commit hooks with lint-staged, Prettier, type checking, and tests. |
| [migrate-to-shoehorn](skills/migrate-to-shoehorn/) | Migrate test files from `as` type assertions to @total-typescript/shoehorn. |
| [scaffold-exercises](skills/scaffold-exercises/) | Create exercise directory structures with sections, problems, solutions, and explainers. |

### In progress (beta)

Upstream ships these as beta: they are excluded from the upstream plugin, and they can change or disappear without warning.

| Skill | Description |
|-------|-------------|
| [implement-spec](skills/implement-spec/) | Implement a whole spec on one branch, working the tickets as a task graph rather than a list and landing the result as a single PR. |
| [loop-me](skills/loop-me/) | Grill yourself into implementable workflow specs over multiple sessions, using the current directory as a stateful workspace. |
| [claude-handoff](skills/claude-handoff/) | Hand the current conversation off to a fresh background agent seeded with a handoff summary via `claude --bg`. |
| [setup-ts-deep-modules](skills/setup-ts-deep-modules/) | Wire dependency-cruiser into a TypeScript repo so each package is a deep module, reachable only through its entry-point files. |
| [writing-fragments](skills/writing-fragments/) | Grilling session that mines you for fragments and appends them to a single document as raw material for a future article. |
| [writing-beats](skills/writing-beats/) | Shape an article as a journey of beats, choose-your-own-adventure style, writing one beat at a time. |
| [writing-shape](skills/writing-shape/) | Take a markdown file of raw material and shape it into an article paragraph by paragraph, arguing format choices at each step. |
| [retro](skills/retro/) | Suggest improvements to the coding agent's environment after a session. Upstream marks this a stub: design notes only, not functional yet. |

### Architecture diagrams

| Skill | Description |
|-------|-------------|
| [architecture-diagrams](skills/architecture-diagrams/) | Render an architecture from a JSON spec to a draw.io `.drawio` file plus matching SVG, PNG, and standalone HTML, in any of 36 visual styles (corporate, AWS re:Invent, blueprint, TRON, ukiyo-e, LEGO, surrealist, and more). Automatic layout, AWS/Azure/GCP service icons, and a comparison gallery when several styles are rendered at once. Python 3 stdlib only; `cairosvg` optional, for PNG. |
| [diagram-picker](skills/diagram-picker/) | Ask what a diagram must show, what it is for, and what visual style to render it in, then pick the diagram type and draw it. Separates content, fidelity, and style into three independent choices, and carries a catalog of ten concrete visual styles. Hands off whole-system structure diagrams to `architecture-diagrams`. |
| [omm-scan](skills/omm-scan/) | Scan a codebase and generate `.omm/` architecture docs by perspective-driven recursive analysis: pick the perspectives that fit the project (overall architecture, request lifecycle, data flow, dependency map, storage, and others), then drill into each diagram element until it bottoms out at a leaf. |
| [omm-view](skills/omm-view/) | Start the local web viewer to explore the generated `.omm/` diagrams in a browser, auto-refreshing as the files change. |
| [omm-push](skills/omm-push/) | Push `.omm/` architecture docs to the oh-my-mermaid hosted service, handling the login, link, and push steps. Sends your architecture docs to a third-party service (`ohmymermaid.com`) and needs an account; the free tier is capped at one project. |

The three `omm-*` skills are a front end for the [`omm`](https://github.com/oh-my-mermaid/oh-my-mermaid) CLI rather than self-contained instructions. They shell out to it and will offer to `npm install -g oh-my-mermaid` if it is missing. `architecture-diagrams` and `diagram-picker` have no such dependency.

### UI & UX

| Skill | Description |
|-------|-------------|
| [ui-ux-pro-max](skills/ui-ux-pro-max/) | Searchable offline UI/UX database with a Python CLI: 88 styles, 192 product palettes and reasoning profiles, 74 font pairings, 1,934 Google Fonts, 119 UX guidelines, 105 icons, 17 motion presets, 25 chart types, and 22 technology stacks. Generates a whole design system from one query, with optional variance/motion/density dials, and persists it as a master document plus per-page overrides. |

Largest skill here by a wide margin (3.7 MB, mostly font and icon catalogs). Runs on the Python 3 standard library with no external packages and makes no network calls.
| [section-508-conformance](skills/section-508-conformance/) | Federal accessibility obligations: what Section 508 actually reaches beyond web applications, testing automated and manual and with assistive technology, writing a conformance report honestly ("supports" means everywhere), exceptions as an agency determination rather than a plan, and putting conformance in the work statement and the VCRM. |

### Framework performance

| Skill | Description |
|-------|-------------|
| [vercel-react-best-practices](skills/vercel-react-best-practices/) | 70 React and Next.js performance rules from Vercel Engineering, across eight categories ordered by impact: eliminating waterfalls and bundle size (critical), server-side and client-side data fetching, re-render and rendering performance, JavaScript micro-optimizations, and advanced patterns. Each rule is its own file with an incorrect example, a correct example, and the reasoning; `AGENTS.md` is the same content compiled into one document. |

### Analytics communication

| Skill | Description |
|-------|-------------|
| [data-storytelling](skills/data-storytelling/) | Turn analysis into a narrative that lands: setup/conflict/resolution structure, a six-beat arc from hook to call-to-action, and the three pillars (data as evidence, narrative as meaning, visuals as clarity). `references/details.md` carries worked story frameworks end to end. |

### Operations & security

| Skill | Description |
|-------|-------------|
| [incident-response](skills/incident-response/) | Run a live production incident and close it out: severity triage, stabilize before diagnosing, timeline reconstruction from timestamped artifacts, blameless postmortem, and turning the fix into a runbook. Hands off to the RCCA skills for root cause once the incident is closed, rather than during it. |
| [threat-modeling](skills/threat-modeling/) | Find security weaknesses in a design before they are built: STRIDE applied per element over a data-flow model with explicit trust boundaries, then each mitigation traced out to a requirement and mapped to its NIST SP 800-53 control family. |

### Proposal bridge

| Skill | Description |
|-------|-------------|
| [engineering-to-proposal](skills/engineering-to-proposal/) | Turn delivered engineering work into proposal evidence: harvest past-performance material from a finished project, build a technical volume from a real architecture, and crosswalk delivered requirements into compliance-matrix rows. Every claim traces to an artifact or is marked unsupported. |

### Systems engineering management

The technical-management layer above the design skills: what could stop the program, how each requirement gets proven, what state the system is in, and whether a gate should pass.

| Skill | Description |
|-------|-------------|
| [verification-validation](skills/verification-validation/) | Plan and run V&V: the four methods (inspection, analysis, demonstration, test), a VCRM mapping every requirement to its method, level, event and evidence, test campaign sequencing, and honest judgment of whether evidence actually closes a requirement. Consumes `requirements-dev` output; feeds `technical-reviews`. |
| [risk-management](skills/risk-management/) | A programmatic risk register: if–then–because risk statements, 1–5 likelihood and consequence on published scales, inherent versus residual scoring, the four handling strategies, triggers, and burn-down. Distinct from `fmea-analysis`, which analyzes design failure modes rather than program exposure. |
| [technical-reviews](skills/technical-reviews/) | Plan, run and close SRR, SFR, PDR, CDR, TRR and FCA/PCA gates: entry and exit criteria per gate, the artifact package each depends on, written RIDs before the meeting, four honest outcomes, and action-item closure. Establishes the baselines that `configuration-management` then holds. |
| [interface-control](skills/interface-control/) | Govern the boundary between two things that must work together: ICD authoring across all eight layers from transport to lifecycle, the assumptions each side makes about the other, two-party signature, and interface change control. `system-dev` models interfaces; this is the agreement about them. |
| [measures-of-effectiveness](skills/measures-of-effectiveness/) | Define and track MOEs, MOPs, KPPs and TPMs: threshold and objective for every measure, planned profiles with tolerance bands, honest source labeling (measured, analyzed, estimated), and the three failure patterns that make a tracking chart worse than none. |
| [configuration-management](skills/configuration-management/) | Control what the system is: configuration items, the functional, allocated and product baselines, change control with a real impact assessment (including which verification a change invalidates), deviations versus waivers, FCA/PCA audits, and status accounting. |
| [trl-assessment](skills/trl-assessment/) | Assess technology readiness on TRL 1–9 against demonstrated evidence rather than confidence, identify critical technology elements, and plan maturation level by level with fallbacks and decision points. Covers MRL and IRL where a program requires them. |

### Technical writing

The documents you produce and review, as distinct from the publishing formats below, which cover how to format a paper for a venue.

| Skill | Description |
|-------|-------------|
| [proposal-writing](skills/proposal-writing/) | Write the RFP response itself: Section M as the scoring rubric and Section L as the format it expects, a compliance matrix built before any prose, annotated outlines and storyboards, theme-proof-consequence sections, action captions that let a graphic carry its claim, and what each color team review actually checks. Picks up where `solution-shaping` stops and consumes `engineering-to-proposal` evidence. |
| [white-paper-and-baa](skills/white-paper-and-baa/) | White papers and research proposals for BAAs, CSOs, SBIR and STTR: a white paper earns an invitation rather than winning an award, the falsifiable claim that replaces "leverages AI/ML", naming your own hard part, and the SBIR phase traps — answering the topic as written, eligibility, and transition scored from Phase I. |
| [technical-editing](skills/technical-editing/) | Edit someone else's technical writing: the four levels of edit and why inverting their order wastes the work, the substantive pass, where technical prose actually fails, plain language for a non-engineer reader, and review comments phrased to be accepted rather than defended against. |
| [procedural-documentation](skills/procedural-documentation/) | Instructions someone follows while doing something: task analysis before writing, one action per step, warnings placed before the hazard rather than after it, observable results so a failed step cannot be carried forward, recovery paths and stop conditions, and validation by watching someone follow it. |
| [test-report](skills/test-report/) | The document that delivers test results: as-tested configuration recorded so results can support a fielding decision, results organized by objective rather than chronology, deficiencies categorized by operational impact, and the limitations section that decides whether the report survives scrutiny. Sits after `test-and-evaluation` plans the event and `verification-validation` judges the evidence. |
| [sow-and-pws](skills/sow-and-pws/) | Write the document that defines the work: SOO versus PWS versus SOW and who owns the risk of the method being wrong, performance standards with a measure and an AQL, why product requirements in a work statement make both documents unverifiable, and CDRLs and DIDs as real priced scope. |
| [briefing-deck](skills/briefing-deck/) | Briefings that work when presented: BLUF because senior audiences interrupt, slide titles written as assertions so a forwarded deck still argues, backup that carries the proof, the five questions a decision brief must already answer, and rehearsing to two-thirds of the scheduled slot. |
| [invention-disclosure](skills/invention-disclosure/) | Protect an idea before publishing it: the disclosure record written while the work is fresh, inventorship as a legal determination rather than a courtesy list, patent versus trade secret, subject-invention reporting on federal contracts, and the timing trap — publishing first can forfeit foreign patent rights outright. Not legal advice. |

### Hardware product development

Developing a physical product — tactical edge compute, networking and sensor payload hardware — as distinct from running a contract, which the program skills cover.

| Skill | Description |
|-------|-------------|
| [hardware-product-development](skills/hardware-product-development/) | The realization lifecycle and what each build proves, from breadboard through EVT, DVT and PVT. Everything follows from getting very few iterations: front-load learning into the cheap part of the program, budget board spins rather than hiding them, design boards that can be debugged, and freeze in stages with mechanical first. |
| [mosa-and-open-standards](skills/mosa-and-open-standards/) | A modular open systems approach that survives examination: module boundaries placed where change and second sources are real, the OpenVPX, SOSA, CMOSS, FACE and VICTORY ecosystem, key interfaces with real ICDs and data rights behind them, and a claim written so it can be checked. The enabling environment is where most MOSA efforts fail, and it is a contracting problem rather than an architectural one. |
| [ruggedization-and-environmental-qual](skills/ruggedization-and-environmental-qual/) | MIL-STD-810 as a tailoring framework rather than a pass/fail specification — there is no such thing as "810 certified". The life cycle environmental profile built before any method is selected, transport and storage included, design for vibration and condensation and ingress, and a campaign that pre-qualifies on an engineering unit. |
| [emi-emc-and-tempest](skills/emi-emc-and-tempest/) | Where tactical hardware programs actually fail, and they fail at the end: requirement selection by platform, the design decisions taken in the first weeks that set a result measured in the last, pigtail shield terminations and split reference planes as the classic causes, pre-compliance testing as the highest-return activity, and emanations security scoped at an unclassified level. |
| [swap-and-thermal-budgeting](skills/swap-and-thermal-budgeting/) | Fitting the envelope: worst-case power against real platform electrical characteristics including inrush and hold-up, the junction-to-ambient thermal path traced stage by stage, altitude degrading convection as the argument for conduction cooling, and compute traded against thermal headroom explicitly. Cooling is the binding constraint more often than power. |
| [component-selection-and-obsolescence](skills/component-selection-and-obsolescence/) | Commercial silicon lives three to five years and the platform twenty to thirty, so obsolescence is a design activity: life cycle position assessed at selection, alternates pre-identified, continuous monitoring with an engineering owner, the six responses and their real costs, and counterfeit avoidance as a system rather than a habit. |
| [manufacturing-and-npi](skills/manufacturing-and-npi/) | Prototype to repeatable production: DFM, DFA and DFT run with the fabricator before layout is final, contract manufacturer qualification including change notification so a substitution cannot invalidate qualification silently, the production test stack, a pilot build watched without helping, and yield as a design output the cost model depends on. |
| [embedded-firmware-and-secure-boot](skills/embedded-firmware-and-secure-boot/) | The software on the box: what belongs in firmware and the twenty-year obligation that follows, a boot chain anchored in hardware with anti-rollback, update designed for the disconnected case with two images and automatic rollback, zeroization and tamper response with its false-trigger risk, and archiving the toolchain rather than just the source. |
| [product-management](skills/product-management/) | Running a product rather than a program: definition from demand across customers rather than one sponsor's SOW, unit cost targeted early and designed to, break-even volume stated, configuration preferred over variant proliferation, and a planned technology refresh rather than one forced by an end-of-life notice. |

### Defense cyber & accreditation

| Skill | Description |
|-------|-------------|
| [rmf-ato](skills/rmf-ato/) | Run the Risk Management Framework and assemble an authorization package: preparation (AO, boundary, common controls), categorization against FIPS 199 / CNSSI 1253, control selection and tailoring with defensible reasons, the SSP written during implementation rather than after, assessment preparation, the AO decision, and continuous monitoring. Consumes `threat-modeling` findings as control rationale. |
| [zero-trust-architecture](skills/zero-trust-architecture/) | Design and argue a zero trust architecture across the seven DoD pillars, from the protect surface and transaction flows outward, with per-pillar target-versus-advanced maturity and the visibility that lets enforcement be demonstrated rather than asserted. |
| [stig-and-hardening](skills/stig-and-hardening/) | Apply STIGs, SRGs and CIS benchmarks, verify by SCAP scan rather than by assertion, tailor with reasons that survive an assessor reading them cold, and stop configuration drift. Feeds `rmf-ato` as control evidence. |
| [cmmc-readiness](skills/cmmc-readiness/) | Your own company's compliance rather than a delivered system's: DFARS 7012/7019/7020/7021, CUI discovery and scoping, 800-171 assessment against the 800-171A objectives, honest SPRS scoring, and C3PAO assessment preparation. |
| [supply-chain-security](skills/supply-chain-security/) | SBOM generation and consumption, the SSDF practice groups and attestation, artifact provenance and signing, and a vulnerability response runbook built around one measure: how long it takes to answer "are we affected". |
| [industrial-security](skills/industrial-security/) | Classified work as a cleared contractor: facility clearance and what it does not authorize, personnel clearances as a schedule item rather than an administrative one, the DD 254 read during the pursuit, foreign ownership and influence, insider threat and reporting obligations, and what classified work costs an estimate and a schedule. |

### Test, evaluation & digital engineering

| Skill | Description |
|-------|-------------|
| [test-and-evaluation](skills/test-and-evaluation/) | DoD T&E: developmental versus operational test, TEMP structure, the evaluation framework from critical operational issues down to data elements, the six cybersecurity T&E phases, and VV&A for models and simulation. Sits above `verification-validation`, which proves requirements rather than fieldability. |
| [digital-engineering](skills/digital-engineering/) | Digital engineering as DoD means it: an authoritative source of truth that is enforced rather than declared, SysML modeled to answer questions rather than for completeness, the three digital thread links worth building first, model governance and curation, and when a digital twin earns its cost. Extends `system-dev`. |
| [mbse-sysml](skills/mbse-sysml/) | The MBSE modeling practice itself: writing down the questions the model must answer before opening a tool, the four pillars with effort put where it is usually missing (behavior and parametrics rather than more structure), allocation queries that find orphans in both directions, depth that follows responsibility boundaries, and the SysML v1 versus v2 decision. `digital-engineering` covers the strategy; this covers the model. |
| [system-safety](skills/system-safety/) | Run a system safety program: hazard identification from several directions, severity and probability assessed before and after mitigation, the order of precedence with procedure named as the weakest rung, residual risk accepted by a named authority rather than by engineering judgment, and software assessed by control authority rather than a failure rate. Uses `fault-tree-analysis` and `fmea-analysis` as techniques. |
| [reliability-and-sustainment](skills/reliability-and-sustainment/) | Design for and prove RAM and supportability: availability as the requirement that matters, prediction for comparison and growth for achievement, maintainability designed early or not at all, the integrated product support elements, level of repair analysis, and comparing options on life-cycle rather than acquisition cost. |
| [human-systems-integration](skills/human-systems-integration/) | Design the system around the people who operate and maintain it: the HSI domains and the trades between them, deliberate function allocation including the takeover, measurable human performance requirements instead of "user friendly", task and workload analysis, and manning that follows from analysis rather than from the legacy figure. |
| [technical-pilot](skills/technical-pilot/) | Running a pilot that leads somewhere rather than succeeding and dying: the decision it informs and who makes it, measurable criteria agreed before launch, and the transition plan — funding, vehicle, accreditation, operational owner — established before the pilot starts. Data and network access are what actually kill pilots, so every lead-time item begins at kickoff. |

### Networks

| Skill | Description |
|-------|-------------|
| [network-architecture](skills/network-architecture/) | Network solutions for defense programs: mission flows before topology, designing for the disconnected case first, layered transport diversity with explicit failover behavior, segmentation that matches the zero trust boundaries, DoDIN connection lead times, and JADC2 framing that turns on data and decision timelines rather than diagrams. |
| [cloud-architecture](skills/cloud-architecture/) | Cloud for a government customer: the impact level decided before design because it determines the service catalog, what is inherited from the provider and what is not, the six migration approaches with rehost named honestly, landing zone before workloads, connectivity as the real schedule risk, and cost modeled at production volume including egress. |
| [devsecops-pipeline](skills/devsecops-pipeline/) | The pipeline that delivers continuously and safely: what a green pipeline asserts, gates ordered by feedback speed, SBOM and provenance generated at build time, mapping gates to controls so continuous authorization has an argument behind it, and keeping it fast enough that nobody routes around it. |
| [modernization-and-migration](skills/modernization-and-migration/) | Replace or move a system that is already running: establishing ground truth before deciding, disposition chosen per component including retire and retain, strangling incrementally behind a seam rather than a big-bang rewrite, data as the part that fails cutovers, and planning rollback before cutover. |

### Artificial intelligence

| Skill | Description |
|-------|-------------|
| [ai-governance](skills/ai-governance/) | Govern an AI system so its risk is managed and demonstrable: the NIST AI RMF functions, use-case mapping with an explicit operating envelope, impact determination, DoD Responsible AI principles, and human oversight designed so the reviewer can actually disagree. Consumes `ai-evaluation` as its Measure function. |
| [ai-policy-and-training](skills/ai-policy-and-training/) | Write the company's AI use policy with a source marked on every clause, then build the staff training deck from it, with speaker notes, a quiz, and a policy reference on every slide. For one AI system use `ai-governance`. |
| [ai-vendor-vetter](skills/ai-vendor-vetter/) | Decide whether an AI tool may be used at work, with which information, on what conditions, and who has to sign. Covers banned sources, the model underneath, training and retention, FedRAMP and DFARS, and export control, and keeps a dated evidence record. |
| [ai-evaluation](skills/ai-evaluation/) | Prove an AI system is good enough to field: acceptance criteria set before measuring, evaluation sets representative of deployment rather than training, metrics matched to the decision, validated human review, per-case regression diffing, and a failure taxonomy that says which failures are caught downstream. AI TEVV sits inside `test-and-evaluation`. |
| [ai-solution-architecture](skills/ai-solution-architecture/) | Choose and justify an AI architecture: prompting through retrieval, fine-tuning and agentic in ascending order of commitment, model selection as a trade, and the failure design — unavailability, malformed output, confidently wrong output, refusal, logging — that separates a system from a demo. |
| [ai-cost-modeling](skills/ai-cost-modeling/) | What an AI solution costs at contract volume: cost per unit of work rather than per token, the consumers people miss (system prompts, retrieved context, retries, agentic step tails, conversation growth), the levers in order of effect, and the commercial shape under a given contract type. |
| [data-strategy-and-governance](skills/data-strategy-and-governance/) | Make data usable and trustworthy: start from decisions rather than an inventory, named owners per domain, quality thresholds set per use, lineage captured from pipelines rather than written in a document, retention driven by obligation, and governance fast enough that shadow copies do not appear. Sits upstream of `ai-evaluation` and `ai-governance`. |
| [edge-ai-deployment](skills/edge-ai-deployment/) | Inference on constrained, disconnected or classified hardware — the case `ai-solution-architecture` and `ai-cost-modeling` both name as a different problem and neither covers. On-device versus reachback decided by data gravity as much as latency, model selection against memory bandwidth and a thermal budget rather than a cloud bill, compression measured on your own evaluation set per class, evaluating a device you cannot collect telemetry from, and model updates signed and delivered like firmware. |
| [agentic-system-design](skills/agentic-system-design/) | Designing a system whose output is a trajectory rather than an answer: establishing that you need an agent rather than a pipeline, the tool surface as both capability boundary and attack surface, one loop until it demonstrably fails, stop conditions and budgets, and evaluating outcome, path and each call. The error arithmetic — 95% per step over twenty steps is 36% — explains most disappointing agentic systems. |

### Program & contract

| Skill | Description |
|-------|-------------|
| [earned-value-management](skills/earned-value-management/) | Read and run EVM: the three numbers and what the derived indices mean, why SPI misleads late in a program, EAC methods and the TCPI reality check, the measurement-method choices that decide whether the baseline is honest, and variance analysis that names causes rather than restating arithmetic. |
| [contract-vehicles-and-clauses](skills/contract-vehicles-and-clauses/) | What a contract type and its clauses commit you to: who carries risk under each type, CLIN structure and funding, CDRLs as real scope, data rights and what determines them, the changes clause and constructive change, and flow-down. Engineering consequences, not legal advice. |
| [export-control-and-markings](skills/export-control-and-markings/) | Handle export-controlled and CUI material correctly: ITAR versus EAR, deemed exports and why cloud and AI services are transmissions, the CUI marking system, distribution statements A through F, and a pre-release checklist. A guardrail, with a bias toward asking before disclosing. |
| [cost-estimating-and-boe](skills/cost-estimating-and-boe/) | Estimate what work costs and write the basis that justifies it: the four estimating methods and when each is right, estimating against the WBS, labor category and rate mapping, a BOE traceable to sources a third party can inspect, cost realism versus price reasonableness, and management reserve sized from the risk register rather than as a flat percentage. |
| [wbs-and-scheduling](skills/wbs-and-scheduling/) | Build the artifacts `earned-value-management` reads: product-oriented decomposition and the 100% rule, control accounts and work packages with discrete measurable output, schedules whose logic drives dates rather than the reverse, critical path and float, the schedule health checks including the critical path test, and schedule risk analysis reported by driver. |
| [capture-management](skills/capture-management/) | Run the pursuit before the RFP arrives: qualification with evidence rather than optimism, customer and competitive intelligence, legitimate requirement shaping and where the OCI line sits, black hat done as a real bid rather than a logo slide, price-to-win as a decision rather than a target to hit, and the handoff into the proposal chain. |
| [teaming-and-subcontracts](skills/teaming-and-subcontracts/) | Decide who does the work and on what terms: prime versus sub, make-or-buy including the integration cost people omit, work share defined by WBS element rather than percentage, small business obligations, organizational conflicts of interest checked at qualification, deliberate clause flow-down, and managing a supplier after award. |
| [program-startup](skills/program-startup/) | Stand up a program after award: reading the contract you actually won rather than the proposal, the CDRL calendar in week one, clearance lead times as the usual critical path, the three baselines, documenting what government-furnished property actually arrived, and setting the customer working pattern while it is still being set. |
| [agile-on-a-government-contract](skills/agile-on-a-government-contract/) | Iterative delivery inside a contract written for waterfall: making the contract permit iteration by contracting capabilities rather than enumerated requirements, mapping sprints to control accounts so EVM and agile coexist, earning value on accepted work rather than effort, a government product owner who can actually decide, contract obligations inside the definition of done, and a release cadence the authorization can keep up with. |
| [program-recovery](skills/program-recovery/) | Turn around a program in trouble: the diagnosis that decides everything — was the baseline ever achievable, or is this an execution problem — since the two need opposite responses. The six options and what each costs, a get-well plan that names what actually changes, telling the customer while descope is still a choice, and knowing when a program cannot be recovered. Acts on what `earned-value-management` measures. |
| [lessons-learned](skills/lessons-learned/) | Capture what a program learned so the next one benefits: designed against the six reasons it normally fails, captured at gates rather than at close-out, written with four parts so it is actionable, and pushed into the template or checklist where the work happens rather than filed in a repository nobody searches. The best system is one where the lesson changes the artifact and nobody has to remember it. |

### Executive & professional practice

| Skill | Description |
|-------|-------------|
| [solution-shaping](skills/solution-shaping/) | Shape the technical solution before the proposal exists: the customer's actual problem rather than the stated requirement, an evaluation-factor crosswalk, discriminators tested against four conditions, competitive position including transition risk, and a descope ladder agreed before the price forces one. |
| [executive-decision-memo](skills/executive-decision-memo/) | The one-page memo that gets a decision from someone who will read it without you: the ask in the first line, why now, options with a recommendation, and what executives actually check — total cost, the do-nothing case, the real risk, and who disagrees. |
| [business-case](skills/business-case/) | Argue for a course of action against doing nothing: complete costing including internal labor and opportunity cost, benefits separated into hard, soft and strategic rather than converted optimistically, payback and NPV with a stated discount rate, and sensitivity that names what would have to be true for this to be a bad decision. |
| [applied-statistics](skills/applied-statistics/) | Statistics on real decisions: sizing the sample before collecting, choosing the test by question and data, reporting effect sizes with intervals rather than p-values alone, experiment design that isolates what you are testing, and the seven questions that find most defects in someone else's analysis. |
| [structured-interviewing](skills/structured-interviewing/) | Interviews that predict performance: attributes with described evidence, a scorecard written before anyone is seen, behavioral and work-sample questions, and independent scoring before debrief — the single highest-leverage rule in the process. |
| [performance-feedback](skills/performance-feedback/) | Feedback that changes behavior: behavior, effect, and ask; one-to-ones that belong to the other person; reviews where nothing is a surprise; and performance conversations where the person leaves knowing they had one. |
| [manuscript-submission](skills/manuscript-submission/) | Get a paper through peer review: venue choice before finishing, submission preparation, reading a decision properly, the response-to-reviewers document that is frequently done badly, handling rejection, and reviewing others' work. |
| [technology-roadmapping](skills/technology-roadmapping/) | Decide what capability to build, when, and for whom across a portfolio: demand and need dates first rather than collecting what each unit already intended, finding duplication and the gaps nobody owns, horizons funded separately so the near term does not consume the pipeline, and kill criteria written before an investment starts. |
| [quality-management-system](skills/quality-management-system/) | A QMS people actually use: which standard and why, documenting what happens rather than an idealized process, governed tailoring, corrective action that names a cause and has its effectiveness verified, audits that find things before an external auditor does, and measuring escaped defects rather than certification status. |
| [technical-workshop-facilitation](skills/technical-workshop-facilitation/) | Run a technical session that reaches a decision: one purpose per session, the decision rule stated at the start, separating divergence from convergence, and naming which of the four kinds of disagreement is actually in the room — the interest-based one being what derails cross-unit sessions and cannot be settled technically. |
| [organizational-change](skills/organizational-change/) | Get a delivered system actually used: what each affected group loses rather than gains, involvement while the design can still change, a pilot whose findings are acted on before expanding, the productivity dip named in advance, and measuring adoption and outcome rather than deployment. |
| [resource-and-capacity-management](skills/resource-and-capacity-management/) | Match the people you have to the work you have committed to: capacity as available skilled people rather than headcount, the pipeline weighted by honest pWin, why planning at full utilization makes everything late, protecting the constrained few who sit on every critical path, hiring worked backward from need dates through clearance lead time, and modeling what happens if you win everything you are bidding. |
| [negotiation](skills/negotiation/) | Preparing for and running a negotiation, which `contract-vehicles-and-clauses` explicitly scopes out: interests rather than positions, both walk-aways decided in advance, bundling issues so there is something to trade, never conceding without getting, and negotiating with someone you will work alongside for years — where a deal the other side cannot perform is not a win. |
| [business-unit-finance](skills/business-unit-finance/) | The numbers a business unit is run on: bookings, backlog, revenue and cash as four different things, indirect rates as a competitiveness lever engineering rarely knows about, where program margin actually goes, B&P and IRAD as investment budgets with rules, and reading a program's financial health while intervention is still cheap. Not accounting advice. |

### Strategy & business analysis

Working frameworks, not explanations of them. Every skill here takes your inputs as a small spec, runs a script, and writes finished files: an Excel workbook, plus a Word memo and an interactive HTML page in most cases.

| Skill | Description |
|-------|-------------|
| [issue-tree-decomposer](skills/issue-tree-decomposer/) | Break a messy problem into a MECE logic tree, either a why-tree for causes or a how-tree for levers, then rank the branches so the team knows what to test first. |
| [decision-tree-ev](skills/decision-tree-ev/) | Choose under uncertainty: decisions, chances and payoffs rolled back to expected value, the best path, and a recommendation. `trade-study-analysis` scores options on criteria; this one works from probabilities. |
| [two-by-two-matrix](skills/two-by-two-matrix/) | Sort any list into four quadrants on two dimensions, impact versus effort by default, with an action for each quadrant. |
| [market-entry-assessment](skills/market-entry-assessment/) | PESTEL, Five Forces and SWOT chained into one weighted score and a go, conditional go or no-go verdict. Handles one market in depth or several ranked against each other. |
| [portfolio-analyzer](skills/portfolio-analyzer/) | Classify business units or products on the GE-McKinsey nine-box and the BCG growth-share matrix, with an allocation table and a strategy memo. |
| [three-horizons-planner](skills/three-horizons-planner/) | Sort initiatives into core, emerging and future bets, total the investment in each, and flag a portfolio that is starving the future. |
| [value-chain-analyzer](skills/value-chain-analyzer/) | Score the nine Porter activities on cost share, strength and differentiation to show where the business creates value and where it only spends. |
| [vrio-analyzer](skills/vrio-analyzer/) | Test which resources and capabilities are a lasting advantage, which are temporary, and which are only parity. |
| [mckinsey-7s](skills/mckinsey-7s/) | Score the seven elements of an organization against where they need to be and flag the pairs that pull against each other. |
| [influence-model-planner](skills/influence-model-planner/) | A change plan built on four levers: role modeling, understanding, reinforcement and skills. Any lever scored 2 or below is flagged as a gap that can sink the change. |
| [kpi-scorecard-builder](skills/kpi-scorecard-builder/) | Break a top metric into the drivers that roll up to it, or lay KPIs out as a Balanced Scorecard with targets, status and owners. |
| [raci-sipoc-builder](skills/raci-sipoc-builder/) | Assign who is responsible, accountable, consulted and informed, with the rules checked automatically, and map the process from supplier to customer. |
| [six-sigma-walkthrough](skills/six-sigma-walkthrough/) | Fix or design a process in phases: root cause analysis, DMAIC for an existing process, DMADV for a new one. The RCCA skills go deeper on a single failure. |

### Decks & storylines

Consulting-style decks, from raw notes to build instructions. Start with `mck-workflow` for the whole pipeline, or run one step on its own.

| Skill | Description |
|-------|-------------|
| [mck-workflow](skills/mck-workflow/) | Run the five steps in order with a checkpoint after each: deck content, title review, storyline review, content review, build instructions. |
| [mck-ghost-deck](skills/mck-ghost-deck/) | Turn meeting notes or a transcript into a titles-only outline and a three-sentence story. The fast first pass. |
| [mck-deck-builder](skills/mck-deck-builder/) | Build full deck content from project context: action titles, proving bullets, callouts, speaker notes and source tags. |
| [mck-action-title-reviewer](skills/mck-action-title-reviewer/) | Score every slide title from 0 to 100 and revise until each one reaches 90. |
| [mck-storyline-reviewer](skills/mck-storyline-reviewer/) | Read the titles in order and judge whether they tell a complete story: situation, complication, resolution. |
| [mck-slide-content-reviewer](skills/mck-slide-content-reviewer/) | Check that every bullet proves its title instead of sitting near it, and check the numbers against the source documents. |
| [mck-pyramid-checker](skills/mck-pyramid-checker/) | Audit a memo, one-pager or executive summary for answer-first structure. The one skill in this group that is not about slides. |
| [mck-pptx-briefing-generator](skills/mck-pptx-briefing-generator/) | Turn finished slide content into paste-ready build instructions for Claude in PowerPoint, with colors, layouts and dimensions. |
| [action-title-reviewer](skills/action-title-reviewer/) | An earlier copy of `mck-action-title-reviewer` that points at older skill names. Install the `mck-` version instead. |

### Federal capture & proposals

These produce the document or the spreadsheet. The judgment behind them lives in `capture-management`, `solution-shaping` and `proposal-writing`.

| Skill | Description |
|-------|-------------|
| [bid-no-bid-scorecard](skills/bid-no-bid-scorecard/) | Score an opportunity on the Shipley five-factor weighted model and return a recommendation, the flags, and what is still missing. |
| [capture-plan-generator](skills/capture-plan-generator/) | Draft a Shipley-format capture plan where every element carries evidence or is marked as an open question. |
| [rfp-shredder](skills/rfp-shredder/) | Pull every requirement out of a solicitation word for word into a structured matrix, with the section it came from. |
| [compliance-matrix-builder](skills/compliance-matrix-builder/) | Take the shredded RFP and crosswalk Sections L, M, C and J with owners and status, and list the orphans that match nothing. |
| [win-theme-discriminator-generator](skills/win-theme-discriminator-generator/) | Write themes as feature, benefit, proof and discriminator, and sort claimed strengths into real discriminators, me-toos and ghosts. |
| [executive-summary-builder](skills/executive-summary-builder/) | Draft the four-box executive summary: customer first, themes worked in, strengths called out. |
| [past-performance-volume-drafter](skills/past-performance-volume-drafter/) | Build the relevance matrix and the per-contract narratives in the order CPARS evaluates them. |

### Writing & notes

| Skill | Description |
|-------|-------------|
| [ai-fingerprint](skills/ai-fingerprint/) | Write in the owner's voice and strip the patterns that make text read as machine-written. Holds the guardrails and the voice profile. Replaces `anti-ai-writing` when both are installed. |
| [anti-ai-writing](skills/anti-ai-writing/) | The general rules without the personal voice profile, with before and after examples for each pattern. |
| [army-writing](skills/army-writing/) | Army memorandums, correspondence, staff papers and military email: bottom line up front, active voice, and the regulation's format. |
| [ste-writing](skills/ste-writing/) | Write or audit procedures, warnings and maintenance steps against ASD-STE100 Simplified Technical English, with a checker script. |
| [ste-explain](skills/ste-explain/) | The everyday version: explain or rewrite ordinary prose in that clear, short style without the compliance check. |
| [ieee-writing](skills/ieee-writing/) | IEEE citations, reference lists and manuscript structure, including converting from other styles, with a checker script. `ieee-publishing` goes further, enforcing the format through the LaTeX class and a validator. |
| [executive-meeting-notes](skills/executive-meeting-notes/) | Turn a transcript into a record that survives scrutiny: bottom line first, then 14 sections covering decisions, votes, dissent, actions, risks and gaps. It extracts; it does not summarize. |
| [meeting-notes](skills/meeting-notes/) | The short version: action items, owners and deadlines from a transcript. |
| [astrion-ai-weekly-brief](skills/astrion-ai-weekly-brief/) | Package a week's AI defense news into the branded Word brief: masthead, bottom line, three sections and a closing So What. It formats what you give it and does not do the research. |

### Brands & images

Each brand skill carries its own colors, fonts, logos and layout rules. Install one per brand; two for the same brand will compete.

| Skill | Description |
|-------|-------------|
| [brand-kit](skills/brand-kit/) | Every personal palette and the S&L Milestone brand in one skill: six approved palettes, eleven candidate systems, 120 icons, and scripts for tokens and avatars. Name the brand or palette and it applies it. |
| [sl-advanced-systems](skills/sl-advanced-systems/) | S&L Advanced Systems: the Signal Blue palette, logo, fonts, icon library and Word rules, with scripts that build and check documents and decks. The current brand for the consulting practice. |
| [sl-milestone-branding](skills/sl-milestone-branding/) | The earlier consulting brand, replaced by `sl-advanced-systems`. |
| [shane-turner-branding](skills/shane-turner-branding/) | The personal brand and its six palettes on their own. `brand-kit` covers the same ground and more. |
| [astrion-2026-brand](skills/astrion-2026-brand/) | The 2026 Astrion identity for decks, documents, web pages and social posts: palette, type, wordmark, voice, imagery, the PowerPoint template, and builders for Word and HTML. |
| [brand-check](skills/brand-check/) | Audit a finished file against the 2026 Astrion brand: retired colors and fonts, leftover template copy, style slips, and markings to verify. |
| [astrion-branding](skills/astrion-branding/) | The 2025 Astrion standards, replaced by `astrion-2026-brand`. Kept for older documents. |
| [mcbranding](skills/mcbranding/) | A high-contrast consulting look: deep blue on white, serif headlines, and numbered exhibits whose titles state the finding. |
| [ai-image-prompt-builder](skills/ai-image-prompt-builder/) | Turn a rough picture idea into a detailed prompt for an image generator, using seven elements. |

### 3D & video

| Skill | Description |
|-------|-------------|
| [sketch-to-3d](skills/sketch-to-3d/) | Turn a 3D model into a marker sketch that draws itself on, then wipes to the real render. Makes a video at any size, with a see-through version for editing over footage, or a live version for a website. Opens GLB, OBJ, STL, FBX and other mesh files, STEP parts after a short conversion, and objects written in three.js. Needs Node 18 and ffmpeg; its setup script installs the rest once. |

### Technical publishing

| Skill | Description |
|-------|-------------|
| [ieee-publishing](skills/ieee-publishing/) | Write, format, validate and submit IEEE papers with formatting enforced by the IEEEtran document class and verified by a script rather than remembered: the venue established before drafting, a scaffolder for conference, journal, Access, Letters, Magazine and double-blind variants, and a validator over LaTeX, Word and PDF covering caption placement, float and mention order, cross-references, bibliography and font embedding. No manuscript is handed back until validation passes. |
| [dod-technical-report](skills/dod-technical-report/) | DoD technical reports for DTIC and contract delivery: the three determinations made before writing, report structure, and the SF 298 block by block — with the abstract and subject terms that decide whether the report is ever retrieved again. |
| [nasa-sti](skills/nasa-sti/) | NASA STI reports: the series types and which one a contractor produces, the self-contained Summary, subject categories, availability determination, and the review path. Export control is not softened by the sponsor being civil. |
| [acm-paper](skills/acm-paper/) | ACM venues via the `acmart` class: format options set by the venue, required CCS concepts and rights commands, and the difference that produces real rework — ACM orders references alphabetically where IEEE orders by first appearance. |
| [apa-7](skills/apa-7/) | APA 7th edition: student versus professional papers, the five heading levels including the two that run into the paragraph, author–date citation with `et al.` from the first citation, sentence-case titles, and the statistics conventions reviewers in these fields notice. |
| [chicago-turabian](skills/chicago-turabian/) | Chicago's two citation systems and how to choose: notes–bibliography for archives, government documents and policy writing; author–date where the date should be visible. Turabian as the student adaptation. |
| [latex-authoring](skills/latex-authoring/) | Building any of the above in LaTeX: writing into a publisher's class rather than fighting it, BibTeX versus BibLaTeX and the brace-protection problem, float placement, the compile sequence, and the errors worth recognizing on sight. |

## Attribution

Most skills here are vendored from their upstream repositories, each redistributed under the MIT License (a copy is included in every skill directory). Skills written for this repository are listed under [Original skills](#original-skills) and carry no third-party license. Skills copied from the owner's Claude account are covered under [Account skills](#account-skills).

One repo-wide edit is applied on top of every vendored copy: British spellings in prose are converted to US English, so the whole collection reads in one dialect. Nothing else is touched — no logic, no structure, no code identifiers, and no data files, since font names, icon names, CSS keywords and lookup keys are not prose. The 18 vendored skills this affected are named in the sections below; every other vendored skill was already US English and remains byte-identical to upstream. One of the 18, `sketch-to-3d`, was also extended, and [its section](#dannystuartsketch-to-3d) says how.

### ddunnock/claude-plugins

The [Systems engineering](#systems-engineering), [RCCA](#root-cause--quality-analysis-rcca), and [Documentation, research & tooling](#documentation-research--tooling) skills come from [ddunnock/claude-plugins](https://github.com/ddunnock/claude-plugins) at commit [`e22db30`](https://github.com/ddunnock/claude-plugins/tree/e22db30ce9da9ff3686cda59edd8855443451ba0/skills), authored by David Dunnock.

Omitted from the copy: the upstream author's internal planning history (`system-dev/.planning/`) and a committed code-index artifact (`concept-dev/.codegraph/`). All functional content (SKILL.md files, commands, agents, schemas, scripts, templates, tests, references, data, plugin manifests) is included.

Modified from upstream: the US English spelling conversion described above, in `documentation-architect` (1 line) and `research-opportunity-investigator` (8 lines). The rest of this collection is unmodified.

Known upstream test-suite quirks at this commit (vendored as-is): 6 ReqIF-export tests fail in `requirements-dev` and one stale test module (`test_report_gen.py`) in `skill-tester` imports a function its script no longer exports; both reproduce identically in the upstream repository. The upstream repo also hosts MCP servers (`session-memory`, `knowledge-mcp`) that are not part of this skills collection.

### mattpocock/skills

The [Engineering workflow](#engineering-workflow), [Productivity](#productivity), [Misc tooling](#misc-tooling), and [In progress](#in-progress-beta) skills come from [mattpocock/skills](https://github.com/mattpocock/skills) at commit [`6654f6b`](https://github.com/mattpocock/skills/tree/6654f6b60cd9d5be8b54c6fafe44346dabeb3b76/skills), authored by Matt Pocock.

Upstream groups its skills into `skills/engineering/`, `skills/productivity/`, `skills/misc/`, and `skills/in-progress/`. Those buckets are flattened here to match this repo's one-directory-per-skill layout, and are preserved as the section headings above. Skill directory contents are otherwise byte-identical to upstream, including each skill's supporting reference files, `scripts/`, and `agents/openai.yaml`.

Modified from upstream: the US English spelling conversion described above, in `ask-matt`, `code-review`, `codebase-design`, `diagnosing-bugs`, `handoff`, `improve-codebase-architecture`, `prototype`, `resolving-merge-conflicts`, `setup-matt-pocock-skills`, `setup-ts-deep-modules`, `teach`, `to-tickets`, `triage`, `wayfinder` and `writing-for-agents` — 55 lines across the 15. The rest of this collection is byte-identical.

Omitted from the copy: upstream repo infrastructure that is not skill content (`docs/` marketing pages, `.agents/`, `.changeset/`, `.github/`, `CHANGELOG.md`, `CLAUDE.md`, `CONTEXT.md`, `package.json`, `scripts/`) and the root `.claude-plugin/` manifests, which describe the upstream plugin rather than these vendored copies. The upstream `skills/deprecated/` bucket is empty and was not copied.

Several of these skills expect repo-level configuration written by `setup-matt-pocock-skills` (issue tracker, triage labels, domain doc layout); run it once in a target repo before using `to-spec`, `to-tickets`, `triage`, `wayfinder`, or `implement`.

### oh-my-mermaid/oh-my-mermaid

The three `omm-*` skills under [Architecture diagrams](#architecture-diagrams) come from [oh-my-mermaid/oh-my-mermaid](https://github.com/oh-my-mermaid/oh-my-mermaid) at commit [`38ccdb6`](https://github.com/oh-my-mermaid/oh-my-mermaid/tree/38ccdb69298adec949177c92c88d6e3ddfb5bab7/skills), MIT licensed, Copyright (c) 2025 oh-my-mermaid.

All three of upstream's skills are included, byte-identical to upstream. Omitted: the `omm` CLI itself (`src/`, `package.json`, `tsconfig.json`, build config), which ships from npm as [`oh-my-mermaid`](https://www.npmjs.com/package/oh-my-mermaid), plus upstream's own `.omm/` architecture docs, `docs/`, `PLAN.md`, `CLAUDE.md`, `.github/`, and the root `.claude-plugin/` manifests.

These skills do not work on their own: install the CLI with `npm install -g oh-my-mermaid` first. `omm-push` additionally talks to the hosted service at `ohmymermaid.com` and requires an account there.

### Original skills

Written for this repository, not vendored:

- [diagram-picker](skills/diagram-picker/) — three-question interview (content, fidelity, style) before drawing a diagram.
- [incident-response](skills/incident-response/) — live incident handling, postmortem, and runbook authoring.
- [threat-modeling](skills/threat-modeling/) — STRIDE over a data-flow model, traced to NIST 800-53 control families.
- [engineering-to-proposal](skills/engineering-to-proposal/) — delivered engineering work into past-performance and technical-volume evidence.
- [which-skill](skills/which-skill/) — router across the whole collection.
- [verification-validation](skills/verification-validation/) — V&V planning, VCRM, and evidence closure.
- [risk-management](skills/risk-management/) — programmatic risk register, 5×5 scoring, burn-down.
- [technical-reviews](skills/technical-reviews/) — SRR/PDR/CDR/TRR gates with entry and exit criteria.
- [interface-control](skills/interface-control/) — ICD authoring and interface change control.
- [measures-of-effectiveness](skills/measures-of-effectiveness/) — MOE/MOP/KPP definition and TPM tracking.
- [configuration-management](skills/configuration-management/) — baselines, change control, and audits.
- [trl-assessment](skills/trl-assessment/) — technology readiness assessment and maturation planning.
- [rmf-ato](skills/rmf-ato/) — RMF process and authorization package assembly.
- [zero-trust-architecture](skills/zero-trust-architecture/) — DoD zero trust across the seven pillars.
- [stig-and-hardening](skills/stig-and-hardening/) — benchmark application, tailoring, and drift control.
- [cmmc-readiness](skills/cmmc-readiness/) — CUI scoping, 800-171 assessment, SPRS scoring.
- [supply-chain-security](skills/supply-chain-security/) — SBOM, SSDF, provenance, vulnerability response.
- [test-and-evaluation](skills/test-and-evaluation/) — DT&E, OT&E, TEMP, cyber T&E, and VV&A.
- [digital-engineering](skills/digital-engineering/) — authoritative source of truth, MBSE, digital thread.
- [mbse-sysml](skills/mbse-sysml/) — SysML modeling practice: four pillars, allocation, parametrics, v1 versus v2.
- [network-architecture](skills/network-architecture/) — mission flows, DIL operation, transport diversity.
- [ai-governance](skills/ai-governance/) — NIST AI RMF, impact determination, oversight design.
- [ai-evaluation](skills/ai-evaluation/) — eval harness, acceptance criteria, regression, failure taxonomy.
- [ai-solution-architecture](skills/ai-solution-architecture/) — approach selection and failure design.
- [ai-cost-modeling](skills/ai-cost-modeling/) — unit economics of an AI solution at volume.
- [earned-value-management](skills/earned-value-management/) — CPI, SPI, EAC, and variance analysis.
- [contract-vehicles-and-clauses](skills/contract-vehicles-and-clauses/) — contract types, CLINs, data rights.
- [export-control-and-markings](skills/export-control-and-markings/) — ITAR/EAR, CUI, distribution statements.
- [solution-shaping](skills/solution-shaping/) — technical solution strategy before the proposal.
- [executive-decision-memo](skills/executive-decision-memo/) — the one-pager that gets a decision.
- [business-case](skills/business-case/) — ROI, payback, NPV, and sensitivity.
- [applied-statistics](skills/applied-statistics/) — hypothesis testing, sample size, experiment design.
- [structured-interviewing](skills/structured-interviewing/) — scorecards, evidence, independent scoring.
- [performance-feedback](skills/performance-feedback/) — feedback, one-to-ones, reviews.
- [manuscript-submission](skills/manuscript-submission/) — peer review and responding to reviewers.
- [dod-technical-report](skills/dod-technical-report/) — DTIC reports and the SF 298.
- [nasa-sti](skills/nasa-sti/) — NASA STI report series and NTRS submission.
- [acm-paper](skills/acm-paper/) — ACM venues via the acmart class.
- [apa-7](skills/apa-7/) — APA 7th edition.
- [chicago-turabian](skills/chicago-turabian/) — Chicago's two citation systems.
- [latex-authoring](skills/latex-authoring/) — LaTeX mechanics across every format above.
- [proposal-writing](skills/proposal-writing/) — RFP response: compliance matrix, storyboards, color team reviews.
- [white-paper-and-baa](skills/white-paper-and-baa/) — BAA, CSO, SBIR and STTR white papers and proposals.
- [technical-editing](skills/technical-editing/) — levels of edit, plain language, review comments that land.
- [procedural-documentation](skills/procedural-documentation/) — procedures, warnings, verification and recovery.
- [test-report](skills/test-report/) — delivering test results with deficiencies and limitations.
- [sow-and-pws](skills/sow-and-pws/) — SOO, PWS, SOW, performance standards, CDRLs and DIDs.
- [briefing-deck](skills/briefing-deck/) — decision and information briefings, BLUF, backup.
- [invention-disclosure](skills/invention-disclosure/) — disclosure records, inventorship, publish-before-file timing.
- [cost-estimating-and-boe](skills/cost-estimating-and-boe/) — estimating methods, BOE, cost realism, management reserve.
- [wbs-and-scheduling](skills/wbs-and-scheduling/) — product WBS, control accounts, IMS, critical path, schedule risk.
- [capture-management](skills/capture-management/) — qualification, intelligence, black hat, price-to-win, bid decision.
- [teaming-and-subcontracts](skills/teaming-and-subcontracts/) — prime or sub, make-or-buy, work share, OCI, flow-down.
- [cloud-architecture](skills/cloud-architecture/) — impact levels, control inheritance, migration approach, cloud cost.
- [devsecops-pipeline](skills/devsecops-pipeline/) — pipeline gates, SBOM and provenance, continuous authorization.
- [reliability-and-sustainment](skills/reliability-and-sustainment/) — RAM requirements, reliability growth, product support, LCC.
- [system-safety](skills/system-safety/) — hazard tracking, risk matrix, order of precedence, risk acceptance.
- [data-strategy-and-governance](skills/data-strategy-and-governance/) — ownership, quality, lineage, retention, sharing.
- [technology-roadmapping](skills/technology-roadmapping/) — capability demand, portfolio horizons, kill criteria.
- [program-startup](skills/program-startup/) — transition-in, baselines, clearances, GFP, the first ninety days.
- [quality-management-system](skills/quality-management-system/) — process assets, corrective action, audit, measures.
- [technical-workshop-facilitation](skills/technical-workshop-facilitation/) — IPTs and decision workshops that converge.
- [industrial-security](skills/industrial-security/) — facility and personnel clearances, DD 254, insider threat.
- [section-508-conformance](skills/section-508-conformance/) — federal accessibility obligations and the conformance report.
- [human-systems-integration](skills/human-systems-integration/) — HSI domains, function allocation, workload, manning.
- [modernization-and-migration](skills/modernization-and-migration/) — legacy assessment, strangler migration, cutover.
- [organizational-change](skills/organizational-change/) — adoption, resistance as information, measuring use.
- [hardware-product-development](skills/hardware-product-development/) — build stages, board spins, long lead, staged freeze.
- [mosa-and-open-standards](skills/mosa-and-open-standards/) — MOSA, key interfaces, OpenVPX/SOSA/CMOSS/FACE.
- [ruggedization-and-environmental-qual](skills/ruggedization-and-environmental-qual/) — MIL-STD-810 tailoring, LCEP, qualification campaign.
- [emi-emc-and-tempest](skills/emi-emc-and-tempest/) — MIL-STD-461, EMC design, pre-compliance, emanations security.
- [swap-and-thermal-budgeting](skills/swap-and-thermal-budgeting/) — SWaP budgets, platform power, conduction cooling, altitude.
- [component-selection-and-obsolescence](skills/component-selection-and-obsolescence/) — DMSMS, lifetime buys, counterfeit avoidance.
- [manufacturing-and-npi](skills/manufacturing-and-npi/) — DFM/DFA/DFT, CM qualification, production test, yield.
- [embedded-firmware-and-secure-boot](skills/embedded-firmware-and-secure-boot/) — boot chain, disconnected update, zeroization.
- [product-management](skills/product-management/) — product versus program, unit economics, configuration strategy.
- [agile-on-a-government-contract](skills/agile-on-a-government-contract/) — agile under EVM, CDRLs and a baseline.
- [program-recovery](skills/program-recovery/) — baseline versus execution diagnosis, re-baselining, get-well plans.
- [lessons-learned](skills/lessons-learned/) — capture at gates, write it actionable, push it into the template.
- [resource-and-capacity-management](skills/resource-and-capacity-management/) — capacity, utilization, the matrix, hiring lead time.
- [edge-ai-deployment](skills/edge-ai-deployment/) — on-device inference, compression, disconnected evaluation and update.
- [agentic-system-design](skills/agentic-system-design/) — tool surface, stop conditions, trajectory evaluation.
- [negotiation](skills/negotiation/) — interests, walk-aways, trading, and long relationships.
- [technical-pilot](skills/technical-pilot/) — POCs with criteria, lead times and a transition plan.
- [business-unit-finance](skills/business-unit-finance/) — bookings and backlog, indirect rates, where margin goes.
- [architecture-diagrams](skills/architecture-diagrams/) — spec-driven draw.io/SVG/PNG/HTML renderer with 36 styles. Added from a bundle supplied by the repo owner; it carries no upstream license or authorship of its own.

### Account skills

Copied from the repository owner's Claude account on December 29, 2026: everything under [Reviewers](#reviewers), [Strategy & business analysis](#strategy--business-analysis), [Decks & storylines](#decks--storylines), [Federal capture & proposals](#federal-capture--proposals), [Writing & notes](#writing--notes) and [Brands & images](#brands--images). None of them names an upstream source or ships an open-source license.

Six more followed on December 30, 2026: `code-checker`, `data-notebook-reviewer` and `ai-red-team` under [Reviewers](#reviewers), `ai-policy-and-training` and `ai-vendor-vetter` under [Artificial intelligence](#artificial-intelligence), and `deep-research-analyst` under [Documentation, research & tooling](#documentation-research--tooling). The federal rules, vendor bans and platform facts in them were checked on December 29, 2026. Those move, so each skill says to look them up again.

Three carry third-party files with their licenses alongside. `sl-advanced-systems` bundles Inter, Manrope and DM Mono, and `astrion-2026-brand` bundles Archivo, JetBrains Mono and Space Grotesk, all under the SIL Open Font License. `brand-kit` bundles Lucide icons under the ISC License.

These copies differ from the account versions:

- `portfolio-analyzer`: stray null bytes at the end of its script stopped Python from running it. Removed, and the script now runs. The same padding was removed from eight other files, where it did no harm.
- `anti-ai-writing`: `PATTERNS.md` moved into `references/`, where the skill looks for it. A packaged duplicate of the skill inside its own folder was dropped.
- `action-title-reviewer`: a colon in the description made the header invalid YAML. Reworded.
- `executive-meeting-notes`: its five reference files were missing. Restored from the chat that wrote them, with every person, company and pursuit in the examples replaced by an invented one.
- `murder-board`: no longer on the account. Rebuilt from the chat that wrote it.
- `deep-research-analyst`: the description no longer points to two skills that are not in this repository, and one word moved to US spelling.
- `astrion-2026-brand` and `brand-check`: one plugin on the account, split here into two folders. The plugin's README and manifest sit with the first.

### dannystuart/sketch-to-3d

[sketch-to-3d](skills/sketch-to-3d/) comes from [dannystuart/sketch-to-3d](https://github.com/dannystuart/sketch-to-3d) at commit [`7c471f0`](https://github.com/dannystuart/sketch-to-3d/tree/7c471f0a7ec0d88ec7037985774c2dbe4e400078) (version 1.0.0), MIT licensed, Copyright (c) 2026 sketch-to-3d contributors. The boombox model in its test cases is from [Poly Haven](https://polyhaven.com), released as CC0.

Unlike the other vendored skills, this copy is extended, and is numbered 1.1.0. The drawing itself is the author's and is unchanged. Most of the work went into where it runs: a setup script keeps the tools in the user's cache folder, any installed Chrome, Edge or Chromium will do, an interrupted render resumes, and the web preview is a single file that opens anywhere. It also draws in the user's own colors, and fixes colors that shifted in the video, a see-through version that turned solid on colored paper, and OBJ files that lost their colors. The [skill's README](skills/sketch-to-3d/README.md#what-changed-from-the-original) has the full list.

Also modified: the US English spelling conversion described above, in the instructions, the test cases and code comments. A fourth test case, for a STEP part, was added.

Omitted from the copy: the upstream demo site (`site/`), its preview image (`docs/`), `.github/`, and `pnpm-lock.yaml`, which an npm lock file replaces.

Verified at vendoring time, on Linux only: 381 frames drawn by both versions in the same browser match to the pixel; 19 test files covering every listed format open; and setup, a video and a web page work on Node 18, 20, 22 and 24. The Windows and Mac paths have not been run.

### ieee-publishing

[ieee-publishing](skills/ieee-publishing/) was supplied as a complete skill bundle by the repository owner. It carries no upstream license or authorship of its own.

It vendors two files that do: `assets/IEEEtran.cls` (V1.8b, 2015/08/26) and `assets/IEEEtran.bst`, the official IEEE LaTeX class and BibTeX style by Michael Shell and earlier contributors. Both are distributed under the [LaTeX Project Public License](http://www.latex-project.org/) version 1.3, which permits free use, distribution and modification provided contribution notices are retained and modified files are clearly marked. Both files are vendored **unmodified**, with their original copyright and license headers intact.

This skill replaced an earlier `ieee-paper` skill, which described IEEE formatting values in prose. The replacement enforces them through the class file and a validation script instead, which removes the need to hardcode measurements that drift between template revisions.

### nextlevelbuilder/ui-ux-pro-max-skill

[ui-ux-pro-max](skills/ui-ux-pro-max/) comes from [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) at commit [`8bd29e7`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/8bd29e775453ebcae52b6e6514fbf134df0c5770/.claude/skills/ui-ux-pro-max) (v2.13.0), MIT licensed, Copyright (c) 2024 Next Level Builder.

Vendored byte-identical to upstream apart from the added `LICENSE` and a stripped `__pycache__`. Upstream ships seven skills (`banner-design`, `brand`, `design`, `design-system`, `slides`, `ui-styling`, and this one) plus an npm CLI installer; only `ui-ux-pro-max` is taken here, since it is self-contained and the others overlap skills this repo already has.

Verified at vendoring time: every advertised catalog count matches the data exactly; upstream's own suite passes 153 tests and 7,936 subtests; and all 1,344 text-on-surface pairs across the 192 palettes clear the WCAG AA 4.5:1 contrast ratio the skill itself makes its top rule, the tightest at 4.60:1.

Note that upstream's `skill.json` and `.claude-plugin/plugin.json` are stale at this commit, advertising "84 styles" and "98 UX guidelines" where the data holds 88 and 119. `SKILL.md` states the correct figures, and the table above follows the data rather than the manifests.

### vercel-labs/agent-skills

[vercel-react-best-practices](skills/vercel-react-best-practices/) comes from [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) at commit [`063bee9`](https://github.com/vercel-labs/agent-skills/tree/063bee94c3f4df8453406c830b0a7df0f2860278/skills/react-best-practices), vendored byte-identical.

Upstream declares MIT in its [README](https://github.com/vercel-labs/agent-skills#license) and in the skill's own frontmatter (`license: MIT`), but the repository ships no `LICENSE` file, so unlike every other vendored skill here this directory carries no license copy. There was nothing to copy, and writing one would mean inventing a copyright line upstream never stated.

The upstream directory is `react-best-practices` while the skill's frontmatter name is `vercel-react-best-practices`. The directory here follows the frontmatter, keeping this repo's invariant that a skill's directory name matches the name it is invoked by.

Verified at vendoring time: 70 rule files, 70 rules listed in `SKILL.md`, every listed rule backed by a file and no orphan files. Note that the skill's `metadata.json` understates the catalog as "40+ rules" where `SKILL.md` and the files both say 70; the table above follows the files.

Upstream also ships `composition-patterns`, `deploy-to-vercel`, `react-native-skills`, `react-view-transitions`, `vercel-cli-with-tokens`, `vercel-optimize`, `web-design-guidelines`, and `writing-guidelines`, none of which are taken here.

### wshobson/agents

[data-storytelling](skills/data-storytelling/) comes from [wshobson/agents](https://github.com/wshobson/agents) at commit [`38e19c2`](https://github.com/wshobson/agents/tree/38e19c20d2b154510b0e624a2e3e186b19b5c527/plugins/business-analytics/skills/data-storytelling), MIT licensed, Copyright (c) 2024 Seth Hobson. Vendored byte-identical apart from the added `LICENSE`.

Upstream organizes 181 skills under 91 plugins; this one sits in the `business-analytics` plugin alongside `kpi-dashboard-design`, which is not taken here. The nesting is flattened to this repo's one-directory-per-skill layout, and the directory name already matched the skill's frontmatter name.
