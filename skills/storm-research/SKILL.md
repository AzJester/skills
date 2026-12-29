---
name: storm-research
description: Use when someone asks to run Storm Research, use the storm-research skill, run the STORM method on a topic, says "storm research this" / "storm report on X" / "give me a STORM briefing on X", or wants a multi-perspective, citation-verified research briefing delivered as a polished HTML file. Also use for deep-research requests on contested or hype-prone topics where competing viewpoints and fact-checked claims matter more than speed. Runs a 4-phase pipeline of five expert lenses (Practitioner, Academic, Skeptic, Economist, Historian), then a contradiction map, then a synthesized HTML report from the bundled template, then adversarial peer review plus primary-source citation verification. Works with or without subagents. Overkill for a simple factual lookup.
---

# Storm Research

## What this does

Turns one topic into a verified, multi-perspective HTML briefing. It researches the topic through five expert lenses, maps where they contradict each other, synthesizes everything into a single self-contained HTML report cloned from the bundled template, then adversarially peer-reviews its own output and checks every citation against its primary source before delivering. The output is one HTML file with no blind spots and no unchecked claims.

Run the full pipeline end to end. Do not shortcut a phase. This is heavier than a quick web lookup; that is the point.

## Pick an execution mode first

The pipeline and deliverables are identical in both modes; only the mechanics differ.

- **Parallel mode**: your toolset includes a subagent dispatch tool (an `Agent`/`Task` tool with a general-purpose agent, as in Claude Code): spawn the five lens agents concurrently in Phase 1 and one verifier agent per citation cluster in Phase 4b.
- **Sequential mode**: no subagent tool (claude.ai and most single-agent environments): run the same prompts yourself, one at a time. Adopt each lens as a distinct research pass with its own web searches; do not blend lenses or recycle one search across all five. Verify citation clusters one after another in Phase 4b.

Sequential runs are long. That is expected; the depth is the product. If you cannot search the web at all, stop and tell the user the skill can't run rather than inventing sources.

## Phase 0: Scope the topic

1. If the request names the topic, use it. Otherwise ask what to research.
2. State your interpretation of the topic in one line and proceed. Only ask a clarifying question if the topic is genuinely ambiguous in a way that changes the research. Default to proceeding.
3. Identify the **reader's role** so the actionable section can target it. Infer it from the topic and any stated context; if unclear, ask in one line, or default to "a practitioner or decision-maker in this field."
4. Derive a kebab-case `topic-slug` from the topic for filenames. Note today's actual date: it goes in the report header and in recency-sensitive search queries. Create a scratch folder `storm-work/{topic-slug}/` in the working directory.
5. Tell the user the pipeline is running (5 lenses, then verify) and which mode you're in. One line.

## Phase 1: Five expert lenses

Each lens gets the SAME topic framing plus its own prompt below, substituting `{TOPIC}` and a one-line `{TOPIC_FRAME}` (your Phase 0 interpretation).

- **Parallel mode:** spawn five `general-purpose` agents in a single message so they run concurrently, one per prompt.
- **Sequential mode:** work through the lenses one at a time. For each, do the web research that lens demands, produce the exact deliverable the prompt specifies, and write it to `storm-work/{topic-slug}/lens-{name}.md` before starting the next lens. The 400-word cap is the compression that makes Phase 2 work; respect it.

**1. THE PRACTITIONER**: `You are THE PRACTITIONER for: {TOPIC} ({TOPIC_FRAME}). You work with this daily. Do real web research (prioritize recent sources, case studies, practitioner threads, operator data). Surface the GAP between what hands-on operators know and what academics/pundits miss, and the practical realities (workflow friction, what actually works, where it breaks) that get ignored. Return EXACTLY: 1) CORE POSITION in 2 sentences. 2) STRONGEST EVIDENCE, 3-5 bullets each with a concrete data point/case/named source + URL. 3) THE ONE THING only a practitioner would say. Cite real sources with URLs. Under 400 words.`

**2. THE ACADEMIC**: `You are THE ACADEMIC for: {TOPIC} ({TOPIC_FRAME}). You care about peer-reviewed evidence and effect sizes, not anecdotes. Do real web research (peer-reviewed studies, arXiv, university and research-institute reports, journals). Answer: what does the rigorous evidence ACTUALLY say vs popular belief, and where does it CONTRADICT the hype. Return EXACTLY: 1) CORE POSITION in 2 sentences. 2) STRONGEST EVIDENCE, 3-5 bullets each tied to a named study/report + URL with the actual finding/effect size. 3) THE ONE THING only an academic would say. Flag where evidence is thin or contested, and note peer-review status (published vs preprint). Under 400 words.`

**3. THE SKEPTIC**: `You are THE SKEPTIC for: {TOPIC} ({TOPIC_FRAME}). You think the mainstream view is overstated or wrong. Build the STRONGEST steelman bear case. Do real web research for backlash, failures, contradicting data, policy/regulatory changes, debunkings. Answer: the strongest counterargument, and what proponents conveniently ignore. Return EXACTLY: 1) CORE POSITION in 2 sentences. 2) STRONGEST EVIDENCE, 3-5 bullets each with a concrete source + URL. 3) THE ONE THING only a skeptic would say. Be rigorous, not contrarian for sport. Cite real sources with URLs. Under 400 words.`

**4. THE ECONOMIST**: `You are THE ECONOMIST for: {TOPIC} ({TOPIC_FRAME}). You follow the money. Do real web research for revenues, valuations, market size, funding flows, unit economics, incentives. Answer: who profits from the current narrative, and what financial incentives shape the research and hype. Return EXACTLY: 1) CORE POSITION in 2 sentences. 2) STRONGEST EVIDENCE, 3-5 bullets each with a real number (revenue/valuation/market size/funding) + named source + URL. 3) THE ONE THING only an economist would say (the follow-the-money insight). Cite real figures with URLs. Under 400 words.`

**5. THE HISTORIAN**: `You are THE HISTORIAN for: {TOPIC} ({TOPIC_FRAME}). You have seen disruption cycles before and look for patterns. Do real web research for genuine historical parallels (prior technologies, manias, market shifts). Answer: what parallels actually fit, and what we learn from how they played out (who won, who lost, what stabilized). Return EXACTLY: 1) CORE POSITION in 2 sentences. 2) STRONGEST EVIDENCE, 3-5 bullets each a specific historical case with dates/outcomes + a source URL. 3) THE ONE THING only a historian would say (the pattern no one else surfaces). Cite sources with URLs. Under 400 words.`

When all five briefs exist, post a 2-3 line note in chat: which way they converge, and the sharpest disagreement. Keep the raw briefs out of chat.

## Phase 2: Map the contradictions

Working only from the five briefs, determine (do this inline, no agents):

1. **Direct conflicts**: where two or more lenses claim opposite things. Name the specific clashing claims, not just topics.
2. **Strongest vs weakest evidence**: which lens is best-supported (rank: peer-reviewed causal > official data > anecdote/analogy) and which is weakest, with why.
3. **The resolving question**: the single empirical question that would settle the biggest contradiction.
4. **Universal agreement**: what every lens confirms, even opponents. This is the likely-true load-bearing finding.
5. **The blind spot**: what NO lens addressed. This becomes the "missing 6th lens" and feeds the Frontier Question.

This map is not a separate deliverable. It is the raw material for the report's findings (supports/challenges), hidden connection, 6th-lens box, and frontier question.

## Phase 3: Synthesize the HTML report

1. Read `assets/report-template.html` inside this skill's folder (the folder containing this SKILL.md). Clone it: keep the `<style>` block verbatim, fill every `{{TOKEN}}`, delete the instructional comments, and repeat the repeating blocks (finding cards, refs, action items) as many times as needed. Do not rebuild or restyle the CSS.
2. Fill every section. Mapping from the phases:
   - **60-second summary**: decision-maker-grade, nuance not headline. Lead with the settled fact, then the contested interpretation.
   - **5 key findings, ranked by reliability**: most important things now known, highest reliability first. Each carries a 1-10 confidence score (set in Phase 4) and Supported-by / Challenged-by chips drawn from the contradiction map.
   - **Hidden connection**: the non-obvious link from Phase 2 that only appears across all five lenses.
   - **Key assumption / missing 6th lens**: the blind spot from Phase 2, framed as the lens that could change the conclusions.
   - **Actionable insight**: 3-6 specific moves for the reader's role identified in Phase 0. Specific, not abstract.
   - **Claim safety guide**: assert / caveat / avoid, populated after Phase 4 verification.
   - **Frontier question**: the one question that would change everything.
   - **References**: every citation with a verification-status tag (set in Phase 4).
3. Write the file where the user can actually reach it:
   - Platform with a designated output directory (claude.ai: `/mnt/user-data/outputs/`): write `{topic-slug}-briefing.html` there.
   - Otherwise: write `storm-reports/{topic-slug}-briefing.html` relative to the working directory, creating the folder if needed.

## Phase 4: Adversarial peer review + verification (do not skip)

This is what separates Storm Research from a normal report. Run it before delivering.

**4a. Self-review (inline).** Score each of the 5 findings 1-10 for reliability and justify. Identify the weakest link and what would verify it. Run a bias check (which lens dominated the synthesis, what got underweighted). Name the missing 6th perspective. Assign an honest overall grade.

**4b. Verify every citation.** Group the report's citations into clusters of related claims (~4-6 clusters). Parallel mode: spawn `general-purpose` agents in one message, one per cluster. Sequential mode: verify cluster by cluster yourself, applying the same standard. Either way, the verifier instruction is:

`Independently verify a citation against its PRIMARY source. Be skeptical; do not trust secondary blog summaries. CLAIM: {claim + cited figure + named source}. Find the actual primary source. Confirm or correct: exact title/authors/venue/year/URL, the real figure or effect size as published, sample/method and any author-stated limits, and peer-review status (published vs preprint). For any contested claim, find the strongest credible counter-source. Return: VERDICT = CONFIRMED / PARTIALLY CONFIRMED (list corrections) / UNVERIFIED / FALSE, then the corrected one-line citation, then 2-4 bullets of specifics with the primary URL. Under 280 words.`

Verification means reaching the primary source: fetch the actual page, paper, filing, or dataset. A search snippet, or a secondary blog restating the number, does not count as verified. Any citation whose primary source cannot be reached gets VERDICT = UNVERIFIED and is demoted, not quietly kept.

**4c. Apply corrections.** Edit the report:
- Fix any wrong figures, titles, dates, or mischaracterizations.
- Downgrade confidence scores where evidence turned out thin; demote preprints and contested claims into the "Contested signal" sidebar.
- Re-attribute single-survey or commissioned stats honestly.
- Fill the verification banner (`X fabricated, Y corrected, Z demoted`) and the per-citation status tags.
- Populate the claim safety guide from the verdicts.

## Output

1. Final deliverable: the post-verification v2 HTML file at the Phase 3 path.
2. Deliver it: if a file-presentation tool exists (e.g., `present_files` on claude.ai), use it. Otherwise open with the platform's default opener: macOS `open <path>`, Linux `xdg-open <path>`, Windows `start "" <path>` (or PowerShell `Start-Process <path>`). If neither applies, give the path.
3. In chat, give: the file path, the verification tally (`N/N checked, X fabricated, Y corrected, Z demoted`), the one universal finding, the frontier question, and the claim safety summary (what is safe to assert vs avoid). Keep it tight.

## Notes & guardrails

- **Real research only.** Every citation must trace to a source actually returned by a search or fetch during this run. No invented studies, numbers, or URLs, and no citing from training memory. If a figure can't be verified, demote or cut it; never paper over it.
- **The panel is author-built.** Always disclose this in the report (the template's "How to read this" box carries it). Agreement across lenses is a strong hypothesis, not independent proof. Do not present convergence as consensus of the field.
- **Verification is mandatory and the banner must be truthful.** Count a citation as checked only if its primary source was actually reached in Phase 4b. A report delivered without Phase 4 is not a Storm Research report.
- **Reliability = evidence quality, not confidence.** Score on the source hierarchy: peer-reviewed causal > official policy/financial data > single commissioned survey > analogy > preprint.
- **Thin evidence is a finding.** If a lens turns up little, say so in its brief and let the reliability scores reflect it. Do not pad a weak lens to match the others.
- **Target the reader, not a default person.** The actionable insight and claim safety guide speak to the role identified in Phase 0. Keep them generic if no role is given.
- **Cost.** Parallel mode spawns ~9-11 agents per run; sequential mode runs 20+ searches and fetches in one session. Both are expected. Do not fan out wider than five lenses or one verifier per citation cluster.
- **Design.** Clean white and professional (Montserrat / Roboto Mono, blue accent). Keep the template CSS verbatim. Do not swap in a different visual style.
