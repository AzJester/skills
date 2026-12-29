# Imperative Handling Rules

How to classify and handle the various ways requirements appear in federal solicitations.

## The four imperatives, ranked by binding strength

### shall

The strongest. Absolutely binding on whoever the subject of the sentence is. Default treatment: hard requirement, must be addressed in the proposal and traceable to a deliverable.

Edge cases:
- "The Contractor shall not..." is still a shall. Capture it as a prohibition.
- Conditional shalls: "The Contractor shall, if directed by the Contracting Officer, provide..." are still requirements. Capture the condition in a separate column note if needed, but the row goes in the matrix.
- "Shall be" used in passive voice: "Reports shall be submitted monthly." Capture verbatim. The subject is implicit (the contractor).

### must

Functionally identical to shall in modern federal contracting. FAR drafters have moved toward "must" for plain-language reasons. Treat as binding.

### will

Two flavors. Read the subject of every sentence.

- **Government will**: "The Government will provide GFE within 30 days." Not a contractor requirement. Capture as an assumption or as background context.
- **Contractor will**: "The Contractor will deliver the prototype by Q4." Treat as binding. Some contracting officers use "will" interchangeably with "shall" for the contractor; do not assume "will" is softer when applied to the contractor.

### should

A preference, recommendation, or evaluation discriminator. Not binding, but often signals what the source selection authority wants to see. Flag in the matrix as "should" in the Imperative column. The proposal team decides whether to address it. In best-value tradeoff source selections, "should" statements often map to discriminators.

## Imperatives that are not imperatives

Watch for these false positives.

- **"may"**: Permissive, not required. "The Offeror may include resumes in an attachment." Do not treat as a requirement.
- **"is required to"** or **"is responsible for"**: Treat as binding. These are imperatives in a different syntactic dress.
- **"will be evaluated"**: This is a Section M phrase, not a contractor action. Capture as evaluation criterion, not as a requirement on the offeror.

## Compound sentences

Federal RFPs are full of compound sentences. Split them.

**Example:**
> "The Contractor shall provide monthly status reports and shall maintain a risk register that is updated weekly and reviewed at each program management review."

This is three requirements:
1. Provide monthly status reports.
2. Maintain a risk register updated weekly.
3. Review the risk register at each PMR.

Each gets its own row, each with the verbatim text from its clause. Yes, this is tedious. Yes, it is correct.

## Embedded references

Some requirements are stated by reference: "The Contractor shall comply with NIST SP 800-171." The reference itself is the requirement; do not try to extract sub-requirements from the referenced document unless the user explicitly asks for that. Capture the sentence as a single row.

## Conditional requirements

"If the Contractor identifies a conflict of interest, the Contractor shall notify the Contracting Officer within 5 business days."

Capture as a single row. The condition is part of the verbatim text. Do not split conditions into separate rows.

## Negations

"The Contractor shall not subcontract more than 50% of the work without prior written approval."

These are requirements too. The Imperative column entry is "shall" (or "shall not" if you want to be precise; either is fine as long as you are consistent within a single shred).

## Section C narrative requirements

The most commonly missed requirements live in Section C narrative paragraphs. A single paragraph might describe a system architecture in flowing prose, with a "shall" buried in the middle of the third sentence. These do not appear in enumerated lists. Read every Section C paragraph and extract every imperative, no matter how deep in the prose.

When in doubt about whether a Section C statement is a requirement, ask: does it describe an action the contractor must take, or a state the contractor must achieve? If yes, it is a requirement.

## CDRLs as requirements

Each CDRL on a DD Form 1423 is a deliverable requirement. The CDRL itself rarely uses the word "shall," but the existence of the CDRL is the imperative. Format the matrix entry like this:

- Requirement ID: `CDRL-A001`
- Source Section: `J-Attachment-N` (where N is the attachment letter)
- Verbatim Text: The DID title and frequency, copied from the CDRL form.
- Imperative: `shall` (CDRLs are binding via Section C language requiring delivery in accordance with Section J CDRLs).
- Volume Assignment: Usually `V1-Technical` or `V2-Management` depending on what the deliverable supports.

## Government-furnished items

GFE, GFI, and GFP are not contractor requirements. They are Government commitments. Capture them in the analysis section of the markdown deliverable as assumptions, not in the compliance matrix as requirements. If GFE delivery dates are stated, note them; missed GFE is a common contract-performance risk.

## Q&A modifications

When a solicitation is amended via Q&A, the answers are binding and modify the original RFP. If a Q&A document is provided, treat each numbered answer as a potential requirement modification. Read each one and check whether it adds, removes, or changes a requirement already in the matrix. Update the matrix accordingly and note the Q&A reference (e.g., "Modified by Q&A 14") in a comments column or in the analysis section.

## Amendments

Solicitation amendments (SF 30) modify the RFP. Each amendment is its own document and must be shredded against the base RFP. The compliance matrix should reflect the cumulative effect of all amendments through the proposal due date.
