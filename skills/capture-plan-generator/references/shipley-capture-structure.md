# Shipley Capture Plan Structure

The six core sections of a Shipley-format capture plan with content patterns, length guidance, and structural requirements per section. This is the analytical framework the skill operates from.

## Section 1: Customer Profile

**Purpose**: define who the customer is, what they need, why, and who in the customer organization drives the decision.

**Length**: typically 2-4 pages of the capture plan. Longer for complex programs with multiple stakeholder organizations.

### Required content elements

1. **Customer mission and strategic priorities**: the customer's stated mission and the strategic priorities relevant to this procurement. Cite agency strategy documents, public testimony, industry day presentations.

2. **Organizational structure relevant to this procurement**: the customer organization, the program office, the contracting office, the user community. Identify reporting relationships when known.

3. **Key personnel**: program manager, contracting officer, technical lead, source selection authority where known. Names, roles, and tenure when documented; "OPEN" placeholders when not.

4. **Recent procurement history**: contracts in this area awarded recently. For each, capture award amount, incumbent, contract type, and any public-source CPARS or performance information. USAspending.gov and SAM.gov are the primary sources.

5. **Customer hot buttons**: the customer's stated priorities for this procurement. Each hot button captures:
   - The hot button itself (specific, not generic).
   - The source (RFI response, capture call, industry day presentation, agency strategy document).
   - The intensity (Critical, Important, Background).
   - The validation status (validated through customer engagement, hypothesized pending validation).

6. **Customer financial situation**: budget context for the program element, agency budget pressure, anticipated funding stability. Sources include OMB apportionments, agency budget justification books, and public Congressional testimony.

### Pattern: documented hot button

> **Hot button**: program timeline pressure due to digital transformation pace.
>
> **Source**: AFLCMC Industry Day presentation, October 2025 ("we cannot afford the legacy 18-month integration cycles"); reinforced in capture call notes from January 2026 with Deputy PM.
>
> **Intensity**: Critical.
>
> **Validation status**: validated through customer engagement.

### Pattern: hypothesized hot button

> **Hot button**: cybersecurity compliance maturity (hypothesized).
>
> **Source**: agency CISO recent testimony emphasizing CMMC implementation; not yet confirmed as a priority for this specific opportunity.
>
> **Intensity**: Important (estimated).
>
> **Validation status**: hypothesized pending capture call validation.

The pattern distinction matters. Validated hot buttons drive theme development; hypothesized hot buttons need engagement before they harden.

## Section 2: Competitive Analysis

**Purpose**: identify who else is pursuing this opportunity and how they are likely to position.

**Length**: typically 3-5 pages plus the bidder comparison matrix as a separate XLSX deliverable.

### Required content elements

1. **Competitor pool**: the most likely competitors (typically 3-7). Name each with rationale for inclusion in the pool.

2. **Per-competitor profile**: for each named competitor:
   - Recent contract awards in this area (USAspending.gov, SAM.gov)
   - Capability portfolio relevant to this scope (company website, SEC filings, press releases)
   - Past performance themes (CPARS data when public via FAPIIS, customer testimonials in trade press)
   - Known certifications and qualifications (CMMC marketplace, GSA Schedule, FedRAMP marketplace)
   - Probable positioning on this opportunity (what win themes they will likely claim)
   - Known competitor weaknesses (with public sources)
   - Probable price strategy (USAspending data for similar past contracts)
   - Incumbency status

3. **Bidder comparison matrix**: the offeror tabulated against each competitor across the comparison dimensions. Produced as XLSX.

4. **Probable winning approach**: what approach is most likely to win, based on customer hot buttons and competitor positioning analysis.

### Source discipline

Every competitor claim cites a public source. The skill rejects unsourced claims. See `references/competitor-analysis-discipline.md` for the source-acceptance rules.

### Pattern: competitor profile entry

> **Competitor**: [Competitor X]
>
> **Recent awards in this area**: $230M IDIQ awarded by AFRL in 2024 (USAspending.gov contract identifier FA8650-24-D-0042); $75M task order under that IDIQ in 2025.
>
> **Capability portfolio**: systems engineering, cybersecurity, integration. Public capability statement on company website. SEC 10-K (2024) describes systems engineering as 35% of revenue.
>
> **Past performance themes**: technical depth on rotary-wing platforms; managed deliveries on tight schedules per public CPARS data.
>
> **Certifications**: CMMC Level 3 certified November 2024 (CMMC marketplace public data).
>
> **Probable positioning**: technical depth and rotary-wing experience. Likely discriminator: AFRL contract experience.
>
> **Known weaknesses**: CMMC certification only 18 months old; no documented experience on this specific platform; recent program management transitions disclosed in trade press (Defense News, March 2026).
>
> **Probable price strategy**: based on the $230M IDIQ awards, likely competitive but not predatory.
>
> **Incumbency**: not the incumbent.

## Section 3: Gap Analysis

**Purpose**: identify where the offeror's position falls short of what the opportunity requires, and what closes each gap.

**Length**: typically 2-3 pages.

### Gap categories

1. **Capability gaps**: technical or management capabilities the offeror does not have at required scale.
2. **Past performance gaps**: relevant past performance the offeror does not have.
3. **Relationship gaps**: customer relationships the offeror does not have.
4. **Personnel gaps**: key personnel the offeror does not currently employ.
5. **Certification or qualification gaps**: required certifications the offeror does not have.
6. **Geographic or facility gaps**: required infrastructure the offeror does not have.

### Required content per gap

- The gap itself (specific, not generic).
- The opportunity requirement that exposes the gap.
- The remediation: hire, team, partner, accept the limitation, or change pursuit strategy.
- The owner of the remediation.
- The target completion date.
- The risk if remediation fails or is delayed.

### Pattern: documented gap with action

> **Gap**: cleared engineer scale below required workload.
>
> **Opportunity requirement**: the program's parallel work streams require sustained access to 30+ cleared engineers at any given time.
>
> **Current state**: 18 cleared engineers across the relevant business unit.
>
> **Remediation**: combination of (a) hiring 8 cleared engineers in Q3 2026 (in process; 4 offers extended), and (b) teaming with [partner] to provide additional cleared resources under subcontract.
>
> **Owner**: [Capture lead name] for hiring; [BD director name] for teaming.
>
> **Target date**: hiring completion June 30, 2026; teaming agreement signed July 15, 2026.
>
> **Risk**: if hiring lags or teaming fails, capability gap forces no-bid or accept-the-limitation positioning. Both reduce Pwin substantially.

Every gap follows this structure. Gaps without remediation owners and target dates are flagged.

## Section 4: Win Themes (Preliminary)

**Purpose**: establish the initial positioning hypothesis. These themes are preliminary and feed into the win-theme-discriminator-generator skill once the capture matures.

**Length**: typically 2-3 pages plus working notes.

### Required content per theme

- The customer hot button it addresses (with documentation source).
- The capability or proof point that supports it.
- The probable competitor weakness it exploits (with public source).
- The validation status: validated through customer engagement, hypothesized pending validation, or speculative.

### Pattern: preliminary theme

> **Preliminary Theme T1**: continuous CMMC Level 3 certification eliminates classified-work delay.
>
> **Hot button addressed**: program timeline pressure (validated, AFLCMC Industry Day October 2025).
>
> **Supporting capability**: continuous CMMC L3 certification through three audit cycles since 2019.
>
> **Probable competitor weakness exploited**: of the four likely competitors, two have CMMC L3 only since 2024 (less than 12 months); two are still pursuing certification (CMMC marketplace public data).
>
> **Validation status**: theme is hypothesized; validation requires customer call to confirm the program timeline pressure is severe enough to elevate certification continuity above other factors.

The skill produces preliminary themes that feed validation activity. Final theme architecture comes from win-theme-discriminator-generator.

## Section 5: Teaming Approach

**Purpose**: identify what partnerships, subcontractors, or other arrangements close gaps and strengthen position.

**Length**: typically 1-2 pages plus the teaming target tracker.

### Required content elements

1. **Identified teaming targets**: each target with rationale for inclusion (which gap they close, what discriminator they add).

2. **Status of each teaming discussion**: not started, exploratory, NDA in place, teaming agreement drafted, agreement signed.

3. **Subcontracting plan implications**: small business participation, socioeconomic targets (SDB, WOSB, HUBZone, SDVOSB) when subcontracting plan applies.

4. **Risk analysis**: what happens if a target teaming arrangement falls through. What is the backup plan.

### Pattern: teaming target entry

> **Teaming target**: [Partner Y]
>
> **Gap addressed**: cleared engineer scale (see Gap Analysis); HUBZone small business goal.
>
> **Discriminator added**: HUBZone certification (offeror is not HUBZone); 50+ cleared engineers in the target labor categories.
>
> **Status**: NDA in place since February 2026; teaming agreement drafted; signature pending negotiation of profit split (currently at 75/25 prime/sub, negotiating to 70/30).
>
> **Subcontracting plan implication**: HUBZone goal of 8% can be met through this team if subcontract value exceeds $4.5M.
>
> **Risk if falls through**: HUBZone goal becomes harder to meet (alternative HUBZone partners are smaller); cleared engineer scale gap reverts to hire-only remediation.

## Section 6: Action Plan

**Purpose**: the operational core. Specific activities with owners and dates that move the capture forward.

**Length**: typically 1-2 pages plus the action tracker XLSX as a separate deliverable.

### Action categories

1. **Customer engagement**: capture calls, industry day attendance, RFI responses, draft RFP comments.
2. **Intelligence gathering**: hot button validation, competitor intelligence updates, evaluation criteria intelligence.
3. **Internal positioning**: gap remediation, teaming discussions, theme validation, internal training.
4. **Proposal preparation**: storyboard development, past performance preparation, capture-to-proposal handoff.

### Required content per action

- Action description (specific, not generic).
- Category.
- Owner (single person).
- Target date.
- Status: not started, in progress, complete, blocked.
- Dependencies (other actions that must complete first).
- Output (what deliverable the action produces).

### Pattern: action entry

> **Action 12**: validate program timeline pressure as the dominant hot button through capture call with Deputy PM.
>
> **Category**: customer engagement.
>
> **Owner**: [Capture lead name].
>
> **Target date**: April 25, 2026.
>
> **Status**: in progress (call scheduled).
>
> **Dependencies**: none.
>
> **Output**: capture call notes documenting Deputy PM's articulation of timeline pressure relative to other priorities.

## Length and structure

A typical major-pursuit capture plan runs 15-25 pages plus the XLSX deliverables. Smaller pursuits (task orders under existing IDIQs, smaller competitive opportunities) may run 8-12 pages. The skill scales section content to the opportunity's size; it does not pad smaller plans to look more complete.

## Versioning

Capture plans are living documents. The skill produces versioned drafts (v0.1, v0.2, v1.0 at first capture review, v2.0 after major intelligence updates). Each version captures what changed and what new evidence drove the change.

The version control is part of the discipline. Capture managers who treat the plan as fixed at first draft miss the entire point of the document.
