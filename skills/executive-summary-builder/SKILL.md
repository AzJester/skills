---
name: executive-summary-builder
description: Draft Shipley four-box executive summaries (Summary, Introduction, Body, Closing) for federal proposals with customer-focused openings, theme integration, strength callouts, and ghost language. Use this skill whenever the user asks to "draft an executive summary," "write the exec summary," "build a four-box exec sum," "rewrite this to lead with customer benefit," "draft an opening for the proposal," or anything similar involving executive summary development. Also trigger when the user provides customer hot buttons, win themes, top strengths, and an offering value statement and asks for an opening or front-of-volume narrative. Apply this skill any time the conversation is about drafting or rewriting the customer-facing front matter that frames a proposal volume. This skill is for proposal writers and capture managers building executive summaries before or during draft development.
---

# Executive Summary Builder

Drafts executive summaries using the Shipley four-box model: Summary, Introduction, Body, Closing. The four boxes work together to frame the proposal for evaluators who may read only the executive summary before forming an initial impression. Theme integration, customer-benefit framing, and strength callouts are baked into the structure rather than bolted on.

This skill operates downstream of capture and theme development. The output is the customer-facing opening that integrates the validated themes, hot buttons, and discriminators produced by upstream skills into a coherent narrative an evaluator can absorb in five minutes.

## Operating principles

1. **Customer-facing language only.** The executive summary is written for the evaluator, not for the company. Every sentence should pass the test: does this address what the customer cares about? Sentences about the company's history, capabilities, or culture without explicit connection to customer benefit get cut.

2. **Lead with customer benefit, not company history.** The first paragraph names the customer, addresses the customer's stated priority, and previews how the proposal solves the customer's problem. The company's name, history, and credentials enter later, in support of the customer benefit, not as the lead.

3. **Every theme must appear.** The executive summary previews the themes that the volume body develops. A theme that does not appear in the executive summary either (a) is not actually a theme worth developing or (b) signals an executive summary that fails to set up the volume. Theme coverage is checked at QC.

4. **No proposed pricing in the executive summary.** Pricing belongs in the cost volume, not the executive summary. Even directional statements about cost ("we offer competitive pricing") get cut. The executive summary frames technical and management value; cost framing is handled in the cost volume's own narrative.

5. **No source-selection-sensitive material.** Source selection plans, evaluation criteria not yet released publicly, and procurement-sensitive content cannot appear. The executive summary works only from publicly released RFP content, validated themes, and the company's own public-or-internal capability descriptions.

6. **No internal jargon.** Acronyms, internal program codes, internal team names, and BD vocabulary that the customer would not recognize get translated or removed. The customer is not the proposal team's manager. The customer is the program office.

## Required inputs

Confirm before drafting. If any are missing, ask.

- **Customer**: Name, agency, command, program office. Specific, not generic. The executive summary opens by naming the customer.
- **Customer hot buttons**: What the customer actually cares about on this opportunity. Three to five typically. Each hot button drives content in the four boxes.
- **Win themes**: The validated themes from the win-theme-discriminator-generator skill output, or equivalent. Each theme appears in the executive summary at the level appropriate to its OST category.
- **Top three to five strengths**: Validated strengths from the proposal team or, if available, candidate strengths from prior color team work. Strengths are featured in the Body box.
- **Offering value statement**: One-sentence summary of what the proposal offers the customer. Drives the Closing box.
- **Page limit**: One to four pages typical. Drives length budget.
- **Volume context**: Which volume the executive summary opens (Volume I Technical, full proposal exec sum, etc.). Affects emphasis.
- **Optional - Solicitation number and agency**: For artifact headers and filenames.

If hot buttons are stated as generic categories rather than specific articulations, ask for specifics. Generic hot buttons produce generic openings. If themes have not been validated through the win-theme-discriminator-generator workflow, the executive summary will reflect that weakness; flag this rather than producing a polished surface over weak content.

## The Shipley four-box model

The Shipley four-box structure organizes the executive summary into four logical sections that work together. Each box has a specific job; the four boxes sequence builds the customer's understanding from problem to solution to validation to commitment.

| Box | Purpose | Length budget |
|---|---|---|
| **Summary** | Open with customer focus. Name the customer, articulate the customer's challenge, preview the proposal's response. Sets the frame. | 15-20% of total |
| **Introduction** | Establish context. Articulate the customer's mission, the program's strategic importance, and the criteria for success. | 20-25% of total |
| **Body** | Present the proposal's response. Feature the top strengths, integrate the win themes, develop the discriminators. The longest box. | 45-55% of total |
| **Closing** | Close with commitment. State the offering value, reinforce themes, and signal the company's commitment. | 10-15% of total |

The boxes are typically rendered as titled sections in a one-to-four-page document, sometimes with graphics (callout boxes, strength visualizations, discriminator graphics). The structure is flexible enough to support different page lengths and proposal types.

See `references/four-box-structure.md` for detailed treatment of each box, including content patterns, length guidance for different page budgets, and common pitfalls.

## Workflow

### Step 1: Validate inputs

Confirm the user has provided the required inputs. For each hot button, confirm specificity. For each theme, confirm validation status (themes from the win-theme-discriminator-generator output are validated; themes provided ad-hoc may not be).

If the page limit is below 1 page or above 4 pages, ask for confirmation. Below 1 page is rare and suggests a different deliverable. Above 4 pages typically indicates the user is conflating the executive summary with the volume body.

### Step 2: Map themes and strengths to boxes

Each theme gets a primary box. Discriminator themes typically anchor the Body. Strength themes typically support the Body. Compliance themes appear in the Body if they relate to a customer hot button, otherwise they do not appear in the executive summary at all.

Strengths get callout treatment in the Body. Three to five strengths is the typical range; below three suggests weak content, above five dilutes emphasis.

Hot buttons drive content selection across all four boxes:
- The most critical hot button anchors the Summary box opening.
- Important hot buttons drive Introduction context.
- All hot buttons should be addressed somewhere in the Body.

See `references/theme-and-strength-integration.md` for mapping logic.

### Step 3: Draft the Summary box

Open with the customer's name and the customer's challenge. Within the first paragraph, preview the proposal's response. Avoid the company name in the first sentence.

Strong opening pattern:
> "[Customer name] faces [specific challenge tied to top hot button]. [One-sentence preview of the proposal's approach to addressing the challenge]. This proposal describes how [company name] will [specific action that delivers the customer benefit]."

Weak opening pattern (avoid):
> "[Company name] is pleased to submit this proposal in response to [solicitation number]. With our [years] of experience..."

The weak pattern leads with the company. The strong pattern leads with the customer. Federal evaluators read dozens of executive summaries; the weak pattern reads as boilerplate and signals that the rest of the proposal will be company-centered.

See `references/customer-focused-language.md` for language patterns and translations.

### Step 4: Draft the Introduction box

Establish the customer's mission and the program's strategic context. Reference the customer's stated priorities (from RFP language, agency strategy documents, public industry day presentations). Set up the criteria for success.

The Introduction box answers the implicit question: what is the customer trying to accomplish, and what does success look like?

Avoid: industry context that the customer already knows, history of the program (the customer wrote it), generic claims about the importance of the work.

Include: specific references to the customer's stated priorities, specific references to the program's strategic context as the customer has articulated it, and the criteria the customer has stated for success.

### Step 5: Draft the Body box

The Body presents the proposal's response. Feature the top strengths as callout content, integrate the win themes throughout, and develop discriminators with proof.

Body structure varies by page budget:
- 1-page exec sum: Body is 4-5 sentences; one or two strengths featured; themes integrated tightly.
- 2-page exec sum: Body is 1 page; three to four strengths featured; themes developed through 2-3 paragraphs.
- 3-4 page exec sum: Body has subsections, often organized by Section M factor structure; 5+ strengths featured; themes developed with proof and graphics.

Strength callouts should be visually distinct (callout boxes, bolded leads, strength icons) so the evaluator can absorb them at a glance.

Theme integration is the harder discipline. Themes should appear in the Body's flowing narrative, not as bullet lists at the end. Each theme gets its short-form articulation embedded in Body text where it supports the relevant strength or hot button.

Ghost language belongs in the Body, typically embedded in passages discussing approach or risk. The ghost-language patterns from the win-theme-discriminator-generator skill apply directly. See `references/ghost-language-placement.md` for guidance on placing ghost language without disrupting narrative flow.

### Step 6: Draft the Closing box

State the offering value and signal commitment. The Closing reinforces themes one final time and gives the evaluator the takeaway impression.

Strong closing pattern:
> "[Company name] offers [customer name] [offering value statement]. [One sentence reinforcing the most important theme]. We commit to [specific outcome]."

Weak closing pattern (avoid):
> "We look forward to working with you and appreciate your consideration of our proposal."

The weak pattern is generic and adds nothing. The strong pattern restates the value, reinforces the theme, and commits to an outcome.

### Step 7: Run QC checks

Run before delivering.

1. **Customer name in first sentence**: Use `scripts/check_executive_summary.py` to verify. The customer must appear in the first sentence of the Summary box.

2. **Theme coverage**: Every input theme appears at least once in the executive summary. The script flags missing themes.

3. **No proposed pricing**: The script flags any sentence containing dollar amounts, rate references, or pricing language ("competitive pricing," "cost savings," "price-to-win," etc.).

4. **No internal jargon**: The script flags acronyms not defined on first use, internal program codes (typically uppercase patterns the customer would not recognize), and BD vocabulary.

5. **Customer-focused opening**: The first paragraph mentions the customer or the customer's challenge before mentioning the company. The script checks first-paragraph word ordering.

6. **Page limit compliance**: The draft fits the requested page budget. The script estimates pages from word count using standard formatting assumptions.

## Output deliverables

Save to `/mnt/user-data/outputs/` and present with `present_files`.

### 1. Executive summary draft (Markdown)

Filename: `<solicitation-number>_executive_summary.md`

The draft executive summary in four-box structure. Box headers visible. Inline annotations capture which themes and strengths each section integrates.

### 2. Executive summary (DOCX)

Filename: `<solicitation-number>_executive_summary.docx`

Formatted Word document version. Customer name and key themes called out with bolded leads. Strength callouts formatted as boxed text where the page budget supports it. Use the docx skill for production.

### 3. Four-box organizer (Markdown)

Filename: `<solicitation-number>_four_box_organizer.md`

The planning artifact showing how each box was constructed: themes mapped, strengths placed, hot buttons addressed. Used by capture managers and proposal managers to verify content coverage before draft review.

### 4. QC report (Markdown)

Filename: `<solicitation-number>_executive_summary_qc.md`

The output of the QC checks. Lists any issues found (themes missing, pricing language, internal jargon, customer name placement, page count). Used by writers to remediate before submission.

## Reference materials

- `references/four-box-structure.md`: Detailed treatment of each Shipley box. Content patterns, length guidance for 1, 2, 3, and 4-page budgets, common pitfalls.
- `references/customer-focused-language.md`: Strong vs. weak language patterns. Common phrasings to avoid and their customer-focused replacements.
- `references/theme-and-strength-integration.md`: Mapping logic for placing themes and strengths into the four boxes. How to handle theme overlap and strength ranking.
- `references/ghost-language-placement.md`: Where to place ghost language in the Body without disrupting narrative flow. Ghost language constraints carry over from the win-theme-discriminator-generator skill.
- `references/source-citations.md`: Citations to Shipley four-box model articles, APMP BOK "Executive Summary" entry, Lohfeld "7 Tips" article.

## Scripts

- `scripts/check_executive_summary.py`: Runs the QC checks against a draft executive summary Markdown file. Reports issues found.

## Templates

- `assets/four_box_organizer_template.md`: Planning worksheet for content mapping before drafting begins.
- `assets/executive_summary_template.md`: Markdown structure for the executive summary draft with placeholder fields.
- `assets/qc_report_template.md`: Format for the QC output.

## Example prompts and how to handle them

**"Draft a 2-page executive summary for this opportunity."**
Standard run. Confirm the eight required inputs. Map themes and strengths to boxes. Draft each of the four boxes against the 2-page budget (Summary 0.3-0.4 pages, Introduction 0.4-0.5 pages, Body 0.9-1.1 pages, Closing 0.2-0.3 pages). Run QC. Produce all four deliverables.

**"Rewrite this exec summary to lead with customer benefit."**
Subset run focused on the Summary box. Read the existing draft. Identify where the company name or company-centered content leads. Rewrite the first paragraph with customer-focused opening pattern. Run QC on the rewrite. The user may want only the Summary box rewritten or the full document; ask if unclear.

**"Draft an executive summary that integrates these themes."**
The user has themes ready and wants the executive summary built around them. Confirm the themes are validated. Confirm the other inputs (customer, hot buttons, strengths, value statement, page limit) are present. Standard workflow.

**"Build the four-box organizer first, then draft."**
Two-step run. Build the planning artifact (four_box_organizer) first and present it. Wait for capture manager review. After approval, proceed with drafting. This is the recommended approach for proposals where executive review of the executive summary plan is required before drafting.

**"Trim this exec summary to 1 page."**
Trimming run. Read the existing draft. Identify what to cut while preserving theme coverage and customer focus. Default cuts: industry context the customer already knows, generic capability claims, redundant theme statements. Default preserves: customer name in first sentence, every theme, top strengths, value statement, ghost language. Run QC after trim.

## Anti-patterns

- Do not lead with the company name. Federal evaluators read this pattern as boilerplate.
- Do not include pricing language. The cost volume handles cost framing.
- Do not include source-selection-sensitive material.
- Do not use undefined acronyms or internal jargon. The customer is not the proposal team.
- Do not list themes at the end. Integrate them into the narrative.
- Do not use generic capability claims. Every claim should connect to a customer benefit.
- Do not produce an executive summary without the validated themes. Themes built ad-hoc during executive summary drafting bypass capture validation and produce weaker content.
- Do not exceed the page limit. Federal evaluators stop reading at the page limit; content beyond is wasted.
- Do not produce only the draft. The four-box organizer and the QC report are part of the package.
