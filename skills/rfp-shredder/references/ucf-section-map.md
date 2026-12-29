# Uniform Contract Format Section Map

The Uniform Contract Format (UCF) is established by FAR 15.204-1 and structures most negotiated federal solicitations into thirteen sections, lettered A through M. Knowing what lives in each section is what makes a clean shred possible.

## The thirteen sections

### Part I: The Schedule

**Section A: Solicitation/contract form.** SF 33 or SF 1449 cover sheet. Contains the solicitation number, response date, and addressee. Few requirements live here, but capture the response date as your due date and the issuing office as the agency.

**Section B: Supplies or services and prices/costs.** The CLIN structure. This tells you what you are bidding on. Pricing volume (Volume III or Volume IV depending on the agency) follows this section's structure exactly. Capture each CLIN as a requirement entry (Requirement ID format: `B-CLIN-0001`). Note which CLINs are FFP, T&M, or cost-reimbursement.

**Section C: Description/specifications/statement of work.** The PWS, SOW, or SOO. This is where the technical scope lives. Heavy density of requirements here. Read it twice. Many requirements are buried in narrative paragraphs rather than enumerated lists.

**Section D: Packaging and marking.** Shipping and labeling requirements. Usually short. Capture verbatim.

**Section E: Inspection and acceptance.** How the Government will accept deliverables. Cross-reference Section E inspection criteria to Section C deliverables.

**Section F: Deliveries or performance.** Period of performance, place of performance, delivery schedules. Capture the PoP dates and place. Most relevant requirements: delivery schedule for each CLIN.

**Section G: Contract administration data.** Invoicing, payment, COR designation. Usually administrative; capture as background but rarely a proposal-writing concern.

**Section H: Special contract requirements.** Catch-all for unique terms: organizational conflict of interest (OCI) clauses, key personnel requirements, security requirements, data rights clauses. **Read this section carefully.** OCI and key personnel clauses often drive entire proposal sections.

### Part II: Contract Clauses

**Section I: Contract clauses.** FAR and agency clauses, usually incorporated by reference. Skim for any clause requiring a representation or certification (those go in Section K). Most Section I content is incorporated by reference and not extracted as individual requirements.

### Part III: List of Documents, Exhibits, and Other Attachments

**Section J: List of attachments.** The list of attachments. Each attachment listed in J is a separate document that often contains heavy requirement density: CDRLs (DD Form 1423), the SOO, sample task orders, government-furnished information lists, technical exhibits, and Q&A summaries. **Always read every Section J attachment.** Hidden requirements live here.

### Part IV: Representations and Instructions

**Section K: Representations, certifications, and other statements of offerors.** What the offeror represents about itself: small business size, ownership, certifications. The proposal manager usually hands this section to contracts; the BD team rarely writes against it. Capture as "K" requirements but do not assign to a technical volume.

**Section L: Instructions, conditions, and notices to offerors.** **The most important section for proposal writing.** Tells you what to write, how to format it, what page limits apply, and how to submit. Every Section L instruction must trace to a Section M evaluation criterion. If it does not, that is a Q&A item.

**Section M: Evaluation factors for award.** **The other most important section.** Tells you how the Government will evaluate your proposal. Factor structure (often Technical, Management, Past Performance, Cost), subfactor breakdown, evaluation method (best value tradeoff, LPTA, value adjustment). Every M factor must trace to an L instruction.

## The L-to-M relationship

This is the spine of the shred. Section L tells the offeror what to write. Section M tells the offeror how it will be scored. They must align. When they do not align, one of three things is true:

1. The RFP is poorly written. File a Q&A.
2. The L instruction is purely administrative (font, margins, submission method) and has no M counterpart by design. This is normal.
3. The M factor is evaluating something the offeror is not instructed to write. The offeror has to guess. File a Q&A.

The compliance matrix's Cross-Reference column captures this relationship. Every row in the matrix sourced from L should reference its M paragraph; every M factor should reference the L instructions that produce its inputs.

## Non-UCF formats

Some solicitations deviate from UCF. Common cases:

- **OTA prototype solicitations**: Often loosely structured, sometimes formatted as a white paper request followed by a downselect. Map content to UCF logic anyway: scope = C, instructions = L, evaluation = M.
- **GSA Schedule task order RFPs**: Often abbreviated, with the underlying schedule contract providing the I and K equivalents. Focus on the SOW and the evaluation criteria.
- **DHS, DoE, NASA agency-specific formats**: Some agencies use their own templates. The logical structure is usually still recognizable. Note the deviation in the analysis section of the markdown deliverable.

When in doubt, the principle holds: capture every imperative, cite its location verbatim, and cross-reference instructions to evaluation criteria.

## Section J attachment density

Section J is where shredders fail. The list itself is short, but each attachment can carry hundreds of requirements. Common Section J contents and what to look for:

- **CDRLs (DD Form 1423)**: Each CDRL line item is a deliverable requirement. Format ID as `CDRL-A001`, `CDRL-A002`, etc. Pull the data item description, frequency, distribution, and approval authority.
- **Statement of Objectives (SOO)**: High-level objectives the offeror translates into a PWS. SOO text is full of "the Government's objective is..." statements; extract these as objectives, not as binding requirements, but flag them for the technical volume.
- **Government Furnished Information/Equipment lists**: What the Government will provide. Usually not requirements on the offeror, but tracked as assumptions.
- **Sample task orders or scenarios**: For IDIQ vehicles, often used as the basis for a sample task order response. Each scenario is its own mini-shred.
- **Technical exhibits**: Drawings, specifications, performance data. Capture references but rarely individual requirements unless the exhibit is itself a specification document.
- **Q&A summaries**: Government answers to industry questions modify the RFP. A Q&A answer is binding. Treat each Q&A entry as a potential requirement amendment.

## Page limits and formatting

Page limits are usually stated in Section L. Watch for:
- Volume-by-volume page limits
- Font and margin specifications (these are de facto page limits in disguise)
- Page count exclusions (cover pages, ToC, glossary, resumes often excluded)
- Attachments to the proposal (resumes, past performance questionnaires) and whether they count against page limits

Capture all of this in the analysis section of the markdown deliverable.
