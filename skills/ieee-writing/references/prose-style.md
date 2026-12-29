# IEEE Prose and Editorial Style

From the IEEE Editorial Style Manual. American English spelling throughout.

## Units and numbers

SI units, roman upright, with a space between the number and the unit: `5 kHz`, `12 dB`, `3.5 GHz`. Exception: no space before a degree or percent sign in most IEEE usage, though `50 %` appears in some publications. Be consistent.

Unit symbols are never pluralized and take no period: `10 kg`, not `10 kgs` or `10 kg.`

Spell out numbers below 10 in ordinary prose (`three sensors`), use numerals with units and in technical comparisons (`3 dB`, `an increase from 4 to 11`). Never start a sentence with a numeral.

Decimals take a leading zero: `0.25`, not `.25`. Use a thin space or comma for thousands consistently. IEEE prefers `10 000` in typeset math contexts and `10,000` in prose; pick one.

Ranges in prose use `to`: `from 5 to 20 GHz`. Ranges in tables and parentheses use an en dash.

Tolerance and uncertainty: `12.4 ± 0.3 dB`, with the unit stated once at the end.

## Tense and voice

Present tense for established facts and for what the paper does: `Section IV presents the results.` Past tense for what was done and observed: `The array was calibrated at 20 °C. Convergence occurred within nine iterations.`

Passive voice is acceptable and often preferred for method description, because the actor is irrelevant. `The samples were annealed at 400 °C` is better IEEE prose than `We annealed the samples.` Do not contort a sentence to avoid the passive.

First person plural (`we`) is accepted by most IEEE publications for describing contributions. Some venues discourage it. `We propose` is fine; `we feel` and `we believe` are not, because the paper should not rest on feeling.

## Hedging

Claim exactly what the data supports. `The method reduces latency by 34 % on the tested workloads` is defensible. `The method dramatically improves performance` is not, and a reviewer will say so.

Words to use carefully: `optimal` (only if you proved optimality), `novel` (let the related work section establish it), `significant` (reserve for statistical significance, and then report the test), `real-time` (state the deadline), `robust` (state to what).

## Cross-references

`Section IV`, `Fig. 3`, `Table II`, `(5)`, `Appendix A`. Capitalized, abbreviated as shown. `Section` is spelled out and capitalized. `Fig.` is abbreviated except at the start of a sentence. `Table` is never abbreviated.

Do not write `see Section IV below` or `as mentioned above`. The reader can navigate.

## Hyphenation

Hyphenate compound modifiers before a noun: `closed-loop control`, `high-frequency signal`, `real-time system`. Not after: `the control is closed loop`.

No hyphen after an adverb ending in `-ly`: `a highly sensitive detector`.

Prefixes generally close up: `nonlinear`, `multipath`, `subsystem`, `preprocessing`, `intermodulation`. Hyphenate before a capital or a numeral: `non-Gaussian`, `pre-1990`.

Common IEEE forms: `time-domain` (adjective) and `time domain` (noun), `state-of-the-art` (adjective) and `state of the art` (noun), `open-source` (adjective), `dataset` (one word), `wave form` is `waveform`, `on-line` is `online`.

## Punctuation

Serial comma usage varies by publication. The IEEE Editorial Style Manual uses it; individual copy editors differ. Be internally consistent.

`i.e.` and `e.g.` take a comma after and are set in roman, not italic. Prefer `that is` and `for example` in prose. Avoid both in the abstract.

`et al.` is roman with a period on `al` only, and takes a plural verb: `Nakamura et al. report`.

`etc.` is weak in technical writing. Name the items or say `among others`.

Em dashes: IEEE permits them. If the author has a house rule against them, use colons, parentheses or separate sentences instead. Never mix a dash style within a document.

## Word choice

`Which` for nonrestrictive clauses with a comma, `that` for restrictive without.

`Affect` is the verb, `effect` is the noun (except `to effect a change`).

`Comprise` means "consists of" and takes no `of`: `The system comprises three modules.`

`Data` takes a plural verb in formal IEEE usage: `the data are consistent`. Some publications now accept the singular. Pick one.

`Alternate` means every other; `alternative` means another option.

`Insure` is for insurance; `ensure` is what you mean.

Avoid: `utilize` (use `use`), `in order to` (use `to`), `due to the fact that` (use `because`), `it is important to note that` (delete it), `a novel and innovative approach` (pick one word or neither).

## Acknowledgment

Singular, American spelling, unnumbered heading. Name the funding source with the grant number, then people who helped but do not meet authorship criteria, then any generative AI use. Keep it to a few sentences.

```
ACKNOWLEDGMENT

This work was supported by the U.S. Air Force Research Laboratory under
Contract FA8650-24-C-1234. The authors thank J. Wade for access to the
range instrumentation.
```

Do not thank the reviewers in the submitted version; add it at camera-ready if the venue permits.

## Footnotes

Numbered consecutively with superscript numerals, placed at the bottom of the column. Use them sparingly. IEEE puts the manuscript history, funding and author contact in a first-page footnote in journal papers, which the template handles.

Do not use footnotes for citations. Citations go in brackets in the reference list.
