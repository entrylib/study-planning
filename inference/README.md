# Inference: comparisons, effects and tests

Guides for studies that compare conditions, methods or groups, or estimate an effect: designed experiments,
observational comparisons and causal questions. Simulation studies are in [simulation/](../simulation/README.md).
Read the route for your kind of study, entry by entry.

| Guide | What it covers | Status |
|---|---|---|
| [design.md](design.md) | before the data: the estimand, randomisation and the unit of analysis, confounding in observational comparisons, sample size, stopping rules, preregistration | draft, v0.6 |
| [analysis.md](analysis.md) | the significance level, missing data, effect sizes, claims of no difference, multiple tests, reporting | draft, v0.7 |

## Routes

### A comparison or an effect (an experiment, an observational comparison)

1. The quantity estimated: [estimand](design.md#estimand).
2. How units come to be in the conditions: in an experiment, [randomisation](design.md#randomisation); in an
   observational comparison, [confounding](design.md#confounding).
3. How many units, and when collection stops: [significance-level](analysis.md#significance-level) (the sample size
   needs it), [sample-size](design.md#sample-size), [stopping](design.md#stopping).
4. The analysis, fixed before the data: [missing-data](analysis.md#missing-data),
   [effect-sizes](analysis.md#effect-sizes); for a claim of no difference, [no-difference](analysis.md#no-difference);
   with several tests, [multiple-tests](analysis.md#multiple-tests).
5. The plan fixed before the data are seen, and how deviations and exploratory analyses are reported:
   [preregistration](design.md#preregistration).
6. [reporting](analysis.md#reporting); a test or a level proposed because others used it: [precedent](analysis.md#precedent).

### A simulation study of methods

Moved to [simulation/](../simulation/README.md), route *A Monte Carlo study of methods*.

A study that compares prediction methods starts from [prediction](../prediction/README.md) and comes here for the
comparison.
