# Simulation: simulation models and Monte Carlo studies

Guides for studies that rest on simulated data. Two kinds share the theory of simulation experiments:

- **A simulation model of a system:** a model of a queue, a factory, a hospital, a supply chain or an epidemic
  (discrete-event, agent-based or system dynamics) is run to learn how the system behaves under conditions, often
  conditions that cannot be observed.
- **A Monte Carlo study of methods:** methods (estimators, tests, forecasting methods) are applied to data simulated
  from a process whose truth is known, to show a property of a method, compare methods, or find where a method fails.

The central guides, [design.md](design.md) and [analysis.md](analysis.md), hold what both need, from simulation
theory. The Monte Carlo guides add what only a study of methods needs, from its own literature. Read the route for your
kind of study, entry by entry. The terms (condition, repetition, run length, terminating, steady-state, warm-up,
random-number stream, performance measure) are defined at the top of [design.md](design.md#terms).

| Guide | What it covers | Status |
|---|---|---|
| [design.md](design.md) | the purpose; what to derive instead of simulate; validation of a model; input distributions; calibration; stochastic or deterministic; terminating or steady-state; warm-up; design of conditions; sensitivity analysis; repetitions; common random numbers; seeds and streams; software for simulation models | draft, v0.2 |
| [analysis.md](analysis.md) | output analysis; Monte Carlo error; why tests of no difference do not decide a simulated comparison; interpretation; reporting (STRESS, ODD, ADEMP) | draft, v0.2 |
| [design-monte-carlo.md](design-monte-carlo.md) | aims and phase; the data-generating process; true values; starting values of ARIMA and ETS series; the methods compared; repetitions; failures; the protocol; R and Python functions for simulating data and running studies | draft, v0.2 |
| [analysis-monte-carlo.md](analysis-monte-carlo.md) | performance measures; formulas for Monte Carlo standard errors | draft, v0.2 |

## Routes

### A simulation model of a system

1. Design, in this order: [purpose](design.md#purpose), [analytical-first](design.md#analytical-first),
   [model-validation](design.md#model-validation), [input-modelling](design.md#input-modelling),
   [calibration](design.md#calibration) when parameters are fitted to the system's data (agent-based and epidemic
   models, often), [model-type](design.md#model-type).
2. A stochastic model: [run-type](design.md#run-type), [warm-up](design.md#warm-up) for a steady-state simulation,
   [conditions](design.md#conditions), [repetitions](design.md#repetitions),
   [common-random-numbers](design.md#common-random-numbers), [seeds](design.md#seeds); a deterministic model:
   [conditions](design.md#conditions), [sensitivity-analysis](design.md#sensitivity-analysis).
3. Uncertain inputs or parameters: [sensitivity-analysis](design.md#sensitivity-analysis).
4. The plan fixed before the runs: [preregistration](../inference/design.md#preregistration).
5. Analysis: [output-analysis](analysis.md#output-analysis), [monte-carlo-error](analysis.md#monte-carlo-error),
   [no-tests](analysis.md#no-tests), [interpretation](analysis.md#interpretation), [reporting](analysis.md#reporting).
6. Tools: [Software](design.md#software).

### A Monte Carlo study of methods

1. Design, in this order: [purpose](design.md#purpose), [aims](design-monte-carlo.md#aims),
   [analytical-first](design.md#analytical-first),
   [data-generating-process](design-monte-carlo.md#data-generating-process),
   [true-values](design-monte-carlo.md#true-values), [starting-values](design-monte-carlo.md#starting-values) when the
   data are simulated series (ARIMA, ETS), [methods](design-monte-carlo.md#methods) when methods are compared,
   [conditions](design.md#conditions), [repetitions](design.md#repetitions) then
   [repetitions](design-monte-carlo.md#repetitions), [common-random-numbers](design.md#common-random-numbers),
   [seeds](design.md#seeds), [failures](design-monte-carlo.md#failures).
2. The quantity estimated: [estimand](../inference/design.md#estimand); the plan fixed before the runs:
   [protocol](design-monte-carlo.md#protocol).
3. Analysis: [measures](analysis-monte-carlo.md#measures), [monte-carlo-error](analysis.md#monte-carlo-error) then
   [monte-carlo-error](analysis-monte-carlo.md#monte-carlo-error), [no-tests](analysis.md#no-tests),
   [interpretation](analysis.md#interpretation), [reporting](analysis.md#reporting).
4. Tools: [Software](design-monte-carlo.md#software).

A Monte Carlo study of forecasting or prediction methods takes its accuracy measures from
[prediction/evaluation](../prediction/evaluation.md), through [measures](analysis-monte-carlo.md#measures).
