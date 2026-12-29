# QC Checklist for Compliance Matrix Shreds

Run these before declaring a shred complete. They are written as red-team probes, the kind of question a senior capture manager will ask the proposal manager during the kickoff brief.

## Coverage checks

**1. Imperative count parity.**
Run `scripts/count_imperatives.py` against the source text. Compare to the matrix row count by imperative type. Matrix count should equal or slightly exceed source count (compound sentences split into multiple rows). If matrix count is lower, you missed requirements.

**2. Section coverage.**
Every UCF section that exists in the document should have at least one row in the matrix or an explicit note that it contains no contractor requirements (Section A, parts of G, parts of K). If Sections C, L, M, or any Section J attachment have zero rows, you skipped them.

**3. Attachment coverage.**
Every attachment listed in Section J appears in the matrix at least once. CDRLs each get their own row.

**4. Amendment coverage.**
If the solicitation has been amended (SF 30 amendments), every amendment has been read and its modifications integrated into the matrix.

## Verbatim verification

**5. Spot-check sample.**
Pick five rows at random. Open the source document. Confirm the Verbatim Text matches character-for-character, including punctuation and capitalization. If any fail, redo extraction.

**6. Source Section traceability.**
Every row's Source Section field cites a real paragraph in the source. Spot-check three. If any cite a section that does not exist or points to the wrong place, the citation system is broken; redo.

## Cross-reference integrity

**7. L-to-M coverage.**
Every Section L row's Cross-Reference column is populated with a Section M paragraph reference, or explicitly marked `NO M REF - Q&A ITEM`. Empty cells are a defect.

**8. M-to-L coverage.**
Every Section M factor traces back to at least one Section L instruction. M factors with no L instruction are a Q&A item.

**9. Section C-to-deliverable mapping.**
Every Section C scope element either traces to a CDRL deliverable or to a Section L instruction telling the offeror to address it. Scope elements with no proposal touch point are a risk; flag them in the analysis section.

## Volume and page limit checks

**10. Volume assignments are populated.**
Every row sourced from Section L has a Volume Assignment. Section C scope rows can be marked `N/A-Scope`. Empty Volume Assignment fields are a defect.

**11. Page limits captured.**
Page limit per volume is captured in the Page Limit Tag column. Format and font requirements (Times New Roman 12, single-spaced, 1-inch margins) are captured in the analysis section.

**12. Total page budget reconciles.**
Sum the page limits across all volumes. Compare to any stated overall page limit. If they disagree, that is a Q&A item.

## Imperative classification

**13. "Will" subject check.**
For every "will" row, confirm the subject is the contractor, not the Government. Government "will" statements are assumptions, not requirements; they belong in the analysis section, not the matrix.

**14. "Should" treatment.**
"Should" rows are tagged as `should` in the Imperative column. The proposal team decides whether to address them. Do not silently drop "should" statements.

## Output integrity

**15. CSV opens cleanly.**
Open the CSV in Excel or a CSV viewer. Confirm no malformed rows, no quote-escaping errors, no embedded newlines breaking columns. Verbatim text containing commas, quotes, or line breaks must be properly escaped.

**16. Markdown renders.**
Render the Markdown deliverable. Confirm the table renders as a table, not as raw pipe characters. Confirm the cover header populates with real values, not placeholder `<solicitation-number>` strings.

**17. Filenames match the convention.**
Filenames follow `<solicitation-number>_compliance_matrix.csv`, `<solicitation-number>_compliance_matrix.md`, and `<solicitation-number>_ucf_section_map.md`. Underscores, not spaces. Solicitation number copied exactly from the source (case-sensitive).

## Sanity probes

**18. The "skim test."**
A capture manager skims the matrix for thirty seconds. Can they identify the top three risks, the three most demanding requirements, and the volume strategy? If not, the analysis section is too thin or the matrix is too noisy.

**19. The "writer test."**
A volume lead opens the matrix and filters to their volume. Can they start writing? If they have to go back to the RFP to figure out what the requirement actually says, the verbatim text was paraphrased.

**20. The "Q&A test."**
The matrix surfaces a list of Q&A items (mismatched cross-references, ambiguous language, conflicting requirements). If the analysis section's Q&A list is empty on a non-trivial RFP, you missed something. There is no perfect RFP.
