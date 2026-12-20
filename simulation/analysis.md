# Simulation: analysis

Version 0.1 (draft, to be reviewed by someone who works in the field) · 2026-12-20

After the runs: what the results are measured by, how precise they are, how methods are compared, and what is
reported. The terms are defined in [design.md](design.md#terms); the routes are in [README.md](README.md).

## Principle

In a simulation the truth is known, so a method's results are measured against it, and their uncertainty is the
Monte Carlo error, which more repetitions reduce as far as one is willing to compute (Morris, White and Crowther 2019).
Precision is bought, not found: a difference between methods can be made as significant as one likes by running more
repetitions (White et al. 2014). What a comparison says is how large a difference is, judged against a size that
matters, and the Monte Carlo error says only whether the repetitions were enough to see it.

## measures

- **When:** any simulation.
- **Default:** choose the performance measures by what the simulation is to show ([purpose](design.md#purpose)) and
  by what the methods produce, measured against the true values of the data-generating process.
  - **Estimates of a parameter** (a coefficient, a smoothing parameter, an ARIMA coefficient, an effect): bias,
    empirical standard error and mean squared error, and, for intervals, coverage (Morris, White and Crowther 2019).
    The quantity estimated is stated first ([estimand](../inference/design.md#estimand)).
  - **Forecasts or predictions:** the measure for what the methods predict, from
    [prediction/evaluation](../prediction/evaluation.md): [mean-forecasts](../prediction/evaluation.md#mean-forecasts),
    [quantile-forecasts](../prediction/evaluation.md#quantile-forecasts),
    [prediction-intervals](../prediction/evaluation.md#prediction-intervals),
    [distribution-forecasts](../prediction/evaluation.md#distribution-forecasts) or
    [class-probabilities](../prediction/evaluation.md#class-probabilities). A study of a forecasting method may
    measure both its forecasts and its estimates of the parameters.
  - **Tests:** the rejection rate when the null hypothesis is true (the size) and when it is false (the power) (Morris,
    White and Crowther 2019).
  - **A simulation model:** the output variables named when the model was validated
    ([model-validation](design.md#model-validation)).
  - **Every simulation:** the number of failed repetitions of each method in each condition
    ([seeds-and-failures](design.md#seeds-and-failures)).
- **Why:** the measure follows from the question; changed after the results are seen, it can make a favoured method
  look best (Pawel, Kook and Reeve 2024). With a known truth, each method's performance is computed against the truth,
  not against a control method (Morris, White and Crowther 2019).
- **Avoid:** a measure chosen because a well-known study used it ([precedent](../prediction/evaluation.md#precedent)).
- **Record:** the performance measures, each tied to what the simulation is to show.
- **References:** Morris, White and Crowther 2019; Pawel, Kook and Reeve 2024.

## monte-carlo-error

- **When:** any performance measure estimated from repetitions.
- **Default:** report the Monte Carlo standard error with each estimated performance measure, and report no more
  digits than it supports (Morris, White and Crowther 2019; Koehler, Brown and Haneuse 2009).
- **Why:** the estimates of performance are themselves estimates, from a finite number of repetitions; without their
  error, a reader cannot tell a real difference from Monte Carlo noise (Koehler, Brown and Haneuse 2009; Pawel, Kook
  and Reeve 2024).
- **Avoid:** performance measures with no Monte Carlo standard error.
- **Record:** that the Monte Carlo standard error is reported with each performance measure.
- **References:** Morris, White and Crowther 2019; Koehler, Brown and Haneuse 2009; Pawel, Kook and Reeve 2024.

## no-tests

- **When:** methods or configurations of a system are compared by simulation.
- **Default:** do not decide whether methods differ by a hypothesis test, or by whether a confidence interval for
  their difference excludes zero. Fix in advance the size of difference that matters in practice, and judge each
  estimated difference against it. The Monte Carlo standard error ([monte-carlo-error](#monte-carlo-error)) is reported
  to show that the repetitions were enough to estimate a difference of that size, not to test it.
  - This holds for simulated series too: the tests in [many-series](../prediction/evaluation.md#many-series)
    (Friedman with Nemenyi, multiple comparisons with the best, Diebold–Mariano) are for real series and data sets, not
    for series a study generated.
- **Why:** a p-value in a simulation measures the number of repetitions, which the researcher sets, not whether the
  effect is real: with enough repetitions any difference is significant, and two different methods are known in
  advance not to perform identically, so the null hypothesis is false before the test is run (White et al. 2014). In
  very large samples, p-values go to zero for differences of no practical importance (Lin, Lucas and Shmueli 2013).
- **Avoid:**
  - "Significantly better" as a finding of a simulation.
  - Adding repetitions until a difference becomes significant.
- **Record:** the size of difference that matters in practice, for each key performance measure (asked of the person
  who supervises).
- **References:** White et al. 2014; Lin, Lucas and Shmueli 2013.

## reporting

- **When:** any simulation.
- **Default:** report every condition and every method planned, not a selection.
  - **A Monte Carlo study:** by aims, data-generating mechanisms, estimands, methods and performance measures (ADEMP)
    (Morris, White and Crowther 2019); the ADEMP-PreReg template serves both to fix the plan before the runs and to
    report it (Siepe et al. 2024).
  - **A simulation model:** by the STRESS checklist for discrete-event, agent-based and system-dynamics models, which
    asks for the purpose, the warm-up and how it was chosen, the initial conditions, the run length, the number of
    repetitions, the random-number generator, and how streams are assigned when common random numbers are used (Monks
    et al. 2019). An agent-based model is described by the ODD protocol (Grimm et al. 2020).
  - **Both:** the code, the seeds and the generator, so that every result can be produced again (Pawel, Kook and Reeve
    2024).
- **Why:** reporting only the conditions or methods where the favoured method does well makes any method look best
  (Pawel, Kook and Reeve 2024); a simulation cannot be checked or repeated unless its model, data and random numbers are
  described (Monks et al. 2019).
- **Avoid:** reporting a subset of the conditions or methods without saying which were left out and why.
- **Record:** the reporting standard followed (ADEMP, STRESS, ODD), and where the code and seeds are kept.
- **References:** Morris, White and Crowther 2019; Siepe et al. 2024; Monks et al. 2019; Grimm et al. 2020; Pawel,
  Kook and Reeve 2024.

## References

- Grimm, V., Railsback, S. F., Vincenot, C. E., Berger, U., Gallagher, C., DeAngelis, D. L., Edmonds, B., Ge, J.,
  Giske, J., Groeneveld, J., Johnston, A. S. A., Milles, A., Nabe-Nielsen, J., Polhill, J. G., Radchuk, V.,
  Rohwäder, M.-S., Stillman, R. A., Thiele, J. C., and Ayllón, D. (2020). The ODD protocol for describing agent-based
  and other simulation models: a second update to improve clarity, replication, and structural realism. *Journal of
  Artificial Societies and Social Simulation*, 23(2), 7. [doi:10.18564/jasss.4259](https://doi.org/10.18564/jasss.4259)
- Koehler, E., Brown, E., and Haneuse, S. J.-P. A. (2009). On the assessment of Monte Carlo error in simulation-based
  statistical analyses. *The American Statistician*, 63(2), 155–162.
  [doi:10.1198/tast.2009.0030](https://doi.org/10.1198/tast.2009.0030)
- Lin, M., Lucas, H. C., and Shmueli, G. (2013). Too big to fail: large samples and the p-value problem. *Information
  Systems Research*, 24(4), 906–917. [doi:10.1287/isre.2013.0480](https://doi.org/10.1287/isre.2013.0480)
- Monks, T., Currie, C. S. M., Onggo, B. S., Robinson, S., Kunc, M., and Taylor, S. J. E. (2019). Strengthening the
  reporting of empirical simulation studies: introducing the STRESS guidelines. *Journal of Simulation*, 13(1), 55–67.
  [doi:10.1080/17477778.2018.1442155](https://doi.org/10.1080/17477778.2018.1442155)
- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086)
- Pawel, S., Kook, L., and Reeve, K. (2024). Pitfalls and potentials in simulation studies: questionable research
  practices in comparative simulation studies allow for spurious claims of superiority of any method. *Biometrical
  Journal*, 66(1), 2200091. [doi:10.1002/bimj.202200091](https://doi.org/10.1002/bimj.202200091)
- Siepe, B. S., Bartoš, F., Morris, T. P., Boulesteix, A.-L., Heck, D. W., and Pawel, S. (2024). Simulation studies for
  methodological research in psychology: a standardized template for planning, preregistration, and reporting.
  *Psychological Methods*, advance online publication. [doi:10.1037/met0000695](https://doi.org/10.1037/met0000695)
- White, J. W., Rassweiler, A., Samhouri, J. F., Stier, A. C., and White, C. (2014). Ecologists should not use
  statistical significance tests to interpret simulation model results. *Oikos*, 123(4), 385–388.
  [doi:10.1111/j.1600-0706.2013.01073.x](https://doi.org/10.1111/j.1600-0706.2013.01073.x)

## Versions

- **0.1** (2026-12-20): first draft, for review by someone in the field.
