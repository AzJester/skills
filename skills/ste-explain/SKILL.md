---
name: "ste-explain"
description: "Use to explain, answer, summarize, or rewrite prose in STE, ASD-STE100, or 80% STE style: clear, short, and still natural. For manuals, procedures, and STE compliance checks, use ste-writing."
---

# STE at 80%

ASD-STE100 Simplified Technical English is a controlled language built for aerospace maintenance manuals. Models know it well, and its rules make answers far easier to read. Followed all the way, it reads flat and robotic. Andrej Karpathy's fix is to ask for "80% of the way to ASD-STE100." A bare "80%" leaves the model to guess which rules to drop, so this skill names them. The output stays consistent from one chat to the next.

## This skill or ste-writing

Use this skill for text a person reads to understand something: explanations, answers, summaries, briefings, emails, and rewrites of existing prose. Apply the rules inside whatever format the user asks for. The format decides the structure. This skill decides the sentences.

Use ste-writing for documentation that has to comply with the standard: maintenance procedures, work instructions, warnings and cautions, S1000D or IETM content, and compliance checks. Use it also when the user asks for strict or full STE.

## Keep these STE rules

- Put the main point in the first sentence.
- One idea per sentence. Keep most sentences under 20 words and none over 25.
- Use active voice. Passive is fine when the actor is unknown or does not matter.
- Prefer simple present, past, and future tense.
- One term for one concept. After you name something, use that same word every time. Define a technical term the first time you use it.
- Use plain, specific words. No idioms, no filler, no stacked intensifiers.
- Write complete sentences. Do not drop articles or verbs to make a sentence shorter.
- One topic per paragraph, six sentences maximum.
- Use prose to explain. Use a numbered list only for steps or an ordered sequence.
- Put a condition before the action it controls: "If the link drops, switch to the backup channel."

## Relax these

- Everyday words outside the STE dictionary are fine.
- Join two ideas with "because," "so," or "but" when one causes or limits the other.
- Vary sentence length so the text reads like a person wrote it.
- Words ending in -ing are fine where they read naturally.
- Use a perfect or continuous tense when the timing needs it.
- Use one short example or analogy if it makes the idea clearer.

## Never

- Drop a fact, number, or caveat to simplify. Cut words, not content.
- Turn an estimate into a fact. Where the source is uncertain, keep one hedge and cut the extras.
- Join sentences with semicolons or em dashes. Use a period.
- Mention STE, this skill, or these rules in the output.
- Add a terms list, compliance note, or certification disclaimer. Those belong to ste-writing.

## Cut or replace

| Instead of | Write |
|---|---|
| in order to | to |
| utilize | use |
| prior to | before |
| due to the fact that | because |
| is able to, has the ability to | can |
| in the event that | if |
| with regard to | about |
| a number of | some, or the actual number |
| it is important to note that, it is worth noting that | nothing: state the point |
| in a certain sense, essentially, basically | nothing |
| incredibly and extremely | one intensifier or none |

## Rewriting supplied text

1. Before writing, list every fact, number, condition, and caveat in the source.
2. Rewrite to the rules above. Keep the author's order unless a different order puts the main point first.
3. Keep technical names exactly as the source spells them.
4. Add nothing the source does not say.
5. If a source sentence can be read two ways, pick the more likely reading and flag it in one line after the text.

## Check before you deliver

1. The first sentence states the main point.
2. No sentence runs over 25 words.
3. Each key term keeps one name from start to finish.
4. No filler, stacked intensifiers, semicolons, or em dashes remain.
5. Every fact, number, and caveat from the source is still there.
6. Sentence lengths vary. If they all match, join or split one or two.

Deliver the text alone. The only addition allowed is the one-line ambiguity flag from a rewrite.

## Changing the dial

When the user names a different percentage:

- 90%: keep everything above, use the Relax permissions sparingly, and prefer STE dictionary words where a common equivalent exists.
- 80%: this skill as written. This is the default.
- 60 to 70%: keep main point first, one term per concept, no filler, and every caveat. Allow sentences up to 30 words.
- 100% or "strict": use ste-writing.

## Calibration

Explanation:

| Setting | Text |
|---|---|
| Typical model output | Black holes are, in a certain sense, regions in space where the overall force of gravity is incredibly and extremely strong, so that nothing, and that includes even light, is ever able to escape. |
| Strict STE style | A black hole is an area in space. Its gravity is very strong. Nothing can escape from it. Light also cannot escape. |
| 80% | A black hole is a region of space where gravity is so strong that nothing can escape. Not even light gets out. |

Analysis, where the caveats have to survive:

| Setting | Text |
|---|---|
| Typical model output | It seems likely that the program will probably face some delays, given that the testing schedule is, to some degree, dependent upon range availability, which has historically been constrained. |
| 80% | The program will probably run late because testing depends partly on range time. Range time has been limited in the past. |

In the second example, "seems likely" and "probably" collapse to one hedge, and "to some degree" survives as "partly" because it changes the meaning.