# Simulation: Monte Carlo studies and simulation models

Guides for studies that rest on simulated data. Two kinds share most of their design:

- **A Monte Carlo study of methods:** methods (estimators, tests, forecasting methods) are applied to data simulated
  from a process whose truth is known, to show a property of a method, compare methods, or find where a method fails.
- **A simulation model of a system:** a model of a queue, a supply chain, a hospital or an epidemic is run to learn how
  the system behaves under conditions, often conditions that cannot be observed.

Read the route for your kind of study, entry by entry. The terms (data-generating process, condition, repetition,
performance measure, warm-up) are defined at the top of [design.md](design.md#terms).

| Guide | What it covers | Status |
|---|---|---|
| [design.md](design.md) | the purpose, what to derive instead of simulate, the data-generating process or the model's validation, the methods compared, the conditions, repetitions, common random numbers, seeds and failures, warm-up | draft, v0.1 |
| [analysis.md](analysis.md) | performance measures, Monte Carlo error, why tests do not decide a simulated comparison, reporting | draft, v0.1 |

## Routes

### A Monte Carlo study of methods

1. Design, in this order: [purpose](design.md#purpose), [analytical-first](design.md#analytical-first),
   [data-generating-process](design.md#data-generating-process), [warm-up](design.md#warm-up) when the data come from
   a process with memory (ARIMA, ETS), [methods](design.md#methods) when methods are compared,
   [conditions](design.md#conditions), [repetitions](design.md#repetitions),
   [common-random-numbers](design.md#common-random-numbers), [seeds-and-failures](design.md#seeds-and-failures).
2. The quantity estimated: [estimand](../inference/design.md#estimand); the plan fixed before the runs:
   [preregistration](../inference/design.md#preregistration).
3. Analysis: [measures](analysis.md#measures), [monte-carlo-error](analysis.md#monte-carlo-error),
   [no-tests](analysis.md#no-tests), [reporting](analysis.md#reporting).

### A simulation model of a system

1. Design, in this order: [purpose](design.md#purpose), [analytical-first](design.md#analytical-first),
   [model-validation](design.md#model-validation), [conditions](design.md#conditions), [warm-up](design.md#warm-up),
   [repetitions](design.md#repetitions), [common-random-numbers](design.md#common-random-numbers),
   [seeds-and-failures](design.md#seeds-and-failures).
2. The plan fixed before the runs: [preregistration](../inference/design.md#preregistration).
3. Analysis: [measures](analysis.md#measures), [monte-carlo-error](analysis.md#monte-carlo-error),
   [no-tests](analysis.md#no-tests), [reporting](analysis.md#reporting).

A Monte Carlo study of forecasting or prediction methods takes its accuracy measures from
[prediction/evaluation](../prediction/evaluation.md), through [measures](analysis.md#measures).
