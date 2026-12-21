# Prediction: designing a forecasting experiment

Version 0.2 (draft, to be reviewed by someone who works in the field) · 2026-12-21

The choices made before any forecast is scored, in a study that produces and compares forecasts of time series: what
is forecast and for which decision, how the data are split, from which origins and over which horizons the forecasts
are made, against which benchmarks, on which series, and how methods are tuned and run. What the forecasts are scored
by is in [evaluation.md](evaluation.md); the routes for each kind of study are in [README.md](README.md).

Terms, used with one meaning each: the **test set** is the data held back for the final evaluation; the **training
set** is everything before it. An **origin** is the last observation a forecast may use; the **forecast window** is
the h observations after it, for a horizon h. A **rolling origin** moves the origin forward through the test set. A
**benchmark** is a simple or standard method that every proposed method is compared with, because a new method is
worth its cost only if it beats it (the guide for other predictions, [design-machine-learning.md](design-machine-learning.md),
uses the term with this meaning). A **global model** is one model trained on many series together; a **local model** is
fitted to each series on its own.

## Principle

A forecasting experiment reproduces, as closely as it can, the conditions in which the forecasts will be used: each
forecast is made at an origin from the data up to it, for the horizons the decision needs, and is judged on data the
methods never saw (Svetunkov 2023, chapter 2; Hyndman and Athanasopoulos 2021, section 5.8). Every choice that can
favour one method (the series, the split, the measure, the tuning, the seeds, the significance level) is fixed before
the results are seen.

## decision

- **When:** any forecasting study. This is the first choice: the others follow from it.
- **Default:** start from the decision the forecasts serve. Say what is forecast (the variable, its level of
  aggregation and its frequency), for which horizons, what kind of forecast the decision needs (a mean, a quantile such
  as the level of a safety stock, a whole distribution), and what an error costs. These fix the horizon (see
  [horizon](#horizon)) and the measure (see [measures](#measures)). Where the decision's own outcome can be computed
  (inventory cost, service level, profit), report it beside the accuracy measures.
  - **Exception:** a pure forecasting experiment, which compares methods in general with no decision behind it. It
    says so, and takes its settings from an established competition (see [horizon](#horizon), [datasets](#datasets)).
- **Why:** forecasts are made to help decisions, so "the correct way to evaluate forecasts is to consider and compare
  the realized values of different decisions made from using alternative sets of forecasts" (Granger and Pesaran
  2000); the decision maker's preferences and constraints define the loss by which forecasts are judged (Granger and
  Machina 2006). A method that is more accurate by a standard measure need not give better stock control, so a
  forecast that feeds an inventory system is evaluated by its consequences for it as well (Syntetos, Nikolopoulos and
  Boylan 2010). A point forecast can be judged only by a scoring function specified in advance (Gneiting 2011).
- **Avoid:**
  - A measure chosen before saying what the forecasts are for.
  - Reading a gain in accuracy as a gain for the decision, when the decision's own outcome could be computed and is not.
- **Record:** the decision (or that the study is a pure forecasting experiment), the variable, its level and
  frequency, the kind of forecast the decision needs, and any decision outcome reported (all asked of the person who
  supervises).
- **References:** Granger and Pesaran 2000; Granger and Machina 2006; Syntetos, Nikolopoulos and Boylan 2010; Gneiting
  2011.

## test-set

- **When:** any forecasting study, as the first step of the work, before any model is fitted, explored or tuned.
- **Default:** split each series into a training set and a test set before anything else, and do not look at the
  test set until the final evaluation. The person who supervises sets the horizon h and the number of origins k, s
  observations apart (see [horizon](#horizon), [rolling-origin](#rolling-origin)); the agent sizes the test set from
  them: h + (k − 1) × s observations, at least h. For example, monthly data with h = 18 and 12 origins one month
  apart: 18 + 11 × 1 = 29 observations in the test set.
  - **No leakage:** nothing from the test set reaches a model. Scaling, transformations, outlier treatment,
    imputation, feature selection and the choice of model use the training set only, and at each origin only the data
    up to it. Explanatory variables enter with the values known at the origin (their forecasts), unless they are truly
    known in advance (calendar effects), and the study says which. A model trained across series is split by date:
    see [global-models](#global-models).
  - **Exception:** data sets of established competitions come with the split done and their test sets kept apart; use
    that split as it is (M4 repository 2018). The competition's split also overrides [rolling-origin](#rolling-origin):
    where its test set is h observations long, as in M4, each series has one origin, and the number of series supplies
    the errors.
- **Why:** how well a method forecasts can be known only from data that were not used to fit it (Hyndman and
  Athanasopoulos 2021, section 5.8). Leakage, information about the target that would not be available when
  forecasting, makes a method look better than it is (Kaufman et al. 2012); flawed evaluation practices lead to
  spurious conclusions about which methods are competitive (Hewamalage, Ackermann and Bergmeir 2023).
- **Avoid:**
  - A test set sized as a fixed share of the data (80/20, 70/30): any such share is arbitrary. The horizon and the
    origins size it.
  - A test set shorter than the longest horizon (Hyndman and Athanasopoulos 2021, section 5.8).
- **Record:** the length of the test set and how it follows from h, k and s (or the competition's split); which
  explanatory variables are known in advance and which are forecast.
- **References:** Hyndman and Athanasopoulos 2021; Kaufman et al. 2012; Hewamalage, Ackermann and Bergmeir 2023; M4
  repository 2018.

## rolling-origin

- **When:** forecasts are evaluated on a test set.
- **Default:** use a rolling origin, also called time series cross-validation (Tashman 2000; Hyndman and
  Athanasopoulos 2021, section 5.10): forecast from k origins, moving the origin forward by s observations each time,
  and evaluate over all of them. Use one setting for every method, and say which:
  - the number of origins k and the step s (asked of the person who supervises, as is how many errors are enough).
    Count the errors k gives at each horizon that is reported, over the origins and the series (k × the number of
    series), and say that number: the more errors, the more reliably the measure ranks the methods (see *Why*), and
    the data may allow few origins;
  - a full forecast window at every origin, or a window that shortens as the origin nears the end of the series
    (which gives more errors from a short series);
  - the data up to each origin all used (a growing training window), or only the last part of fixed length (a moving
    window);
  - the models re-estimated at each origin, or estimated once and only updated with the new data.

  Without a reason to do otherwise: a full forecast window, a growing training window and re-estimation at each
  origin, which is what is done in practice when new data arrive (Svetunkov 2023, section 2.4).
  - **Exception:** a competition's split, used as it is ([test-set](#test-set)): one origin per series where its test
    set is h observations long. Say so in the plan.
- **Why:** one origin can mislead: an outlier or a level shift can make a poor method look better by chance, and
  several origins give many errors per series (Svetunkov 2023, section 2.4). On real series, which are not stationary,
  evaluation that keeps the time order estimates performance better than cross-validation that does not (Cerqueira,
  Torgo and Mozetič 2020). The number of errors decides how reliably a measure picks the forecast it rewards: in a
  simulation of test sets of independent outcomes (lognormal, s = 0.5), for example, the quantile level of the forecast
  RMSE ranked first spanned 0.43 to 0.75 (5th to 95th percentiles over test sets) with 18 outcomes, 0.53 to 0.67
  with 100 and 0.58 to 0.62 with 1,000, around the level it rewards, 0.60 (Svetunkov 2026, entrylib:2026.000009@v7#C8). Errors from one
  origin at several horizons, or from nearby origins of one series, are correlated and carry less information than
  as many independent outcomes. These figures show how the spread narrows with the number of errors in one setting;
  they set no minimum.
- **Avoid:**
  - Classical (k-fold) cross-validation: it shuffles the observations, or fits on data after the period it forecasts,
    and breaks the structure of the time series (Cerqueira, Torgo and Mozetič 2020). For tuning, see the exception in
    [tuning](#tuning).
  - A single origin, except with a competition's split (the exception above).
  - A number of origins chosen by habit, without the number of errors per horizon it gives.
- **Record:** k and s, and the number of errors per horizon they give (k × the number of series); full or shortening
  forecast window; growing or moving training window (and its length); re-estimated or updated at each origin.
- **References:** Tashman 2000; Svetunkov 2023; Hyndman and Athanasopoulos 2021; Cerqueira, Torgo and Mozetič 2020;
  Svetunkov 2026.

## global-models

- **When:** a global model (see the terms at the top) is trained, such as a neural network or gradient-boosted trees
  fitted to the lags of all the series, and evaluated on a test set.
- **Default:** make sure that, within the set of series, no series holds in its training period information about the
  future of another (Hewamalage, Ackermann and Bergmeir 2023). One way to do it is to give every series the same
  origin dates, so that no observation used for training, of any series, is later than the origin a forecast is
  evaluated from. Fit, tune and scale the model on the data up to each origin only, across all the series.
  - **Exception:** a competition's split, used as it is ([test-set](#test-set)), on series that are not aligned in
    time (as in M3 and M4), where this can happen (Hewamalage, Ackermann and Bergmeir 2023). Say in the plan that the
    series are not aligned.
- **Why:** a series can carry information about the future of another: a shock that hits every series at once (a
  recession, a pandemic) is already in the training data if the series are not aligned and one of them runs later
  than the period another is tested on (Hewamalage, Ackermann and Bergmeir 2023).
- **Avoid:**
  - Splitting each series at its own last observations when the series end at different dates.
- **Record:** how the split keeps each series' training period free of the future of the others (for example, the
  origin dates shared by all the series); or that a competition's split of series not aligned in time is used.
- **References:** Hewamalage, Ackermann and Bergmeir 2023.

## horizon

- **When:** any forecasting study.
- **Default:** use the horizon of the decision (a lead time, a planning period), and score each horizon of interest:
  report the errors per horizon as well as averaged over the horizons.
  - **Exception:** a pure forecasting experiment uses the horizon an established competition uses for the data's
    frequency; in M4: 6 for yearly, 8 for quarterly, 18 for monthly, 13 for weekly, 14 for daily and 48 for hourly
    series (M4 repository 2018).
- **Why:** a measure averaged over the horizon hides how a method does at each step; dropping the averaging gives the
  error per horizon, and a rolling origin gives it from every origin (Svetunkov 2023, sections 2.1 and 2.4).
- **Avoid:**
  - Only the error averaged over the horizons: it hides at which steps a method does well or badly.
  - A horizon chosen for convenience, shorter or longer than the decision needs, without saying so.
- **Record:** h (asked of the person who supervises), and the horizons reported separately.
- **References:** Svetunkov 2023; M4 repository 2018.

## measures

- **When:** any forecasting study.
- **Default:** before any run, say what each method produces (a mean, a median, quantiles, intervals, a whole
  distribution) and choose the measure for it in [evaluation.md](evaluation.md), following the route in
  [README.md](README.md). Do not change it after the results are seen.
- **Why:** comparing point forecasts by a measure not matched to the forecasting task can lead to grossly misguided
  conclusions, and the scoring function has to be specified in advance (Gneiting 2011).
- **Avoid:**
  - A measure chosen, or changed, after the results are seen.
  - One measure for every method, whatever each produces.
- **Record:** what each method produces, and the measure, as the evaluation entry for it says.
- **References:** Gneiting 2011.

## benchmarks

- **When:** any comparison of forecasting methods.
- **Default:** include simple benchmarks and standard statistical models: the naive (random walk) forecast, and for
  seasonal data the seasonal naive (Hyndman and Athanasopoulos 2021, section 5.2); ETS with automatic model selection
  (Hyndman et al. 2002); and ARIMA with automatic order selection (Hyndman and Khandakar 2008). Implementations:
  - R: forecast (`naive()`, `snaive()`, `ets()`, `auto.arima()`), smooth (`adam()`, `es()`, `auto.msarima()`), fable
    (`NAIVE()`, `SNAIVE()`, `ETS()`, `ARIMA()`).
  - Python: statsforecast (`Naive`, `SeasonalNaive`, `AutoETS`, `AutoARIMA`), smooth (`ES`, `AutoADAM`, `AutoMSARIMA`),
    aeon (`NaiveForecaster`, `AutoETS`, `AutoARIMA`), sktime (`NaiveForecaster`, `AutoETS`, `AutoARIMA`), darts
    (`NaiveSeasonal`, `AutoETS`, `AutoARIMA`).
  - **Also:** a method built on features (CART, random forests, gradient boosting, a neural network on lags and
    explanatory variables) is compared with a regression model on the same features as well.
- **Why:** which kind of method wins depends on the data, so neither kind can be left out. On the M3 series, fitted
  one series at a time, machine-learning methods were dominated by statistical ones for every measure and horizon,
  and the studies that had proposed them used no benchmarks (Makridakis, Spiliotis and Assimakopoulos 2018); with
  many series available, machine-learning methods trained across them have become competitive, when the pitfalls of
  evaluation are avoided (Hewamalage, Ackermann and Bergmeir 2023). A new method is worth its cost only if it beats
  what is cheap to obtain.
- **Avoid:**
  - Comparing a method only with other complex methods.
- **Record:** each benchmark, and the package, function and version that produce it.
- **References:** Hyndman and Athanasopoulos 2021; Hyndman et al. 2002; Hyndman and Khandakar 2008; Makridakis,
  Spiliotis and Assimakopoulos 2018; Hewamalage, Ackermann and Bergmeir 2023.

## datasets

- **When:** any comparison of forecasting methods.
- **Default:** use many series, chosen and written into the plan before any run: public collections, such as the
  Monash archive (Godahewa et al. 2021) or the M4 data (M4 repository 2018), as well as the study's own, and where the
  question allows from more than one domain. Report the results on every series and data set used, those where the
  proposed method loses included: negative results are results.
- **Why:** with few series, a difference between methods can be chance; with many, the conclusion can change: in an
  illustration with simulated values of the error measure, the method ranked first on 100 series was significantly
  worse on 100,000 (Svetunkov 2023, section 2.5). Results that are not reported leave a biased record (Rosenthal
  1979).
- **Avoid:**
  - Choosing, adding or dropping series or data sets after seeing results.
  - Reporting a subset of the series.
- **Record:** every data set with its source and version, the number of series, and any rule that selects series
  within it (asked of the person who supervises).
- **References:** Godahewa et al. 2021; M4 repository 2018; Svetunkov 2023; Rosenthal 1979.

## tuning

- **When:** a method has hyperparameters, or its model form, lags or features are chosen from the data.
- **Default:** tune by a rolling origin within the training set only, with origins in its last part and never in the
  test set (see [rolling-origin](#rolling-origin)), and give every method the same tuning budget.
  - **Exception:** a purely autoregressive model (its forecast a function of the series' own lags only: no
    explanatory variables, and no state carried along the series, as ETS or a recurrent network carry) on a stationary
    series may be tuned by K-fold cross-validation within the training set, provided its errors are uncorrelated:
    check the autocorrelation of its residuals, and use the rolling origin if some is left.
- **Why:** choosing a model on the data used to evaluate it biases the evaluation (Cawley and Talbot 2010). For a
  purely autoregressive model with uncorrelated errors, standard K-fold cross-validation is valid (Bergmeir, Hyndman
  and Koo 2018); the result is for stationary series, and it helps with short series, where the first origins of a
  rolling origin leave little data to fit on (Hewamalage, Ackermann and Bergmeir 2023).
- **Avoid:**
  - Tuning on the test set.
  - Tuning by classical cross-validation outside the exception (see [rolling-origin](#rolling-origin)).
- **Record:** for each method, the search space, the budget, and the origins (or, under the exception, the folds and
  the residual check) used for tuning.
- **References:** Cawley and Talbot 2010; Bergmeir, Hyndman and Koo 2018; Hewamalage, Ackermann and Bergmeir 2023.

## seeds

- **When:** a method uses random numbers (neural networks, random forests, bootstrapping, random initial values). For
  simulated data, the repetitions of the simulation take the place of seeds: see
  [seeds](../simulation/design.md#seeds) in the simulation guide.
- **Default:** fix in the plan, before any run, the number of seeds and the reason for it (asked of the person who
  supervises). Two ways of setting it are in use: the precision wanted of the mean over seeds of the key measure, as
  the number of repetitions of a simulation is set ([repetitions](../simulation/design.md#repetitions)); or the power to
  detect a given difference between two methods, from the spread over seeds in a pilot (Colas, Sigaud and Oudeyer
  2018; Bouthillier et al. 2021). Run every method with every seed, and report over all the seeds: the mean and the
  spread. Derive the seeds from one master seed, recorded: for example `numpy.random.SeedSequence(master).spawn(n)`; in
  R, `set.seed(master)`, or for parallel streams `RNGkind("L'Ecuyer-CMRG")` with `parallel::nextRNGStream()`. Keep the
  master seed and the generator with the results. In a claimset lab, the plan is recorded before the runs, so seeds chosen after the
  results would show.
- **Why:** results vary with the seed, and an outlying seed that performs much better or much worse than the average is
  easy to find (Picard 2021; Henderson et al. 2018). Variance from initialisation and data sampling calls for multiple
  runs (Bouthillier et al. 2021). How many runs are enough depends on how much the results vary, which a pilot
  shows; a small pilot underestimates that spread, and with it the number of runs needed (Colas, Sigaud and Oudeyer
  2018). Seeds derived from one master seed cannot be chosen after the results, and the seeds of different runs do not
  overlap, as they can when each worker's seed is the run's seed plus its number (NumPy Developers 2026).
- **Avoid:**
  - A number of seeds chosen by habit (5, 10, 30) without its reason.
  - Seeds of parallel workers made by adding the worker's number to the run's seed: the sets of seeds of different
    runs overlap (NumPy Developers 2026).
  - Reporting the best seed, or a seed chosen after the results.
  - Rerunning with new seeds and dropping the earlier runs; adding seeds until a favoured method leads.
- **Record:** the number of seeds and its reason (a precision or a power, asked of the person who supervises), the
  master seed, and the generator and function that derive the seeds.
- **References:** Picard 2021; Henderson et al. 2018; Bouthillier et al. 2021; Colas, Sigaud and Oudeyer 2018; NumPy
  Developers 2026.

## reporting

- **When:** any forecasting study.
- **Default:** report the errors per horizon and averaged, their spread over series and over origins, the tests of
  difference, and the setting that produced them:
  - per horizon and averaged over the horizons (see [horizon](#horizon));
  - over the series, the mean of a scaled measure with its median and quartiles, and whether methods differ by rank
    tests (see [many-series](evaluation.md#many-series)), at a significance level agreed before the runs (see
    [significance-level](../inference/analysis.md#significance-level));
  - over the origins, the spread of the errors (boxplots per origin), to show whether a method performs consistently
    (Svetunkov 2023, section 2.4);
  - the setting: the series and their sources, the split, the rolling origin, the tuning, the seeds, and the versions
    of the software.
- **Why:** an average hides where a method fails: the error per horizon shows at which steps it does, and the spread
  over origins whether it performs consistently (Svetunkov 2023, sections 2.1 and 2.4); the errors' distribution over
  series is typically skewed, so a mean alone misleads, and methods whose summaries are close may differ by no more
  than chance, which a test over the series tells (Svetunkov 2023, section 2.5). A reader can check or repeat a
  comparison only with the setting that produced it.
- **Avoid:**
  - The mean error over series alone: the errors' distribution over series is typically skewed.
  - A ranking of methods without a test of whether they differ by more than chance.
  - Results without the setting that produced them: the series, the split, the origins, the tuning, the seeds and the
    software.
- **Record:** the summaries and the test that will be reported, and the significance level (asked of the person who
  supervises).
- **References:** Svetunkov 2023.

## References

- Bergmeir, C., Hyndman, R. J., and Koo, B. (2018). A note on the validity of cross-validation for evaluating
  autoregressive time series prediction. *Computational Statistics and Data Analysis*, 120, 70–83.
  [doi:10.1016/j.csda.2017.11.003](https://doi.org/10.1016/j.csda.2017.11.003)
- Bouthillier, X., Delaunay, P., Bronzi, M., et al. (2021). Accounting for variance in machine learning benchmarks. arXiv:2103.03098.
  <https://arxiv.org/abs/2103.03098>
- Cawley, G. C., and Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent selection bias in
  performance evaluation. *Journal of Machine Learning Research*, 11, 2079–2107. <https://jmlr.org/papers/v11/cawley10a.html>
- Cerqueira, V., Torgo, L., and Mozetič, I. (2020). Evaluating time series forecasting models: an empirical study on
  performance estimation methods. *Machine Learning*, 109, 1997–2028. [doi:10.1007/s10994-020-05910-7](https://doi.org/10.1007/s10994-020-05910-7)
- Gneiting, T. (2011). Making and evaluating point forecasts. *Journal of the American Statistical Association*,
  106(494), 746–762. [doi:10.1198/jasa.2011.r10138](https://doi.org/10.1198/jasa.2011.r10138)
- Godahewa, R., Bergmeir, C., Webb, G. I., Hyndman, R. J., and Montero-Manso, P. (2021). Monash time series
  forecasting archive. Neural Information Processing Systems Track on Datasets and Benchmarks. arXiv:2105.06643.
  <https://arxiv.org/abs/2105.06643>
- Colas, C., Sigaud, O., and Oudeyer, P.-Y. (2018). How many random seeds? Statistical power analysis in deep
  reinforcement learning experiments. arXiv:1806.08295. <https://arxiv.org/abs/1806.08295>
- Granger, C. W. J., and Machina, M. J. (2006). Forecasting and decision theory. In *Handbook of Economic
  Forecasting*, vol. 1, 81–98. [doi:10.1016/S1574-0706(05)01002-5](https://doi.org/10.1016/S1574-0706%2805%2901002-5)
- Granger, C. W. J., and Pesaran, M. H. (2000). Economic and statistical measures of forecast accuracy. *Journal of
  Forecasting*, 19(7), 537–560. [doi:10.1002/1099-131X(200012)19:7<537::AID-FOR769>3.0.CO;2-G](https://doi.org/10.1002/1099-131X%28200012%2919:7%3C537::AID-FOR769%3E3.0.CO;2-G)
- Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., and Meger, D. (2018). Deep reinforcement learning
  that matters. *Proceedings of the AAAI Conference on Artificial Intelligence*, 32. [doi:10.1609/aaai.v32i1.11694](https://doi.org/10.1609/aaai.v32i1.11694)
- Hewamalage, H., Ackermann, K., and Bergmeir, C. (2023). Forecast evaluation for data scientists: common pitfalls
  and best practices. *Data Mining and Knowledge Discovery*, 37, 788–832. [doi:10.1007/s10618-022-00894-5](https://doi.org/10.1007/s10618-022-00894-5)
- Hyndman, R. J., Koehler, A. B., Snyder, R. D., and Grose, S. (2002). A state space framework for automatic
  forecasting using exponential smoothing methods. *International Journal of Forecasting*, 18(3), 439–454.
  [doi:10.1016/S0169-2070(01)00110-8](https://doi.org/10.1016/S0169-2070%2801%2900110-8)
- Hyndman, R. J., and Khandakar, Y. (2008). Automatic time series forecasting: the forecast package for R. *Journal of
  Statistical Software*, 27(3), 1–22. [doi:10.18637/jss.v027.i03](https://doi.org/10.18637/jss.v027.i03)
- Hyndman, R. J., and Athanasopoulos, G. (2021). *Forecasting: principles and practice* (3rd ed.), chapter 5, The
  forecaster's toolbox (sections 5.2, 5.8, 5.10). OTexts. <https://otexts.com/fpp3/toolbox.html>
- Kaufman, S., Rosset, S., Perlich, C., and Stitelman, O. (2012). Leakage in data mining: formulation, detection, and
  avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4), 1–21. [doi:10.1145/2382577.2382579](https://doi.org/10.1145/2382577.2382579)
- M4 repository (2018). *M4-methods*, by the M Open Forecasting Center: the M4 competition's data (train and test
  sets, horizon per series) and methods. <https://github.com/Mcompetitions/M4-methods>
- Makridakis, S., Spiliotis, E., and Assimakopoulos, V. (2018). Statistical and machine learning forecasting methods:
  concerns and ways forward. *PLoS ONE*, 13(3), e0194889. [doi:10.1371/journal.pone.0194889](https://doi.org/10.1371/journal.pone.0194889)
- NumPy Developers (2026). Parallel random number generation. *NumPy documentation*.
  <https://numpy.org/doc/stable/reference/random/parallel.html>
- Picard, D. (2021). Torch.manual_seed(3407) is all you need: on the influence of random seeds in deep learning
  architectures for computer vision. arXiv:2109.08203. <https://arxiv.org/abs/2109.08203>
- Rosenthal, R. (1979). The file drawer problem and tolerance for null results. *Psychological Bulletin*, 86(3),
  638–641. [doi:10.1037/0033-2909.86.3.638](https://doi.org/10.1037/0033-2909.86.3.638)
- Svetunkov, I. (2023). *Forecasting and Analytics with the Augmented Dynamic Adaptive Model (ADAM)*, chapter 2,
  Forecasts evaluation (sections 2.1, 2.4, 2.5). Chapman and Hall/CRC. [doi:10.1201/9781003452652](https://doi.org/10.1201/9781003452652); online:
  <https://openforecast.org/adam/forecastsEvaluation.html>
- Svetunkov, I. (2026). Which forecast does each error measure reward? A simulation study of the functionals targeted
  by RMSE, MAE, MAPE and sMAPE, version 7. *EntryLib*. [entrylib:2026.000009@v7](https://entrylib.org/p/2026.000009@v7);
  claim C8: <https://entrylib.org/p/2026.000009/C8>
- Syntetos, A. A., Nikolopoulos, K., and Boylan, J. E. (2010). Judging the judges through accuracy-implication
  metrics: the case of inventory forecasting. *International Journal of Forecasting*, 26(1), 134–143.
  [doi:10.1016/j.ijforecast.2009.05.016](https://doi.org/10.1016/j.ijforecast.2009.05.016)
- Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: an analysis and review. *International Journal
  of Forecasting*, 16(4), 437–450. [doi:10.1016/S0169-2070(00)00065-0](https://doi.org/10.1016/S0169-2070%2800%2900065-0)

## Versions

- **0.1** (2026-12-02): first draft, for review by someone in the field.
- **0.2** (2026-12-21): after a review. Changed defaults: rolling-origin records the number of errors per horizon its
  origins give, the person who supervises deciding how many are enough (entrylib:2026.000009@v7#C8 illustrates how the
  spread of a measure's choice narrows with their number); a competition's split overrides the rolling origin as well
  (test-set, rolling-origin); a new entry, global-models: no series holds in its training period the future of another
  (Hewamalage, Ackermann and Bergmeir 2023), shared origin dates being one way; tuning may use K-fold cross-validation
  for purely autoregressive models with uncorrelated errors (Bergmeir, Hyndman and Koo 2018); seeds: their number and
  its reason (a precision or a power) are the person's, fixed in the plan, and they are derived from one recorded master
  seed so that runs' seeds do not overlap (NumPy Developers 2026), and simulated data follow the simulation guide's
  seeds. Other changes: the no-leakage rule is a sub-item of test-set's default; datasets reports Svetunkov 2023's
  example as an illustration with simulated errors; benchmarks' *Why* is balanced; reporting has a *Why*; "benchmark"
  and "global model" are defined in the terms.