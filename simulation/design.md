# Simulation: design

Version 0.1 (draft, to be reviewed by someone who works in the field) · 2026-12-20

Before the runs: what the simulation is for, where its data come from, which conditions, how many repetitions, and how
its random numbers and starting values are handled. For both kinds of simulation study; the routes are in
[README.md](README.md).

## Terms

- **Monte Carlo study:** a study that applies methods (estimators, tests, forecasting methods) to data simulated from a
  process whose truth is known, to learn how the methods behave.
- **Simulation model:** a model of a system (a queue, a supply chain, a hospital, an epidemic) that is run to learn how
  the system behaves under conditions, often conditions that cannot be observed. Its output is the data the study
  analyses.
- **Data-generating process:** the process a Monte Carlo study simulates its data from, with its parameter values,
  distributions and starting values (Morris, White and Crowther 2019 call it the data-generating mechanism).
- **Condition:** one combination of the values of the factors a study varies (sample size, parameter values, the
  distribution of the errors, a decision in the system).
- **Repetition:** one simulated data set (Monte Carlo study) or one run of the model (simulation model) in a condition,
  each with its own random numbers. Other texts call it a replication.
- **Performance measure:** a quantity computed over the repetitions that says how a method or the system did (bias,
  coverage, forecast accuracy, mean waiting time).
- **Warm-up:** the first part of a simulated series or run, discarded because it still depends on the values the
  simulation started from rather than on the process. Other texts call it the burn-in.

## Principle

A simulation is an experiment run on a computer. Its strength is that the truth is known, or that a system can be run
under conditions that cannot be observed; its limit is that it shows what happens only in the processes and conditions
it simulates (Morris, White and Crowther 2019; Sargent 2013). So a simulation starts from what it is to show, and its
data-generating process, conditions and measures are chosen for that, and fixed before the runs. Changed after the
results are seen, any of them can make any method look best (Pawel, Kook and Reeve 2024).

## purpose

- **When:** any simulation.
- **Default:** state first what the simulation is to show, and under which conditions. A Monte Carlo study shows a
  property of a method (an estimator is unbiased or consistent, an interval reaches its stated coverage), compares
  methods (which is more accurate, which is more robust when its assumptions fail), or finds where a method fails. A
  simulation model answers a question about its system (how waiting times change with the number of staff). The
  conditions are listed with the purpose: the factors varied, their values, and why those values.
- **Why:** the aim determines the data-generating process, the methods and the performance measures; without it, none
  of them can be chosen for a reason (Morris, White and Crowther 2019). A simulation model is valid only for its
  purpose and its conditions: one valid for one set of conditions may be invalid for another (Sargent 2013).
- **Avoid:**
  - Simulating because it can be done, with no claim the runs are to support ("to explore the performance of …").
  - Conditions added, dropped or changed after the results are seen (Pawel, Kook and Reeve 2024).
- **Record:** what the simulation is to show, and the conditions under which it is to be shown (asked of the person
  who supervises).
- **References:** Morris, White and Crowther 2019; Sargent 2013; Pawel, Kook and Reeve 2024.

## analytical-first

- **When:** before deciding to simulate.
- **Default:** derive what can be derived, and simulate only what cannot. Where a property can be derived for some
  conditions, derive it there, and use the simulation for the conditions the derivation does not reach (wrong
  assumptions, small samples, messy data). Where a method's properties are known, include it, as a check that the
  simulation reproduces them.
- **Why:** an analytical result holds for every case it covers; a simulation gives results only for the conditions it
  ran (Morris, White and Crowther 2019). A method with known properties that does not show them reveals an error in the
  code (Morris, White and Crowther 2019).
- **Avoid:** simulating a property that follows from the model's equations.
- **Record:** what is derived and what is simulated; the method with known properties used as a check.
- **References:** Morris, White and Crowther 2019.

## data-generating-process

- **When:** a Monte Carlo study.
- **Default:** choose the data-generating process for the purpose, and say why it suits it. To show a property under a
  method's assumptions, the process meets them. To show robustness, it breaks one assumption at a time, by stated
  amounts. To compare methods, it is not the model of one of them unless the purpose is to see how the others do when
  that one is correct; prefer processes motivated by real data, or several processes. To stay close to real data, a
  plasmode keeps observed data as they are and simulates only the outcome, with an effect chosen in advance (Franklin
  et al. 2014). State the whole process: the model, its parameter values, the distribution of the errors, the sample
  sizes, and its starting values (see [warm-up](#warm-up)).
- **Why:** results hold only for the processes simulated, and a process can favour one method over another; a reader
  has to be able to see why this one was chosen (Morris, White and Crowther 2019). A process adapted until the favoured
  method wins makes any method look best (Pawel, Kook and Reeve 2024).
- **Avoid:**
  - Simulating only from the model of the method being proposed.
  - Parameter values chosen without a reason, or values not found in practice when the claim is about practice.
  - Changing the process after the results are seen (Pawel, Kook and Reeve 2024).
- **Record:** the data-generating process in full, with its parameter values and starting values, and why it suits the
  purpose (asked of the person who supervises).
- **References:** Morris, White and Crowther 2019; Franklin et al. 2014; Pawel, Kook and Reeve 2024.

## model-validation

- **When:** a simulation model of a system.
- **Default:** verify the model (the program does what the model says) and validate it (its output is accurate enough
  for its purpose within the conditions it is to be used for), against data from the system where they exist. Fix the
  accuracy the model needs, and the output variables it is judged by, before the model is built (Sargent 2013).
- **Why:** a model is built for a purpose, and its validity is decided for that purpose and over the conditions of its
  intended use, not in general (Sargent 2013).
- **Avoid:** calling a model valid without saying for what purpose and under which conditions.
- **Record:** the output variables and the accuracy required of them (asked of the person who supervises), how the
  model was verified, and the data it was validated against.
- **References:** Sargent 2013.

## methods

- **When:** a Monte Carlo study that compares methods.
- **Default:** compare the proposed method with the established methods for the problem and with simple benchmarks
  (for forecasting, [benchmarks](../prediction/design-forecasting.md#benchmarks)), and give every method the same care:
  tune each by the same rule, fixed in advance, or leave each at its defaults.
- **Why:** comparisons made by the authors of a new method tend to favour it (Boulesteix, Lauer and Eugster 2013);
  tuning the favoured method until it wins, leaving its competitors at their defaults, or removing a competitor that
  does well are ways of doing so (Pawel, Kook and Reeve 2024).
- **Avoid:**
  - Removing a competitor after the results are seen.
  - Tuning the proposed method more than its competitors.
- **Record:** the methods compared, and how each is tuned.
- **References:** Boulesteix, Lauer and Eugster 2013; Pawel, Kook and Reeve 2024.

## conditions

- **When:** a simulation that varies more than one factor.
- **Default:** vary the factors together, in a full factorial design (every combination of their values). When there
  are too many combinations to run, use a fractional factorial design, or, for many factors, a space-filling design
  such as Latin hypercube sampling (Kleijnen 2005). Include values where the method is expected to fail, as well as
  values where it should work.
- **Why:** a design that changes one factor at a time from a base case cannot estimate how factors interact (Kleijnen
  2005); varying them factorially is more informative (Morris, White and Crowther 2019).
- **Avoid:** one factor at a time from a base case.
- **Record:** the factors, their values, and the design that combines them.
- **References:** Kleijnen 2005; Morris, White and Crowther 2019.

## repetitions

- **When:** any simulation that uses random numbers.
- **Default:** choose the number of repetitions for the Monte Carlo standard error you accept on the key performance
  measure, before the runs (Morris, White and Crowther 2019; Koehler, Brown and Haneuse 2009). For coverage, the number
  is E(coverage) × (1 − E(coverage)) / SE²: for an expected coverage of 95% and an accepted standard error of 0.5
  percentage points, 1,900 repetitions (Morris, White and Crowther 2019). For a bias or a mean, it is the variance of the
  estimates, from a small pilot run, divided by SE², because the Monte Carlo standard error of a mean is the standard
  deviation of the estimates divided by the square root of the number of repetitions. For a simulation model, the number of runs can be chosen the same
  way, for the precision wanted of the mean of its output (Hoad, Robinson and Davies 2010b).
- **Why:** too few repetitions give estimates of performance whose error is larger than the differences they are used
  to show; a number not fixed in advance can be raised or lowered until a result appears (Pawel, Kook and Reeve 2024).
- **Avoid:** a number of repetitions chosen by habit (500, 1,000) without its standard error; adding repetitions
  after seeing the results.
- **Record:** the key performance measure, the Monte Carlo standard error accepted for it (asked of the person who
  supervises), and the number of repetitions that gives it.
- **References:** Morris, White and Crowther 2019; Koehler, Brown and Haneuse 2009; Hoad, Robinson and Davies 2010b;
  Pawel, Kook and Reeve 2024.

## common-random-numbers

- **When:** methods or system configurations are compared.
- **Default:** apply every method to the same simulated data sets: one data set per repetition, analysed by all the
  methods (Morris, White and Crowther 2019). In a simulation model, run each configuration with the same random numbers
  (common random numbers), with a separate random-number stream for each source of randomness so that the streams stay
  matched between configurations.
- **Why:** methods matched on the same data are affected by the same Monte Carlo error, which makes the comparison
  between them more precise (Morris, White and Crowther 2019). Common random numbers are a widely used way to reduce the
  variance of a comparison between simulated systems, though they are proved to help only for some kinds of system
  (Glasserman and Yao 1992).
- **Avoid:** simulating separate data for each method.
- **Record:** that the methods share data sets, or how the streams are assigned to the sources of randomness.
- **References:** Morris, White and Crowther 2019; Glasserman and Yao 1992.

## seeds-and-failures

- **When:** any simulation that uses random numbers.
- **Default:** fix the random-number generator and the seed before the runs, as in [seeds](../prediction/design-forecasting.md#seeds),
  set the seed once, and store the generator's state at the start of each repetition, so that any repetition can be
  run again alone (Morris, White and Crowther 2019). Decide in advance how a failed repetition is handled (a method that
  does not converge, an estimate that cannot be computed): record it as missing, with the reason, and report the number
  of failures of each method in each condition as a performance measure of its own (Morris, White and Crowther 2019).
- **Why:** a failure usually depends on the data set, so dropping it or replacing it changes the comparison; a rule for
  failures chosen after the results, or a seed changed until a method wins, can make any method look best (Morris,
  White and Crowther 2019; Pawel, Kook and Reeve 2024).
- **Avoid:**
  - Replacing a failed data set with a new one without counting the failure.
  - Choosing the seed, or the rule for failures, after seeing results.
- **Record:** the generator, the seed, and the rule for failed repetitions.
- **References:** Morris, White and Crowther 2019; Pawel, Kook and Reeve 2024.

## warm-up

- **When:** the data come from a process with memory (ARIMA, ETS, any recursive model), or a simulation model starts
  from a state that is not typical of the system.
- **Default:** depends on the process.
  - **A stationary process (ARMA):** start the series from the process's stationary distribution, so that every value
    has the right distribution from the first (McLeod, Yu and Krougly 2007; Jónasson 2026); otherwise simulate a
    warm-up and discard it, long enough for the process's persistence. A process with a root close to the unit circle
    needs a long warm-up: 200 discarded values can leave the first kept value with too small a variance (Jónasson 2026).
    R's `arima.sim()` discards a warm-up of length `n.start` (McLeod, Yu and Krougly 2007).
  - **A process with a unit root (ARIMA with d > 0, ETS with a level or a trend):** the process has no stationary
    distribution, so its starting values are never forgotten: they are part of the data-generating process, and must
    be stated (Jónasson 2026). In ETS the initial states (level, trend, seasonal states) are part of the model, as its
    parameters are (Hyndman et al. 2002; Hyndman and Athanasopoulos 2021); state them, as Hyndman et al. (2002) state
    the initial states of the series they simulate. Decide whether the series kept starts at those states or after a
    warm-up: with no warm-up, the first observation starts from the stated states; after a warm-up, the states at the
    first observation are random, as in a real series observed from some point after it began. A warm-up also brings a damped trend (|φ| < 1), which is
    stationary, to its own distribution.
  - **A simulation model:** when the measure is of the system's long-run (steady-state) behaviour, discard a warm-up
    whose length is found by a stated method, such as MSER-5 (Hoad, Robinson and Davies 2010a). When the measure is of a
    defined period from a defined start (a day of a clinic that opens empty), there is no warm-up: the starting state is
    part of the model, and is reported (Monks et al. 2019).
- **Why:** values that still depend on where the simulation started do not have the distribution of the process, and
  bias every performance measure computed from them (Jónasson 2026; Hoad, Robinson and Davies 2010a).
- **Avoid:**
  - Starting an ARIMA or ETS series from zeros or arbitrary states without saying so, and without a warm-up.
  - A warm-up of a fixed length chosen by habit, for a process close to a unit root.
- **Record:** the starting values or initial states, whether a warm-up is used and its length, and, for a simulation
  model, how the warm-up length was found.
- **References:** McLeod, Yu and Krougly 2007; Jónasson 2026; Hyndman et al. 2002; Hyndman and Athanasopoulos 2021;
  Hoad, Robinson and Davies 2010a; Monks et al. 2019.

## References

- Boulesteix, A.-L., Lauer, S., and Eugster, M. J. A. (2013). A plea for neutral comparison studies in computational
  sciences. *PLoS ONE*, 8(4), e61562. [doi:10.1371/journal.pone.0061562](https://doi.org/10.1371/journal.pone.0061562)
- Franklin, J. M., Schneeweiss, S., Polinski, J. M., and Rassen, J. A. (2014). Plasmode simulation for the evaluation
  of pharmacoepidemiologic methods in complex healthcare databases. *Computational Statistics & Data Analysis*, 72,
  219–226. [doi:10.1016/j.csda.2013.10.018](https://doi.org/10.1016/j.csda.2013.10.018)
- Glasserman, P., and Yao, D. D. (1992). Some guidelines and guarantees for common random numbers. *Management
  Science*, 38(6), 884–908. [doi:10.1287/mnsc.38.6.884](https://doi.org/10.1287/mnsc.38.6.884)
- Hoad, K., Robinson, S., and Davies, R. (2010a). Automating warm-up length
  estimation. *Journal of the Operational Research Society*, 61(9), 1389–1403.
  [doi:10.1057/jors.2009.87](https://doi.org/10.1057/jors.2009.87)
- Hoad, K., Robinson, S., and Davies, R. (2010b). Automated selection of the number of
  replications for a discrete-event simulation. *Journal of the Operational Research Society*, 61(11), 1632–1644.
  [doi:10.1057/jors.2009.121](https://doi.org/10.1057/jors.2009.121)
- Hyndman, R. J., and Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3rd ed.), section 8.5,
  Innovations state space models for exponential smoothing. OTexts.
  [otexts.com/fpp3/exponential-smoothing.html](https://otexts.com/fpp3/exponential-smoothing.html)
- Hyndman, R. J., Koehler, A. B., Snyder, R. D., and Grose, S. (2002). A state space framework for automatic
  forecasting using exponential smoothing methods. *International Journal of Forecasting*, 18(3), 439–454.
  [doi:10.1016/S0169-2070(01)00110-8](https://doi.org/10.1016/S0169-2070(01)00110-8)
- Jónasson, K. (2026). Burn-in-free simulation of VARMA time series. *SoftwareX*, 36, 103100.
  [doi:10.1016/j.softx.2026.103100](https://doi.org/10.1016/j.softx.2026.103100)
- Kleijnen, J. P. C. (2005). An overview of the design and analysis of simulation experiments for sensitivity
  analysis. *European Journal of Operational Research*, 164(2), 287–300.
  [doi:10.1016/j.ejor.2004.02.005](https://doi.org/10.1016/j.ejor.2004.02.005)
- Koehler, E., Brown, E., and Haneuse, S. J.-P. A. (2009). On the assessment of Monte Carlo error in simulation-based
  statistical analyses. *The American Statistician*, 63(2), 155–162.
  [doi:10.1198/tast.2009.0030](https://doi.org/10.1198/tast.2009.0030)
- McLeod, A. I., Yu, H., and Krougly, Z. L. (2007). Algorithms for linear time series analysis: with R package.
  *Journal of Statistical Software*, 23(5), 1–26. [doi:10.18637/jss.v023.i05](https://doi.org/10.18637/jss.v023.i05)
- Monks, T., Currie, C. S. M., Onggo, B. S., Robinson, S., Kunc, M., and Taylor, S. J. E. (2019). Strengthening the
  reporting of empirical simulation studies: introducing the STRESS guidelines. *Journal of Simulation*, 13(1), 55–67.
  [doi:10.1080/17477778.2018.1442155](https://doi.org/10.1080/17477778.2018.1442155)
- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086)
- Pawel, S., Kook, L., and Reeve, K. (2024). Pitfalls and potentials in simulation studies: questionable research
  practices in comparative simulation studies allow for spurious claims of superiority of any method. *Biometrical
  Journal*, 66(1), 2200091. [doi:10.1002/bimj.202200091](https://doi.org/10.1002/bimj.202200091)
- Sargent, R. G. (2013). Verification and validation of simulation models. *Journal of Simulation*, 7(1), 12–24.
  [doi:10.1057/jos.2012.20](https://doi.org/10.1057/jos.2012.20)

## Versions

- **0.1** (2026-12-20): first draft, for review by someone in the field. Replaces the single entry
  [simulation-studies](../inference/design.md#simulation-studies) in inference/design.md, and covers simulation models
  of systems as well as Monte Carlo studies.
