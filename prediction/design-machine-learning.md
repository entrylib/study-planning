# Prediction: designing a machine-learning study

Version 0.1 (draft, to be reviewed by someone who works in the field) · 2026-12-18

The choices made before any model is scored, in a study that fits machine-learning models (neural networks, trees and
their ensembles, k-nearest neighbours, kernel methods, regularised regressions) and judges how well they predict. What
the predictions are scored by is in [evaluation.md](evaluation.md); time series follow
[design-forecasting.md](design-forecasting.md), whose entries this guide points to and does not repeat; the routes are
in [README.md](README.md).

Terms, used with one meaning each: the **test set** is the data held back for the final evaluation; the **training
set** is everything else. A **validation set** is a part of the training set held out from fitting, on which models
are chosen; the **validation error** is the error on it. In k-fold **cross-validation**, the training set is split
into k **folds**, each serving once as the validation set. **Model selection** is every choice about the model made
from the data: its form, structure, inputs, hyperparameters, and when its training stops.

## Principle

Every choice made from the data is part of the learning procedure: it is made on the training set, by validation
error, and the test set judges the whole procedure once, split as the model will be used (Hastie, Tibshirani and
Friedman 2009, chapter 7; Kapoor and Narayanan 2023).

## task

- **When:** any study. The split follows from it.
- **Default:** say how the cases the model will be used on arrive (new records of known units, new units, new sites,
  later times), and split so that the test set stands to the training set as they will: by unit
  ([grouping](#grouping)), by site, or by time ([time-order](#time-order)). Split at random only when the cases are
  independent and the model will be used on the same population.
- **Why:** an evaluation shows how the model does in use only if its split mimics that use: record-wise splits
  massively overestimated accuracy where the model would be used on new subjects (Saeb et al. 2017). Performance on
  new cases from the same population need not carry over to other places or periods (Justice, Covinsky and Berlin
  1999).
- **Record:** the units, and how the cases the model will be used on arrive (asked of the person who supervises).
- **References:** Saeb et al. 2017; Justice, Covinsky and Berlin 1999.

## time-order

- **When:** the data have a time order, and the model will predict later cases.
- **Default:** time series follow [test-set](design-forecasting.md#test-set),
  [rolling-origin](design-forecasting.md#rolling-origin) and [tuning](design-forecasting.md#tuning). Other records
  collected over time (transactions, patient records) are split the same way: the test set is the latest period, and
  each validation set comes after the data its model is fitted on.
- **Why:** a model's performance is often limited to the period it was developed in (Justice, Covinsky and Berlin
  1999).
- **Record:** the time variable, and the periods of the training, validation and test sets.
- **References:** Justice, Covinsky and Berlin 1999.

## test-set

- **When:** any study, before any exploration or fitting.
- **Default:** as in [test-set](design-forecasting.md#test-set): set aside before anything else, not sized as a fixed
  share, and not looked at until the final evaluation, which uses it once. Size it by the precision the study needs,
  for its measure or for the difference between methods. That size depends on the measure, the outcome and the
  dependence between cases, so it is calculated for the case at hand: for error rates (Guyon et al. 1998); for
  continuous, binary and time-to-event outcomes (Riley et al. 2024).
  - **Exception:** with too few cases for a test set of that size, there is no test set, and [nested-cv](#nested-cv)
    estimates the error of the whole procedure.
  - **Exception:** a benchmark's published split is used as it is.
- **Why:** with small samples, the error bars of a held-out estimate are wide (Varoquaux 2018). A test set used to
  choose a model no longer estimates that model's error (Cawley and Talbot 2010).
- **Avoid:**
  - Testing, changing the model and testing again. If it happened, say how often.
  - Refitting on all the data and reporting the test-set estimate, with its interval, as the refitted model's (Bates,
    Hastie and Tibshirani 2024).
- **Record:** the size of the test set and its calculation (the precision needed is asked of the person who
  supervises); how many times the test set was used.
- **References:** Guyon et al. 1998; Riley et al. 2024; Varoquaux 2018; Cawley and Talbot 2010; Bates, Hastie and
  Tibshirani 2024.

## grouping

- **When:** several records come from one unit (a patient's visits, a subject's sensor windows, images of one object),
  or the data are spatial or nested.
- **Default:** put every record of a unit in one set and one fold (grouped k-fold); split spatial data in blocks.
- **Why:** record-wise cross-validation massively overestimated accuracy (Saeb et al. 2017); ignoring spatial,
  temporal or hierarchical structure seriously underestimates the error, and blocking corrects it (Roberts et al.
  2017).
- **Record:** the grouping variable or the blocks.
- **References:** Saeb et al. 2017; Roberts et al. 2017.

## cross-validation

- **When:** models are chosen on the training set, or the error is estimated without a test set.
- **Default:** k-fold cross-validation, with k chosen for the sample size: large enough that models fitted on
  (k − 1)/k of the training set are nearly as good as one fitted on all of it, and no larger. Check it on the learning
  curve (the validation error against the size of the training sample, for example at 50%, 70% and 90% of the
  training set): where it is flat, few folds suffice; where it still falls, more folds, repeated. Use one partition
  into folds, fixed before the runs (from a seed in the plan) and shared by every candidate: every model, input set
  and hyperparameter value. Compare candidates by their differences fold by fold, and repeat over new partitions when
  the computation allows. With rare classes, stratify the folds by class (within groups, when [grouping](#grouping)
  applies).
  - **Exception:** with large data or costly fits, one validation set, sized as the [test-set](#test-set) is.
  - **Note:** the literature mostly uses k = 5 or 10 (Breiman and Spector 1992; Kohavi 1995; Hastie, Tibshirani and
    Friedman 2009, section 7.10.1). These are heuristics, drawn from simulations and experiments on particular data,
    and fit only where the learning curve is flat at 80–90% of the training set; a plan that uses them shows that it
    is.
- **Why:**
  - Each model is fitted on (k − 1)/k of the training set, so cross-validation overstates the error by as much as the
    learning curve still falls there (Hastie, Tibshirani and Friedman 2009, section 7.10.1). Beyond about 10 folds, its
    variance hardly falls (Arlot and Lerasle 2016). For choosing among models, larger validation folds choose more
    reliably: leave-one-out does not choose the right model even as the sample grows (Shao 1993), and the split
    needed depends on the models compared (Yang 2007; Arlot and Celisse 2010).
  - Candidates scored on different folds differ by their cases as well as by their models; on the same folds, the
    difference is the models', which the paired tests of [comparisons](#comparisons) rest on. One partition is one
    draw, and repeating it gives stabler choices (Krstajić et al. 2014).
  - How the folds are drawn shifts the data between them, and worse schemes need more repetitions (Moreno-Torres,
    Sáez and Herrera 2012); stratified ten-fold cross-validation chose models best in Kohavi 1995.
- **Avoid:**
  - Random folds drawn anew for each candidate.
  - A confidence interval from fold errors treated as independent (Bengio and Grandvalet 2004; Bates, Hastie and
    Tibshirani 2024).
- **Record:** k and the learning curve that supports it, the number of repetitions, the seed of the partition, and
  the stratification.
- **References:** Hastie, Tibshirani and Friedman 2009; Arlot and Lerasle 2016; Shao 1993; Yang 2007; Arlot and
  Celisse 2010; Breiman and Spector 1992; Kohavi 1995; Krstajić et al. 2014; Moreno-Torres, Sáez and Herrera 2012;
  Bengio and Grandvalet 2004; Bates, Hastie and Tibshirani 2024.

## nested-cv

- **When:** there is no test set, and the learning procedure includes model selection.
- **Default:** nested cross-validation: an inner cross-validation within each outer training fold makes every choice,
  and the outer folds, which took no part in it, estimate the error of the whole procedure.
- **Why:** the cross-validation error of the model it chose is substantially biased, even on data with no signal,
  while the nested estimate is nearly unbiased (Varma and Simon 2006) and its intervals cover about as they should
  (Bates, Hastie and Tibshirani 2024).
- **Record:** k and the repetitions of the inner and the outer cross-validation.
- **References:** Varma and Simon 2006; Bates, Hastie and Tibshirani 2024.

## leakage

- **When:** any study.
- **Default:** apply the leakage rule of [test-set](design-forecasting.md#test-set) within each fold: every step
  that learns from data (imputation, scaling, encoding, resampling of rare classes, feature selection, dimension
  reduction) is fitted on the training folds, as one pipeline, and applied unchanged to the validation fold. Remove
  exact and near duplicates across the training, validation and test sets.
- **Why:** selecting genes on all the data before cross-validation made prediction rules look nearly error-free
  (Ambroise and McLachlan 2002); leakage was found in 294 papers across 17 fields (Kapoor and Narayanan 2023); 3.3% of
  the CIFAR-10 and 10% of the CIFAR-100 test images had duplicates in the training sets (Barz and Denzler 2020).
- **Avoid:**
  - Preprocessing, feature selection or oversampling (SMOTE and the like) before splitting.
- **Record:** the steps of the pipeline; how duplicates were looked for.
- **References:** Ambroise and McLachlan 2002; Kapoor and Narayanan 2023; Barz and Denzler 2020.

## tuning

- **When:** hyperparameters, the structure, or when training stops are chosen from the data.
- **Default:** as in [tuning](design-forecasting.md#tuning) (the same budget for every method, baselines included;
  never on the test set), with [cross-validation](#cross-validation) in place of the rolling origin, and by the
  measure the study evaluates with ([measures](design-forecasting.md#measures)). Fix the search space and the budget
  in the plan, search at random rather than on a grid, and stop training early on a validation set.
- **Why:** tuned equally, older models matched or beat newer ones: LSTMs in language modelling (Melis, Dyer and
  Blunsom 2018), generative adversarial networks (Lucic et al. 2018), metric learning (Musgrave, Belongie and Lim
  2020). Random search finds settings as good in fewer trials when few hyperparameters matter (Bergstra and Bengio
  2012).
- **Record:** for each method, the search space, the search method and the budget.
- **References:** Melis, Dyer and Blunsom 2018; Lucic et al. 2018; Musgrave, Belongie and Lim 2020; Bergstra and
  Bengio 2012.

## validation-overfitting

- **When:** many candidates are compared on the same validation sets: a large search over hyperparameters,
  structures or input sets.
- **Default:** keep the search within what the validation data can bear, and prefer the simplest candidate whose
  validation error is within one standard error of the best (Hastie, Tibshirani and Friedman 2009, section 7.10.1).
  The chosen model's error is estimated on data the choice did not use: the [test-set](#test-set), or the outer folds
  of [nested-cv](#nested-cv).
- **Why:** the lowest of many validation errors is biased downward (Tibshirani and Tibshirani 2009); model selection
  can overfit the validation data as fitting overfits the training data (Cawley and Talbot 2010), and with thousands
  of candidates, cross-validation no longer estimated the error on new data (Rao, Fung and Rosales 2008).
- **Avoid:**
  - Reporting the best validation error as the chosen model's error.
  - Widening the search after seeing the validation errors.
- **Record:** the selection rule.
- **References:** Hastie, Tibshirani and Friedman 2009; Tibshirani and Tibshirani 2009; Cawley and Talbot 2010; Rao,
  Fung and Rosales 2008.

## information-criteria

- **When:** the structure or complexity of a flexible non-linear model is chosen (the layers and units of a neural
  network, the depth or leaves of trees, the number of trees or boosting rounds, the k of k-nearest neighbours, a
  kernel's width), or such models are compared with each other or with statistical models.
- **Default:** choose by validation error ([tuning](#tuning)), never by information criteria or another fit penalised
  by a count of parameters (adjusted R², Mallows' Cp).
  - **Exception:** regular statistical models estimated by maximum likelihood, with identifiable parameters and a
    stated likelihood (linear and generalised linear models, ETS, ARIMA) (Akaike 1974; Burnham and Anderson 2002).
  - **Exception:** Bayesian models used through their posterior: WAIC or WBIC, which are derived for singular models
    (Watanabe 2010; Watanabe 2013).
- **Why:** information criteria assume a regular model, fitted by maximum likelihood, with a known number of
  parameters (Akaike 1974; Watanabe 2013). Flexible models meet none of these:
  - Neural networks are singular: many weights give the same function, the approximations behind information
    criteria fail (Watanabe 2009; Watanabe 2013), and the likelihood ratio and the overfitting are larger than in
    regular models (Fukumizu 2003; Hagiwara 2002).
  - Training with weight decay, dropout or early stopping is not maximum likelihood, and the effective number of
    parameters is not the count of weights (Moody 1992); networks with more weights than cases still generalise
    (Zhang et al. 2021).
  - Trees, their ensembles and k-nearest neighbours have no likelihood and no count of parameters: their complexity is
    the degrees of freedom the fitting procedure spends, which are measured, not counted (Ye 1998).
  - Even in linear regression, Cp and adjusted R² were highly biased for choosing among submodels, unlike
    cross-validation (Breiman and Spector 1992).
- **Avoid:**
  - An information criterion computed from a loss that is not the log-likelihood of a stated model.
  - Information criteria compared between a flexible model and a statistical model, or across different data.
- **Record:** the selection criterion; where an information criterion is used, why the model is regular.
- **References:** Akaike 1974; Burnham and Anderson 2002; Watanabe 2009; Watanabe 2010; Watanabe 2013; Fukumizu 2003;
  Hagiwara 2002; Moody 1992; Zhang et al. 2021; Ye 1998; Breiman and Spector 1992.

## variable-selection

- **When:** the inputs are chosen from the data.
- **Default:** fix the inputs in advance from what is known of the problem, or let a regularised model choose them
  (the lasso, the elastic net), tuned by cross-validation. Any choice from the data is made within the training folds
  ([leakage](#leakage)).
- **Why:** the lasso chooses inputs and fits in one step (Tibshirani 1996), the elastic net also with correlated
  inputs (Zou and Hastie 2005); selection by significance gives biased estimates and models that do not hold up
  (Harrell 2015, section 4.3).
- **Avoid:**
  - Stepwise selection, by p-values or by information criteria (Whittingham et al. 2006; Smith 2018). P-values are
    the subject of [inference/analysis.md](../inference/analysis.md).
  - Impurity-based random-forest importance for inputs of different scales or numbers of categories (Strobl et al.
    2007).
- **Record:** how the inputs are chosen, and within which loop.
- **References:** Tibshirani 1996; Zou and Hastie 2005; Harrell 2015; Whittingham et al. 2006; Smith 2018; Strobl et
  al. 2007.

## baselines

- **When:** any comparison of methods.
- **Default:** as in [benchmarks](design-forecasting.md#benchmarks), with these baselines, tuned as the proposed method
  is: a constant (the mean, the most frequent class), a regularised linear or logistic regression, and for tabular
  data gradient-boosted trees.
- **Why:** on medium-sized tabular data, tree-based models remained the best (Grinsztajn, Oyallon and Varoquaux 2022),
  and deep models proposed for tabular data did worse than XGBoost on data sets other than their own (Shwartz-Ziv and
  Armon 2022).
- **Record:** each baseline, its tuning, and the package, function and version that produce it.
- **References:** Grinsztajn, Oyallon and Varoquaux 2022; Shwartz-Ziv and Armon 2022.

## comparisons

- **When:** methods are compared.
- **Default:** over several data sets, [many-series](evaluation.md#many-series). On one data set, a paired test on the
  same folds that allows for their overlapping training sets: the corrected resampled t-test (Nadeau and Bengio 2003)
  or the 5×2 cross-validation test (Dietterich 1998). Seeds: [seeds](design-forecasting.md#seeds); significance
  levels, effect sizes and multiple tests: [inference/analysis.md](../inference/analysis.md).
- **Why:** the training sets of different folds overlap, so a t-test that treats the folds as independent finds
  differences that are not there (Dietterich 1998; Nadeau and Bengio 2003).
- **Avoid:**
  - A t-test over folds or random splits as if they were independent.
- **Record:** the test and the resampling it runs on.
- **References:** Nadeau and Bengio 2003; Dietterich 1998.

## reporting

- **When:** any study.
- **Default:** follow the REFORMS checklist (Kapoor et al. 2024); for a clinical prediction model, TRIPOD+AI (Collins
  et al. 2024).
- **Why:** REFORMS sets out, by consensus across fields, what a study that uses machine learning reports so that its
  validity can be judged and it can be reproduced (Kapoor et al. 2024).
- **Record:** the checklist followed.
- **References:** Kapoor et al. 2024; Collins et al. 2024.

## References

- Akaike, H. (1974). A new look at the statistical model identification. *IEEE Transactions on Automatic Control*,
  19(6), 716–723. [doi:10.1109/TAC.1974.1100705](https://doi.org/10.1109/TAC.1974.1100705)
- Ambroise, C., and McLachlan, G. J. (2002). Selection bias in gene extraction on the basis of microarray
  gene-expression data. *Proceedings of the National Academy of Sciences*, 99(10), 6562–6566.
  [doi:10.1073/pnas.102102699](https://doi.org/10.1073/pnas.102102699)
- Arlot, S., and Lerasle, M. (2016). Choice of V for V-fold cross-validation in least-squares density estimation.
  *Journal of Machine Learning Research*, 17(208), 1–50. [jmlr.org/papers/v17/14-296](https://jmlr.org/papers/v17/14-296.html)
- Arlot, S., and Celisse, A. (2010). A survey of cross-validation procedures for model selection. *Statistics
  Surveys*, 4, 40–79. [doi:10.1214/09-SS054](https://doi.org/10.1214/09-SS054)
- Barz, B., and Denzler, J. (2020). Do we train on test data? Purging CIFAR of near-duplicates. *Journal of Imaging*,
  6(6), 41. [doi:10.3390/jimaging6060041](https://doi.org/10.3390/jimaging6060041)
- Bates, S., Hastie, T., and Tibshirani, R. (2024). Cross-validation: what does it estimate and how well does it do it?
  *Journal of the American Statistical Association*, 119(546), 1434–1445.
  [doi:10.1080/01621459.2023.2197686](https://doi.org/10.1080/01621459.2023.2197686)
- Bengio, Y., and Grandvalet, Y. (2004). No unbiased estimator of the variance of K-fold cross-validation. *Journal of
  Machine Learning Research*, 5, 1089–1105. [jmlr.org/papers/v5/grandvalet04a](https://jmlr.org/papers/v5/grandvalet04a.html)
- Bergstra, J., and Bengio, Y. (2012). Random search for hyper-parameter optimization. *Journal of Machine Learning
  Research*, 13, 281–305. [jmlr.org/papers/v13/bergstra12a](https://jmlr.org/papers/v13/bergstra12a.html)
- Breiman, L., and Spector, P. (1992). Submodel selection and evaluation in regression. The X-random case.
  *International Statistical Review*, 60(3), 291–319. [doi:10.2307/1403680](https://doi.org/10.2307/1403680)
- Burnham, K. P., and Anderson, D. R. (2002). *Model Selection and Multimodel Inference: A Practical
  Information-Theoretic Approach* (2nd ed.). Springer. [doi:10.1007/b97636](https://doi.org/10.1007/b97636)
- Cawley, G. C., and Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent selection bias in
  performance evaluation. *Journal of Machine Learning Research*, 11, 2079–2107.
  [jmlr.org/papers/v11/cawley10a](https://jmlr.org/papers/v11/cawley10a.html)
- Collins, G. S., Moons, K. G. M., Dhiman, P., et al. (2024). TRIPOD+AI statement: updated guidance for reporting
  clinical prediction models that use regression or machine learning methods. *BMJ*, 385, e078378.
  [doi:10.1136/bmj-2023-078378](https://doi.org/10.1136/bmj-2023-078378)
- Dietterich, T. G. (1998). Approximate statistical tests for comparing supervised classification learning algorithms.
  *Neural Computation*, 10(7), 1895–1923. [doi:10.1162/089976698300017197](https://doi.org/10.1162/089976698300017197)
- Fukumizu, K. (2003). Likelihood ratio of unidentifiable models and multilayer neural networks. *The Annals of
  Statistics*, 31(3), 833–851. [doi:10.1214/aos/1056562464](https://doi.org/10.1214/aos/1056562464)
- Grinsztajn, L., Oyallon, E., and Varoquaux, G. (2022). Why do tree-based models still outperform deep learning on
  typical tabular data? *Advances in Neural Information Processing Systems 35, Datasets and Benchmarks Track*.
  [proceedings.neurips.cc](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html)
- Guyon, I., Makhoul, J., Schwartz, R., and Vapnik, V. (1998). What size test set gives good error rate estimates?
  *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 20(1), 52–64.
  [doi:10.1109/34.655649](https://doi.org/10.1109/34.655649)
- Hagiwara, K. (2002). On the problem in model selection of neural network regression in overrealizable scenario.
  *Neural Computation*, 14(8), 1979–2002. [doi:10.1162/089976602760128090](https://doi.org/10.1162/089976602760128090)
- Harrell, F. E. (2015). *Regression Modeling Strategies* (2nd ed.), chapter 4, Multivariable modeling strategies
  (section 4.3, Variable selection). Springer. [doi:10.1007/978-3-319-19425-7](https://doi.org/10.1007/978-3-319-19425-7)
- Hastie, T., Tibshirani, R., and Friedman, J. (2009). *The Elements of Statistical Learning* (2nd ed.), chapter 7,
  Model assessment and selection (section 7.10.1). Springer. [doi:10.1007/978-0-387-84858-7](https://doi.org/10.1007/978-0-387-84858-7)
- Justice, A. C., Covinsky, K. E., and Berlin, J. A. (1999). Assessing the generalizability of prognostic information.
  *Annals of Internal Medicine*, 130(6), 515–524. [doi:10.7326/0003-4819-130-6-199903160-00016](https://doi.org/10.7326/0003-4819-130-6-199903160-00016)
- Kapoor, S., and Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science.
  *Patterns*, 4(9), 100804. [doi:10.1016/j.patter.2023.100804](https://doi.org/10.1016/j.patter.2023.100804)
- Kapoor, S., Cantrell, E. M., Peng, K., et al. (2024). REFORMS: consensus-based recommendations for
  machine-learning-based science. *Science Advances*, 10(18), eadk3452. [doi:10.1126/sciadv.adk3452](https://doi.org/10.1126/sciadv.adk3452)
- Kohavi, R. (1995). A study of cross-validation and bootstrap for accuracy estimation and model selection.
  *Proceedings of the 14th International Joint Conference on Artificial Intelligence*, 2, 1137–1143.
  [ijcai.org/Proceedings/95-2/Papers/016.pdf](https://www.ijcai.org/Proceedings/95-2/Papers/016.pdf)
- Krstajić, D., Buturović, L. J., Leahy, D. E., and Thomas, S. (2014). Cross-validation pitfalls when selecting and
  assessing regression and classification models. *Journal of Cheminformatics*, 6, 10.
  [doi:10.1186/1758-2946-6-10](https://doi.org/10.1186/1758-2946-6-10)
- Lucic, M., Kurach, K., Michalski, M., Gelly, S., and Bousquet, O. (2018). Are GANs created equal? A large-scale
  study. *Advances in Neural Information Processing Systems 31*.
  [proceedings.neurips.cc](https://proceedings.neurips.cc/paper_files/paper/2018/hash/e46de7e1bcaaced9a54f1e9d0d2f800d-Abstract.html)
- Melis, G., Dyer, C., and Blunsom, P. (2018). On the state of the art of evaluation in neural language models.
  *International Conference on Learning Representations*. [arXiv:1707.05589](https://arxiv.org/abs/1707.05589)
- Moody, J. E. (1992). The effective number of parameters: an analysis of generalization and regularization in
  nonlinear learning systems. *Advances in Neural Information Processing Systems 4*, 847–854.
  [proceedings.neurips.cc](https://proceedings.neurips.cc/paper_files/paper/1991/hash/d64a340bcb633f536d56e51874281454-Abstract.html)
- Moreno-Torres, J. G., Sáez, J. A., and Herrera, F. (2012). Study on the impact of partition-induced dataset shift on
  k-fold cross-validation. *IEEE Transactions on Neural Networks and Learning Systems*, 23(8), 1304–1312.
  [doi:10.1109/TNNLS.2012.2199516](https://doi.org/10.1109/TNNLS.2012.2199516)
- Musgrave, K., Belongie, S., and Lim, S.-N. (2020). A metric learning reality check. *Computer Vision – ECCV 2020*,
  Lecture Notes in Computer Science 12370, 681–699. [doi:10.1007/978-3-030-58595-2_41](https://doi.org/10.1007/978-3-030-58595-2_41)
- Nadeau, C., and Bengio, Y. (2003). Inference for the generalization error. *Machine Learning*, 52(3), 239–281.
  [doi:10.1023/A:1024068626366](https://doi.org/10.1023/A:1024068626366)
- Rao, R. B., Fung, G., and Rosales, R. (2008). On the dangers of cross-validation. An experimental evaluation.
  *Proceedings of the 2008 SIAM International Conference on Data Mining*, 588–596.
  [doi:10.1137/1.9781611972788.54](https://doi.org/10.1137/1.9781611972788.54)
- Riley, R. D., Snell, K. I. E., Archer, L., et al. (2024). Evaluation of clinical prediction models (part 3):
  calculating the sample size required for an external validation study. *BMJ*, 384, e074821.
  [doi:10.1136/bmj-2023-074821](https://doi.org/10.1136/bmj-2023-074821)
- Roberts, D. R., Bahn, V., Ciuti, S., et al. (2017). Cross-validation strategies for data with temporal, spatial,
  hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929. [doi:10.1111/ecog.02881](https://doi.org/10.1111/ecog.02881)
- Saeb, S., Lonini, L., Jayaraman, A., Mohr, D. C., and Kording, K. P. (2017). The need to approximate the use-case in
  clinical machine learning. *GigaScience*, 6(5), gix019. [doi:10.1093/gigascience/gix019](https://doi.org/10.1093/gigascience/gix019)
- Shao, J. (1993). Linear model selection by cross-validation. *Journal of the American Statistical Association*,
  88(422), 486–494. [doi:10.1080/01621459.1993.10476299](https://doi.org/10.1080/01621459.1993.10476299)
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
  singular learning theory. *Journal of Machine Learning Research*, 11, 3571–3594.
  [jmlr.org/papers/v11/watanabe10a](https://jmlr.org/papers/v11/watanabe10a.html)
- Watanabe, S. (2013). A widely applicable Bayesian information criterion. *Journal of Machine Learning Research*, 14,
  867–897. [jmlr.org/papers/v14/watanabe13a](https://jmlr.org/papers/v14/watanabe13a.html)
- Whittingham, M. J., Stephens, P. A., Bradbury, R. B., and Freckleton, R. P. (2006). Why do we still use stepwise
  modelling in ecology and behaviour? *Journal of Animal Ecology*, 75(5), 1182–1189.
  [doi:10.1111/j.1365-2656.2006.01141.x](https://doi.org/10.1111/j.1365-2656.2006.01141.x)
- Yang, Y. (2007). Consistency of cross validation for comparing regression procedures. *The Annals of Statistics*,
  35(6), 2450–2473. [doi:10.1214/009053607000000514](https://doi.org/10.1214/009053607000000514)
- Ye, J. (1998). On measuring and correcting the effects of data mining and model selection. *Journal of the American
  Statistical Association*, 93(441), 120–131. [doi:10.1080/01621459.1998.10474094](https://doi.org/10.1080/01621459.1998.10474094)
- Zhang, C., Bengio, S., Hardt, M., Recht, B., and Vinyals, O. (2021). Understanding deep learning (still) requires
  rethinking generalization. *Communications of the ACM*, 64(3), 107–115. [doi:10.1145/3446776](https://doi.org/10.1145/3446776)
- Zou, H., and Hastie, T. (2005). Regularization and variable selection via the elastic net. *Journal of the Royal
  Statistical Society, Series B*, 67(2), 301–320. [doi:10.1111/j.1467-9868.2005.00503.x](https://doi.org/10.1111/j.1467-9868.2005.00503.x)

## Versions

- **0.1** (2026-12-18): first draft, for review by someone in the field.
