# Simulation: analysis

Version 0.2 (draft, to be reviewed by someone who works in the field) · 2026-12-21

After the runs: how the output is turned into estimates, how precise they are, how conditions are compared, what
the results can be said to show, and what is reported. This is the central guide, from the theory of simulation output
analysis; the measures and Monte Carlo errors that only a Monte Carlo study of methods needs are in
[analysis-monte-carlo.md](analysis-monte-carlo.md). The terms are defined in [design.md](design.md#terms); the routes
are in [README.md](README.md).

## Principle

A simulation's output is data, and the precision of what it estimates is set by the experimenter: more repetitions,
or longer runs, make any estimate as precise as one is willing to compute (Law 2015; Morris, White and Crowther 2019).
So the analysis estimates each performance measure with its precision, measured from independent repetitions; it
judges differences against the smallest difference that matters, fixed in advance, not by whether they are
statistically significant,
which only says how many repetitions were run (White et al. 2014); and it claims no more than the conditions run and
the model's domain of validity support (Sargent 2013).

## output-analysis

- **When:** a stochastic simulation model of a system.
- **Default:** estimate each performance measure from independent repetitions, by the method for the
  [run type](design.md#run-type) (Law 2015).
  - **Terminating:** take one value of the measure from each repetition (the average delay over a day), and estimate
    its mean by the mean over the repetitions, with a confidence interval from their variance (Law 2015).
  - **Steady-state:** replication/deletion: delete the warm-up from each repetition, take the mean of the rest, and
    proceed as for a terminating simulation (Law 2015). Or batch means: split one long run, after its warm-up, into
    batches long enough that their means are nearly uncorrelated, and treat the batch means as the independent values
    (Currie and Cheng 2016).
  - **Comparing conditions run with common random numbers:** take the difference between the conditions within each
    repetition, and estimate the mean difference and its variance from those differences (Currie and Cheng 2016).
  - **A deterministic model:** there is no sampling variation to estimate; report the output in each condition and the
    [sensitivity-analysis](design.md#sensitivity-analysis).
- **Why:** observations within one run are autocorrelated (Currie and Cheng 2016); computing a variance from them as if
  they were independent can underestimate it grossly, which is the first of the major pitfalls of output analysis (Law
  2015). Repetitions are independent, so the usual formulas apply to them (Law 2015).
- **Avoid:**
  - A standard error from the observations within one run.
  - A steady-state mean that includes the warm-up.
- **Record:** the method of output analysis (repetitions, replication/deletion, batch means) and the batch size where
  batch means are used.
- **References:** Law 2015; Currie and Cheng 2016.

## monte-carlo-error

- **When:** any performance measure estimated from repetitions.
- **Default:** report the precision of every estimated performance measure, as its Monte Carlo standard error or the
  half-width of its confidence interval, and report no more digits than it supports (Law 2015; Koehler, Brown and
  Haneuse 2009; Morris, White and Crowther 2019). The formulas for the measures of a Monte Carlo study are in
  [analysis-monte-carlo](analysis-monte-carlo.md#monte-carlo-error).
- **Why:** an estimate from a finite number of repetitions is itself uncertain; without its precision a reader cannot
  tell a difference from noise (Koehler, Brown and Haneuse 2009; Pawel, Kook and Reeve 2024). Failing to give the
  precision of simulation output is one of the major pitfalls of output analysis (Law 2015).
- **Avoid:**
  - Performance measures without their precision.
  - More digits than the precision supports.
- **Record:** that each performance measure is reported with its Monte Carlo standard error or confidence interval.
- **References:** Law 2015; Koehler, Brown and Haneuse 2009; Morris, White and Crowther 2019; Pawel, Kook and Reeve
  2024.

## no-tests

- **When:** conditions (system configurations, or methods) are compared by simulation, or a property of a method is
  to be shown.
- **Default:** do not decide whether conditions differ by a test of no difference, or by whether a confidence interval
  for their difference excludes zero. Fix in advance, for each key performance measure, the smallest difference that
  matters, and judge each estimated difference against it. The Monte Carlo interval shows whether the repetitions were
  enough to place the difference against the smallest difference that matters: wholly beyond it, wholly within it, or
  across it, in which case more repetitions are run by the rule in [repetitions](design.md#repetitions).
  - **Choosing the best of several system configurations:** a ranking-and-selection procedure, in which the smallest
    difference that matters (the indifference zone) is fixed in advance and the procedure chooses the number of
    repetitions to select the best with a stated probability (fixed precision), or spends a fixed number of repetitions
    as well as it can (fixed budget) (Hong, Fan and Luo 2021).
  - **A property of a method** (an interval keeps its coverage, an estimator is unbiased): fix a margin in advance (a
    coverage between 94% and 96% for a nominal 95%; a bias within a stated amount), and show that the estimate and its
    Monte Carlo interval lie inside it, not that a test of no difference fails to reject. With the 7,600 repetitions
    of the worked example in [repetitions](design-monte-carlo.md#repetitions) (standard error 0.25 points, half-width
    1.96 × 0.25 = 0.49 points), the interval lies inside 94–96% whenever the estimate is between 94.49% and 95.51%.
  - **An interval wholly inside the margin, or wholly within the smallest difference that matters,** is the interval
    form of the equivalence test of [no-difference](../inference/analysis.md#no-difference): the two one-sided tests
    (Lakens 2017), each at level α, both reject exactly when the 1 − 2α interval lies inside the margin, so a 95%
    interval inside it is the two one-sided tests at α = 0.025 each. The two guides agree: what this entry rules out is
    the test of no difference, not the equivalence test.
  - **Simulated series:** the tests in [many-series](../prediction/evaluation.md#many-series) (Friedman with Nemenyi,
    multiple comparisons with the best, Diebold–Mariano) are for real series and data sets, not for series a study
    generated.
  - **Exception:** validating a model against data from the real system is inference on real data, and there
    confidence intervals and tests are preferred where the data allow them (Sargent 2020).
- **Why:** in a simulation, a p-value is set by the number of repetitions, which can be made as large as one likes, so
  any difference becomes significant; and two different conditions are known in advance not to perform identically, so
  the null hypothesis is false before the test is run (White et al. 2014). The many runs a simulation allows increase
  the sensitivity of tests "possibly to the point of absurdity" (Lee et al. 2015). Simulation texts often compare
  configurations by a confidence interval for their difference (Currie and Cheng 2016); this guide uses that interval
  for the precision of the difference, and decides against the smallest difference that matters. Failing to reject a
  test of no difference is not evidence of no difference; an equivalence test, against bounds set by the smallest
  difference that matters, can reject the presence of a difference that large (Lakens 2017).
- **Avoid:**
  - "Significantly better" as a finding of a simulation.
  - Adding repetitions until a difference becomes significant.
- **Record:** the smallest difference that matters, for each key performance measure, and the margin for each property
  to be shown (asked of the person who supervises).
- **References:** Hong, Fan and Luo 2021; Lakens 2017; Sargent 2020; White et al. 2014; Lee et al. 2015; Currie and
  Cheng 2016.

## interpretation

- **When:** drawing conclusions from a simulation.
- **Default:** state each conclusion for the conditions it was shown in, and report results by condition. Say where
  each method or configuration does well and where it fails, rather than naming one winner over all conditions (Heinze
  et al. 2024; Strobl and Leisch 2024). A conclusion about a real system holds within the model's domain of validity
  ([model-validation](design.md#model-validation)) (Sargent 2013).
- **Why:** a simulation gives results only for the conditions it ran (Morris, White and Crowther 2019), and a model may
  be valid in one set of conditions and invalid in another (Sargent 2013). A study of established methods is most
  useful when it finds the settings where each is preferred and where it breaks down (Heinze et al. 2024); asking which
  single method is best over all data sets rests on assumptions that are not warranted (Strobl and Leisch 2024).
- **Avoid:**
  - Conclusions about conditions that were not run.
  - Averaging over conditions chosen by the study to name one best method.
- **Record:** the conditions each conclusion is stated for.
- **References:** Heinze et al. 2024; Strobl and Leisch 2024; Sargent 2013; Morris, White and Crowther 2019.

## reporting

- **When:** any simulation.
- **Default:** report every condition and every method planned, not a selection, and the code, the seeds and the
  generator, so that every result can be produced again (Pawel, Kook and Reeve 2024; Luijken et al. 2024).
  - **A simulation model:** by the STRESS checklist for discrete-event, agent-based and system-dynamics models, which
    asks for the purpose, the model's logic, its inputs, the initial conditions, the warm-up and how it was found, the
    run length, the number of repetitions, the random-number generator, and how streams are assigned when common random
    numbers are used (Monks et al. 2019). An agent-based model is described by the ODD protocol, which can serve for
    other simulation models too (Grimm et al. 2020).
  - **A Monte Carlo study:** by aims, data-generating mechanisms, estimands, methods and performance measures (ADEMP)
    (Morris, White and Crowther 2019), following the protocol ([protocol](design-monte-carlo.md#protocol)).
- **Why:** reporting only the conditions or methods where the favoured one does well makes any method look best
  (Pawel, Kook and Reeve 2024). Published simulation studies were often impossible to replicate for lack of
  information, and available code made replication much easier (Luijken et al. 2024); a simulation model cannot be
  reproduced unless its model, data and random numbers are described (Monks et al. 2019).
- **Avoid:**
  - Reporting a subset of the conditions or methods without saying which were left out and why.
- **Record:** the reporting standard followed (STRESS, ODD, ADEMP), and where the code and seeds are kept.
- **References:** Pawel, Kook and Reeve 2024; Luijken et al. 2024; Monks et al. 2019; Grimm et al. 2020; Morris, White
  and Crowther 2019.

## References

- Currie, C. S. M., and Cheng, R. C. H. (2016). A practical introduction to analysis of simulation output data. In
  *Proceedings of the 2016 Winter Simulation Conference*, 118–132. IEEE.
  [doi:10.1109/WSC.2016.7822084](https://doi.org/10.1109/WSC.2016.7822084)
- Grimm, V., Railsback, S. F., Vincenot, C. E., Berger, U., Gallagher, C., DeAngelis, D. L., Edmonds, B., Ge, J.,
  Giske, J., Groeneveld, J., Johnston, A. S. A., Milles, A., Nabe-Nielsen, J., Polhill, J. G., Radchuk, V.,
  Rohwäder, M.-S., Stillman, R. A., Thiele, J. C., and Ayllón, D. (2020). The ODD protocol for describing agent-based
  and other simulation models: a second update to improve clarity, replication, and structural realism. *Journal of
  Artificial Societies and Social Simulation*, 23(2), 7. [doi:10.18564/jasss.4259](https://doi.org/10.18564/jasss.4259)
- Heinze, G., Boulesteix, A.-L., Kammer, M., Morris, T. P., White, I. R., and the Simulation Panel of the STRATOS
  initiative (2024). Phases of methodological research in biostatistics: building the evidence base for new methods.
  *Biometrical Journal*, 66(1), 2200222. [doi:10.1002/bimj.202200222](https://doi.org/10.1002/bimj.202200222)
- Hong, L. J., Fan, W., and Luo, J. (2021). Review on ranking and selection: a new perspective. *Frontiers of
  Engineering Management*, 8(3), 321–343. [doi:10.1007/s42524-021-0152-6](https://doi.org/10.1007/s42524-021-0152-6)
- Koehler, E., Brown, E., and Haneuse, S. J.-P. A. (2009). On the assessment of Monte Carlo error in simulation-based
  statistical analyses. *The American Statistician*, 63(2), 155–162.
  [doi:10.1198/tast.2009.0030](https://doi.org/10.1198/tast.2009.0030)
- Lakens, D. (2017). Equivalence tests: a practical primer for t tests, correlations, and meta-analyses. *Social
  Psychological and Personality Science*, 8(4), 355–362. [doi:10.1177/1948550617697177](https://doi.org/10.1177/1948550617697177)
- Law, A. M. (2015). Statistical analysis of simulation output data: the practical state of the art. In *Proceedings
  of the 2015 Winter Simulation Conference*, 1810–1819. IEEE.
  [doi:10.1109/WSC.2015.7408297](https://doi.org/10.1109/WSC.2015.7408297)
- Lee, J.-S., Filatova, T., Ligmann-Zielinska, A., Hassani-Mahmooei, B., Stonedahl, F., Lorscheid, I., Voinov, A.,
  Polhill, G., Sun, Z., and Parker, D. C. (2015). The complexities of agent-based modeling output analysis. *Journal
  of Artificial Societies and Social Simulation*, 18(4), 4. [doi:10.18564/jasss.2897](https://doi.org/10.18564/jasss.2897)
- Luijken, K., Lohmann, A., Alter, U., Claramunt Gonzalez, J., Clouth, F. J., Fossum, J. L., Hesen, L., Huizing, A. H.
  J., Ketelaar, J., Montoya, A. K., Nab, L., Nijman, R. C. C., Penning de Vries, B. B. L., Tibbe, T. D., Wang, Y. A.,
  and Groenwold, R. H. H. (2024). Replicability of simulation studies for the investigation of statistical methods: the
  RepliSims project. *Royal Society Open Science*, 11(1), 231003. [doi:10.1098/rsos.231003](https://doi.org/10.1098/rsos.231003)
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
- Sargent, R. G. (2020). Verification and validation of simulation models: an advanced tutorial. In *Proceedings of
  the 2020 Winter Simulation Conference*, 16–29. IEEE. [doi:10.1109/WSC48552.2020.9384052](https://doi.org/10.1109/WSC48552.2020.9384052)
- Strobl, C., and Leisch, F. (2024). Against the "one method fits all data sets" philosophy for comparison studies in
  methodological research. *Biometrical Journal*, 66(1), 2200104. [doi:10.1002/bimj.202200104](https://doi.org/10.1002/bimj.202200104)
- White, J. W., Rassweiler, A., Samhouri, J. F., Stier, A. C., and White, C. (2014). Ecologists should not use
  statistical significance tests to interpret simulation model results. *Oikos*, 123(4), 385–388.
  [doi:10.1111/j.1600-0706.2013.01073.x](https://doi.org/10.1111/j.1600-0706.2013.01073.x)

## Versions

- **0.1** (2026-12-20): first draft, for review by someone in the field.
- **0.2** (2026-12-21): no-tests uses one term, the smallest difference that matters; says that an interval wholly
  inside the margin is the interval form of the equivalence test of
  [no-difference](../inference/analysis.md#no-difference) (Lakens 2017), and that what it rules out is the test of no
  difference; its coverage example agrees with the 7,600 repetitions of
  [repetitions](design-monte-carlo.md#repetitions). Each *Avoid* is a list.
