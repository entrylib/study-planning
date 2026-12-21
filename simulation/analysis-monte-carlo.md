# Simulation: analysis of a Monte Carlo study

Version 0.2 (draft, to be reviewed by someone who works in the field) · 2026-12-21

After the runs, for a Monte Carlo study of methods: which performance measures, and how their Monte Carlo errors are
computed. The entries shared with simulation models (precision, comparisons, interpretation, reporting) are in the
central guide, [analysis.md](analysis.md). The terms are defined in [design.md](design.md#terms) and
[design-monte-carlo.md](design-monte-carlo.md#terms); the routes are in [README.md](README.md).

## Principle

In a Monte Carlo study the truth is known, so each method is measured against it, not against another method (Morris,
White and Crowther 2019); and every performance measure is an estimate from a finite number of repetitions, whose own
error is computed and reported with it (Koehler, Brown and Haneuse 2009).

## measures

- **When:** any Monte Carlo study.
- **Default:** choose the performance measures by the [aims](design-monte-carlo.md#aims) and by what the methods
  produce, measured against the [true values](design-monte-carlo.md#true-values).
  - **Estimates of a parameter** (a coefficient, a smoothing parameter, an ARIMA coefficient, an effect): bias,
    empirical standard error and mean squared error; for intervals, coverage; for model-based standard errors, their
    average against the empirical standard error (Morris, White and Crowther 2019). State the estimand first
    ([estimand](../inference/design.md#estimand)).
  - **Forecasts or predictions:** the measure for what the methods predict, from
    [prediction/evaluation](../prediction/evaluation.md): [mean-forecasts](../prediction/evaluation.md#mean-forecasts),
    [median-forecasts](../prediction/evaluation.md#median-forecasts),
    [quantile-forecasts](../prediction/evaluation.md#quantile-forecasts),
    [prediction-intervals](../prediction/evaluation.md#prediction-intervals),
    [distribution-forecasts](../prediction/evaluation.md#distribution-forecasts) or
    [class-probabilities](../prediction/evaluation.md#class-probabilities); against the simulated values, and, where
    the aim is the accuracy of the forecast itself, against the true conditional mean or quantiles. A study of a
    forecasting method may measure both its forecasts and its estimates of the parameters.
  - **Tests:** the rejection rate when the null hypothesis is true (the size) and when it is false (the power) (Morris,
    White and Crowther 2019).
  - **Every study:** the number of failed repetitions of each method in each condition
    ([failures](design-monte-carlo.md#failures)).
- **Why:** the measures follow from the aims (Morris, White and Crowther 2019); changed after the results are seen,
  they can make a favoured method look best (Pawel, Kook and Reeve 2024). With a known truth, each method's performance
  is computed against the truth, not as a contrast with a control method (Morris, White and Crowther 2019).
- **Avoid:**
  - A measure chosen because a well-known study used it ([precedent](../prediction/evaluation.md#precedent)).
  - A measure changed after the results are seen (Pawel, Kook and Reeve 2024).
- **Record:** the performance measures, each tied to the aims.
- **References:** Morris, White and Crowther 2019; Pawel, Kook and Reeve 2024.

## monte-carlo-error

- **When:** reporting the performance measures of a Monte Carlo study (with
  [monte-carlo-error](analysis.md#monte-carlo-error) in the central guide).
- **Default:** compute the Monte Carlo standard error of each performance measure by its formula, with n the number of
  repetitions (Morris, White and Crowther 2019):
  - **Bias:** the empirical standard error of the estimates divided by √n.
  - **Coverage or rejection rate:** √(p(1 − p)/n), where p is the estimated coverage or rate.
  - **Empirical standard error:** the empirical standard error divided by √(2(n − 1)), which assumes the estimates are
    normally distributed.
  - **A difference between two methods applied to the same data sets:** the standard deviation of the differences
    within each repetition divided by √n, not a combination of the two methods' separate errors (Boos and Osborne 2015;
    Morris, White and Crowther 2019).
  - **Measures with no simple formula** (root mean squared error, ratios, relative measures, rankings): the delta
    method, or the jackknife or bootstrap over repetitions, resampling whole repetitions so that the methods stay paired
    (Koehler, Brown and Haneuse 2009; Boos and Osborne 2015).
  - R's rsimsum and simhelpers compute these errors ([Software](design-monte-carlo.md#software)).
- **Why:** each performance measure is an estimate from n repetitions (Koehler, Brown and Haneuse 2009). Estimates of
  methods applied to the same data sets are highly correlated, so the error of their difference is much smaller than
  the separate errors suggest (Boos and Osborne 2015).
- **Avoid:**
  - Comparing two methods by whether their separate intervals overlap.
- **Record:** the Monte Carlo standard error reported with each performance measure, and how it is computed for
  measures without a formula.
- **References:** Morris, White and Crowther 2019; Boos and Osborne 2015; Koehler, Brown and Haneuse 2009.

## References

- Boos, D. D., and Osborne, J. A. (2015). Assessing variability of complex descriptive statistics in Monte Carlo
  studies using resampling methods. *International Statistical Review*, 83(2), 228–238.
  [doi:10.1111/insr.12087](https://doi.org/10.1111/insr.12087)
- Koehler, E., Brown, E., and Haneuse, S. J.-P. A. (2009). On the assessment of Monte Carlo error in simulation-based
  statistical analyses. *The American Statistician*, 63(2), 155–162.
  [doi:10.1198/tast.2009.0030](https://doi.org/10.1198/tast.2009.0030)
- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086)
- Pawel, S., Kook, L., and Reeve, K. (2024). Pitfalls and potentials in simulation studies: questionable research
  practices in comparative simulation studies allow for spurious claims of superiority of any method. *Biometrical
  Journal*, 66(1), 2200091. [doi:10.1002/bimj.202200091](https://doi.org/10.1002/bimj.202200091)

## Versions

- **0.1** (2026-12-20): first draft, for review by someone in the field.
- **0.2** (2026-12-21): each *Avoid* is a list. No default changed.
