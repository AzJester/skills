# Relevance Criteria Application

How to score contracts against RFP relevance criteria. The relevance matrix is a planning artifact and a deliverable; volume leads use it to decide which contracts to feature in narrative form. Wrong scoring here produces narratives on the wrong contracts.

## Relevance dimensions

RFP relevance criteria typically cover six dimensions. Each dimension scores independently; the overall relevance assessment combines them.

| Dimension | Question |
|---|---|
| Recency | Was the contract performed recently enough? |
| Scope similarity | Does the work match what the new RFP asks for? |
| Dollar magnitude | Was the contract value at or near the new opportunity's scale? |
| Complexity | Did the contract present comparable technical or management complexity? |
| Customer type | Was the customer the same agency, related agency, or different? |
| Contract type | Was the vehicle/contract type comparable? |

Section L typically defines specific thresholds per dimension. When Section L is silent on a dimension, apply the default per below.

## Recency scoring

### Default windows

- DoD past performance: typically 3-5 years from proposal due date.
- Civilian agency past performance: typically 3-5 years; some agencies use 5-7 years.
- Construction or major systems: often 5-10 years.

Section L language to look for: "within the past [N] years," "performed within the relevant period," "current contracts and contracts completed within the past [N] years."

### Scoring tiers

| Tier | Definition |
|---|---|
| Recent | Contract completed within the RFP recency window, or currently active. |
| Borderline | Contract completed 6-12 months outside the window. |
| Older | Contract completed substantially outside the window. |

### Edge cases

- **Currently active contracts**: typically count as recent regardless of start date. The current performance is what matters.
- **Recently completed contracts**: end date within the window even if start date predates it.
- **Multi-year IDIQ task orders**: each task order can be evaluated separately on recency.
- **Older contracts with strong scope match**: may still be cited but should be flagged for the user. Section L sometimes allows older contracts when scope match is exceptional; sometimes does not.

## Scope similarity scoring

The hardest dimension. Scope similarity requires matching the new RFP's specific scope to the past contract's specific scope.

### Scoring tiers

| Tier | Definition |
|---|---|
| Direct match | Same work, same domain, same level of integration. |
| Similar | Same domain, comparable work, may differ in some specifics. |
| Related-but-different | Adjacent domain or different scale; relevant capabilities but not direct match. |
| Dissimilar | Different domain or different scope category. |

### Application rules

- Section L often defines scope match in specific terms (e.g., "systems engineering on weapon systems," "cybersecurity for federal information systems"). Apply the Section L language.
- Avoid stretching scope match. A contract supporting "IT systems" is not a direct match to a contract supporting "weapon systems engineering" even though both involve technology.
- When scope is multi-element (the new opportunity has technical, management, and integration components), score against each element separately if Section L breaks them out.

### Edge cases

- **Multi-domain contracts**: a contract with multiple scope elements may score Direct match on some and Related-but-different on others. Capture per-element scoring.
- **Evolving programs**: a contract that started in one domain and evolved into the new opportunity's domain may have late-period scope match but early-period mismatch.
- **Customer-defined scope**: when the customer's RFP defines scope in their own taxonomy, use that taxonomy rather than imposing an external one.

## Dollar magnitude scoring

### Default thresholds

Section L often defines dollar magnitude in terms of "comparable in size" or "minimum dollar value." When Section L provides a specific dollar threshold:

| Tier | Definition |
|---|---|
| At or above | Contract value at or above the threshold. |
| Comparable | Contract value within ~50% of the threshold. |
| Smaller | Contract value 25-50% of the threshold. |
| Much smaller | Contract value below 25% of the threshold. |

When Section L is silent on dollar threshold, use the new opportunity's estimated value as the implicit benchmark.

### Application rules

- Use total contract value (TCV) including all options exercised, not annual obligation.
- For IDIQ task orders, use the task order value, not the parent IDIQ ceiling.
- For multi-year contracts, total value across the actual performance period is the relevant figure.

### Edge cases

- **Cost-reimbursement contracts**: actual obligation may differ from awarded ceiling. Use the obligated value as cited in USAspending.gov or contract closeout documents.
- **Mid-performance contracts**: report value-to-date plus expected value through end of POP.
- **Joint venture or teaming contracts**: report the offeror's share of the contract value (typically a percentage based on the teaming agreement), not the full contract value.

## Complexity scoring

### Scoring tiers

| Tier | Definition |
|---|---|
| Comparable complexity | Similar technical/management complexity to the new RFP. |
| Simpler | Lower complexity than the new RFP. |
| More complex | Higher complexity than the new RFP. |
| Different complexity profile | Complexity in different dimensions (e.g., technical complexity matches but management complexity differs). |

### Application rules

- Complexity is multidimensional: technical complexity, management complexity, integration complexity, regulatory complexity, schedule complexity. Address each dimension if Section L distinguishes them.
- "More complex" is typically a positive signal; the offeror has executed harder work than the new opportunity requires.
- "Simpler" is typically a negative signal; the offeror's experience is below the new opportunity's complexity bar.

## Customer type scoring

### Scoring tiers

| Tier | Definition |
|---|---|
| Same customer | Same agency, same command, same program office where applicable. |
| Related customer | Same agency, different command or program office. |
| Related agency | Same department, different agency (e.g., Army to Air Force within DoD). |
| Different customer | Different department or non-federal customer. |

### Application rules

- Same customer is highest signal; the customer-side relationship and existing knowledge of the offeror carry forward.
- Different customer scoring depends on Section L. Some RFPs accept any federal past performance; some require same-department past performance.
- Commercial past performance under FY26 NDAA reform may count for DoD opportunities awarded after April 1, 2026 if the references are verifiable per DoD's forthcoming guidance. Until DoD issues that guidance, commercial past performance cannot be assumed acceptable.

## Contract type scoring

### Scoring tiers

| Tier | Definition |
|---|---|
| Same vehicle/type | Same contract vehicle (IDIQ, BPA, GSA Schedule) or same contract type (FFP, T&M, cost-reimbursement). |
| Similar | Comparable vehicle or type with similar performance and pricing dynamics. |
| Different | Different vehicle and type with different performance and pricing dynamics. |

### Application rules

- Contract type matters because performance dynamics differ. A FFP contract demonstrates pricing discipline; a cost-reimbursement contract demonstrates cost-realism management.
- IDIQ task orders demonstrate task-by-task execution; single-award contracts demonstrate full-program execution.
- OTAs demonstrate flexibility but may not satisfy traditional past performance criteria; check Section L language carefully.

## Overall relevance assessment

The overall relevance assessment combines the dimension scores. The skill applies this logic:

| Dimension scores | Overall assessment |
|---|---|
| Most dimensions at top tier (Recent, Direct match, At or above, Comparable complexity, Same customer, Same vehicle) | Highly Relevant |
| Most dimensions at top or second tier; no dimension at bottom | Relevant |
| Mixed; some dimensions at second tier and some at third | Somewhat Relevant |
| Multiple dimensions at bottom tier; key dimensions (recency or scope) failing | Not Relevant |

The assessment is judgment-based; the skill produces a recommended assessment that the past performance lead validates.

## Featuring decisions

The relevance matrix drives narrative selection:

- **Highly Relevant**: feature with full narrative (1-2 pages, all six CPARS areas).
- **Relevant**: feature with full narrative or shortened narrative depending on Section L count limit.
- **Somewhat Relevant**: cite as supporting reference (one-paragraph mention) or omit depending on Section L count limit.
- **Not Relevant**: omit from the past performance volume.

Section L typically caps the contract count (often 3-5). When relevance assessment produces more candidates than the count limit, prioritize Highly Relevant first, then Relevant by overall strength, then by recency.

## Edge case: limited past performance portfolio

When the offeror has fewer relevant contracts than Section L allows, the volume includes all relevant contracts and may include Somewhat Relevant ones to fill the count. The narrative for Somewhat Relevant contracts should explicitly address relevance gaps and what the offeror brings despite the gap (key personnel from related work, methodology transfer, etc.).

When the offeror has zero relevant contracts, the past performance volume cannot honestly support the bid. The bid/no-bid decision should be reconsidered, or the offeror should team with a partner whose past performance covers the gap.
