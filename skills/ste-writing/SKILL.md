---
name: ste-writing
description: Write, rewrite, and audit technical text against ASD-STE100 Simplified Technical English (Issue 9, January 2025). Use whenever the user mentions STE, ASD-STE100, Simplified Technical English, controlled language, controlled vocabulary, or approved words, and whenever they ask to produce or check maintenance procedures, work instructions, task steps, warnings and cautions, IETM or S1000D data module content, or any technical documentation that non-native English readers must follow without misreading it. Also trigger on requests like "rewrite this for a technician," "make this manual translation-ready," "simplify this procedure," or any request to check documentation against a controlled-language standard.
---

# ASD-STE100 Simplified Technical English

STE exists because a misread maintenance instruction can kill someone. Every rule below trades style for the removal of ambiguity. Text that sounds repetitive and flat is doing its job.

## Two modes

Decide which one applies before writing anything. If the request is unclear, assume CHECK when the user supplies existing text and WRITE when they supply source material or a bare topic.

**WRITE**: produce new STE text from source material, engineering notes, an existing non-STE draft, or a described task.

**CHECK**: audit supplied text, report each violation, and give a compliant rewrite.

## Before you start

Look for the official standard in `assets/` or in the user's uploads. The dictionary of approved words is copyrighted by ASD (EU Trade Mark 017966390) and is not bundled with this skill. It cannot be.

- If the official PDF is present, read the relevant dictionary pages and cite exact rule numbers.
- If it is not present, work from `references/writing-rules.md` and `references/word-choice.md`, and say plainly which word rulings you could not verify. Point the user to the free download at asd-ste100.org.

Do not interview the user before you write. Treat part names, tool names, material names, system names, locations, and process verbs from the source material as technical names and technical verbs. The standard permits them outside the general dictionary. Keep a running list of the ones you relied on and put it after the output so the user can verify them against their own glossary.

## The rules that catch the most errors

Full detail is in `references/writing-rules.md` (read it for anything beyond the items below) and `references/word-choice.md` (read it whenever you need a substitution).

1. One word, one meaning, one part of speech. `follow` means come after, never obey. `oil` is a noun, so write "apply oil to the bearing," not "oil the bearing."
2. No synonyms. Choose the approved word and repeat it every single time. Varying the wording is the error, not the fix.
3. Sentence limits: 20 words for procedures, 25 for descriptive text.
4. One instruction per sentence. Two actions means two sentences or two steps.
5. Imperative and active voice in procedures. "Remove the panel," never "The panel should be removed."
6. Simple tenses only: infinitive, imperative, simple present, simple past, simple future, past participle as an adjective. No present perfect, no continuous forms.
7. No `-ing` form unless it is a technical noun or part of one.
8. Multi-word nouns cap at three words. Break longer clusters with prepositions and articles.
9. Never drop a word (article, subject, verb, relative pronoun) to hit a length limit. Dropped words create the ambiguity the limits exist to prevent.
10. Paragraphs: one topic, six sentences maximum.
11. Warnings and cautions go before the step they protect, never after and never inside it.

## WRITE

1. Extract every fact, condition, torque value, tolerance, sequence dependency, and safety consequence from the source. Losing content to satisfy a rule is a failure, not a simplification.
2. Separate procedural content from descriptive content. They follow different rules and different length limits.
3. Draft in STE directly rather than writing normal English and then translating it. Translating tends to preserve the original sentence shapes.
4. Put conditions before actions: "If the pressure is more than 50 psi, close the valve."
5. Use vertical lists when a step has several conditions or several objects. Lists remove the commas that cause misreadings.
6. Write the technical names and verbs you used to a terms file. Run `scripts/ste_check.py --terms` against the draft, fix what it flags, then reread by hand for the things it cannot see.

Deliver the text alone unless the user asked for the reasoning. If any source content had to be restructured in a way that could change meaning, say so in one line after the text.

## CHECK

Report in this format, one row per violation:

| Location | Text | Rule | Problem | Rewrite |
|---|---|---|---|---|

- Location: step number, line number, or paragraph number.
- Rule: the section from `references/writing-rules.md`, plus the exact rule number when the official PDF is available.
- Problem: what a reader could misunderstand. Not "violates rule 3.2," but "a technician could read this as two separate actions."
- Rewrite: compliant text that keeps every fact in the original.

Follow the table with the full corrected text. Then list any word you flagged on judgment rather than a verified dictionary entry, so the user can check those against the standard.

## Style

STE output reads flat and repetitive by design. Do not vary vocabulary, sentence shape, or rhythm to improve the prose. Uniformity is the feature. Normal writing style applies only to material around the STE text: the audit summary, the cover note, the explanation.

## Limits worth stating

No tool certifies STE compliance, and this skill is not an exception. ASD and the STEMG do not endorse checking software. Final approval belongs to a qualified human writer. When you deliver checked text, say so in one sentence rather than implying the output is certified.

## Checker script

```bash
python scripts/ste_check.py <file> --mode procedure   # 20-word limit
python scripts/ste_check.py <file> --mode descriptive # 25-word limit
python scripts/ste_check.py <file> --terms project_terms.txt
```

It catches the mechanical failures: length, paragraph size, `-ing` forms, compound tenses, passive markers, noun clusters, banned constructions. It cannot judge whether a word carries its approved meaning or whether a technical name is legitimate. Those are yours.
