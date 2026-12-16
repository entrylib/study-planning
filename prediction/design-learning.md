# Prediction: designing a machine-learning study

Version 0.1 (draft, to be reviewed by someone who works in the field) · 2026-12-16

The choices made before any model is scored, in a study that fits machine-learning models (neural networks, tree
ensembles, kernel methods, regularised regressions) and judges how well they predict: how the data are split into
training, validation and test sets, how models, architectures, hyperparameters and inputs are chosen, against which
baselines, and how methods are compared. What the predictions are scored by is in [evaluation.md](evaluation.md); for
time series, the split, the rolling origin and the tuning are in [design-forecasting.md](design-forecasting.md); the
routes for each kind of study are in [README.md](README.md).

Terms, used with one meaning each: the **test set** is the data held back for the final evaluation, used once; the
**training set** is everything else. A **validation set** is a part of the training set held out from fitting, on
which models and hyperparameters are chosen; in **cross-validation**, the training set is split into k **folds**, and
each fold serves once as the validation set while the model is fitted on the others. **Model selection** is every
choice made from the data about the model: its form or architecture, its inputs, its hyperparameters, when its
training stops. The **learning procedure** is everything that turns data into a fitted model, model selection
included.

## Principle

A study of a learning method estimates how well the models it produces predict cases they were not fitted on, in the
setting where they will be used. Every choice made from the data (preprocessing, inputs, architecture,
hyperparameters) is part of the learning procedure: it is made on the training set, by error on data held out from
fitting, and the test set judges the whole procedure once (Hastie, Tibshirani and Friedman 2009, chapter 7; Cawley
and Talbot 2010; Kapoor and Narayanan 2023). A choice made any other way, on the test set, on all the data, or by a
criterion whose assumptions the model does not meet, makes the evaluation say more than the data can.

## task

- **When:** any machine-learning study. This is the first choice: the split follows from it.
- **Default:** say what is predicted, for which units (patients, customers, images, molecules, regions), and how the
  cases arrive on which the model will be used: new records of units already seen, new units, new sites or
  populations, or later times. Split the data so that the test set stands to the training set as those cases will
  stand to the data the model is fitted on: by unit (see [grouping](#grouping)), by site, or by time (see
  [time-order](#time-order)). For time series, start from [decision](design-forecasting.md#decision).
- **Why:** for cross-validation to be meaningful, "the relationship between the training and the validation set
  should mimic the relationship between the training set and the dataset expected for the clinical use" (Saeb et al.
  2017). A model that predicts well for new cases from the same population (reproducibility) need not predict well for
  a related population, place or period (transportability), so the evaluation says which it shows (Justice, Covinsky
  and Berlin 1999; Altman and Royston 2000).
- **Avoid:**
  - Splitting records at random when the model will be used on new units, sites or later times.
- **Record:** what is predicted, the units, and how the cases arrive on which the model will be used (asked of the
  person who supervises).
- **References:** Saeb et al. 2017; Justice, Covinsky and Berlin 1999; Altman and Royston 2000.

## time-order

- **When:** the data have a time order: time series, or records collected over time (transactions, patient records,
  sensor readings) when the model will be used on later cases.
- **Default:** time series follow [design-forecasting.md](design-forecasting.md): [test-set](design-forecasting.md#test-set),
  [rolling-origin](design-forecasting.md#rolling-origin) and [tuning](design-forecasting.md#tuning). Records collected
  over time and used on later cases: the test set is the latest period, the validation sets come before it, and no
  model is fitted on data later than those it is validated or tested on.
  - **Exception (for discussion):** a model whose inputs are only lags of the series, with errors that are not
    correlated, may be tuned by k-fold cross-validation over the rows of lagged inputs (Bergmeir, Hyndman and Koo
    2018); the test set is still the latest period.
- **Why:** the performance of a prediction model is commonly limited to the period it was developed in (Justice,
  Covinsky and Berlin 1999); dependence in time persists in the residuals, and random cross-validation then
  underestimates the error (Roberts et al. 2017). Training on data from after the test data is one of the forms of
  leakage found across the fields that use machine learning (Kapoor and Narayanan 2023).
- **Avoid:**
  - A random split, or shuffled k-fold cross-validation, of records that the model will predict forward in time.
- **Record:** the time variable, the periods of the training, validation and test sets.
- **References:** Bergmeir, Hyndman and Koo 2018; Justice, Covinsky and Berlin 1999; Roberts et al. 2017; Kapoor and
  Narayanan 2023.

## test-set

- **When:** any study, as the first step of the work, before any exploration, preprocessing or fitting.
- **Default:** set the test set aside first, split as [task](#task) says, and use it once, to evaluate the learning
  procedure that model selection chose. Size it by the precision the study needs, not by a share of the data: an
  accuracy estimated on n test cases has a standard error of about √(p(1 − p)/n), about ±0.05 at p = 0.8 and
  n = 64, and a study of what it compares says whether that is enough.
  - **Exception:** with too few cases for a test set of useful size, use no separate test set and estimate the
    performance of the whole learning procedure by [nested-cv](#nested-cv).
  - **Exception:** an established benchmark comes with its split; use it as it is, and say so.
- **Why:** the test set should be "kept in a vault" and "brought out only at the end of the data analysis" (Hastie,
  Tibshirani and Friedman 2009, section 7.2). With small samples, the error of a held-out estimate is large: in
  neuroimaging, about ±10% for 100 cases (Varoquaux 2018). A test set used to choose a model no longer estimates the
  error of the chosen one (Cawley and Talbot 2010); reusing a holdout for adaptively chosen analyses invalidates it
  unless the reuse is controlled (Dwork et al. 2015).
- **Avoid:**
  - A test set sized as a fixed share (80/20, 70/30) without checking its precision.
  - Looking at test results, changing the model, and testing again. If the test set was used more than once, say how
    many times and what changed.
  - Refitting on training and test data together and reporting the test estimate with its interval as that of the
    refitted model: the interval is then invalid (Bates, Hastie and Tibshirani 2024).
- **Record:** the size of the test set and how it was chosen, the split rule, and how many times the test set was
  used.
- **References:** Hastie, Tibshirani and Friedman 2009; Varoquaux 2018; Cawley and Talbot 2010; Dwork et al. 2015;
  Bates, Hastie and Tibshirani 2024.

## grouping

- **When:** several records come from one unit (a patient's visits, a subject's sensor windows, several images of one
  object, documents of one author), or the data are spatial, or units are nested (patients in hospitals).
- **Default:** split by unit: every record of a unit falls in one set, and in one fold (grouped k-fold). Spatial data
  and other structured data are split in blocks (in space, by site, by cluster), chosen so that the validation blocks
  stand to the training blocks as new cases will.
- **Why:** record-wise cross-validation, which puts records of one subject in both training and validation sets,
  "often massively overestimates the prediction accuracy"; almost half of the studies reviewed used it (Saeb et al.
  2017). Ignoring temporal, spatial, hierarchical or phylogenetic structure in cross-validation underestimates
  predictive error seriously, and blocking fixes it, though blocks that are too large can turn interpolation into
  extrapolation (Roberts et al. 2017).
- **Avoid:**
  - Splitting records at random when records of one unit are alike.
- **Record:** the grouping variable or the blocks, and why they match the use.
- **References:** Saeb et al. 2017; Roberts et al. 2017.

## stratification

- **When:** classification, above all with rare classes or few cases.
- **Default:** stratify the splits and the folds by class, so that each holds the classes in about the proportions of
  the whole; within groups when [grouping](#grouping) applies (stratified grouped k-fold).
- **Why:** in a large experiment on real data sets, ten-fold stratified cross-validation was the best method for model
  selection (Kohavi 1995).
- **Record:** whether the splits are stratified, and by what.
- **References:** Kohavi 1995.

## cross-validation

- **When:** models or hyperparameters are chosen on the training set, or performance is estimated without a separate
  test set.
- **Default:** k-fold cross-validation with k = 5 or 10, repeated with new random partitions when the computation
  allows, with the same folds for every compared method. Read its result as the expected error of the learning
  procedure on training sets of that size, not as the error of the one model finally fitted.
- **Why:** ten-fold cross-validation selected models better than leave-one-out (Kohavi 1995; Ambroise and McLachlan
  2002 recommend it too). The partition into folds changes the result, so selection and assessment repeat the
  cross-validation (Krstajić et al. 2014). Cross-validation estimates the average error of models fitted on other
  training sets from the same population, not that of the model at hand (Bates, Hastie and Tibshirani 2024).
- **Avoid:**
  - Leave-one-out cross-validation for model selection (Kohavi 1995).
  - A confidence interval from the fold errors treated as independent: there is no unbiased estimator of the variance
    of k-fold cross-validation (Bengio and Grandvalet 2004), and the usual intervals can cover far below their level
    (Bates, Hastie and Tibshirani 2024). See [nested-cv](#nested-cv).
- **Record:** k, the number of repetitions, and that the folds are shared by every method.
- **References:** Kohavi 1995; Ambroise and McLachlan 2002; Krstajić et al. 2014; Bengio and Grandvalet 2004; Bates,
  Hastie and Tibshirani 2024.

## nested-cv

- **When:** the learning procedure includes model selection, and its performance is estimated by cross-validation
  instead of a separate test set; or an interval for the estimated error is wanted.
- **Default:** nested cross-validation: an inner cross-validation within each outer training fold makes every choice of
  model selection, and the outer folds, which took no part in it, estimate the error of the whole procedure. Report
  the outer estimate.
- **Why:** the cross-validation error of the model whose parameters minimised it is "a substantially biased estimate
  of the true error", even on data with no signal, while nested cross-validation is nearly unbiased (Varma and Simon
  2006). The minimum of the cross-validation error is biased downward (Tibshirani and Tibshirani 2009), and model
  selection can over-fit the selection criterion itself (Cawley and Talbot 2010). Nested cross-validation also gives
  intervals with about the right coverage (Bates, Hastie and Tibshirani 2024).
- **Avoid:**
  - Reporting the best cross-validation score found during tuning as the performance of the selected model.
- **Record:** the inner and outer schemes (k and repetitions of each).
- **References:** Varma and Simon 2006; Tibshirani and Tibshirani 2009; Cawley and Talbot 2010; Krstajić et al. 2014;
  Bates, Hastie and Tibshirani 2024.

## leakage

- **When:** any study.
- **Default:** fit every step that learns from data inside the training folds only, as one pipeline, and apply it
  unchanged to the validation fold or the test set: imputation, scaling, encoding, resampling for rare classes,
  feature construction, feature selection, dimension reduction. Remove exact and near duplicates across the training,
  validation and test sets. Use as inputs only what will be known when the prediction is made.
- **Why:** selecting genes on all the data before cross-validating made prediction rules look nearly error-free; done
  within each fold, the error was no longer zero (Ambroise and McLachlan 2002; Hastie, Tibshirani and Friedman 2009,
  section 7.10.2). Leakage has been found in 17 fields and 294 papers, in some cases leading to "wildly
  overoptimistic conclusions"; corrected, complex models no longer beat logistic regression in a much-cited case
  (Kapoor and Narayanan 2023; Kaufman et al. 2012). Of the CIFAR-10 and CIFAR-100 test images, 3.3% and 10% had
  duplicates in the training sets (Barz and Denzler 2020).
- **Avoid:**
  - Preprocessing, feature selection or oversampling (SMOTE and the like) on all the data before splitting.
  - Inputs recorded after the outcome, or derived from it.
- **Record:** the steps of the pipeline, each fitted within the training folds; how duplicates were looked for.
- **References:** Ambroise and McLachlan 2002; Hastie, Tibshirani and Friedman 2009; Kapoor and Narayanan 2023;
  Kaufman et al. 2012; Barz and Denzler 2020.

## tuning

- **When:** hyperparameters, the architecture, the model form or when training stops are chosen from the data.
- **Default:** tune on validation sets within the training set (see [cross-validation](#cross-validation)), by the
  measure the study evaluates with (see [measures](#measures)), and give every method the same budget, the baselines
  included: the same search effort, number of trials or compute. Fix the search space and the budget before the runs.
  With more than a few hyperparameters, search at random rather than on a grid. Early stopping watches a validation
  set. For time series, [tuning](design-forecasting.md#tuning).
- **Why:** when recurrent language models were all tuned at large scale, standard LSTMs beat more recent architectures
  (Melis, Dyer and Blunsom 2018); most generative adversarial networks reached similar scores with enough tuning and
  restarts (Lucic et al. 2018); and in metric learning, the gains reported over a decade mostly vanished in a fair
  comparison (Musgrave, Belongie and Lim 2020). Random search is more efficient than grid search when only a few of the
  hyperparameters matter (Bergstra and Bengio 2012). Choosing a model on the data used to evaluate it biases the
  evaluation (Cawley and Talbot 2010).
- **Avoid:**
  - Tuning the proposed method more than the baselines, or taking the baselines' settings from other studies.
  - Early stopping, or any choice, on the test set.
- **Record:** for each method, the search space, the search method, the budget, and the validation scheme.
- **References:** Melis, Dyer and Blunsom 2018; Lucic et al. 2018; Musgrave, Belongie and Lim 2020; Bergstra and Bengio
  2012; Cawley and Talbot 2010.

## information-criteria

- **When:** the architecture or complexity of a machine-learning model is chosen (the number of layers or hidden
  units, the depth of trees, the number of trees or boosting rounds), or such models are compared with each other or
  with statistical models.
- **Default:** choose by error on data held out from fitting (see [tuning](#tuning), [cross-validation](#cross-validation)),
  not by an information criterion (AIC, AICc, BIC, HQ) with the number of weights or nodes as the number of
  parameters.
  - **Exception:** regular statistical models estimated by maximum likelihood, whose parameters are identifiable and
    whose likelihood is stated (linear and generalised linear models, ETS, ARIMA), where information criteria are an
    established tool for selection (Akaike 1974; Burnham and Anderson 2002).
  - **Exception:** Bayesian models used through their posterior may use WAIC or WBIC, which are derived for singular
    models (Watanabe 2010; Watanabe 2013).
- **Why:**
  - AIC and BIC rest on a regular model: one in which each parameter value gives a different distribution and the
    Fisher information matrix is positive definite, so that the estimator is asymptotically normal (Akaike 1974;
    Watanabe 2013). A neural network is not regular: swapping hidden units, or a unit whose outgoing weights are zero,
    gives the same function for many parameter values, so it is a singular model, for which the approximations behind
    AIC and BIC do not hold (Watanabe 2009; Watanabe 2013).
  - For networks with redundant units, the likelihood ratio is of a larger order than in regular models (Fukumizu
    2003), and the training error is smaller and the generalisation error larger than for a regular model, so neural
    networks over-fit more than the regular theory behind such criteria assumes (Hagiwara 2002).
  - A trained network is not a maximum-likelihood estimate: weight decay, dropout, early stopping and stochastic
    gradient descent stop short of it, and its effective number of parameters differs from the number of weights
    (Moody 1992). The degrees of freedom a procedure spends are not the number of its terms (Ye 1998). A tree, a
    forest or a boosted ensemble has no likelihood and no number of parameters at all.
  - Networks with more weights than cases can fit even random labels (Zhang et al. 2021), yet test error can fall as
    the size grows beyond the point where the training data are fitted exactly (Belkin et al. 2019): a penalty on the
    number of weights can point the wrong way.
- **Avoid:**
  - AIC or BIC computed with the number of weights or nodes as the number of parameters.
  - An information criterion computed from a loss that is not the log-likelihood of a stated model (squared error
    without its variance; a loss with label smoothing or with a penalty).
  - Comparing information criteria of a neural network and a statistical model, or of models fitted to different data.
  - Corrections derived for regular models, such as the network information criterion (Murata, Yoshizawa and Amari
    1994), as a way round the problem (for discussion).
- **Record:** the selection criterion (the measure, on which validation sets); where an information criterion is used,
  the model class and why it is regular.
- **References:** Akaike 1974; Burnham and Anderson 2002; Watanabe 2009; Watanabe 2010; Watanabe 2013; Fukumizu 2003;
  Hagiwara 2002; Moody 1992; Ye 1998; Zhang et al. 2021; Belkin et al. 2019; Murata, Yoshizawa and Amari 1994.

## variable-selection

- **When:** the inputs (variables, features) are chosen from the data.
- **Default:** make the choice part of the learning procedure: inside each training fold, by error on held-out data
  (see [leakage](#leakage), [nested-cv](#nested-cv)). Prefer an input set fixed in advance from what is known of the
  problem, or regularisation that shrinks and selects (the lasso, the elastic net) tuned by cross-validation, to
  selection by tests.
- **Why:** selection outside the cross-validation biases the estimated error (Ambroise and McLachlan 2002; Hastie,
  Tibshirani and Friedman 2009, section 7.10.2). The lasso shrinks coefficients and sets some to zero, choosing inputs
  and fitting in one step (Tibshirani 1996); the elastic net does so with correlated inputs as well (Zou and Hastie
  2005). Selecting variables by statistical significance biases the estimates and gives models that do not hold up
  (Harrell 2015, section 4.3).
- **Avoid:**
  - Stepwise selection, forward or backward, by p-values or by an information criterion: it biases the estimates,
    hides multiple testing and relies on one model among many that fit as well (Whittingham et al. 2006), and is less
    effective the more candidate inputs there are (Smith 2018).
  - Screening inputs one at a time on all the data before cross-validation.
  - Random-forest importance based on impurity to select inputs that differ in scale or number of categories: it
    prefers some inputs for that reason alone (Strobl et al. 2007).
  - Reporting p-values or intervals of the selected model as if no selection had taken place (Leeb and Pötscher 2005).
- **Record:** how inputs are chosen, and within which loop.
- **References:** Ambroise and McLachlan 2002; Hastie, Tibshirani and Friedman 2009; Tibshirani 1996; Zou and Hastie
  2005; Harrell 2015; Whittingham et al. 2006; Smith 2018; Strobl et al. 2007; Leeb and Pötscher 2005.

## baselines

- **When:** any comparison of learning methods.
- **Default:** include simple baselines, tuned with the same budget as the proposed method (see [tuning](#tuning)): a
  model that predicts a constant (the mean, the most frequent class); a regularised linear or logistic regression; and
  for tabular data, gradient-boosted trees. For time series, [benchmarks](design-forecasting.md#benchmarks).
- **Why:** on medium-sized tabular data, tree-based models remained the best (Grinsztajn, Oyallon and Varoquaux 2022);
  deep models proposed for tabular data did worse than XGBoost on data sets other than those they were proposed with
  (Shwartz-Ziv and Armon 2022). With leakage corrected, complex models did no better than logistic regression (Kapoor
  and Narayanan 2023).
- **Avoid:**
  - Comparing a method only with other complex methods, or with baselines left untuned.
  - Copying baseline results from other studies with other splits and tuning.
- **Record:** each baseline, its tuning, and the package, function and version that produce it.
- **References:** Grinsztajn, Oyallon and Varoquaux 2022; Shwartz-Ziv and Armon 2022; Kapoor and Narayanan 2023.

## measures

- **When:** any study.
- **Default:** before any run, say what each model predicts (a mean, a median, a quantile, class probabilities, a
  label) and take the measure for it from [evaluation.md](evaluation.md), following the route in
  [README.md](README.md); for class probabilities, [class-probabilities](evaluation.md#class-probabilities). Tune by the
  same measure as the study evaluates with, or by one consistent for the same target.
- **Why:** a measure consistent for a different target rewards a different prediction from the one the model was
  built to make (Gneiting 2011).
- **Record:** what each model predicts, and the measure, as the evaluation entry for it says.
- **References:** Gneiting 2011.

## comparisons

- **When:** learning methods are compared.
- **Default:** over several data sets, [many-series](evaluation.md#many-series). On one data set, repeated
  cross-validation with a test that allows for the overlap of training sets: the corrected resampled t-test (Nadeau
  and Bengio 2003) or the 5×2 cross-validation test (Dietterich 1998); when each method can be run only once,
  McNemar's test (Dietterich 1998). Run methods that use random numbers with several seeds
  ([seeds](design-forecasting.md#seeds)), and report effect sizes
  ([effect-sizes](../inference/analysis.md#effect-sizes)) at a significance level agreed before the runs
  ([significance-level](../inference/analysis.md#significance-level)).
- **Why:** a paired t-test over random train-test splits, or over the folds of a cross-validation, has a high or
  elevated probability of finding a difference where there is none, because the training sets overlap (Dietterich
  1998; Nadeau and Bengio 2003).
- **Avoid:**
  - A paired t-test over random splits or over folds, as if they were independent.
- **Record:** the test, the scheme it runs on, the seeds, and the significance level (asked of the person who
  supervises).
- **References:** Dietterich 1998; Nadeau and Bengio 2003.

## reporting

- **When:** any study.
- **Default:** report the split and why it matches the use, the pipeline, the tuning of every method, the baselines,
  the results on every data set and seed, and how often the test set was used, following the REFORMS checklist
  (Kapoor et al. 2024); a clinical prediction model, TRIPOD+AI (Collins et al. 2024).
- **Why:** REFORMS gathers, by consensus across fields, what a study that uses machine learning reports so that its
  validity can be judged and it can be reproduced (Kapoor et al. 2024).
- **Record:** the checklist followed.
- **References:** Kapoor et al. 2024; Collins et al. 2024.

## References

- Akaike, H. (1974). A new look at the statistical model identification. *IEEE Transactions on Automatic Control*,
  19(6), 716–723. [doi:10.1109/TAC.1974.1100705](https://doi.org/10.1109/TAC.1974.1100705)
- Altman, D. G., and Royston, P. (2000). What do we mean by validating a prognostic model? *Statistics in Medicine*,
  19(4), 453–473. [doi:10.1002/(SICI)1097-0258(20000229)19:4<453::AID-SIM350>3.0.CO;2-5](https://doi.org/10.1002/%28SICI%291097-0258%2820000229%2919:4%3C453::AID-SIM350%3E3.0.CO;2-5)
- Ambroise, C., and McLachlan, G. J. (2002). Selection bias in gene extraction on the basis of microarray
  gene-expression data. *Proceedings of the National Academy of Sciences*, 99(10), 6562–6566.
  [doi:10.1073/pnas.102102699](https://doi.org/10.1073/pnas.102102699)
- Barz, B., and Denzler, J. (2020). Do we train on test data? Purging CIFAR of near-duplicates. *Journal of Imaging*,
  6(6), 41. [doi:10.3390/jimaging6060041](https://doi.org/10.3390/jimaging6060041)
- Bates, S., Hastie, T., and Tibshirani, R. (2024). Cross-validation: what does it estimate and how well does it do it?
  *Journal of the American Statistical Association*, 119(546), 1434–1445.
  [doi:10.1080/01621459.2023.2197686](https://doi.org/10.1080/01621459.2023.2197686)
- Belkin, M., Hsu, D., Ma, S., and Mandal, S. (2019). Reconciling modern machine-learning practice and the classical
  bias–variance trade-off. *Proceedings of the National Academy of Sciences*, 116(32), 15849–15854.
  [doi:10.1073/pnas.1903070116](https://doi.org/10.1073/pnas.1903070116)
- Bengio, Y., and Grandvalet, Y. (2004). No unbiased estimator of the variance of K-fold cross-validation. *Journal of
  Machine Learning Research*, 5, 1089–1105. <https://jmlr.org/papers/v5/grandvalet04a.html>
- Bergmeir, C., Hyndman, R. J., and Koo, B. (2018). A note on the validity of cross-validation for evaluating
  autoregressive time series prediction. *Computational Statistics & Data Analysis*, 120, 70–83.
  [doi:10.1016/j.csda.2017.11.003](https://doi.org/10.1016/j.csda.2017.11.003)
- Bergstra, J., and Bengio, Y. (2012). Random search for hyper-parameter optimization. *Journal of Machine Learning
  Research*, 13, 281–305. <https://jmlr.org/papers/v13/bergstra12a.html>
- Burnham, K. P., and Anderson, D. R. (2002). *Model Selection and Multimodel Inference: A Practical
  Information-Theoretic Approach* (2nd ed.). Springer. [doi:10.1007/b97636](https://doi.org/10.1007/b97636)
- Cawley, G. C., and Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent selection bias in
  performance evaluation. *Journal of Machine Learning Research*, 11, 2079–2107. <https://jmlr.org/papers/v11/cawley10a.html>
- Collins, G. S., Moons, K. G. M., Dhiman, P., et al. (2024). TRIPOD+AI statement: updated guidance for reporting
  clinical prediction models that use regression or machine learning methods. *BMJ*, 385, e078378.
  [doi:10.1136/bmj-2023-078378](https://doi.org/10.1136/bmj-2023-078378)
- Dietterich, T. G. (1998). Approximate statistical tests for comparing supervised classification learning algorithms.
  *Neural Computation*, 10(7), 1895–1923. [doi:10.1162/089976698300017197](https://doi.org/10.1162/089976698300017197)
- Dwork, C., Feldman, V., Hardt, M., Pitassi, T., Reingold, O., and Roth, A. (2015). The reusable holdout: preserving
  validity in adaptive data analysis. *Science*, 349(6248), 636–638. [doi:10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375)
- Fukumizu, K. (2003). Likelihood ratio of unidentifiable models and multilayer neural networks. *The Annals of
  Statistics*, 31(3), 833–851. [doi:10.1214/aos/1056562464](https://doi.org/10.1214/aos/1056562464)
- Gneiting, T. (2011). Making and evaluating point forecasts. *Journal of the American Statistical Association*,
  106(494), 746–762. [doi:10.1198/jasa.2011.r10138](https://doi.org/10.1198/jasa.2011.r10138)
- Grinsztajn, L., Oyallon, E., and Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on
  typical tabular data? *Advances in Neural Information Processing Systems 35, Datasets and Benchmarks Track*.
  <https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html>
- Hagiwara, K. (2002). On the problem in model selection of neural network regression in overrealizable scenario.
  *Neural Computation*, 14(8), 1979–2002. [doi:10.1162/089976602760128090](https://doi.org/10.1162/089976602760128090)
- Harrell, F. E. (2015). *Regression Modeling Strategies* (2nd ed.), chapter 4, Multivariable modeling strategies
  (section 4.3, Variable selection). Springer. [doi:10.1007/978-3-319-19425-7](https://doi.org/10.1007/978-3-319-19425-7)
- Hastie, T., Tibshirani, R., and Friedman, J. (2009). *The Elements of Statistical Learning* (2nd ed.), chapter 7,
  Model assessment and selection (sections 7.2 and 7.10.2). Springer. [doi:10.1007/978-0-387-84858-7](https://doi.org/10.1007/978-0-387-84858-7)
- Justice, A. C., Covinsky, K. E., and Berlin, J. A. (1999). Assessing the generalizability of prognostic information.
  *Annals of Internal Medicine*, 130(6), 515–524. [doi:10.7326/0003-4819-130-6-199903160-00016](https://doi.org/10.7326/0003-4819-130-6-199903160-00016)
- Kapoor, S., and Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science.
  *Patterns*, 4(9), 100804. [doi:10.1016/j.patter.2023.100804](https://doi.org/10.1016/j.patter.2023.100804)
- Kapoor, S., Cantrell, E. M., Peng, K., et al. (2024). REFORMS: consensus-based recommendations for
  machine-learning-based science. *Science Advances*, 10(18), eadk3452. [doi:10.1126/sciadv.adk3452](https://doi.org/10.1126/sciadv.adk3452)
- Kaufman, S., Rosset, S., Perlich, C., and Stitelman, O. (2012). Leakage in data mining: formulation, detection, and
  avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4), 1–21. [doi:10.1145/2382577.2382579](https://doi.org/10.1145/2382577.2382579)
- Kohavi, R. (1995). A study of cross-validation and bootstrap for accuracy estimation and model selection.
  *Proceedings of the 14th International Joint Conference on Artificial Intelligence*, 2, 1137–1143.
  <https://www.ijcai.org/Proceedings/95-2/Papers/016.pdf>
- Krstajić, D., Buturović, L. J., Leahy, D. E., and Thomas, S. (2014). Cross-validation pitfalls when selecting and
  assessing regression and classification models. *Journal of Cheminformatics*, 6, 10.
  [doi:10.1186/1758-2946-6-10](https://doi.org/10.1186/1758-2946-6-10)
- Leeb, H., and Pötscher, B. M. (2005). Model selection and inference: facts and fiction. *Econometric Theory*, 21(1),
  21–59. [doi:10.1017/S0266466605050036](https://doi.org/10.1017/S0266466605050036)
- Lucic, M., Kurach, K., Michalski, M., Gelly, S., and Bousquet, O. (2018). Are GANs created equal? A large-scale
  study. *Advances in Neural Information Processing Systems 31*.
  <https://proceedings.neurips.cc/paper_files/paper/2018/hash/e46de7e1bcaaced9a54f1e9d0d2f800d-Abstract.html>
- Melis, G., Dyer, C., and Blunsom, P. (2018). On the state of the art of evaluation in neural language models.
  *International Conference on Learning Representations*. arXiv:1707.05589. <https://arxiv.org/abs/1707.05589>
- Moody, J. E. (1992). The effective number of parameters: an analysis of generalization and regularization in
  nonlinear learning systems. *Advances in Neural Information Processing Systems 4*, 847–854.
  <https://proceedings.neurips.cc/paper_files/paper/1991/hash/d64a340bcb633f536d56e51874281454-Abstract.html>
- Murata, N., Yoshizawa, S., and Amari, S. (1994). Network information criterion: determining the number of hidden
  units for an artificial neural network model. *IEEE Transactions on Neural Networks*, 5(6), 865–872.
  [doi:10.1109/72.329683](https://doi.org/10.1109/72.329683)
- Musgrave, K., Belongie, S., and Lim, S.-N. (2020). A metric learning reality check. *Computer Vision – ECCV 2020*,
  Lecture Notes in Computer Science 12370, 681–699. [doi:10.1007/978-3-030-58595-2_41](https://doi.org/10.1007/978-3-030-58595-2_41)
- Nadeau, C., and Bengio, Y. (2003). Inference for the generalization error. *Machine Learning*, 52(3), 239–281.
  [doi:10.1023/A:1024068626366](https://doi.org/10.1023/A:1024068626366)
- Roberts, D. R., Bahn, V., Ciuti, S., et al. (2017). Cross-validation strategies for data with temporal, spatial,
  hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929. [doi:10.1111/ecog.02881](https://doi.org/10.1111/ecog.02881)
- Saeb, S., Lonini, L., Jayaraman, A., Mohr, D. C., and Kording, K. P. (2017). The need to approximate the use-case in
  clinical machine learning. *GigaScience*, 6(5), gix019. [doi:10.1093/gigascience/gix019](https://doi.org/10.1093/gigascience/gix019)
- Shwartz-Ziv, R., and Armon, A. (2022). Tabular data: deep learning is not all you need. *Information Fusion*, 81,
  84–90. [doi:10.1016/j.inffus.2021.11.011](https://doi.org/10.1016/j.inffus.2021.11.011)
- Smith, G. (2018). Step away from stepwise. *Journal of Big Data*, 5, 32. [doi:10.1186/s40537-018-0143-6](https://doi.org/10.1186/s40537-018-0143-6)
- Strobl, C., Boulesteix, A.-L., Zeileis, A., and Hothorn, T. (2007). Bias in random forest variable importance
  measures: illustrations, sources and a solution. *BMC Bioinformatics*, 8, 25. [doi:10.1186/1471-2105-8-25](https://doi.org/10.1186/1471-2105-8-25)
- Tibshirani, R. (1996). Regression shrinkage and selection via the lasso. *Journal of the Royal Statistical Society,
  Series B*, 58(1), 267–288. [doi:10.1111/j.2517-6161.1996.tb02080.x](https://doi.org/10.1111/j.2517-6161.1996.tb02080.x)
- Tibshirani, R. J., and Tibshirani, R. (2009). A bias correction for the minimum error rate in cross-validation.
  *The Annals of Applied Statistics*, 3(2), 822–829. [doi:10.1214/08-AOAS224](https://doi.org/10.1214/08-AOAS224)
- Varma, S., and Simon, R. (2006). Bias in error estimation when using cross-validation for model selection. *BMC
  Bioinformatics*, 7, 91. [doi:10.1186/1471-2105-7-91](https://doi.org/10.1186/1471-2105-7-91)
- Varoquaux, G. (2018). Cross-validation failure: small sample sizes lead to large error bars. *NeuroImage*, 180,
  68–77. [doi:10.1016/j.neuroimage.2017.06.061](https://doi.org/10.1016/j.neuroimage.2017.06.061)
- Watanabe, S. (2009). *Algebraic Geometry and Statistical Learning Theory*. Cambridge University Press.
  [doi:10.1017/CBO9780511800474](https://doi.org/10.1017/CBO9780511800474)
- Watanabe, S. (2010). Asymptotic equivalence of Bayes cross validation and widely applicable information criterion in
  singular learning theory. *Journal of Machine Learning Research*, 11, 3571–3594. <https://jmlr.org/papers/v11/watanabe10a.html>
- Watanabe, S. (2013). A widely applicable Bayesian information criterion. *Journal of Machine Learning Research*, 14,
  867–897. <https://jmlr.org/papers/v14/watanabe13a.html>
- Whittingham, M. J., Stephens, P. A., Bradbury, R. B., and Freckleton, R. P. (2006). Why do we still use stepwise
  modelling in ecology and behaviour? *Journal of Animal Ecology*, 75(5), 1182–1189.
  [doi:10.1111/j.1365-2656.2006.01141.x](https://doi.org/10.1111/j.1365-2656.2006.01141.x)
- Ye, J. (1998). On measuring and correcting the effects of data mining and model selection. *Journal of the American
  Statistical Association*, 93(441), 120–131. [doi:10.1080/01621459.1998.10474094](https://doi.org/10.1080/01621459.1998.10474094)
- Zhang, C., Bengio, S., Hardt, M., Recht, B., and Vinyals, O. (2021). Understanding deep learning (still) requires
  rethinking generalization. *Communications of the ACM*, 64(3), 107–115. [doi:10.1145/3446776](https://doi.org/10.1145/3446776)
- Zou, H., and Hastie, T. (2005). Regularization and variable selection via the elastic net. *Journal of the Royal
  Statistical Society, Series B*, 67(2), 301–320. [doi:10.1111/j.1467-9868.2005.00503.x](https://doi.org/10.1111/j.1467-9868.2005.00503.x)

## Versions

- **0.1** (2026-12-16): first draft, for review by someone in the field.
