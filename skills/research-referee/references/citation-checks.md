# Citation checks

Three questions for every citation, in this order. Is it real? Does it say that? Is it still good?

## 1. Is it real?

| Verdict | Means |
| --- | --- |
| **Verified** | You looked it up in this conversation, and the title, first author and year agree with a record |
| **Mismatch** | The record exists, but the author, title, year, or DOI in the paper is wrong. Say what differs |
| **Not found** | Two different routes both came up empty |
| **Unchecked** | You could not look it up, or ran out of time |

**With scholarly tools (level A)**
- Run the whole list through the citation checker first, then search by title for anything it did not verify.
- Checkers stop when they run out of time. Entries they never reached are Unchecked. Send those again.
- A checker may match the preprint of a paper that was later published. Look the DOI up and cite the published version.

**With web search only (level B)**
- Search the exact title with the first author's surname. If there is a DOI, open `https://doi.org/` followed by the DOI. If there is an arXiv number, open its page.
- A record is the paper's own page at the DOI, the publisher, arXiv, DBLP, ACL Anthology, PubMed, OpenAlex, Crossref or Semantic Scholar. A search snippet, a citation website or another paper's reference list is not a record.
- **Close is not a match.** Search for an invented title and you will get real papers on the same topic. If the title is not the same, it is not the paper.
- A page that fails to load leaves the entry Unchecked, not Not found.

**With no lookup (level C)**
- Everything is Unchecked. You can still flag what looks wrong on its face: a venue that does not fit the topic, an impossible year, a broken DOI.

Small differences are fine: a year off by one between preprint and publication, initials for first names, a shortened venue name.

A specific title that turns up nowhere is the usual sign of an invented reference. Say it plainly: "I could not find this paper anywhere. Can you send me the PDF?" Do not accuse the author of making it up.

## 2. Does it say that?

Write down what the source would have to say for the citation to be fair. Then read the passage.

| Verdict | Means |
| --- | --- |
| **Supports** | The passage says it. Give the page or section |
| **Partly** | It says something narrower, weaker or about a different setting |
| **Does not support** | It says something else, or the opposite |
| **Abstract only** | You read only the abstract. Say what it does and does not settle |
| **Not read** | You could not open the text |

What goes wrong most often:

- The source found it in one dataset, one model or one group, and the paper states it as general.
- A review is cited for a finding that belongs to one study inside it. Cite that study.
- The source mentions the point in its own background section, citing someone else.
- Four references sit behind one sentence, and none of them says what the sentence says.
- The source is about an older version of the model or benchmark.

## 3. Is it still good?

- Retracted, corrected or flagged by the journal?
- Replaced by a newer version, or by the authors' own later paper?
- A preprint that now has a published version?
- A dataset or benchmark that has been withdrawn, or found to be contaminated?

## When there are a lot of them

Work in this order, and list whatever you did not reach as Unchecked.

1. References holding up the abstract, the contributions and the conclusion
2. References for a specific number
3. References for the methods and the systems compared against
4. Everything else

## The list as a whole

- Entries never cited, and citations with no entry
- The same paper listed twice
- A fast-moving topic with nothing from the last two years
- A lot of self-citation, or every source from one group

## How to report it

| # | Where cited | Real? | Says that? | Still good? | Note and link |
| --- | --- | --- | --- | --- | --- |

Under the table, give corrected entries for mismatches, built only from the record you found. If the record has no DOI, leave the DOI out.
