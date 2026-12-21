# Simulation: design of a Monte Carlo study

Version 0.2 (draft, to be reviewed by someone who works in the field) · 2026-12-21

Before the runs, for a Monte Carlo study of methods: its aims, the data-generating process, the true values, the
starting values of simulated series, the methods compared, the number of repetitions, failures, and the protocol. The
entries shared with simulation models (purpose, conditions, repetitions, common random numbers, seeds) are in the
central guide, [design.md](design.md); this guide adds what only a Monte Carlo study needs. The routes are in
[README.md](README.md).

## Terms

The terms of [design.md](design.md#terms) apply (condition, repetition, performance measure, random-number stream).
In addition:

- **Data-generating process:** the process a Monte Carlo study simulates its data from, with its parameter values,
  distributions and starting values (Morris, White and Crowther 2019 call it the data-generating mechanism).
- **Estimand:** the quantity a method estimates ([estimand](../inference/design.md#estimand)); its **true value** is
  its value under the data-generating process.
- **Method:** a procedure applied to each simulated data set (an estimator, a test, a forecasting method, a model
  selection rule), with all its settings.
- **Starting values:** the values a simulated series begins from: past values and errors of an ARIMA process, initial
  states (level, trend, seasonal states) of an ETS model.

## Principle

A Monte Carlo study is a designed experiment whose units are simulated data sets, and its value comes from knowing
the truth: each method's result can be measured against it (Morris, White and Crowther 2019). Its conclusions hold only
for the processes and conditions it simulated, so they are chosen for the aims and fixed before the runs; changed after
the results are seen, the process, the methods, the measures or the handling of failures can make any method look best
(Pawel, Kook and Reeve 2024). The evidence a study gives depends on its phase, from a first check of a new idea to a
neutral comparison of established methods (Heinze et al. 2024).

## aims

- **When:** any Monte Carlo study (with [purpose](design.md#purpose) in the central guide).
- **Default:** state the kind of thing the study is to show, its phase, and whether it is neutral. What the study is to
  show is stated and recorded once, under [purpose](design.md#purpose); this entry adds its kind, phase and neutrality.
  - **Kind:** a property of a method (an estimator is unbiased or consistent, an interval reaches its stated
    coverage, a test keeps its size), a comparison of methods (which is more accurate, which is more robust when its
    assumptions fail), or the conditions where a method fails (Morris, White and Crowther 2019).
  - **Phase:** a first check of a new method in a narrow setting, its evaluation over a range of practical settings,
    or a study of established methods to find where each is preferred and where it breaks down (Heinze et al. 2024).
  - **Neutral or not:** whether the authors proposed one of the methods compared (Boulesteix, Lauer and Eugster 2013).
- **Why:** the aims determine the data-generating process, the methods and the measures (Morris, White and Crowther
  2019); the phase determines how broad the conditions must be (Heinze et al. 2024). New methods perform better in the
  papers that introduce them than in later comparisons by others (Buchka et al. 2021; Nießl et al. 2024), so a reader
  needs to know which kind of study this is.
- **Avoid:**
  - A claim of general superiority from a study of a narrow setting.
- **Record:** the kind of thing the study is to show, its phase, and whether it is neutral (what it is to show is
  recorded under [purpose](design.md#purpose)).
- **References:** Morris, White and Crowther 2019; Heinze et al. 2024; Boulesteix, Lauer and Eugster 2013; Buchka et
  al. 2021; Nießl et al. 2024.

## data-generating-process

- **When:** any Monte Carlo study.
- **Default:** choose the data-generating process for the aims, and say why it suits them.
  - **A property under a method's assumptions:** the process meets them.
  - **Robustness:** the process breaks one assumption at a time, by stated amounts, including amounts where the method
    is expected to fail; studies that stretch methods to breaking point are as useful as those that show a method
    works (Morris, White and Crowther 2019).
  - **A comparison:** the process is not the model of one of the methods, unless the aim is to see how the others do
    when that one is correct; prefer several processes, or processes motivated by real data (Morris, White and
    Crowther 2019).
  - **Realism:** a plasmode keeps the covariates of a real data set and simulates only the outcome, with an effect
    chosen in advance (Franklin et al. 2014; Schreck et al. 2024). For forecasting, series with diverse and
    controllable features can be generated from mixture autoregressive models (Kang, Hyndman and Li 2020).
  - State the whole process: the model, its parameter values, the distribution of the errors, the sample sizes or
    series lengths, and its [starting values](#starting-values).
- **Why:** results hold only for the processes simulated, and a process can favour one method over another; a reader
  has to be able to see why this one was chosen (Morris, White and Crowther 2019). A process adapted until the
  favoured method wins makes any method look best (Pawel, Kook and Reeve 2024).
- **Avoid:**
  - Simulating only from the model of the method being proposed.
  - Parameter values chosen without a reason, or values not found in practice when the claim is about practice.
  - Changing the process after the results are seen.
- **Record:** the data-generating process in full, and why it suits the aims (asked of the person who supervises).
- **References:** Morris, White and Crowther 2019; Franklin et al. 2014; Schreck et al. 2024; Kang, Hyndman and Li
  2020; Pawel, Kook and Reeve 2024.

## true-values

- **When:** a performance measure is computed against a true value.
- **Default:** state the true value of each estimand and how it is obtained. When the estimand is a parameter of the
  process, it is that parameter. When it is not (a marginal effect from a conditional model, the best value of a
  misspecified model), compute it, analytically or by simulating one very large data set with random numbers separate
  from the study's (Morris, White and Crowther 2019).
  - **Forecasts:** the process gives the true conditional distribution of each future value, so the forecasts can be
    scored against its mean or its quantiles as well as against the simulated values. The expected squared error
    against a simulated value is the variance of the future value plus the squared distance of the forecast from the
    true conditional mean; the variance is the same for every method, so scoring against the true mean removes that
    noise from the comparison. Predictions of probabilities are compared with the true probabilities the same way (van
    Smeden et al. 2019).
- **Why:** a performance measure is only as good as the true value it is measured against (Morris, White and Crowther
  2019).
- **Avoid:**
  - Taking the value used to generate the data as the true value of an estimand that is not that value.
- **Record:** the true value of each estimand, and how it was obtained.
- **References:** Morris, White and Crowther 2019; van Smeden et al. 2019.

## starting-values

- **When:** the data are series simulated from a process with memory (ARIMA, ETS, GARCH, any recursive model).
  (The warm-up of a simulation model of a system is [warm-up](design.md#warm-up).)
- **Default:** start a stationary process from its own distribution; state the starting values of a process that has
  none.
  - **A stationary ARMA process:** start the series from the process's stationary
    distribution, so that every value has the right distribution from the first (McLeod, Yu and Krougly 2007; Jónasson
    2026); otherwise simulate a warm-up and discard it, long enough for the process's persistence. Highly persistent
    processes need a long warm-up: with a default warm-up, the first value kept can have too small a variance (Jónasson
    2026).
  - **ARIMA with d > 0:** simulate the stationary ARMA part of the differenced series as above, then integrate it from
    stated starting values. R's `arima.sim()` integrates from zeros (R Core Team 2026).
  - **ETS:** every ETS model with α > 0 has a level that moves by a share of each error (ℓ_t = ℓ_{t−1} + αε_t in the
    additive case), so the process has no stationary distribution, damped trend or not, and its starting values never
    stop mattering: the initial states (level, trend, seasonal states) are part of the data-generating process,
    as its parameters are (Hyndman et al. 2002). State them, as Hyndman et al. (2002) state the initial states of the
    series they simulate. A process with no stationary distribution has its starting values supplied, not drawn
    (Jónasson 2026).
- **Why:** values that still depend on arbitrary starting values do not have the distribution of the process, and bias
  every performance measure computed from them (Jónasson 2026). For a process with a unit root, a warm-up does not
  remove that dependence; it replaces stated starting values with random ones whose spread grows with the warm-up's
  length, so the length becomes a parameter of the process. For multiplicative-error ETS models a long warm-up can
  also end near zero: Akram, Hyndman and Ord 2009 show, for the multiplicative-error models whose forecast
  distributions do not have an infinite variance, and under the conditions their results state, that the sample paths
  converge to zero almost surely. The simplest case shows why: in ETS(M,N,N), ℓ_t = ℓ_{t−1}(1 + αε_t), so log ℓ_t
  is a random walk with steps log(1 + αε_t), whose mean is negative when ε_t has mean zero and a positive variance
  and α > 0 (Jensen's inequality), and the level drifts to zero. The result is not shown for every ETS model with a
  multiplicative error.
- **Avoid:**
  - Starting a series from zeros or arbitrary states without saying so.
  - Relying on a function's default: the defaults differ (see [Software](#software)).
  - A warm-up chosen by habit for a recursive process whose stationary distribution is not known (GARCH, threshold
    models): check that the length used no longer changes the distribution of the first values kept.
  - A long warm-up for a multiplicative-error ETS model whose sample paths converge to zero.
- **Record:** the starting values or initial states, whether a warm-up is used, and its length.
- **References:** McLeod, Yu and Krougly 2007; Jónasson 2026; R Core Team 2026; Hyndman et al. 2002; Akram, Hyndman
  and Ord 2009.

## methods

- **When:** a Monte Carlo study that compares methods.
- **Default:** compare the method of interest with the established methods for the problem and with simple benchmarks
  (for forecasting, [benchmarks](../prediction/design-forecasting.md#benchmarks)), and give every method the same care:
  tune each by the same rule, fixed in advance, or leave each at its defaults. Include a method whose properties are
  known, as a check ([analytical-first](design.md#analytical-first)).
- **Why:** comparisons in the papers that introduce a method are over-optimistic about it (Boulesteix, Lauer and
  Eugster 2013; Buchka et al. 2021); part of the reason is the authors' choice of data and expertise with their own
  method (Nießl et al. 2024). Tuning the favoured method until it wins, leaving its competitors at their defaults, or
  removing a competitor that does well are ways of making any method look best (Pawel, Kook and Reeve 2024).
- **Avoid:**
  - Removing a competitor after the results are seen.
  - Tuning the method of interest more than its competitors.
- **Record:** the methods compared, their settings, and how each is tuned.
- **References:** Boulesteix, Lauer and Eugster 2013; Buchka et al. 2021; Nießl et al. 2024; Pawel, Kook and Reeve
  2024.

## repetitions

- **When:** any Monte Carlo study (with [repetitions](design.md#repetitions) in the central guide).
- **Default:** choose the number of repetitions for the Monte Carlo standard error (SE) accepted on the key
  performance measure, before the runs (Morris, White and Crowther 2019; Koehler, Brown and Haneuse 2009).
  - **The SE, when a property is to be shown inside a margin** ([no-tests](analysis.md#no-tests)): the half-width of
    the measure's 95% interval, 1.96 × SE, has to be smaller than the distance from the value the property is to have
    (95% for the coverage of a 95% interval, zero for bias) to each bound of the margin, or no estimate can be shown
    inside it. How much smaller is asked of the person who supervises: the smaller the SE, the closer to a bound an
    estimate can lie and still be shown inside the margin, and the more repetitions it takes.
  - **Coverage or rejection rate:** n = E(coverage) × (1 − E(coverage)) / SE² (Morris, White and Crowther 2019). For
    example, with the margin of [no-tests](analysis.md#no-tests), a coverage between 94% and 96% for a nominal 95%
    (each bound 1 percentage point from 95%): with SE = 0.25 points, n = 95 × 5 / 0.25² = 475 / 0.0625 = 7,600
    repetitions, and the half-width is 1.96 × 0.25 = 0.49 points: the interval lies inside 94–96% whenever the estimate is between 94.49% and 95.51%. The
    1,900 repetitions of Morris, White and Crowther's example (SE 0.5 points: 95 × 5 / 0.5² = 1,900) give a
    half-width of 1.96 × 0.5 = 0.98 points, and an interval inside 94–96% only for an estimate within 0.02 points of
    95%.
  - **Bias or a mean:** the variance of the estimates, from a pilot run, divided by SE², because the Monte Carlo
    standard error of a mean is the standard deviation of the estimates over the square root of the number of
    repetitions.
- **Why:** too few repetitions give estimates of performance whose error is larger than the differences they are used
  to show; a number or stopping rule not fixed in advance can be changed until a result appears (Pawel, Kook and Reeve
  2024).
- **Avoid:**
  - A number of repetitions chosen by habit (500, 1,000) without its standard error.
  - A standard error accepted without checking it against the margin or the smallest difference that matters in
    [no-tests](analysis.md#no-tests).
- **Record:** the key performance measure, the Monte Carlo standard error accepted for it (asked of the person who
  supervises), and the number of repetitions it gives.
- **References:** Morris, White and Crowther 2019; Koehler, Brown and Haneuse 2009; Pawel, Kook and Reeve 2024.

## failures

- **When:** a method can fail on a simulated data set (it does not converge, an estimate cannot be computed, an
  estimate is absurd).
- **Default:** decide in advance what is evaluated, and so how a failure is handled (Pawel et al. 2026).
  - **The method alone:** record each failure as missing, with its reason, and compute the performance measures over
    the data sets where the method worked, with the failure rate beside them.
  - **The procedure an analyst would follow:** code a fallback (another method used when the first fails) and
    evaluate the method with its fallback, saying so; this evaluates a hybrid procedure, not the method (White et al.
    2024; Pawel et al. 2026).
  - Report the number of failures of each method in each condition, and say so when there were none (Pawel et al.
    2026). Look at the estimates for outliers before summarising them (White et al. 2024).
- **Why:** failures usually depend on the data set, so how they are handled changes the comparison; a rule chosen
  after the results can make any method look best (Pawel, Kook and Reeve 2024). Which handling fits depends on the
  study's aims (Pawel et al. 2026).
- **Avoid:**
  - Replacing a failed data set with a new one without counting the failure.
  - Comparing methods over different subsets of data sets without saying so.
- **Record:** what is evaluated (the method alone, or with a fallback), and the rule for failed repetitions.
- **References:** Pawel et al. 2026; White et al. 2024; Pawel, Kook and Reeve 2024.

## protocol

- **When:** any Monte Carlo study.
- **Default:** write the plan before the runs as a protocol following ADEMP (aims, data-generating mechanisms,
  estimands, methods, performance measures) (Morris, White and Crowther 2019), using the ADEMP-PreReg template, which
  also asks for the number of repetitions and its justification and for the handling of failures (Siepe et al. 2024).
  In a claimset lab, the plan is the protocol, recorded before the runs.
- **Why:** a protocol fixed before the runs protects against choosing, after the results, the process, methods,
  measures and conditions that favour one method (Pawel, Kook and Reeve 2024; Morris, White and Crowther 2019).
- **Avoid:**
  - A protocol written after the results.
- **Record:** the protocol, with its date.
- **References:** Morris, White and Crowther 2019; Siepe et al. 2024; Pawel, Kook and Reeve 2024.

## Software

Functions and packages for Monte Carlo studies in R and Python, checked on 2026-12-20 against their CRAN, PyPI or
GitHub pages and their documentation. Tools for simulation models of systems are in [design.md](design.md#software).

### Simulating series and data

| Model or data | R | Python |
|---|---|---|
| ARIMA | stats `arima.sim()` (warm-up `n.start`, computed by default; integrates from zeros); forecast `simulate.Arima()`; fable `generate()` | statsmodels `arma_generate_sample()`, `ArmaProcess.generate_sample()` (warm-up `burnin=0` by default), `SARIMAXResults.simulate()` |
| ETS | smooth `sim.es()` (any ETS model, such as `"MAdM"`; seasonal with `frequency`; non-normal errors via `randomizer`); forecast `simulate.ets()`; fable `generate()` | smooth `sim_es()`; statsmodels `ETSResults.simulate()`, `HoltWintersResults.simulate()`; statsforecast `simulate()` |
| Other single-source-of-error state-space models | smooth `sim.ssarima()` (state-space ARIMA with several seasonal lags), `sim.ces()` (complex exponential smoothing: no, simple, partial or full seasonality), `sim.gum()` (generalised univariate model: any measurement, transition and persistence), `sim.sma()` (simple moving average) | smooth `sim_ssarima()`, `sim_ces()`, `sim_gum()`, `sim_sma()` |
| Intermittent data | smooth: every `sim.*()` function takes `probability`, the probability that a value occurs (constant, or a vector varying in time); `sim.oes()` simulates the occurrence itself (probabilities and 0/1 occurrences) from an ETS model, with `occurrence` `"odds-ratio"`, `"inverse-odds-ratio"`, `"direct"` or `"general"` | smooth `sim_oes()` and the `probability` argument of the `sim_*()` functions |
| A fitted model as the process | `simulate()` for fitted smooth models: `es()`, `ssarima()`, `ces()`, `gum()`, `sma()` (through the `sim.*()` functions), `adam()` (ETS, ARIMA and regression, with the error distribution it was fitted with), `om()` and `omg()` (occurrence); forecast `simulate.*()`; fable `generate()` | smooth `.simulate()` for fitted `ADAM` (and `ES`, `MSARIMA`, `SMA`), `OM`, `OMG` and `TBATS` models |
| Diverse series with controlled features | gratis `generate_ts()`, `generate_ts_with_target()` | darts `darts.utils.timeseries_generation`; gluonts `gluonts.dataset.artificial` |
| GARCH | rugarch `ugarchpath()`, `ugarchsim()` (`n.start = 0`); fGarch `garchSim()` (`n.start = 100`) | arch `arch_model(...).simulate()` (`burn=500`) |
| Threshold and vector models | tsDyn `setar.sim()`, `VAR.sim()`, `TVAR.sim()` (no warm-up; `starting` values, zero if not given) | statsmodels `VARResults.simulate_var()` |
| Data sets for regression and other models | `simulate()` for fitted models; simstudy (`defData()`, `genData()`); simsurv (survival times); faux (factorial designs); MASS `mvrnorm()`, mvtnorm `rmvnorm()` | numpy `Generator`; scipy.stats `rvs()` |

The defaults for starting values differ ([starting-values](#starting-values)):

- forecast `simulate.ets()` starts, by default (`future = TRUE`), from the last fitted state, conditional on the data;
  with `future = FALSE` it starts from a state drawn at random from the fitted ones.
- fable `generate()` starts from the state just before the period simulated, by default the last fitted state.
- statsmodels `ETSResults.simulate()` and `SARIMAXResults.simulate()` start from the initial states by default
  (`anchor='start'`); `HoltWintersResults.simulate()` starts from the end (`anchor='end'`).
- smooth `sim.*()` functions start from the initial states given in `initial` (and `initialSeason`); if none are
  given, they generate them, and they generate the smoothing parameters (`persistence`) within the chosen `bounds` if
  none are given, so state both, as part of the [data-generating process](#data-generating-process). They have no
  warm-up argument. `simulate()` for a fitted smooth model starts from the model's estimated initial states.

### Running and analysing a study

| Task | R | Python |
|---|---|---|
| Conditions × repetitions, seeds, parallel runs | SimDesign (`createDesign()`, `runSimulation()`); SimEngine; DeclareDesign (`diagnose_design()`); simChef (GitHub) | no maintained equivalent found; numpy `SeedSequence.spawn()` with a loop or `concurrent.futures` |
| Performance measures with Monte Carlo standard errors | rsimsum (`simsum()`, `multisimsum()`); simhelpers (`calc_absolute()`, `calc_coverage()`, …); SimDesign (`bias()`, `RMSE()`, `ECR()`) | no maintained package on PyPI found (pysiman, a port of Stata's siman, is on GitHub only) |
| Independent random-number streams | parallel (`RNGkind("L'Ecuyer-CMRG")`, `nextRNGStream()`); future.apply (`future.seed = TRUE`); doRNG (`%dorng%`) | numpy `SeedSequence(seed).spawn(n)`, `Generator.spawn()` |

## References

- Akram, M., Hyndman, R. J., and Ord, J. K. (2009). Exponential smoothing and non-negative data. *Australian & New
  Zealand Journal of Statistics*, 51(4), 415–432. [doi:10.1111/j.1467-842X.2009.00555.x](https://doi.org/10.1111/j.1467-842X.2009.00555.x)
- Boulesteix, A.-L., Lauer, S., and Eugster, M. J. A. (2013). A plea for neutral comparison studies in computational
  sciences. *PLoS ONE*, 8(4), e61562. [doi:10.1371/journal.pone.0061562](https://doi.org/10.1371/journal.pone.0061562)
- Buchka, S., Hapfelmeier, A., Gardner, P. P., Wilson, R., and Boulesteix, A.-L. (2021). On the optimistic performance
  evaluation of newly introduced bioinformatic methods. *Genome Biology*, 22, 152.
  [doi:10.1186/s13059-021-02365-4](https://doi.org/10.1186/s13059-021-02365-4)
- Franklin, J. M., Schneeweiss, S., Polinski, J. M., and Rassen, J. A. (2014). Plasmode simulation for the evaluation
  of pharmacoepidemiologic methods in complex healthcare databases. *Computational Statistics & Data Analysis*, 72,
  219–226. [doi:10.1016/j.csda.2013.10.018](https://doi.org/10.1016/j.csda.2013.10.018)
- Heinze, G., Boulesteix, A.-L., Kammer, M., Morris, T. P., White, I. R., and the Simulation Panel of the STRATOS
  initiative (2024). Phases of methodological research in biostatistics: building the evidence base for new methods.
  *Biometrical Journal*, 66(1), 2200222. [doi:10.1002/bimj.202200222](https://doi.org/10.1002/bimj.202200222)
- Hyndman, R. J., Koehler, A. B., Snyder, R. D., and Grose, S. (2002). A state space framework for automatic
  forecasting using exponential smoothing methods. *International Journal of Forecasting*, 18(3), 439–454.
  [doi:10.1016/S0169-2070(01)00110-8](https://doi.org/10.1016/S0169-2070(01)00110-8)
- Jónasson, K. (2026). Burn-in-free simulation of VARMA time series. *SoftwareX*, 36, 103100.
  [doi:10.1016/j.softx.2026.103100](https://doi.org/10.1016/j.softx.2026.103100)
- Kang, Y., Hyndman, R. J., and Li, F. (2020). GRATIS: GeneRAting TIme Series with diverse and controllable
  characteristics. *Statistical Analysis and Data Mining*, 13(4), 354–376.
  [doi:10.1002/sam.11461](https://doi.org/10.1002/sam.11461)
- Koehler, E., Brown, E., and Haneuse, S. J.-P. A. (2009). On the assessment of Monte Carlo error in simulation-based
  statistical analyses. *The American Statistician*, 63(2), 155–162.
  [doi:10.1198/tast.2009.0030](https://doi.org/10.1198/tast.2009.0030)
- McLeod, A. I., Yu, H., and Krougly, Z. L. (2007). Algorithms for linear time series analysis: with R package.
  *Journal of Statistical Software*, 23(5), 1–26. [doi:10.18637/jss.v023.i05](https://doi.org/10.18637/jss.v023.i05)
- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086)
- Nießl, C., Hoffmann, S., Ullmann, T., and Boulesteix, A.-L. (2024). Explaining the optimistic performance evaluation
  of newly proposed methods: a cross-design validation experiment. *Biometrical Journal*, 66(1), 2200238.
  [doi:10.1002/bimj.202200238](https://doi.org/10.1002/bimj.202200238)
- Pawel, S., Bartoš, F., Siepe, B. S., and Lohmann, A. (2026). Handling missingness, failures, and non-convergence in
  simulation studies: a review of current practices and recommendations. *The American Statistician*, 80(1), 31–48.
  [doi:10.1080/00031305.2025.2540002](https://doi.org/10.1080/00031305.2025.2540002)
- Pawel, S., Kook, L., and Reeve, K. (2024). Pitfalls and potentials in simulation studies: questionable research
  practices in comparative simulation studies allow for spurious claims of superiority of any method. *Biometrical
  Journal*, 66(1), 2200091. [doi:10.1002/bimj.202200091](https://doi.org/10.1002/bimj.202200091)
- R Core Team (2026). `arima.sim`: Simulate from an ARIMA model. R package stats, version 4.6.2.
  [github.com/wch/r-source/blob/trunk/src/library/stats/man/arima.sim.Rd](https://github.com/wch/r-source/blob/trunk/src/library/stats/man/arima.sim.Rd)
- Schreck, N., Slynko, A., Saadati, M., and Benner, A. (2024). Statistical plasmode simulations: potentials,
  challenges and recommendations. *Statistics in Medicine*, 43(9), 1804–1825.
  [doi:10.1002/sim.10012](https://doi.org/10.1002/sim.10012)
- Siepe, B. S., Bartoš, F., Morris, T. P., Boulesteix, A.-L., Heck, D. W., and Pawel, S. (2024). Simulation studies for
  methodological research in psychology: a standardized template for planning, preregistration, and reporting.
  *Psychological Methods*, advance online publication. [doi:10.1037/met0000695](https://doi.org/10.1037/met0000695)
- van Smeden, M., Moons, K. G. M., de Groot, J. A. H., Collins, G. S., Altman, D. G., Eijkemans, M. J. C., and
  Reitsma, J. B. (2019). Sample size for binary logistic prediction models: beyond events per variable criteria.
  *Statistical Methods in Medical Research*, 28(8), 2455–2474.
  [doi:10.1177/0962280218784726](https://doi.org/10.1177/0962280218784726)
- White, I. R., Pham, T. M., Quartagno, M., and Morris, T. P. (2024). How to check a simulation study. *International
  Journal of Epidemiology*, 53(1), dyad134. [doi:10.1093/ije/dyad134](https://doi.org/10.1093/ije/dyad134)

## Versions

- **0.1** (2026-12-20): first draft, for review by someone in the field.
- **0.2** (2026-12-21): repetitions ties the accepted standard error to the margin of
  [no-tests](analysis.md#no-tests) (the interval's half-width smaller than the distance to each bound, how much
  smaller asked of the person who supervises), and its worked example compares 1,900 and 7,600 repetitions for a
  coverage margin of 94–96%; its *Why* covers a stopping rule as well as a number.
  starting-values states the convergence to zero of multiplicative-error ETS models with the conditions under which
  Akram, Hyndman and Ord 2009 show it, and the moving level with α > 0. aims records the kind of thing to be shown, its
  phase and neutrality; what is to be shown is recorded once, under [purpose](design.md#purpose). Each *Avoid* is a
  list.
