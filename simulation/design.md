# Simulation: design

Version 0.2 (draft, to be reviewed by someone who works in the field) · 2026-12-21

Before the runs: what a simulation is for, how its model is checked, and how its runs are set up: which conditions,
how long each run is, how many repetitions, and how the random numbers are handled. This is the central guide, from
the theory of simulation experiments; it applies to a simulation model of a system and, where an entry says so, to a
Monte Carlo study of methods, whose own entries are in [design-monte-carlo.md](design-monte-carlo.md). The routes are
in [README.md](README.md).

## Terms

- **Simulation model:** a model of a system (a queue, a factory, a hospital, a supply chain, an epidemic) that is run
  to learn how the system behaves under conditions, often conditions that cannot be observed. Its output is the data
  the study analyses. A discrete-event model changes state at events; an agent-based model is made of interacting
  agents; a system-dynamics model is made of stocks and flows.
- **Monte Carlo study:** a study that applies methods (estimators, tests, forecasting methods) to data simulated from
  a process whose truth is known, to learn how the methods behave. Its terms are in
  [design-monte-carlo.md](design-monte-carlo.md#terms).
- **Stochastic model, deterministic model:** a stochastic model uses random numbers, so two runs give different
  output; a deterministic model gives the same output each time it is run with the same inputs.
- **Condition:** one combination of the values of the factors a study varies (an arrival rate, a number of staff, a
  policy, a sample size). Simulation texts also call it a scenario, a design point or a system configuration.
- **Repetition:** one run of the model, or one simulated data set, in one condition. Within a condition, the
  repetitions use random numbers independent of each other. Simulation texts call it a replication.
- **Run length:** how long one repetition runs, in simulated time or in observations.
- **Terminating simulation:** a simulation whose runs end at a natural event fixed before the runs (the end of a
  working day, an order completed), started from stated initial conditions (Law 2015).
- **Steady-state simulation:** a simulation of a system that has no natural end, run to estimate its long-run
  behaviour; also called non-terminating (Law 2015).
- **Warm-up:** the first part of a run, discarded because it still depends on the initial conditions rather than on
  the long-run behaviour of the system. Other texts call it the burn-in or the initial transient.
- **Random-number stream:** a sequence of random numbers from a generator, independent of the other streams it makes,
  that can be assigned to one source of randomness or one repetition (L'Ecuyer et al. 2002).
- **Performance measure:** a quantity computed over the repetitions that says how the system or a method did (mean
  waiting time, throughput, bias, coverage).

## Principle

A simulation is an experiment run on a computer, and the theory of experiments applies to it: it answers a question
fixed before it is run, by a design chosen for that question, with a precision that is measured (Kleijnen 2005; Law
2015). Its strength is that the conditions are controlled and can be ones that cannot be observed; its limit is that
it shows only what the model and the conditions it ran imply. So a simulation starts from what it is to show, its model
is checked against that purpose, and its conditions, run length and number of repetitions are chosen to show it, and
fixed before the runs (Sargent 2013; Monks et al. 2019).

## purpose

- **When:** any simulation.
- **Default:** state first what the simulation is to show and under which conditions, and name the performance
  measures that answer it. A simulation model answers a question about its system (how waiting times change with the
  number of staff; which of three policies gives the most throughput). A Monte Carlo study shows a property of a
  method, compares methods, or finds where a method fails; its kind, phase and neutrality are added in
  [aims](design-monte-carlo.md#aims), and what it is to show is recorded here. List the conditions
  with the purpose: the factors varied, their values, and why those values. A simulation is run because a question
  needs it, not because it can be run.
- **Why:** a model is built for a purpose, and its validity is decided for that purpose and over the conditions of
  its intended use: a model valid for one set of conditions may be invalid for another (Sargent 2013). Reporting
  starts from the purpose of the study and the model's intended use (Monks et al. 2019). Without a stated aim, the data,
  methods and measures cannot be chosen for a reason (Morris, White and Crowther 2019).
- **Avoid:**
  - A simulation with no claim it is to support ("to explore the behaviour of …").
  - Conditions added, dropped or changed after the results are seen (Pawel, Kook and Reeve 2024).
- **Record:** what the simulation is to show, its performance measures, and the conditions under which it is to be
  shown (asked of the person who supervises).
- **References:** Sargent 2013; Monks et al. 2019; Morris, White and Crowther 2019; Pawel, Kook and Reeve 2024.

## analytical-first

- **When:** before deciding to simulate.
- **Default:** derive what can be derived, and simulate only what cannot. Where a result can be derived for some
  conditions (a queue with exponential times, a method under its own assumptions), derive it there, and run the
  simulation in those conditions too, as a check that it reproduces the known result.
- **Why:** an analytical result holds for every case it covers; a simulation gives results only for the conditions it
  ran, and comes into its own where the derivation does not reach (Morris, White and Crowther 2019). Comparing simple
  cases of a simulation model with the known results of analytic models is a standard check of the model (Sargent
  2013); a simulation that does not reproduce a known answer has an error (White et al. 2024).
- **Avoid:**
  - Simulating a result that follows from the model's equations.
- **Record:** what is derived, what is simulated, and the known results the simulation is checked against.
- **References:** Morris, White and Crowther 2019; Sargent 2013; White et al. 2024.

## model-validation

- **When:** a simulation model of a system.
- **Default:** fix, before the model is built, the output variables it is judged by and the accuracy required of them
  for its purpose (Sargent 2013). Then check the four parts of its validity (Sargent 2013; Sargent 2020):
  - **Data validity:** the data used to build, evaluate and run the model are correct and sufficient.
  - **Conceptual model validity:** the theories and assumptions of the model are correct (tested on data from the
    system where they exist: is the arrival process Poisson?), and its structure and logic are reasonable for its
    purpose.
  - **Verification:** the program does what the conceptual model says (traces, structured walk-throughs, tests of
    each part).
  - **Operational validity:** the model's output is accurate enough for its purpose over the conditions it is to be
    used in. Techniques include comparison with historical data from the system (data not used in
    [calibration](#calibration)), comparison with other models
    (simple cases against analytic results), extreme-condition tests (output stays plausible at extreme values of the
    factors), degenerate tests, and face validity (people who know the system judge whether the behaviour is
    reasonable) (Sargent 2013).
- **Why:** a model's validity is decided for its purpose, within its domain of intended use, not in general; several
  versions of a model are usually built before one is valid (Sargent 2013). Comparing the model's output with the
  system's by confidence intervals or tests is preferred, because it gives an objective decision, when the data allow
  it (Sargent 2020).
- **Avoid:**
  - Calling a model valid without saying for what purpose, over which conditions, and by which techniques.
- **Record:** the output variables and the accuracy required of them (asked of the person who supervises), and the
  techniques used for each part of validity, with the data they used.
- **References:** Sargent 2013; Sargent 2020.

## input-modelling

- **When:** a stochastic simulation model whose random inputs (arrival times, service times, failures) stand for a
  real system.
- **Default:** model each source of randomness by a probability distribution chosen for it: fitted to data from the
  system where they exist (a theoretical distribution, or the empirical distribution of the data), and, where no data
  exist, from expert judgement, for example a triangular distribution from a minimum, a most likely value and a maximum
  (Law 2016). Say how much data each fit rests on, and, where the data are few, assess how the uncertainty in the
  fitted inputs changes the results (Corlu, Akcay and Xie 2020).
  - **Dependent inputs:** where inputs depend on each other, in time (successive weekly demands, successive
    interarrival times) or across inputs (the demands for different products), model the dependence with a time-series
    or multivariate input model, not independent draws from each distribution (Biller and Gunes 2010).
  - **Inputs that change over time:** where an arrival rate changes over the period simulated (customers at
    lunchtime, calls to a call centre through the day, seasonal demand), model the arrivals as a nonhomogeneous
    Poisson process, whose rate is a function of time, not as a Poisson process with one constant rate (Biller and
    Gunes 2010).
- **Why:** replacing a distribution by its mean, or using the wrong distribution, are two of the pitfalls that most
  often undermine a simulation study (Law 2016). Ignoring the uncertainty of inputs fitted to limited data often leads to
  poor estimates of the system's performance (Corlu, Akcay and Xie 2020). The standard input models assume
  independent values from one distribution, and fail to represent inputs that are dependent or that change over time
  (Biller and Gunes 2010).
- **Avoid:**
  - A constant in place of a random input ("every service takes 5 minutes").
  - A normal distribution by default for service or repair times, which it rarely fits (Law 2016).
  - Independent draws for inputs that are dependent, or one constant arrival rate for arrivals whose rate changes over
    time.
- **Record:** the distribution of each random input, the data or judgement it rests on, how dependence between inputs
  and changes over time are modelled, and how input uncertainty is assessed.
- **References:** Law 2016; Corlu, Akcay and Xie 2020; Biller and Gunes 2010.

## calibration

- **When:** a simulation model of a system with parameters that cannot be estimated directly from data and are fitted
  instead, by running the model and comparing its output with data from the system; common for agent-based and
  epidemic models.
- **Default:** fix before calibrating, and record, the calibration targets (the summary statistics of the system's
  data that the output is to match, such as prevalence over time), the parameters calibrated and their ranges, the
  goodness-of-fit measure, the parameter-search strategy, the criterion for accepting a parameter set and the rule for
  stopping (Hazelbag et al. 2020); and keep apart, before calibrating, the data that will validate the model, which the
  calibration does not use ([model-validation](#model-validation)).
  - **Search:** use an algorithm, not adjustment by hand; a sampling algorithm where the uncertainty of the
    parameters is to be carried into the results (Hazelbag et al. 2020).
- **Why:** formal calibration needs targets, a search strategy, a goodness-of-fit measure, an acceptance criterion and
  a stopping rule; in a review of 84 articles of 2013–2018 that calibrated individual-based models of HIV,
  tuberculosis and malaria, more than half used a search that could not be identified or was informal and not
  reproducible, 17% gave a reason for their calibration method, and 37% reported a validation (Hazelbag et al. 2020). Calibration by hand rests on subjective judgement and
  usually keeps one parameter set, which hides how uncertain the parameters are, and hides that many sets may fit
  equally well when the data cannot identify the parameters (Hazelbag et al. 2020). Validation tests the model on data
  not included in calibration, and when data should be reserved for it is debated (Hazelbag et al. 2020); this guide
  reserves them, because a model checked against the data it was fitted to has been shown only to fit them. Targets or
  a fit measure chosen after the output is seen can be chosen to make the fit look good.
- **Avoid:**
  - Parameters "adjusted until the output looked right", in a model whose results are to inform a decision.
  - Validating the model on its calibration targets.
  - One parameter set reported where many fit equally well.
- **Record:** the calibration targets and the data they come from, and the data kept for validation (asked of the
  person who supervises); the parameters calibrated and their ranges; the goodness-of-fit measure, the search
  strategy, the acceptance criterion and the stopping rule.
- **References:** Hazelbag et al. 2020.

## model-type

- **When:** a simulation model of a system.
- **Default:** say whether the model is stochastic or deterministic. A stochastic model needs the entries on
  [run-type](#run-type), [repetitions](#repetitions), [common-random-numbers](#common-random-numbers) and
  [seeds](#seeds). A deterministic model (most system-dynamics models) gives one output per condition: it needs no
  repetitions, and the uncertainty of its results comes from its inputs and parameters, explored by
  [sensitivity-analysis](#sensitivity-analysis).
- **Why:** how a model's output is estimated and reported depends mainly on whether it is deterministic or stochastic
  (Monks et al. 2019).
- **Avoid:**
  - Repetitions of a deterministic model: each gives the same output, and their spread is zero.
  - The output of one run of a stochastic model, reported as the model's result.
- **Record:** whether the model is stochastic or deterministic.
- **References:** Monks et al. 2019.

## run-type

- **When:** a stochastic simulation model of a system.
- **Default:** decide whether the simulation is terminating or steady-state, from the question, before choosing the
  run length or the analysis (Law 2015).
  - **Terminating:** each repetition starts from the same initial conditions and ends at the event fixed in advance;
    the run length follows from that event. The initial conditions are part of the model, chosen to be representative of
    the real system at the start (a bank that opens empty at 9 am), and there is no warm-up (Law 2015). Where the
    system is not empty at the start of the period studied (a shop over its lunch hour), take the initial conditions
    from observation of the system, or from running the model from an earlier time (Currie and Cheng 2016).
  - **Steady-state:** discard a [warm-up](#warm-up), and either make several repetitions, each much longer than the
    warm-up (replication/deletion), or make one long run and analyse it in batches (batch means) (Law 2015; Currie and
    Cheng 2016). Fix the run length: there is no natural one, and a fixed computing budget trades few long repetitions
    against many short ones (Currie and Cheng 2016).
- **Why:** the design and analysis of the runs depend on which of the two the simulation is (Law 2015). In a review of
  114 discrete-event simulation studies of mobile ad hoc networks (MANET), from the proceedings of the MobiHoc
  symposium of 2000–2005, 58% did not say which theirs was (a review by Kurkowski and colleagues, reported by Monks et
  al. 2019).
- **Avoid:**
  - A steady-state measure estimated from runs that include the warm-up.
  - A terminating question answered by a steady-state run.
- **Record:** terminating or steady-state; the initial conditions; the terminating event or the run length.
- **References:** Law 2015; Currie and Cheng 2016; Monks et al. 2019.

## warm-up

- **When:** a steady-state simulation of a system. (The starting values of a simulated time series, ARIMA or ETS,
  are a different question: [starting-values](design-monte-carlo.md#starting-values).)
- **Default:** find the warm-up length by a stated method, from pilot runs, and discard the warm-up from every
  repetition: Welch's graphical method (moving averages of the output over several repetitions) or MSER-5 (Law 2015;
  Currie and Cheng 2016; Hoad, Robinson and Davies 2010a).
- **Why:** observations near the start of a run depend on the initial conditions, so the mean of a run that keeps them
  is a biased estimate of the steady-state mean (Law 2015). Leaving out the warm-up in a steady-state analysis is one of
  the major pitfalls of output analysis (Law 2015). MSER-5 has been found robust in experiments, except for cumulative
  output (Currie and Cheng 2016; Hoad, Robinson and Davies 2010a).
- **Avoid:**
  - A warm-up length chosen by habit, without looking at the output.
- **Record:** the warm-up method and the length it gave (STRESS asks for both; Monks et al. 2019).
- **References:** Law 2015; Currie and Cheng 2016; Hoad, Robinson and Davies 2010a; Monks et al. 2019.

## conditions

- **When:** a simulation that varies more than one factor.
- **Default:** choose the design of the conditions for its purpose, and vary the factors together, never one at a time
  from a base case (Sanchez, Sanchez and Wan 2020; Kleijnen 2005).
  - A few factors: a full factorial design (every combination of their values).
  - Too many combinations to run: a fractional factorial design, which gives up interactions of high order, usually
    small, to estimate the main effects and the interactions of two factors (Kleijnen 2005).
  - Many factors, or a metamodel (a regression or Kriging model of the output as a function of the factors) to be
    fitted: a space-filling design, such as a Latin hypercube or a nearly orthogonal Latin hypercube (Kleijnen 2005;
    Sanchez, Sanchez and Wan 2020); for many factors of which few may matter, screening first.
  - Comparing a few configurations to choose the best: the conditions are the configurations; see
    [no-tests](analysis.md#no-tests) for how the best is chosen.
- **Why:** a design that changes one factor at a time cannot estimate the interactions between factors, and will never
  uncover them (Kleijnen 2005; Sanchez, Sanchez and Wan 2020); varying factors factorially is more informative
  (Morris, White and Crowther 2019).
- **Avoid:**
  - One factor at a time from a base case.
  - Conditions added after the results are seen.
- **Record:** the factors, their values, and the design that combines them.
- **References:** Kleijnen 2005; Sanchez, Sanchez and Wan 2020; Morris, White and Crowther 2019.

## sensitivity-analysis

- **When:** a model whose results depend on inputs or parameters that are uncertain; always for a deterministic model.
- **Default:** a global sensitivity analysis, which varies all the uncertain inputs together over their ranges and
  attributes the variation of the output to them (variance-based methods, or screening methods for many inputs)
  (Saltelli et al. 2019).
  - **Exception:** for an agent-based model, start with each factor varied over its whole range, one at a time, to see
    the shape of its effect, and then run a global method for the interactions (ten Broeke, van Voorn and Ligtenberg
    2016).
- **Why:** varying one factor at a time explores almost none of the input space when there are several factors, and
  is adequate only for a model shown to be linear (Saltelli et al. 2019); it cannot see interactions, so it has to be
  supplemented by a global method (ten Broeke, van Voorn and Ligtenberg 2016).
- **Avoid:**
  - One-at-a-time changes around a base case as the whole sensitivity analysis.
- **Record:** the inputs varied, their ranges, and the method.
- **References:** Saltelli et al. 2019; ten Broeke, van Voorn and Ligtenberg 2016.

## repetitions

- **When:** a stochastic simulation.
- **Default:** fix in the plan the precision wanted of the key performance measure, as the half-width of its
  confidence interval, absolute or relative to the mean, and choose the number of repetitions that gives it (Currie and
  Cheng 2016). Estimate the variance from a pilot of a few repetitions, compute the number needed, and add repetitions by
  that rule until the precision is reached; the rule can be automated (Hoad, Robinson and Davies 2010b). For a Monte
  Carlo study, the number follows from the Monte Carlo standard error accepted for its key performance measure
  ([repetitions](design-monte-carlo.md#repetitions)).
- **Why:** the confidence interval narrows with the square root of the number of repetitions, so the precision wanted
  sets the number (Currie and Cheng 2016). Adding repetitions is cheap in a simulation (Morris, White and Crowther
  2019); a rule that stops on precision, fixed in advance, keeps that from becoming a way to stop when a favoured result
  appears (Pawel, Kook and Reeve 2024).
- **Avoid:**
  - A number of repetitions chosen by habit (10, 100, 1,000) without the precision it gives.
  - Adding repetitions until a difference appears or a favoured method leads.
  - Adding repetitions by rerunning with the seed already used: continue from the stored state of the generator, or
    use new streams (Morris, White and Crowther 2019).
- **Record:** the key performance measure, the precision wanted of it (asked of the person who supervises), and the
  rule that sets the number of repetitions.
- **References:** Currie and Cheng 2016; Hoad, Robinson and Davies 2010b; Morris, White and Crowther 2019; Pawel, Kook
  and Reeve 2024.

## common-random-numbers

- **When:** conditions (system configurations, or methods) are compared.
- **Default:** run every condition with the same random numbers, used for the same purposes: one
  [random-number stream](#terms) for each source of randomness (arrivals, service times, failures), so that the same
  number generates the same variable in every condition (Currie and Cheng 2016; L'Ecuyer et al. 2002). In a Monte Carlo
  study, apply every method to the same simulated data sets (Morris, White and Crowther 2019). Analyse the comparison
  by the differences within each repetition ([output-analysis](analysis.md#output-analysis)). Other ways of reducing
  variance (antithetic variates, control variates) are used only with a reason, and reported (Monks et al. 2019).
- **Why:** comparing conditions under the same random conditions reduces the variance of their difference, which makes
  it much more clearly identified (Currie and Cheng 2016); this is what common random numbers are widely used for,
  though their benefit is proven only for some classes of systems (Glasserman and Yao 1992). Using one stream for
  everything does not keep the numbers matched once the conditions differ (Currie and Cheng 2016).
- **Avoid:**
  - One stream shared by all sources of randomness.
  - Separate data sets for each method in a Monte Carlo study.
- **Record:** how streams are assigned to the sources of randomness, or that the methods share data sets.
- **References:** Currie and Cheng 2016; L'Ecuyer et al. 2002; Glasserman and Yao 1992; Morris, White and Crowther
  2019; Monks et al. 2019.

## seeds

- **When:** any simulation that uses random numbers.
- **Default:** record the generator and the seed, set the seed once, and give each repetition (or each parallel
  worker) its own stream, made by a generator built for independent streams: in R, `RNGkind("L'Ecuyer-CMRG")` with
  `parallel::nextRNGStream()`; in Python, `numpy.random.SeedSequence(seed).spawn(n)` (L'Ecuyer et al. 2002). Store the
  state of the generator at the start of each repetition, so that any repetition can be run again alone (Morris, White
  and Crowther 2019).
  - In a simulation the repetitions play the part that several seeds play in an evaluation of a random method
    ([seeds](../prediction/design-forecasting.md#seeds)): do not also repeat the whole study over several seeds.
- **Why:** independent streams are what make the repetitions independent and keep common random numbers matched
  (L'Ecuyer et al. 2002); a stored state lets a failed or puzzling repetition be reproduced (Morris, White and Crowther
  2019); a seed changed until a method wins can make any method look best (Pawel, Kook and Reeve 2024).
- **Avoid:**
  - Parallel workers seeded with consecutive integers from a generator not built for streams.
  - Choosing the seed after seeing results.
- **Record:** the generator, the seed, and how streams are made.
- **References:** L'Ecuyer et al. 2002; Morris, White and Crowther 2019; Pawel, Kook and Reeve 2024.

## Software

Open-source tools for simulation models of systems, checked on 2026-12-20 against their CRAN, PyPI or GitHub pages.
None of the Python tools below has a warm-up method built in; Welch's method and MSER-5 are a few lines of code. Tools
for Monte Carlo studies are in [design-monte-carlo.md](design-monte-carlo.md#software).

| Kind | R | Python |
|---|---|---|
| Discrete-event | simmer (`trajectory()`, `add_resource()`, `add_generator()`, `run()`) | SimPy (`Environment`, `Resource`, `Store`); salabim (with animation); Ciw (queueing networks: `ciw.create_network()`, `ciw.Simulation`) |
| Agent-based | nlrx (runs NetLogo experiments, with Latin-hypercube and Sobol designs) | Mesa (`Model`, `Agent`, `DataCollector`, `batch_run()`) |
| System dynamics | deSolve (`ode()`; system-dynamics models as differential equations) | PySD (runs Vensim and XMILE models); BPTK-Py |
| Epidemics | EpiModel (compartmental, individual and network models) | |
| Repetitions and comparisons | parallel (`nextRNGStream()`), future.apply (`future.seed = TRUE`) | sim-tools (`ReplicationsAlgorithm`: repetitions by confidence-interval half-width; streams; ranking and selection) |
| Designs of conditions | nlrx (`simdesign_lhs()`, `simdesign_ff()`, `simdesign_sobol()`) | ema-workbench (sampled designs × repetitions) |

Standalone programs: NetLogo (agent-based) and JaamSim (discrete-event, drag-and-drop), both open source.

## References

- Biller, B., and Gunes, C. (2010). Introduction to simulation input modeling. In *Proceedings of the 2010 Winter
  Simulation Conference*, 49–58. IEEE. [doi:10.1109/WSC.2010.5679176](https://doi.org/10.1109/WSC.2010.5679176)
- Corlu, C. G., Akcay, A., and Xie, W. (2020). Stochastic simulation under input uncertainty: a review. *Operations
  Research Perspectives*, 7, 100162. [doi:10.1016/j.orp.2020.100162](https://doi.org/10.1016/j.orp.2020.100162)
- Currie, C. S. M., and Cheng, R. C. H. (2016). A practical introduction to analysis of simulation output data. In
  *Proceedings of the 2016 Winter Simulation Conference*, 118–132. IEEE.
  [doi:10.1109/WSC.2016.7822084](https://doi.org/10.1109/WSC.2016.7822084)
- Glasserman, P., and Yao, D. D. (1992). Some guidelines and guarantees for common random numbers. *Management
  Science*, 38(6), 884–908. [doi:10.1287/mnsc.38.6.884](https://doi.org/10.1287/mnsc.38.6.884)
- Hazelbag, C. M., Dushoff, J., Dominic, E. M., Mthombothi, Z. E., and Delva, W. (2020). Calibration of
  individual-based models to epidemiological data: a systematic review. *PLoS Computational Biology*, 16(5), e1007893.
  [doi:10.1371/journal.pcbi.1007893](https://doi.org/10.1371/journal.pcbi.1007893)
- Hoad, K., Robinson, S., and Davies, R. (2010a). Automating warm-up length estimation. *Journal of the Operational
  Research Society*, 61(9), 1389–1403. [doi:10.1057/jors.2009.87](https://doi.org/10.1057/jors.2009.87)
- Hoad, K., Robinson, S., and Davies, R. (2010b). Automated selection of the number of replications for a
  discrete-event simulation. *Journal of the Operational Research Society*, 61(11), 1632–1644.
  [doi:10.1057/jors.2009.121](https://doi.org/10.1057/jors.2009.121)
- Kleijnen, J. P. C. (2005). An overview of the design and analysis of simulation experiments for sensitivity
  analysis. *European Journal of Operational Research*, 164(2), 287–300.
  [doi:10.1016/j.ejor.2004.02.005](https://doi.org/10.1016/j.ejor.2004.02.005)
- L'Ecuyer, P., Simard, R., Chen, E. J., and Kelton, W. D. (2002). An object-oriented random-number package with many
  long streams and substreams. *Operations Research*, 50(6), 1073–1075.
  [doi:10.1287/opre.50.6.1073.358](https://doi.org/10.1287/opre.50.6.1073.358)
- Law, A. M. (2015). Statistical analysis of simulation output data: the practical state of the art. In *Proceedings
  of the 2015 Winter Simulation Conference*, 1810–1819. IEEE.
  [doi:10.1109/WSC.2015.7408297](https://doi.org/10.1109/WSC.2015.7408297)
- Law, A. M. (2016). A tutorial on how to select simulation input probability distributions. In *Proceedings of the
  2016 Winter Simulation Conference*, 103–117. IEEE. [doi:10.1109/WSC.2016.7822083](https://doi.org/10.1109/WSC.2016.7822083)
- Monks, T., Currie, C. S. M., Onggo, B. S., Robinson, S., Kunc, M., and Taylor, S. J. E. (2019). Strengthening the
  reporting of empirical simulation studies: introducing the STRESS guidelines. *Journal of Simulation*, 13(1), 55–67.
  [doi:10.1080/17477778.2018.1442155](https://doi.org/10.1080/17477778.2018.1442155)
- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086)
- Pawel, S., Kook, L., and Reeve, K. (2024). Pitfalls and potentials in simulation studies: questionable research
  practices in comparative simulation studies allow for spurious claims of superiority of any method. *Biometrical
  Journal*, 66(1), 2200091. [doi:10.1002/bimj.202200091](https://doi.org/10.1002/bimj.202200091)
- Saltelli, A., Aleksankina, K., Becker, W., Fennell, P., Ferretti, F., Holst, N., Li, S., and Wu, Q. (2019). Why so
  many published sensitivity analyses are false: a systematic review of sensitivity analysis practices.
  *Environmental Modelling & Software*, 114, 29–39. [doi:10.1016/j.envsoft.2019.01.012](https://doi.org/10.1016/j.envsoft.2019.01.012)
- Sanchez, S. M., Sanchez, P. J., and Wan, H. (2020). Work smarter, not harder: a tutorial on designing and conducting
  simulation experiments. In *Proceedings of the 2020 Winter Simulation Conference*, 1128–1142. IEEE.
  [doi:10.1109/WSC48552.2020.9384057](https://doi.org/10.1109/WSC48552.2020.9384057)
- Sargent, R. G. (2013). Verification and validation of simulation models. *Journal of Simulation*, 7(1), 12–24.
  [doi:10.1057/jos.2012.20](https://doi.org/10.1057/jos.2012.20)
- Sargent, R. G. (2020). Verification and validation of simulation models: an advanced tutorial. In *Proceedings of
  the 2020 Winter Simulation Conference*, 16–29. IEEE. [doi:10.1109/WSC48552.2020.9384052](https://doi.org/10.1109/WSC48552.2020.9384052)
- ten Broeke, G., van Voorn, G., and Ligtenberg, A. (2016). Which sensitivity analysis method should I use for my
  agent-based model? *Journal of Artificial Societies and Social Simulation*, 19(1), 5.
  [doi:10.18564/jasss.2857](https://doi.org/10.18564/jasss.2857)
- White, I. R., Pham, T. M., Quartagno, M., and Morris, T. P. (2024). How to check a simulation study. *International
  Journal of Epidemiology*, 53(1), dyad134. [doi:10.1093/ije/dyad134](https://doi.org/10.1093/ije/dyad134)

## Versions

- **0.1** (2026-12-20): first draft, for review by someone in the field. Replaces the single entry
  [simulation-studies](../inference/design.md#simulation-studies) in inference/design.md, and covers simulation models
  of systems as well as Monte Carlo studies.
- **0.2** (2026-12-21): a new entry, calibration: the targets, fit measure, search, acceptance criterion and stopping
  rule fixed before calibrating, and the validation data kept apart (Hazelbag et al. 2020). input-modelling covers
  dependent inputs and arrival rates that change over time (Biller and Gunes 2010). model-validation compares the
  model with system data not used in calibration. purpose is the one entry that records what a Monte Carlo study is
  to show (aims adds its kind, phase and neutrality). run-type says that the review of 114 studies was of MANET
  simulations. Each *Avoid* is a list.
