<!-- Shared file: the same copy ships with exam-preparation-summary-sheets and past-exam-solutions. Keep both copies identical. -->

# Verifying calculations

Applies to any document that contains worked arithmetic: model solutions, cheat sheets, revision notes. Read it before writing a calculation-based answer, not after.

## Contents

- [Why prose arithmetic fails](#why-prose-arithmetic-fails)
- [Execute, don't assert](#execute-dont-assert)
- [Lock the source inputs](#lock-the-source-inputs)
- [The internal-consistency check](#the-internal-consistency-check)
- [The convention problem](#the-convention-problem)
- [Rounding robustness](#rounding-robustness)
- [Domain check](#domain-check)
- [Units and dimensions](#units-and-dimensions)
- [Independent checks and invariants](#independent-checks-and-invariants)
- [Ambiguity and sensitivity](#ambiguity-and-sensitivity)
- [What to put in the document](#what-to-put-in-the-document)

## Why prose arithmetic fails

Writing a calculation and performing one are different acts, and only one of them is reliable. A line like

```
r = 2 + 1.155 · (−0.25) = 1.71
```

has the shape of a worked step. It has the right operands, plausible magnitudes, and a result in the right range. It is wrong — the product is −0.289, so the result is 1.711 only if the −0.25 was the correct summand, which in the case this example is drawn from it was not. Nothing about reading the line reveals that.

This is not a rare slip. It is the default failure mode when a document is generated in one pass, because plausible-looking arithmetic is exactly what fluent generation produces. Layout verification does not catch it: the page renders beautifully. Proofreading does not catch it: the numbers look reasonable. **Only execution catches it.**

The consequence is unusually bad, too. A wrong result in a revision document is memorised on purpose. The person carries it into the exam having practised it.

## Execute, don't assert

Every number that appears in the document comes out of a calculation that ran in this session. Use any reliable capability already available: a calculator, spreadsheet, notebook, symbolic tool, or code runtime. Python below is an illustration, not a platform requirement.

```python
from fractions import Fraction as F
import math

ratings = {'A': F(1), 'B': F(2), 'C': F(3)}
mean = sum(ratings.values()) / len(ratings)
print("mean =", mean, float(mean))
```

Three things make this worth the extra minute:

**Use exact arithmetic where the inputs are exact.** `Fraction` for rationals, `decimal.Decimal` for money. Floating point noise in an intermediate value looks like a real digit and gets copied into the document as one. If the true answer is 1.75, the document should not say 1.7499999999999998, and you should not have to guess whether it rounded.

**Print the intermediates, not just the answer.** The intermediates are what goes in the document, and they are what the next check needs.

**Keep the script.** When the person asks "where does the 0.83 come from", you re-run it instead of re-deriving it.

## Lock the source inputs

Execution cannot catch input drift: a formula may run perfectly after a `5` from the source was silently transcribed as `6`, or after values from two variants of an exercise were mixed. Before calculating, create a small input manifest containing the variable, exact value, unit, material ID, and verified locator. Use that same manifest for the calculation and the printed worked example.

```text
variable | value | unit | material_id | locator
cost     | 5.00  | EUR  | exercise-03 | task 2, row 1
units    | 20    | item | exercise-03 | task 2, row 1
```

When a later slide or solution changes an input, treat it as a new variant rather than overwriting the first one. Reconcile the variants explicitly and state which one the guide uses. For image-heavy or handwritten sources, verify every decisive digit visually before locking the manifest.

## The internal-consistency check

This is the highest-yield check in this document, because it catches a specific and very common error class: a normalisation, conversion, or scaling factor applied twice, or applied to a quantity that already includes it.

The method: **take the intermediate values exactly as they are printed in your document, recompute the final line from those printed values alone, and confirm you get the printed answer.**

```python
# the values as they appear in the document
g          = 1.155
summand    = -0.25          # as printed in the table
claimed    = 1.71
base       = 2.0

recomputed = base + g * summand
print(recomputed, abs(recomputed - claimed) < 0.005)
```

Either it reproduces the printed answer or the document is internally inconsistent, and internal inconsistency means at least one of the two is wrong. A reader who checks your working will hit the same wall — and in a revision document that reader is trying to learn the method from exactly those steps.

Run this on every multi-step calculation. It is mechanical, it takes seconds, and it is the check that a fluent single pass will never perform on itself.

## The convention problem

Course-specific mathematics is where correctness and plausibility diverge most sharply. A formula frequently admits more than one reasonable reading — an average taken over one set or a wider one, a denominator that includes or excludes a term, a normalisation over signed values or magnitudes. Both readings produce a defensible number. Only one matches the marking scheme.

The course's own worked example is the arbitrator, but only after its input provenance has been checked. Trace the exact input table through every slide or page the worked example uses; a later step may silently change a value. Reproduce the example from the inputs visibly associated with each step, then see which reading reproduces the printed result.

```python
# The lecture's own example prints an intermediate of 3.50.
# Which reading of "the mean" produces it?
over_all      = (1 + 4 + 3 + 6) / 4     # 3.50  ← matches
over_shared   = (1 + 4 + 3) / 3         # 2.67

# But the source table lists 5, not 6, for the fourth value.
source_all    = (1 + 4 + 3 + 5) / 4     # 3.25 from the source table
```

Here, reproducing 3.50 does not establish the averaging convention, because it first requires accepting an unannounced input change from 5 to 6. Report the input drift and choose the primary convention from the printed formula, its definitions and the rest of the course evidence.

When you do this, three outcomes are worth handling differently:

- **One reading reproduces the example.** Use it. Say in the document which convention it is, so the person can defend the choice.
- **The example is itself inconsistent** — the printed intermediate cannot be produced from the original inputs under any reading, or the inputs change silently between steps. This happens; teaching materials contain errors. Say so plainly, name the inconsistency, and pick the reading the formula definitions and the rest of the course support. The person meeting that slide later will be grateful rather than confused.
- **Two readings both fit.** Give the primary result, note the alternative and what it yields, and advise stating the chosen convention in one clause in the exam. Examiners generally accept a defensible convention that is declared.

## Rounding robustness

Someone sitting the exam works to two decimals on a calculator. If that changes the answer, they need to know.

```python
exact   = compute(full_precision=True)
rounded = compute(precision=2)
print(exact, rounded, abs(exact - rounded))
```

If the two agree, say so — it tells the person their calculator work is safe. If they diverge materially, that is a finding: name the step where precision matters and how many digits to carry through it.

## Domain check

Cheap and worth doing every time. Does the result sit where it must?

- A rating on a 1–5 scale that predicts 6.2 means an error upstream, not an enthusiastic prediction.
- A probability outside [0, 1], a negative variance, a percentage over 100 — same.
- A correlation outside [−1, 1] is a formula error, usually a denominator.

When a result is legitimately surprising — a similarity of exactly 0, a coefficient at a boundary — say why it is legitimate. `0.000` in a table looks like a bug, and a sentence explaining that the deviation products cancel exactly turns it into a teaching point.

## Units and dimensions

Track units through the calculation. A rate per year multiplied by a multi-year quantity, a percentage applied to the wrong base, or a one-time cost treated as recurring can produce a plausible number with the wrong meaning.

Before accepting a formula, ask:

- Do both sides of an equation have the same unit?
- Is each percentage applied to the quantity named in the source or the question?
- Is a flow annual, monthly, per item, or one-time?
- Does a present-value, conversion, or normalisation factor appear exactly once?

If a formula in the materials is dimensionally ambiguous, derive it from the underlying relationship and show the material alternative reading.

## Independent checks and invariants

For a complex algorithm, re-running the same implementation is not an independent check. Use a different route when feasible: direct enumeration, a second formula, a spreadsheet cross-check, or a problem-specific invariant.

Useful invariants include totals that must reconcile, probabilities that must sum to one, matrix row/column totals that must agree, path durations that must equal a project duration, or allocated parts that must return to the original total.

For iterative procedures, recompute state after each step. Do not assume that a critical set, ranking, denominator, or constraint remains unchanged after an intervention.

## Ambiguity and sensitivity

When two defensible conventions materially change the answer:

1. identify the ambiguity in the printed formula or source;
2. choose the primary reading using the current-course source hierarchy;
3. calculate the relevant alternative with the same inputs;
4. explain which assumption causes the difference.

Do not create a catalogue of immaterial variants. Include an alternative only when a learner or marker could reasonably read the task that way or when the course materials actually conflict.

## What to put in the document

Show the working, not only the result. In a marked exam the working carries most of the credit, so a solution that jumps to the answer teaches the wrong habit.

Include, in order: the inputs with units, the intermediate values with their column or step sums, the formula with values substituted, and the result. Then one line of interpretation — what the number means in context, for an exam task in the situation the question describes — because it is often worth marks of its own and is the part learners omit.

Note the convention you used wherever more than one was available. One clause is enough.
