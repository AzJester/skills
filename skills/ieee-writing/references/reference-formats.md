# IEEE Reference Formats

Encoded from the IEEE Reference Guide, 2024 revision. Individual publications vary; the venue's author kit wins.

Work by exemplar. Find the type below, copy its punctuation shape exactly, substitute content. Do not reconstruct a pattern from the prose rules if an exemplar exists.

## Contents

- [Universal rules](#universal-rules)
- [In-text citations](#in-text-citations)
- [Journal article](#journal-article)
- [Conference paper](#conference-paper)
- [Book](#book)
- [Chapter in an edited book](#chapter-in-an-edited-book)
- [Thesis or dissertation](#thesis-or-dissertation)
- [Technical report](#technical-report)
- [Standard](#standard)
- [Patent](#patent)
- [Website or web page](#website-or-web-page)
- [Preprint](#preprint)
- [Dataset](#dataset)
- [Software or code](#software-or-code)
- [Manual or handbook](#manual-or-handbook)
- [Lecture, course notes, presentation](#lecture-course-notes-presentation)
- [Private communication and email](#private-communication-and-email)
- [Video or podcast](#video-or-podcast)
- [Generative AI output](#generative-ai-output)
- [Government and legal documents](#government-and-legal-documents)
- [Type identification](#type-identification)

## Universal rules

**Author names.** Initials before surname, periods after each initial, space between initials: `J. K. Author`. Two authors joined with `and`. Three or more: commas between, `and` before the last. Up to six names listed; beyond six use the first author then `et al.` Some publications cut to three, so check the author kit.

**Title capitalization.** Article, paper and chapter titles go in double quotation marks with sentence-style capitalization (first word, proper nouns, first word after a colon). Journal, book, proceedings and magazine titles are italicized with title-style capitalization.

**Journal titles are abbreviated.** `IEEE Trans. Signal Process.`, never the full name. Use `assets/journal-abbreviations.tsv`.

**Months** abbreviate to three letters with a period: `Jan.`, `Feb.`, `Mar.`, `Apr.`, `Jun.`, `Jul.`, `Aug.`, `Sep.`, `Oct.`, `Nov.`, `Dec.` May is not abbreviated and takes no period.

**Locations.** US locations get city, two-letter state, `USA`. Non-US get city and country. `Hoboken, NJ, USA` and `Yokohama, Japan`.

**DOIs** are preferred over URLs when both exist. Lowercase `doi:` followed by the bare DOI, no `https://doi.org/` prefix, at the end of the entry.

**Page ranges** use `pp.` for multiple pages, `p.` for one. Use an en dash in typeset output; a hyphen is acceptable in plain text.

**Ordering.** Numbered in order of first appearance in the text. Never alphabetical.

## In-text citations

Bracketed numerals, space before the bracket, bracket before the sentence punctuation:

```
The array converged in nine iterations [4].
Two independent groups reported the effect [4], [11].
Earlier surveys cover the pre-2015 methods [1]-[3].
```

The number is a grammatical unit, not a parenthetical:

```
correct:   as shown in [7]
correct:   Nakamura et al. [12] reported the opposite effect
wrong:     as shown in reference [7]
wrong:     as shown in Reference 7
wrong:     (Nakamura, 2019)
```

Groups take separate brackets. `[1], [3], [6]` and not `[1, 3, 6]`. A contiguous run may use a dash: `[4]-[9]`.

Pointing inside a source:

```
[3, pp. 45-47]      [9, Fig. 2]      [11, Th. 4]      [2, Sec. III-B]
```

A source keeps its number for the whole document. The second citation of [4] is still [4].

## Journal article

```
[1] J. K. Author, "Name of paper," IEEE Trans. Signal Process., vol. 62, no. 4,
    pp. 1023-1031, Feb. 2014, doi: 10.1109/TSP.2014.2298415.
```

Early access, no volume or issue assigned yet:

```
[2] L. Ortega and M. Rehman, "Sparse recovery under drift," IEEE Trans. Inf.
    Theory, early access, Mar. 2026, doi: 10.1109/TIT.2026.3341882.
```

Non-English title:

```
[3] R. Dubois, "Analyse des reseaux maillés" ("Mesh network analysis"), Rev.
    Tech. Electr., vol. 8, no. 2, pp. 44-52, Jun. 2019.
```

## Conference paper

```
[4] A. B. Writer and C. D. Coauthor, "Title of paper," in Proc. IEEE Int. Conf.
    Robot. Autom. (ICRA), Yokohama, Japan, 2024, pp. 331-338, doi: 10.1109/ICRA.2024.10557201.
```

Many IEEE publications now drop `Proc.` and lead with the year:

```
[5] A. B. Writer, "Title of paper," in 2024 IEEE Int. Conf. Robot. Autom.
    (ICRA), Yokohama, Japan, 2024, pp. 331-338.
```

Both are current. Pick one and stay consistent inside a single list.

Unpublished paper presented at a meeting:

```
[6] T. Nakashima, "Title of presentation," presented at the 31st Annu. Conf.
    Adapt. Optics, Tucson, AZ, USA, Apr. 12-15, 2025.
```

## Book

```
[7] R. E. Ziemer and W. H. Tranter, Principles of Communications, 7th ed.
    Hoboken, NJ, USA: Wiley, 2015, pp. 88-94.
```

First edition takes no edition statement. Note the period after the edition and before the city.

## Chapter in an edited book

```
[8] M. Patel, "Adaptive filtering in nonstationary channels," in Handbook of
    Statistical Signal Processing, 2nd ed., L. Nguyen and P. Okafor, Eds. New
    York, NY, USA: Springer, 2020, pp. 201-236.
```

`Ed.` for one editor, `Eds.` for more. No comma after `Eds.`

## Thesis or dissertation

```
[9]  S. Turner, "Layered defense architectures for contested autonomy," Ph.D.
     dissertation, Dept. Elect. Comput. Eng., Univ. of Arizona, Tucson, AZ,
     USA, 2019.
[10] H. Lindqvist, "Thermal drift in MEMS gyroscopes," M.S. thesis, Dept. Appl.
     Phys., KTH Royal Inst. Technol., Stockholm, Sweden, 2022.
```

`Ph.D. dissertation` and `M.S. thesis`. Not "PhD thesis."

## Technical report

```
[11] J. R. Halstead and P. Vance, "Blast overpressure modeling for layered
     structures," Sandia Nat. Lab., Albuquerque, NM, USA, Rep. SAND2021-4471,
     Apr. 2021.
```

Corporate author with no personal author:

```
[12] Defense Advanced Research Projects Agency, Arlington, VA, USA, "Resilient
     autonomy program summary," Rep. DARPA-TR-2024-08, Sep. 2024.
```

## Standard

```
[13] IEEE Standard for Floating-Point Arithmetic, IEEE Std 754-2019, Jul. 2019.
[14] Information Technology — Security Techniques — Information Security
     Management Systems — Requirements, ISO/IEC 27001:2022, 2022.
```

Standard titles are italicized with title capitalization and take no quotation marks. The designation follows as a comma-separated element.

## Patent

```
[15] J. P. Wilkinson, "Nonlinear resonant circuit devices," U.S. Patent
     5 231 990, Aug. 3, 1993.
```

Patent numbers are spaced in groups, not comma-separated. Full date. Use `U.S. Patent Application` and the publication number for pending applications.

## Website or web page

Online sources use a period-delimited pattern, not the comma pattern. This is the most commonly botched type.

```
[16] MITRE Corp. "ATT&CK matrix for enterprise." MITRE ATT&CK.
     https://attack.mitre.org/matrices/enterprise (accessed Aug. 12, 2026).
```

Page title in quotes with sentence capitalization, then site name italicized, then bare URL, then the access date in parentheses. No `[Online]. Available:` in this pattern; that construction belongs to the older guide and to datasets and software.

No author available:

```
[17] "Radar cross section measurement methods." Nat. Inst. Standards Technol.
     https://www.nist.gov/example-path (accessed Jan. 4, 2026).
```

## Preprint

```
[18] Y. Chen and D. Roy, "Scaling laws for retrieval-augmented inference,"
     arXiv:2402.09183, Feb. 2024.
```

Do not dress a preprint as a journal article. If the paper has since been published, cite the published version.

## Dataset

```
[19] A. Salcedo and F. Kimani, "Urban millimeter-wave propagation traces,"
     IEEE Dataport, 2023. [Dataset]. Available: https://doi.org/10.21227/example
```

## Software or code

```
[20] Astropy Collaboration, Astropy: A community Python library for astronomy,
     v5.3.4. (2023). [Online]. Available: https://github.com/astropy/astropy
```

Version number matters. Cite the version actually used.

## Manual or handbook

```
[21] Radar Systems Engineering Handbook, 4th ed., Raytheon Co., Waltham, MA,
     USA, 2018, pp. 112-118.
```

## Lecture, course notes, presentation

```
[22] S. Turner. "Test and evaluation of autonomous systems." Class lecture,
     ECE 578: Autonomy Assurance, Dept. Elect. Comput. Eng., Univ. of Arizona,
     Tucson, AZ, USA, Oct. 14, 2025.
```

## Private communication and email

```
[23] C. Doherty, private communication, Mar. 2026.
[24] D. Downs. "FedRAMP boundary question." Email to author. Feb. 18, 2026.
```

Private communications are not retrievable, so many venues require them in a footnote rather than the reference list. Check the author kit.

## Video or podcast

```
[25] IEEE Spectrum. "How lidar actually works." YouTube. Jan. 9, 2025.
     https://www.youtube.com/watch?v=example (accessed Jun. 2, 2026).
```

## Generative AI output

IEEE does not treat an AI system as an author or, in most cases, as a citable source. Current guidance:

- Disclose substantive use of generative AI in the Acknowledgment or the Methods section, naming the tool and version and what it was used for.
- Do not list an AI system as an author.
- Cite the tool only when a specific output is itself the object of study, in which case use the software pattern and archive the prompt and response as supplementary material.

```
[26] OpenAI, ChatGPT, GPT-4o. (2024). [Online]. Available: https://chat.openai.com
```

This is the fastest-moving rule in the guide. For a real submission, check the venue's current policy rather than relying on this file.

## Government and legal documents

```
[27] Cybersecurity Maturity Model Certification Program, 32 C.F.R. § 170, 2024.
[28] National Defense Authorization Act for Fiscal Year 2024, Pub. L. 118-31,
     Dec. 22, 2023.
```

IEEE has thin guidance here. Many engineering papers fall back to the source's own preferred citation. Be consistent within the list and say what convention you used.

## Type identification

Misidentifying the type is the root cause of most malformed entries. Quick tests:

| Signal | Type |
|---|---|
| `arXiv:` identifier, no journal name | Preprint, not a journal article |
| "Proceedings of," "in Proc.," a conference acronym, a city and year | Conference paper |
| `IEEE Std`, `ISO/IEC`, `MIL-STD`, `RFC` | Standard |
| A DOI plus volume and issue | Journal article |
| Publisher and city, ISBN, no volume | Book |
| "Ph.D.," "M.S.," a department and university | Thesis |
| A report number, a lab or agency as author | Technical report |
| Only a URL and a page title | Website |
| A GitHub or PyPI link, a version number | Software |

A conference paper hosted on an author's personal page is still a conference paper. A journal article found on ResearchGate is still a journal article. Cite the work, not the place you found it.
