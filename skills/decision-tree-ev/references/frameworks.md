# Decision Tree with Expected Value, reference

This is the reference material behind the `decision-tree-ev` skill. It covers the node types, the expected value (EV) math, how the optimal path is chosen, and the pitfalls that make decision tree analysis go wrong in practice.

## 1. The three node types

A decision tree is built from exactly three kinds of node, nested recursively.

### Decision node (a choice)

Drawn as a square. The decision maker picks exactly one of a small set of options. Each option may carry a cost (money committed simply by taking that option, regardless of what happens next) and leads to another node.

EV of a decision node:

```
EV(decision) = max over options of ( EV(option.node) - option.cost )
```

The option that achieves this maximum is the "chosen" option. That choice is what the whole analysis is for: it is the recommendation.

### Chance node (an uncertain event)

Drawn as a circle or ellipse. Nature picks the outcome, not the decision maker. Each outcome has a probability, may carry its own cost (for example, a cleanup cost that only applies if that outcome occurs), and leads to another node.

EV of a chance node:

```
EV(chance) = sum over outcomes of ( prob(outcome) * ( EV(outcome.node) - outcome.cost ) )
```

The outcome probabilities under one chance node must sum to 1.0 (they are mutually exclusive and collectively exhaustive). If they do not, the analysis is not describing a coherent set of possibilities, and the tool raises a warning rather than silently rescaling the numbers.

### Terminal node (a payoff)

Drawn as a triangle (or a note shape). This is where the tree ends and a final value is realized.

EV of a terminal node:

```
EV(terminal) = value
```

The value can be positive (a gain) or negative (a loss); the math does not need special-casing for losses.

## 2. Computing EV bottom up (backward induction)

Expected value is computed from the leaves inward, never top down:

1. Start at every terminal node; its EV is simply its stated value.
2. For a chance node whose children all now have an EV, compute the probability weighted average, net of any per-outcome cost.
3. For a decision node whose children all now have an EV, take the best option, net of any per-option cost, and record which option that is.
4. Repeat until the root has an EV.

This is called backward induction (or "folding back" the tree) because you reason from the end of the tree toward the start, the same way you would think through a real decision: "if I end up here, what would I do, and what is that worth," then carry that worth backward to the choice you are actually facing today.

A useful sanity check: the EV at any decision node can never be lower than its worst option and never higher than its best option. At the root, this means the reported root EV must equal the maximum of the (cost-adjusted) EVs of the first-level options. If it does not, something in the recursion is broken.

## 3. The optimal path

The "optimal path" is not a single line through the tree so much as an optimal strategy: at every decision node you reach, take the option with the highest net EV. At a chance node you do not get to choose the outcome, so the optimal strategy includes every outcome that could occur once you have committed to the decisions that lead there.

Concretely, when highlighting the tree:

- At a decision node, only the edge to the chosen option is part of the optimal strategy.
- At a chance node reached under the optimal strategy, every outcome edge is part of the optimal strategy, because all of them are live possibilities once you have made the upstream choices.
- A decision node nested further down the tree (for example, "what to do if the pilot succeeds") is only relevant if you actually reach it, so its own chosen option is only highlighted if the node itself is reached under the optimal strategy.

This is why a diagram can show a whole highlighted subtree rather than a single thread from root to one leaf: the decision maker is committing to a policy ("run the pilot, then launch broadly if it succeeds"), not to a single predicted outcome.

## 4. Costs versus payoffs

Keep the sign convention consistent:

- A **cost** field is a positive number representing money spent to take that option or to be in that branch (an investment, a pilot budget, a cleanup expense). It is always subtracted.
- A **value** field on a terminal node is the net payoff of ending up there, and can be negative to represent a loss.

Do not double count: if a cost is already baked into a terminal payoff (for example, a terminal value that is already "revenue minus cost of goods"), do not also attach that same cost to the option or outcome above it.

## 5. Validating the tree

Before trusting the numbers, check:

- **Probabilities sum to 1.0** at every chance node (within a small tolerance, since real-world estimates are rarely exact to more than two or three significant figures). If they do not, the tree is not describing a complete and non-overlapping set of futures, and the EV is not meaningful until it is fixed.
- **Every branch is reachable and distinct.** If two outcomes describe the same thing, or a decision has an option that is never actually available, the tree is misleading rather than merely incomplete.
- **The units are consistent.** Mixing nominal dollars in one branch with present-valued dollars in another silently biases the comparison.
- **The root EV equals the best first-level option's EV**, as noted above; this is the cheapest sanity check available and should be verified on every run.

## 6. Common pitfalls

- **Ignoring costs already spent (sunk cost).** A pilot that already happened and cost money should not appear as a cost on a still-open decision; only costs that would be newly incurred from this point forward belong in the tree. The EV of an option is about the marginal cost and benefit of choosing it now, not about honoring money already spent.
- **Overstating precision.** A probability of "0.6" is a judgment, not a measurement. It is worth being explicit in the assumptions about where a probability came from (a market study, a base rate, a guess) and giving the recommendation appropriately, not mechanically, with that context attached.
- **Collapsing a real range into a single number.** If an outcome is genuinely "somewhere between a small loss and a large gain," consider splitting it into two or three discrete outcomes with their own probabilities rather than picking one midpoint value; a decision tree is meant to make the range visible, not hide it.
- **Comparing EV alone when variance matters.** EV is the right criterion when the decision can be repeated, or when the decision maker is roughly risk-neutral at this scale of money. When a single loss could be catastrophic (bankruptcy, an unrecoverable reputational hit), note that explicitly alongside the EV rather than letting a high EV silently paper over a fat left tail.
- **Treating the tree as fixed.** A decision tree is a model of the decision maker's current beliefs and options, not a law of nature. If a probability or payoff is contested, it is often more useful to show how the recommendation changes under a different assumption (a quick manual "what if I use 0.4 instead of 0.6") than to defend the original number.

## 7. Worked check

The bundled example (`assets/example_spec.json`) models a launch decision with three options: launch now, run a pilot first, or do not launch. Launching now leads to a market response chance node (60 percent strong adoption, 40 percent weak adoption). Running a pilot first costs money up front but improves the odds of a strong outcome if the pilot succeeds, and allows walking away cheaply if it does not.

Folding the tree back by hand:

- Launch now: 0.6 times a large gain, plus 0.4 times a loss, nets to a positive but moderate expected value.
- Run a pilot first: the pilot's own cost is subtracted once, and then the pilot-success branch leads to a second decision (launch broadly or walk away) whose EV is itself the best of those two options; the pilot-failure branch nets to zero beyond the pilot cost already charged.
- Do not launch: exactly zero.

The tool's printed root EV must equal whichever of these three, after costs, is largest; that option is the one reported as the recommendation.
