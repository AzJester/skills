---
name: market-entry-assessment
description: Assess whether to enter a market by chaining PESTEL (macro environment), Porter's Five Forces (industry attractiveness), and SWOT (the entrant's fit) into a single weighted attractiveness score and a GO / CONDITIONAL-GO / NO-GO verdict, delivered as an Excel workbook and a decision memo. Use whenever the user is weighing a market entry, expansion, launch, or geographic move and asks whether a market is attractive, worth entering, or which market to pick. Trigger on market entry, go-to-market, market attractiveness, PESTEL, Porter's Five Forces, industry analysis, country or market selection, or "should we launch in X." Also trigger when the user describes a target market (country, region, industry, or segment) and wants a go/no-go recommendation, or gives several candidate markets to rank, even if they name no framework. Handles a single-market deep dive and multi-market comparison. Produces a decision-ready verdict, not an explanation of the frameworks.
---

# Market-Entry Assessment

Answers one question: is this market worth entering, and if several are on the table, which one? It does so by running three frameworks as a deliberate chain, not three disconnected exhibits, and collapsing them into one attractiveness score and a clear verdict.

The chain, in order, because each stage feeds the next:

1. **PESTEL** scans the macro environment (Political, Economic, Social, Technological, Environmental, Legal). It sets the context and, critically, surfaces the external Opportunities and Threats that feed SWOT.
2. **Porter's Five Forces** reads industry structure (rivalry, new entrants, substitutes, buyer power, supplier power). Intense forces mean thin profits, so this stage measures how attractive the industry is to a newcomer.
3. **SWOT** weighs the entrant's own Strengths and Weaknesses against the Opportunities and Threats that PESTEL and Five Forces exposed. This is where market attractiveness meets the entrant's actual ability to win.

The three converge into a **weighted Market Attractiveness Score (0-100)** and a verdict band. That single number, with the reasoning behind it, is the product.

## Operating principles

1. **The chain is directional.** Do PESTEL first, carry its Opportunities and Threats into SWOT. Do Five Forces before the verdict. A SWOT written without the PESTEL and Five Forces findings behind it is just opinion.

2. **Score, don't just list.** Every PESTEL dimension gets a favorability score, every force an intensity score, every SWOT item an impact score. Listing factors without scoring them cannot produce a verdict. The book's own note on McKinsey practice is the point: move beyond listing into quantification and prioritization.

3. **A market can be attractive and still be wrong for this entrant.** High industry attractiveness with weak entrant fit (low strengths, high threats) is a CONDITIONAL-GO at best. Say so. The SWOT stage is what separates "good market" from "good market for us."

4. **Name assumptions.** When research or the user's facts are thin on a dimension, score it, mark it as an assumption, and flag it in the memo. Do not present a guessed score as a fact. A verdict resting on assumptions should say which ones would flip it.

5. **The verdict leads.** The memo opens with GO / CONDITIONAL-GO / NO-GO (or the recommended market), then the reasoning. A reader should get the answer in the first sentence.

## Scope: single market vs. comparison

- **Single market**: full three-framework chain on one target, producing one score and verdict.
- **Multiple markets**: run the chain on each candidate, then rank them by composite score and recommend the winner. Use the same criteria and weights across all markets so the comparison is fair.

Detect which the user wants from how they frame it ("should we enter Germany" vs. "Germany, Poland, or Spain"). If ambiguous, ask.

## Data sources

The skill blends two sources and should say which fed each score:

- **Web research**: for public or well-documented markets, research current macro conditions, industry structure, and competitive dynamics to populate the factors. Cite sources in the memo. If web tools are unavailable or the market is niche/confidential, proceed on user facts and say research was not run.
- **User-supplied facts**: incorporate anything the user pastes, attaches, or states. User facts override research where they conflict, since the user knows their situation.

Where a dimension has neither solid research nor a user fact, score it neutral and flag the gap.

## Required inputs

Confirm before generating:

- **The entrant** (company/brand) and **the decision** in one line (e.g., "Should Nordwind enter the German home-EV-charging market?").
- **Target market(s)**: country, region, industry, or segment. One or several.
- Enough context to score the three frameworks. Gather via research and by asking the user; you do not need the user to hand you scores.
- **Optional**: custom weights (default PESTEL 30% / Five Forces 40% / SWOT 30%) and custom verdict thresholds (default GO >=65, CONDITIONAL 45-64, NO-GO <45).

## Workflow

### Step 1: Frame the decision
Pin down the entrant, the decision, and the market(s). Decide single vs. comparison.

### Step 2: PESTEL scan
For each of the six dimensions, gather factors (research + user facts), tag each as risk or opportunity, and set a **favorability score 1-5** for the dimension (5 = the macro environment strongly favors entry). Carry the material opportunities and threats forward to SWOT.

### Step 3: Five Forces
Score each of the five forces for **intensity 1-5** (5 = intense, hostile to a newcomer) with the drivers behind the score. The script converts intensity into an industry-attractiveness score (intense forces lower it).

### Step 4: SWOT and strategic options
List the entrant's Strengths and Weaknesses and the Opportunities and Threats (the latter two informed by Steps 2-3). Score each item's **impact 1-5**. Then write strategic options: SO (use strengths to seize opportunities), WO (fix weaknesses to seize opportunities), ST (use strengths to counter threats), WT (defensive). Options are authored by you and passed into the spec; the script renders them.

### Step 5: Write the JSON spec and generate
Assemble everything into the JSON structure in `references/frameworks.md`, save it (e.g. `market_entry_spec.json`), then run:

```bash
python3 scripts/build_market_entry.py market_entry_spec.json --outdir <output_folder>
```

It computes the three component scores, the weighted composite, and the verdict for each market, and writes `<entrant>_market_entry_analysis.xlsx` and `<entrant>_market_entry_memo.docx`. Install `openpyxl` and `python-docx` if missing.

### Step 6: Review and present
Sanity-check that the verdict matches the scores, then present both files. Lead your message with the verdict.

## Scoring model (summary; full detail in references/frameworks.md)

- **PESTEL score (0-100)** = normalized mean of the six favorability scores.
- **Five Forces attractiveness (0-100)** = normalized inverse of mean force intensity (intense forces = low attractiveness).
- **SWOT fit (0-100)** = the entrant's positive factors (strengths + opportunities) minus negative factors (weaknesses + threats), normalized so a balanced position is 50.
- **Composite (0-100)** = weighted blend, default PESTEL 30% / Five Forces 40% / SWOT 30%.
- **Verdict**: GO >=65, CONDITIONAL-GO 45-64, NO-GO <45 (thresholds configurable).

## What the script produces

Excel workbook:
- **Read Me** with method, weights, and verdict bands.
- **Scorecard** with each market's PESTEL / Five Forces / SWOT / Composite scores and verdict (color-coded), plus a bar chart comparing composites across markets.
- **PESTEL** detail per market: six dimensions, favorability, and the risk/opportunity factors.
- **Five Forces** detail per market: five forces, intensity, computed attractiveness, and drivers.
- **SWOT** detail per market: the scored 2x2 and the SO/WO/ST/WT strategic options.

Word memo (neutral styling): the verdict up front, recommendation and rationale, PESTEL findings, Five Forces (industry attractiveness), SWOT and strategic options, the attractiveness scorecard, and entry conditions / risks / next steps. For multiple markets it leads with the ranking and the recommended market.
