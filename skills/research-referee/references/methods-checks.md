# Methods checks

Find the section for the type of paper. A paper can be two types at once. Read **Every paper** as well.

- Every paper
- AI and machine learning experiments
- LLM and agent studies
- Embedded, edge and systems papers
- Surveys and literature reviews
- Datasets and benchmarks
- Surveys of people, interviews and organizational studies
- Theory, position and framework papers
- Papers worth citing in a report

## Every paper

- What result would have proved the authors wrong? If none could, the claim was not tested.
- Is the comparison fair: same data, same effort, same conditions?
- Is the size of the effect given, with its uncertainty, or only that it was "significant"?
- Could something simpler explain the result?
- Do the conclusions stay inside the conditions that were tested?
- Could a competent stranger repeat it from what is written?
- Are the limitations real ones, or safe ones?

## AI and machine learning experiments

**Leakage.** Check this first. It is common, and it can make a useless model look excellent.
- Is there a test set that nobody touched while choosing the model?
- Was scaling, feature selection or filling in missing values fitted on all the data, including the test set?
- Do duplicates, near duplicates or records from the same person, site or device sit on both sides of the split?
- For data over time, does training ever see the future?
- Does any feature carry the answer, or exist only after the outcome is known?
- Does the test set match the population the paper makes claims about?

**Comparison**
- Were the baselines tuned with the same effort as the new method? Is a simple baseline included?
- Is there an ablation for each part the paper credits?
- Is the gain larger than the spread across random seeds? How many seeds? Best run or average?

**Statistics**
- With this many test cases, could a difference of this size even be detected?
- How many comparisons were run, and was that corrected for?
- Is the metric right for unbalanced classes?

**Reporting**
- Hardware, compute, training time, data sources, licenses and versions

## LLM and agent studies

- **Contamination.** Could the test questions have been in the training data? What was done to check?
- **Identity.** Exact model name, version, date and settings. A hosted model can change under the same name.
- **Prompts.** Are they published in full? How much do results move when the wording changes?
- **Repeats.** Output varies. How many runs per case, and what was the spread?
- **A model as the judge.** Was agreement with human raters measured on this task? Known problems are favoring the first answer shown, favoring longer answers and favoring its own output.
- **Human raters.** How many were there, how were they trained and did they know which system they were rating? How often did they agree?
- **Agents.** Are steps, tool errors, retries and cost reported, or only whether the final answer was right?
- **Baseline effort.** Did the competing system get prompts as carefully written as the authors' own?

## Embedded, edge and systems papers

- Measured on real hardware, or simulated? Which board, clock speed, power mode and cooling?
- Was the rate held until temperature was steady, or measured in a short burst?
- How was power measured: at the wall, at the supply or from a software counter? Was idle power subtracted?
- Is latency a distribution (p50, p95, p99), or one average?
- Are speed and energy compared at equal accuracy?
- After quantization or pruning, is accuracy shown per class, or only overall?
- Does the workload look like the one in the motivation?

## Surveys and literature reviews

- Could someone else run the same search? Databases, search terms, dates and rules for what was included.
- How many papers were found, screened and kept? Why were the rest dropped?
- If it calls itself systematic, does it follow PRISMA 2020?
- Were the included studies judged for quality, or all counted the same?
- Does it compare and weigh the work, or list it one paper at a time?
- Counting how many papers agree is not evidence of strength.
- Is the grouping of the field justified, and does it help the reader see something new?
- Is work that disagrees with the authors' view included and treated fairly?
- How much rests on preprints or company reports, and is that labeled?
- Does each number carry the conditions it was measured under? Results from different setups should not share a table without a warning.

## Datasets and benchmarks

- Where did the data come from, and do the authors have the right to share it?
- Who labeled it, and with what instructions? How often did they agree?
- Who or what is missing from it?
- Are the splits fixed, and checked for overlap?
- What should it not be used for?
- Who will maintain it?

## Surveys of people, interviews and organizational studies

- How were people chosen, how many were asked and how many answered?
- Was the sample size justified before the data came in?
- Has the questionnaire been validated, and is its reliability reported for this sample?
- Did the same people answer both the cause and the effect questions at the same time? That alone can create a correlation.
- Does the paper say "causes" where the design shows only "goes with"?
- Are effect sizes and intervals given?
- For interviews: how were themes found, and by how many coders? What happened when they disagreed?
- Is ethics review stated?

## Theory, position and framework papers

- Are the key terms defined, and used the same way throughout?
- Are the assumptions listed, and are any of them doing all the work?
- What is the strongest case against the argument, and does the paper answer it?
- Does the framework rule anything out? One that fits every case explains none.
- Is there a worked example that could have failed?

## Papers worth citing in a report

Each of these was looked up on 29 December 2026.

| Use it for | Paper |
| --- | --- |
| Types of leakage | Kapoor and Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science," *Patterns*, 2023. doi 10.1016/j.patter.2023.100804 |
| What an ML-based study should report | Kapoor and others, "REFORMS: Consensus-based recommendations for machine-learning-based science," *Science Advances*, 2024. doi 10.1126/sciadv.adk3452 |
| Tests too small to detect the claimed gain | Card and others, "With little power comes great responsibility," EMNLP, 2020. doi 10.18653/v1/2020.emnlp-main.745 |
| Bias when a model does the grading | Zheng and others, "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena," 2023. arXiv 2306.05685 |
| Reporting a systematic review | Page and others, "The PRISMA 2020 statement," *BMJ*, 2021. doi 10.1136/bmj.n71 |
| Documenting a dataset | Gebru and others, "Datasheets for datasets," *Communications of the ACM*, 2021. doi 10.1145/3458723 |
| Documenting a model | Mitchell and others, "Model cards for model reporting," 2019. doi 10.1145/3287560.3287596 |
