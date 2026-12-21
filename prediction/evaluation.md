# Prediction: evaluation

Version 0.9 (draft, to be reviewed by someone who works in the field) · 2026-12-21

What each kind of prediction is scored by: point forecasts, quantiles, intervals, whole predictive distributions and
class probabilities, of time series, of a regression's outcome or of a class. The routes for each kind of study are in
[README.md](README.md).

## Principle

A prediction targets something: the mean of the outcome, its median, a quantile, the probability of a class, or the
whole distribution. Evaluate it with a scoring function that is consistent for that target, one whose expected value
is best when the prediction equals it. A measure that is consistent for a different target rewards a different
prediction from the one the method was built to make, and the comparison then says more about the measure than about
the methods (Gneiting 2011; Kolassa 2020). So the first question of an evaluation is: **what does each compared
method predict?** The measures follow from the answer.

## mean-forecasts

- **When:** the methods give point forecasts of the mean. Check what each implementation returns: the point forecasts
  of ETS models are conditional means except, beyond one step ahead, with a multiplicative trend or seasonality
  (Hyndman and Khandakar 2008); forecasts made on a Box-Cox or log scale and back-transformed are medians unless they are bias-adjusted
  (Hyndman and Athanasopoulos 2018), as in TBATS or ARIMA on a transformed series; models trained on squared error give means.
- **Default:** squared-error measures: RMSE. Across series on different scales, a scaled version: RMSSE (the RMSE
  scaled by the one-step naive RMSE on the training set, as in the M5 competition; M5 guide 2020; Makridakis, Spiliotis and Assimakopoulos 2022a), or the RMSE relative to a
  benchmark method (see [aggregation](#aggregation)). For data without a time order, the scale is not a naive forecast's
  error (see [aggregation](#aggregation)).
- **Why:** squared error is consistent for the mean (Gneiting 2011).
- **Avoid:**
  - MAE and MASE as the main measure: they are consistent for the median and reward median forecasts
    (Gneiting 2011).
  - MAPE: it is consistent for the median of order −1, which lies below the median for positive outcomes, so it
    rewards forecasts that are too low (Gneiting 2011).
  - sMAPE: for the same outcome it penalises a forecast too low by a given amount, in the outcome's units, more
    heavily than one too high by the same amount, so for errors of equal size it rewards forecasts that are too high
    (Goodwin and Lawton 1999; Hyndman and Koehler 2006); over the
    outcome's distribution it rewards a weighted median of the outcome, which for positive outcomes with one peak lies
    close to the median (Svetunkov 2026a, entrylib:2026.000009@v7#C5; Svetunkov 2026b, entrylib:2026.000013@v7#C4),
    and it is
    undefined when actual and forecast are both zero.
- **Record:** what each method predicts (a mean, checked in its implementation), and the measure: RMSE, or RMSSE (or the RMSE relative to a benchmark) across series; how the errors are aggregated over horizons, origins and series, and in which order (asked of the person who
  supervises).
- **References:** Gneiting 2011; M5 guide 2020; Makridakis, Spiliotis and Assimakopoulos 2022a; Goodwin and Lawton 1999; Hyndman and Koehler 2006; Svetunkov 2026a; Svetunkov 2026b; Hyndman and Khandakar 2008; Hyndman and Athanasopoulos 2018.

## median-forecasts

- **When:** the methods give point forecasts of the median (including back-transformed forecasts without bias
  adjustment), or the study's question is about typical errors with equal weight for over- and under-forecasting.
- **Default:** absolute-error measures: MAE. Across series on different scales: MASE (Hyndman and Koehler 2006).
- **Why:** absolute error is consistent for the median (Gneiting 2011).
- **Avoid:**
  - With intermittent data (many zeros), the median can be zero, and absolute-error measures then reward a forecast
    of zero for every period (Kolassa 2016); the M5 competition chose a squared-error measure for this reason
    (Makridakis, Spiliotis and Assimakopoulos 2022a). Evaluate the mean or the whole distribution as well.
- **Record:** what each method predicts (a median), and the measure: MAE, or MASE across series.
- **References:** Gneiting 2011; Hyndman and Koehler 2006; Kolassa 2016; Makridakis, Spiliotis and Assimakopoulos 2022a.

## quantile-forecasts

- **When:** the methods give quantiles (a 90% quantile for a safety stock, several quantiles of a distribution).
- **Default:** the pinball (quantile) loss at each quantile's level, averaged over the levels when there are several.
  Across series on different scales, the scaled pinball loss: each series' pinball loss divided by the mean
  absolute error of its one-step naive forecast on the training set, as in the M5 uncertainty competition (M5 guide 2020; Makridakis et al. 2022b), then
  averaged over the series (see [aggregation](#aggregation)).
- **Why:** the pinball loss at level τ is consistent for the τ-quantile (Gneiting 2011), and its sum over several
  levels is a proper scoring rule for the quantiles at those levels together (Gneiting and Raftery 2007, section 6.1).
- **Avoid:**
  - A measure of point accuracy (MAE, RMSE) for quantiles: it is not consistent for the quantile at any level other than
    the median.
  - Quantile losses at different levels added across series on different scales without scaling them.
- **Record:** the quantile levels, and the measure: the pinball loss, or the scaled pinball loss across series.
- **References:** Gneiting 2011; Gneiting and Raftery 2007; M5 guide 2020; Makridakis et al. 2022b.

## prediction-intervals

- **When:** the methods give prediction intervals.
- **Default:** coverage (the share of outcomes inside the interval, against its nominal level), reported with the
  interval score, which adds the interval's width and a penalty for each miss. Across series on different scales, a
  scaled interval score: each series' interval score scaled by a quantity of that series, then averaged over the series,
  as the mean scaled interval score (MSIS) of the M4 competition does (Makridakis, Spiliotis and Assimakopoulos 2020; see [aggregation](#aggregation)).
- **Why:** coverage alone says nothing about width: intervals that are sharp and intervals that are needlessly wide
  can reach the same coverage. The interval score is a proper scoring rule for central intervals (Gneiting and Raftery 2007).
- **Avoid:**
  - Coverage alone: wide intervals reach their nominal level without being useful.
  - Width alone, or coverage and width reported apart with no rule for weighing them.
- **Record:** the nominal levels, and the measures: coverage with the interval score, or the scaled interval score (MSIS) across series.
- **References:** Gneiting and Raftery 2007; Makridakis, Spiliotis and Assimakopoulos 2020.

## distribution-forecasts

- **When:** the methods give whole predictive distributions (or many quantiles of one).
- **Default:** a proper scoring rule: CRPS, or the log score. Check calibration (the probability integral transform,
  or coverage at several levels) and report sharpness.
  - **Which rule** (asked of the person who supervises): the literature makes neither the default, and the choice
    among proper scoring rules is an open question (Machete 2013; Krüger et al. 2021). Their properties decide it,
    with what the forecasts are used for. The log score needs a predictive density (or, for counts, a probability) at
    the outcome, so it cannot score forecasts given as samples or quantiles without one, and it penalises outcomes the
    forecast gave low probability so harshly that it is highly sensitive to extreme cases; the CRPS needs no density,
    is in the outcome's units, and is less sensitive to extreme cases (Gneiting and Raftery 2007, sections 4.2 and
    8.2). Where a single badly missed outcome is very costly, the log score may fit better (Bracher et al. 2021).
  - **Across series on different scales:** scale the scores first, as [aggregation](#aggregation) says.
- **Why:** proper scoring rules are best in expectation for the true distribution; calibration and sharpness say how
  a forecast fails (Gneiting and Raftery 2007; Gneiting, Balabdaoui and Raftery 2007). For counts, see how the scoring
  rules behave on count distributions (Kolassa 2016). The CRPS reduces to the absolute error for a point forecast, so
  it scales as the absolute error does (Gneiting and Raftery 2007, section 4.2). A CRPS divided by a benchmark's CRPS on the same outcomes is a skill score, and skill scores are in
  general improper even when the score they are built from is proper (Gneiting and Raftery 2007, section 2.3);
  dividing by a quantity from the training set keeps the rule proper.
- **Avoid:**
  - Averaging CRPS over series on different scales unscaled, or reading its distribution over them: the series with
    the largest values dominate (see [aggregation](#aggregation)).
- **Record:** the scoring rule (CRPS or the log score) and why, how calibration is checked, and, across series, how
  the scores are scaled ([aggregation](#aggregation)).
- **References:** Gneiting and Raftery 2007; Gneiting, Balabdaoui and Raftery 2007; Kolassa 2016; Machete 2013; Krüger
  et al. 2021; Bracher et al. 2021.

## class-probabilities

- **When:** classifiers: those that give probabilities of classes, and (by the exception) those that give labels only.
- **Default:** a proper scoring rule: log loss, or the Brier score. Report calibration (a reliability diagram).
  - **Exception:** a classifier that returns labels only. A label is a decision, so score it by what its errors cost:
    the mean cost over the cases, from a cost for each kind of error (asked of the person who supervises); with equal
    costs, the error rate. Where the method can be
    made to give probabilities, score those instead (Ferrer 2022).
- **Why:** proper scoring rules reward the true probabilities (Brier 1950; Gneiting and Raftery 2007). Labels carry no
  probabilities to score: for decisions, the expected cost is the measure to prefer, its costs set with those who know
  the application, and the error rate is its case with equal costs (Ferrer 2022).
- **Avoid:**
  - Accuracy, unless the predictions are labels, the costs of errors are equal and the classes balanced.
  - AUC, which measures how well cases are ranked, not whether the probabilities are right; it also weighs the costs
    of errors differently for different classifiers (Hand 2009). With rare classes, the precision-recall curve can say
    more than the ROC curve (Saito and Rehmsmeier 2015).
- **Record:** the scoring rule (log loss or the Brier score) and how calibration is shown; for labels, the cost of
  each kind of error (asked of the person who supervises).
- **References:** Brier 1950; Gneiting and Raftery 2007; Hand 2009; Saito and Rehmsmeier 2015; Ferrer 2022.

## same-target

- **When:** the compared methods predict different things (one the mean, another the median).
- **Default:** evaluate each against the target it predicts, or make them predict the same target before comparing.
  Say in the claim which target the comparison is about.
- **Why:** different error measures are minimised by different summaries of the same predictive distribution, so a
  single measure favours the methods that target what it is consistent for (Kolassa 2020; Gneiting 2011).
- **Avoid:**
  - One measure for methods that predict different targets (a mean forecast and a median forecast scored by MAE), with
    the result read as one method being more accurate.
- **Record:** the target of each method, and the target the comparison is about.
- **References:** Gneiting 2011; Kolassa 2020.

## aggregation

- **When:** the errors or scores of any measure (of points, quantiles, intervals or whole distributions: RMSE, MAE,
  the pinball loss, the interval score, CRPS) are compared over several series or data sets on different scales:
  aggregated (a mean, a median), or read as a distribution over the series (quartiles, boxplots, ranks of sizes).
- **Default:** scale each series' errors before aggregating them or reading their distribution over the series:
  divide them by a quantity of that series taken from its training set, which does not depend on the compared
  forecasts. Keep the measure that fits what the forecasts target, scaled: RMSSE for means, MASE for medians, the
  scaled pinball loss for quantiles, a scaled interval score (MSIS) for intervals, as the M4 and M5 competitions
  scaled them (Makridakis, Spiliotis and Assimakopoulos 2020; Makridakis, Spiliotis and Assimakopoulos 2022a;
  Makridakis et al. 2022b); for CRPS, which is in the outcome's units as an absolute error is (Gneiting and Raftery
  2007), a quantity in the same units. The quantity:
  - for time series, the error of a naive forecast on the training set: of the one-step naive forecast, its RMSE for
    RMSSE and its mean absolute error for MASE and the scaled pinball loss, as the M5 competitors' guide defines them;
    for MSIS, the quantity the M4 competition defined;
  - for data without a time order (a regression compared over several data sets), no scale is established. Scales in
    use include the error of predicting the mean, from the training set or the test set (as R² does), and ranks of the
    methods within each data set. The scale is asked of the person who supervises, and must not depend on the
    compared forecasts.
  - **The log score:** rescaling a series' outcomes by a factor c shifts every method's log score on that series by
    the same log c: the differences between methods on a series do not depend on its scale, but the scores themselves
    do, so compare methods by their differences per series, or shift the scores to a common scale before reading
    them over the series.
  - **Relative to a benchmark:** where errors are instead divided by a benchmark method's error on the same test data,
    one ratio per series, summarise the ratios over the series by several statistics together: their mean, median,
    first and third quartiles. Their geometric mean may be reported beside these, but is not the main summary.
- **Why:** scale-dependent measures should not be compared across data sets on different scales, and scaled errors
  make series comparable (Hyndman and Koehler 2006). A scaled measure "can be effectively used to compare forecasts across series with
  different scales" (M5 guide 2020). Dividing by a quantity that does not depend on the forecasts keeps the measure's
  target. The naive forecast's error measures how much a series changes from one period to the next, which has no
  meaning without a time order. Ratios to a benchmark are less safe. No one summary of them is enough:
  their mean is asymmetric (a method twice as bad on one series and twice as good on another averages 1.25, not 1,
  which favours the benchmark) and is moved by a few extreme ratios, while the median and the quartiles show where
  most series lie and how widely they spread, as for any measure over many series (see
  [many-series](#many-series)); the geometric mean treats a ratio r and 1/r alike, but is one number, and is undefined
  when a ratio is zero. A ratio breaks when the benchmark's error on a series is close to zero, as it can be on short
  or intermittent series (Hewamalage, Ackermann and Bergmeir 2023); and a score divided by a benchmark's score on the same outcomes is a skill
  score, in general improper (Gneiting and Raftery 2007, section 2.3).
- **Avoid:**
  - Summing or averaging RMSE, MAE, pinball losses, interval scores or CRPS over series as they are, or reading their
    distribution over the series unscaled: the series with the largest values dominate the result (Hyndman and
    Koehler 2006; Athanasopoulos and Kourentzes 2023).
  - One summary of ratios to a benchmark alone, the mean or the geometric mean: report the mean, median and
    quartiles together.
  - A naive forecast's error as the scale for data without a time order.
- **Record:** the quantity each series' errors are scaled by; for ratios, the benchmark and the statistics reported
  (mean, median, quartiles, and the geometric mean if it is reported too).
- **References:** Hyndman and Koehler 2006; Athanasopoulos and Kourentzes 2023; M5 guide 2020; Makridakis, Spiliotis
  and Assimakopoulos 2022a; Makridakis et al. 2022b; Makridakis, Spiliotis and Assimakopoulos 2020; Hewamalage,
  Ackermann and Bergmeir 2023; Gneiting and Raftery 2007.

## many-series

- **When:** methods are compared over many series or data sets.
- **Default:** summarise each method's accuracy over the series by aggregates of a scaled measure (see
  [aggregation](#aggregation)): its mean, together with its median and quartiles. To tell whether methods whose
  aggregates are close differ significantly, test their ranks on each series: a Friedman test with Nemenyi post-hoc
  comparisons (Demšar 2006), or multiple comparisons with the best (MCB), as in the statistical analysis of the M3
  competition (Koning et al. 2005). Implementations: in R, tsutils (`nemenyi()`) and greybox (`rmcb()`); in Python, greybox (`rmcb()`), scikit-posthocs
  (`posthoc_nemenyi_friedman()`; Terpilowski 2019) and autorank (Herbold 2020).
  - **Multiple comparisons:** the Nemenyi or MCB comparison already is the correction for comparing many methods at
    once that [multiple-tests](../inference/analysis.md#multiple-tests) asks for (Demšar 2006; Koning et al. 2005); do
    not correct its pairs again.
    Other tests in the study are corrected as that entry says.
  - **Size of the differences:** report the differences between methods' scaled measures with their intervals, as
    [effect-sizes](../inference/analysis.md#effect-sizes) says, beside the rank test: the test says whether methods
    differ, not by how much.
  - **Exception:** two methods on one long series: the Diebold–Mariano test (Diebold and Mariano 1995). For forecasts
    more than one step ahead (h > 1), the loss differences are autocorrelated, and the test's variance is the long-run
    variance, from their autocovariances up to lag h − 1 (Diebold and Mariano 1995); on series of moderate length, use
    the small-sample modification of the test (Harvey, Leybourne and Newbold 1997).
- **Why:** a mean over many series is sensitive to a few outlying ones (Demšar 2006), and the median and quartiles show what
  it hides. When methods perform very similarly, their aggregates cannot say whether the difference is more than
  chance; rank-based tests can, and they do not assume the errors are comparable across series (Demšar 2006). Their
  limits: they ignore the size of the differences (a method ahead by 0.01 ranks as one ahead by 100), and, like any
  test, they find a difference between any two methods given enough series (Svetunkov 2023, section 2.5); and
  Nemenyi's verdict on a pair of methods depends on which other methods are in the comparison, because it compares
  mean ranks over all of them (Benavoli, Corani and Mangili 2016). Where one pair matters, a test on that pair alone
  (the Wilcoxon signed-rank test) does not have this dependence (Benavoli, Corani and Mangili 2016).
- **Avoid:**
  - A rank test's significance as the finding without the size of the differences.
  - Reading a Nemenyi verdict on a pair as fixed: it can change when methods are added to or dropped from the pool.
- **Record:** the aggregates reported (mean, median, quartiles), the test (Friedman with Nemenyi, MCB or Diebold–Mariano) and its significance level (asked of the person who supervises; see significance-level in inference/analysis.md); the methods in the pool; the differences reported with their intervals.
- **References:** Demšar 2006; Koning et al. 2005; Diebold and Mariano 1995; Harvey, Leybourne and Newbold 1997;
  Terpilowski 2019; Herbold 2020; Svetunkov 2023; Benavoli, Corani and Mangili 2016.

## precedent

- **When:** a measure is proposed because a competition or a well-known study used it ("the M4 used sMAPE and MASE").
- **Default:** decide by what the compared methods predict (the entries above). Use the precedent's measure as well
  only to compare with its published results, and say so.
- **Why:** a precedent says what others did, not why it fits this study; the measure has to be consistent for what
  the methods predict (Gneiting 2011; Kolassa 2020).
- **Avoid:**
  - A measure chosen only because a competition or a well-known study used it.
  - A precedent's measure reported as the study's own evaluation when it is not consistent for what the methods predict.
- **Record:** the precedent's measure only if it is reported to compare with published results, and say so.
- **References:** Gneiting 2011; Kolassa 2020.

## References

- Athanasopoulos, G., and Kourentzes, N. (2023). On the evaluation of hierarchical forecasts. *International Journal
  of Forecasting*, 39(4), 1502–1511. [doi:10.1016/j.ijforecast.2022.08.003](https://doi.org/10.1016/j.ijforecast.2022.08.003)
- Benavoli, A., Corani, G., and Mangili, F. (2016). Should we really use post-hoc tests based on mean-ranks? *Journal
  of Machine Learning Research*, 17(5), 1–10. <https://jmlr.org/papers/v17/benavoli16a.html>
- Bracher, J., Ray, E. L., Gneiting, T., and Reich, N. G. (2021). Evaluating epidemic forecasts in an interval format.
  *PLOS Computational Biology*, 17(2), e1008618. [doi:10.1371/journal.pcbi.1008618](https://doi.org/10.1371/journal.pcbi.1008618)
- Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review*, 78(1),
  1–3. [doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281950%29078%3C0001:VOFEIT%3E2.0.CO;2)
- Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning
  Research*, 7, 1–30. <https://jmlr.org/papers/v7/demsar06a.html>
- Diebold, F. X., and Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business and Economic
  Statistics*, 13(3), 253–263. [doi:10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599)
- Ferrer, L. (2022). Analysis and comparison of classification metrics. arXiv:2209.05355.
  <https://arxiv.org/abs/2209.05355>
- Gneiting, T., Balabdaoui, F., and Raftery, A. E. (2007). Probabilistic forecasts, calibration and sharpness.
  *Journal of the Royal Statistical Society B*, 69(2), 243–268. [doi:10.1111/j.1467-9868.2007.00587.x](https://doi.org/10.1111/j.1467-9868.2007.00587.x)
- Gneiting, T., and Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the
  American Statistical Association*, 102(477), 359–378. [doi:10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437)
- Gneiting, T. (2011). Making and evaluating point forecasts. *Journal of the American Statistical Association*,
  106(494), 746–762. [doi:10.1198/jasa.2011.r10138](https://doi.org/10.1198/jasa.2011.r10138)
- Goodwin, P., and Lawton, R. (1999). On the asymmetry of the symmetric MAPE. *International Journal of
  Forecasting*, 15(4), 405–408. [doi:10.1016/S0169-2070(99)00007-2](https://doi.org/10.1016/S0169-2070%2899%2900007-2)
- Hand, D. J. (2009). Measuring classifier performance: a coherent alternative to the area under the ROC curve.
  *Machine Learning*, 77(1), 103–123. [doi:10.1007/s10994-009-5119-5](https://doi.org/10.1007/s10994-009-5119-5)
- Harvey, D., Leybourne, S., and Newbold, P. (1997). Testing the equality of prediction mean squared errors.
  *International Journal of Forecasting*, 13(2), 281–291. [doi:10.1016/S0169-2070(96)00719-4](https://doi.org/10.1016/S0169-2070%2896%2900719-4)
- Herbold, S. (2020). Autorank: a Python package for automated ranking of classifiers. *Journal of Open Source
  Software*, 5(48), 2173. [doi:10.21105/joss.02173](https://doi.org/10.21105/joss.02173)
- Hewamalage, H., Ackermann, K., and Bergmeir, C. (2023). Forecast evaluation for data scientists: common pitfalls
  and best practices. *Data Mining and Knowledge Discovery*, 37, 788–832. [doi:10.1007/s10618-022-00894-5](https://doi.org/10.1007/s10618-022-00894-5)
- Hyndman, R. J., and Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal
  of Forecasting*, 22(4), 679–688. [doi:10.1016/j.ijforecast.2006.03.001](https://doi.org/10.1016/j.ijforecast.2006.03.001)
- Hyndman, R. J., and Khandakar, Y. (2008). Automatic time series forecasting: the forecast package for R. *Journal of
  Statistical Software*, 27(3), 1–22. [doi:10.18637/jss.v027.i03](https://doi.org/10.18637/jss.v027.i03)
- Hyndman, R. J., and Athanasopoulos, G. (2018). *Forecasting: principles and practice* (2nd ed.), section 3.2,
  Transformations and adjustments. OTexts. <https://otexts.com/fpp2/transformations.html>
- Kolassa, S. (2016). Evaluating predictive count data distributions in retail sales forecasting. *International
  Journal of Forecasting*, 32(3), 788–803. [doi:10.1016/j.ijforecast.2015.12.004](https://doi.org/10.1016/j.ijforecast.2015.12.004)
- Kolassa, S. (2020). Why the "best" point forecast depends on the error or accuracy measure. *International Journal
  of Forecasting*, 36(1), 208–211. [doi:10.1016/j.ijforecast.2019.02.017](https://doi.org/10.1016/j.ijforecast.2019.02.017)
- Koning, A. J., Franses, P. H., Hibon, M., and Stekler, H. O. (2005). The M3 competition: statistical tests of the
  results. *International Journal of Forecasting*, 21(3), 397–409. [doi:10.1016/j.ijforecast.2004.10.003](https://doi.org/10.1016/j.ijforecast.2004.10.003)
- Krüger, F., Lerch, S., Thorarinsdottir, T., and Gneiting, T. (2021). Predictive inference based on Markov chain
  Monte Carlo output. *International Statistical Review*, 89(2), 274–301. [doi:10.1111/insr.12405](https://doi.org/10.1111/insr.12405)
- M5 guide (2020). M Open Forecasting Center, *The M5 competition: competitors' guide*.
  <https://github.com/Mcompetitions/M5-methods/blob/master/M5-Competitors-Guide.pdf>
- Machete, R. L. (2013). Contrasting probabilistic scoring rules. *Journal of Statistical Planning and Inference*,
  143(10), 1781–1790. [doi:10.1016/j.jspi.2013.05.012](https://doi.org/10.1016/j.jspi.2013.05.012)
- Makridakis, S., Spiliotis, E., and Assimakopoulos, V. (2020). The M4 Competition: 100,000 time series and 61
  forecasting methods. *International Journal of Forecasting*, 36(1), 54–74. [doi:10.1016/j.ijforecast.2019.04.014](https://doi.org/10.1016/j.ijforecast.2019.04.014)
- Makridakis, S., Spiliotis, E., and Assimakopoulos, V. (2022a). M5 accuracy competition: results, findings, and
  conclusions. *International Journal of Forecasting*, 38(4), 1346–1364. [doi:10.1016/j.ijforecast.2021.11.013](https://doi.org/10.1016/j.ijforecast.2021.11.013)
- Makridakis, S., Spiliotis, E., Assimakopoulos, V., Chen, Z., Gaba, A., Tsetlin, I., and Winkler, R. L. (2022b). The M5
  uncertainty competition: results, findings and conclusions. *International Journal of Forecasting*, 38(4),
  1365–1385. [doi:10.1016/j.ijforecast.2021.10.009](https://doi.org/10.1016/j.ijforecast.2021.10.009)
- Saito, T., and Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when
  evaluating binary classifiers on imbalanced datasets. *PLoS ONE*, 10(3), e0118432.
  [doi:10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432)
- Svetunkov, I. (2023). *Forecasting and Analytics with the Augmented Dynamic Adaptive Model (ADAM)*, section 2.5,
  Statistical comparison of forecasts. Chapman and Hall/CRC. [doi:10.1201/9781003452652](https://doi.org/10.1201/9781003452652);
  online: <https://openforecast.org/adam/statisticalTests.html>
- Svetunkov, I. (2026a). Which forecast does each error measure reward? A simulation study of the functionals
  targeted by RMSE, MAE, MAPE and sMAPE, version 7. *EntryLib*. [entrylib:2026.000009@v7](https://entrylib.org/p/2026.000009@v7)
- Svetunkov, I. (2026b). What does sMAPE reward? An analytical and simulation study, version 7. *EntryLib*.
  [entrylib:2026.000013@v7](https://entrylib.org/p/2026.000013@v7)
- Terpilowski, M. A. (2019). scikit-posthocs: pairwise multiple comparison tests in Python. *Journal of Open Source
  Software*, 4(36), 1169. [doi:10.21105/joss.01169](https://doi.org/10.21105/joss.01169)

## Versions

- **0.1** (2026-11-13): first draft, for review by someone in the field.
- **0.2** (2026-11-13): each citation checked against the paper. MAPE's bias rests on Gneiting 2011 (Hyndman and
  Koehler 2006 state its direction the other way, which Hyndman later corrected); mean forecasts say which models'
  point forecasts are medians (multiplicative ETS beyond one step, back-transformed forecasts as in TBATS); the M5
  papers are cited where their measures are named; the interval, AUC, precision-recall and many-series wording
  follows what the papers say.
- **0.3** (2026-11-13): sMAPE rewards forecasts that are too high (Hyndman and Koehler 2006); a new entry,
  aggregation: scale each series' errors before averaging over series on different scales, never sum them unscaled.
- **0.4** (2026-11-13): errors of series on different scales are scaled per series before they are averaged, for
  quantiles and intervals too (the scaled pinball loss of the M5 competitors' guide; the scaled interval score of the
  M4 competition); many series: aggregates of a scaled measure (mean, median and quartiles) summarise accuracy, and
  rank tests tell whether methods that perform similarly differ. The M4 paper was checked by its record and by
  others' accounts of it only: its full text could not be reached.
- **0.5** (2026-12-02): sMAPE is still to be avoided, said more precisely: it rewards forecasts that are too high for
  errors of equal size in the outcome's units, while over the outcome's distribution it rewards a weighted median,
  close to the median for positive outcomes with one peak (Svetunkov 2026a, 2026b). Each entry's *Avoid* is a list,
  one item per measure or practice.
- **0.6** (2026-12-02): moved to prediction/evaluation.md, unchanged; prediction/README.md routes each kind of study to its entries.
- **0.7** (2026-12-02): many-series names implementations of the rank tests (tsutils, greybox, scikit-posthocs,
  autorank).
- **0.8** (2026-12-02): each entry ends with *Record*, the choices a plan records (those asked of the person who
  supervises marked so); citations in the text are by author and year, the links only under *References*; exceptions to
  a default are a sub-item of it. No default changed.
- **0.9** (2026-12-21): after a review. Changed defaults: aggregation leaves the scale of data without a time order to
  the person (no scale is established; not a naive forecast's error), and summarises ratios to a benchmark by their
  mean, median and quartiles together, the geometric mean being at most one more summary beside them;
  distribution-forecasts leaves the choice between CRPS and the log score to the person, with their properties, and
  aggregation applies to every measure, CRPS included: scaled before it is aggregated or its distribution over the
  series is read; class-probabilities scores labels by the cost of their errors; many-series reports the size of
  differences beside rank tests, notes that Nemenyi's verdict on a pair depends on the pool (Benavoli, Corani and
  Mangili 2016) and that Nemenyi and MCB already correct for multiple comparisons, and gives Diebold–Mariano the
  long-run variance for h > 1 and the small-sample modification (Harvey, Leybourne and Newbold 1997). Other changes:
  EntryLib citations name their version and claim; each entry's *References* lists only works its text cites.