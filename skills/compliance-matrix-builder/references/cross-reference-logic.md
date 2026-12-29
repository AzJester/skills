# Cross-Reference Logic

How to match Section L instructions to Section M evaluation factors, Section C scope to Section L instructions, and how to handle Section J attachments. This is the analytical core of the skill.

## L-to-M matching

For each Section L instruction, find the matching Section M evaluation factor.

### Confidence tier 1: Explicit reference

Section L cites Section M by paragraph number, or vice versa.

**Example:**
> L.3.2.1: "The Offeror shall address the technical approach as evaluated under Section M.4.a."

The cross-reference is M.4.a. Highest confidence. Capture in both directions: L.3.2.1's M column gets `M.4.a`, and M.4.a's L column gets `L.3.2.1`.

### Confidence tier 2: Subject-matter match

The L instruction asks for content on Topic X. The M factor evaluates Topic X. The language overlaps even though no paragraph cite exists.

**Example:**
> L.3.2.1: "The Offeror shall describe its approach to systems engineering, including requirements management, design reviews, and verification."
> M.4.a: "The Government will evaluate the Offeror's systems engineering approach, including the rigor of requirements management and the suitability of the proposed verification methodology."

Match L.3.2.1 to M.4.a. The matching evidence is the overlap in subject ("systems engineering," "requirements management," "verification"). Note in the Notes column: "Matched by subject overlap; no explicit cross-reference in source."

### Confidence tier 3: Volume-level match

The L instruction is at the volume or section level rather than paragraph level. The M factor evaluates at the volume or section level. Match by structural position.

**Example:**
> L.3.2: "Volume I, Technical, shall address all requirements in Section C."
> M.4: "Volume I, Technical, will be evaluated against the technical approach factor."

Match L.3.2 to M.4. Note: "Volume-level match; specific subfactor cross-references occur at lower paragraphs."

### Confidence tier 4: No match (orphan)

No paragraph cite, no subject overlap, no volume-level alignment. Flag as `ORPHAN` and add to the orphan report.

## M-to-L matching

The reverse direction. Every Section M evaluation factor should trace back to at least one Section L instruction telling the offeror to write the content that gets evaluated.

The matching logic is the same four tiers, run in reverse. M factors with no L instruction are orphans of a different type: the Government plans to evaluate something the offeror is not instructed to write. Flag prominently. These are high-priority Q&A items.

## L-to-C matching

For each Section L instruction, find the Section C scope language that establishes the underlying technical requirement.

L instructions usually say "describe your approach to" or "address the requirements in." The C language is what defines those requirements. Match by topic.

**Example:**
> L.3.2.1: "The Offeror shall describe its approach to performing the integration tasks specified in Section C.5.2."
> C.5.2: "The Contractor shall integrate the avionics suite with the platform mission system, including software interface development, hardware-in-the-loop testing, and flight test support."

L.3.2.1's C column is `C.5.2`. Confidence is high because L cites C explicitly.

If L instructions are general ("address all requirements in Section C") without specific paragraph cites, populate the C column with `C-various` and note in the Notes column that paragraph-level traceability requires manual review during outline development.

## C-without-L (write-in opportunities)

Section C scope language with no Section L instruction telling the offeror to address it. The offeror has to volunteer the content; the Government did not ask for it explicitly.

These are subtle. Volume leads should evaluate each one:
- **Critical scope**: address it in the volume even though L is silent. Risk of nonresponsiveness if omitted.
- **Background scope**: cover briefly or in an executive summary.
- **Boilerplate**: skip; not worth proposal real estate.

Flag every C-without-L item in the orphan report's third section. The proposal manager decides treatment.

## Section J handling

Section J is the attachment list. Each attachment is a separate document with its own requirements. Common attachment types and how to cross-reference them:

### CDRLs (DD Form 1423)

Each CDRL line item is a deliverable requirement. Cross-references work like this:
- **L cross-reference**: Find the L instruction telling the offeror to address deliverables. Often "L.3.2.X: Describe your approach to delivering the items listed in Section J, Attachment Y." If no specific L instruction exists, mark `ORPHAN` and recommend the offeror address deliverables in the management volume by default.
- **M cross-reference**: Find the M factor evaluating deliverable approach or schedule. Often falls under management or technical depending on the agency.
- **C cross-reference**: Find the C language establishing the deliverable. CDRLs reference C paragraphs by DID number; trace back.

### Statement of Objectives (SOO)

When the solicitation provides a SOO and asks the offeror to propose its own PWS, the SOO objectives are quasi-requirements. Cross-reference each SOO objective to the L instruction that asks for the PWS, and note that the offeror's PWS will be evaluated under the M factor that addresses technical approach.

### Sample task orders (IDIQ vehicles)

Each sample task order is a separate mini-shred. Treat the sample task order's L equivalent (instructions for the sample response) as the cross-reference for sample-task-order rows. The M cross-reference is whichever M factor evaluates sample task order responses (often a separate factor or subfactor).

### Government-furnished items lists

Not contractor requirements. Cross-references not applicable. Capture as background in the Notes column of any row that references GFE/GFI as an assumption.

### Q&A summaries

When Q&A answers modify the RFP, update the affected rows in the matrix and add a "Modified by Q&A #N" entry in the Notes column. The Q&A document itself does not get its own row; it modifies existing rows.

## Multi-paragraph L instructions

Some L instructions span multiple paragraphs. Treat each paragraph as a separate row in the matrix (the shredder should have already split these), and cross-reference each one independently. They may cross-reference different M factors.

## M factors with subfactors

Section M often has a hierarchy: Factor 1 with subfactors 1.a, 1.b, 1.c, etc. When matching, cross-reference to the most specific subfactor that applies. If the L instruction maps to a parent factor (e.g., "evaluated under Factor 1") with no subfactor specificity, use the parent factor reference and note in Notes that subfactor-level mapping requires evaluator judgment.

## Section H special clauses

Section H (Special Contract Requirements) often contains key personnel clauses, OCI clauses, security clauses, and data rights clauses. These rarely cross-reference to L and M directly because they are contract terms rather than evaluation factors. Treat Section H requirements as their own category:
- L cross-reference: Often `N/A-Contract Term`.
- M cross-reference: Often `N/A-Contract Term` unless an M factor explicitly evaluates approach to the H clause (e.g., key personnel evaluation under management factor).
- C cross-reference: Sometimes maps to scope language; sometimes purely contractual.

Note these as `N/A-Contract Term` rather than `ORPHAN` so they do not pollute the orphan report. Section H items belong in the Contracts review track, not the Q&A list.
