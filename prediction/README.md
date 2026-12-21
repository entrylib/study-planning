# Prediction: forecasting, regression and classification

Guides for any study that evaluates predictions: point forecasts, quantiles, intervals or whole predictive
distributions, of time series, of a regression's outcome, or of a class. Read the route for your kind of study, entry
by entry; no study needs every entry.

| Guide | What it covers | Status |
|---|---|---|
| [design-forecasting.md](design-forecasting.md) | time series: the decision, the split, rolling origin, global models, horizons, benchmarks, data sets, tuning, seeds, reporting | draft, v0.2 |
| [evaluation.md](evaluation.md) | what each kind of prediction is scored by; aggregation over series; comparing many methods | draft, v0.9 |
| [design-machine-learning.md](design-machine-learning.md) | regression and classification, by machine learning or not: the split, grouping, cross-validation, leakage, tuning, model and variable selection, benchmarks (anchor `baselines`), comparisons, reporting | draft, v0.2 |

## Routes

### Forecasting experiment (time series)

1. Design, in this order: [decision](design-forecasting.md#decision), [test-set](design-forecasting.md#test-set); when one model is trained
   across series, [global-models](design-forecasting.md#global-models); [rolling-origin](design-forecasting.md#rolling-origin),
   [horizon](design-forecasting.md#horizon), [measures](design-forecasting.md#measures), [benchmarks](design-forecasting.md#benchmarks),
   [datasets](design-forecasting.md#datasets), [tuning](design-forecasting.md#tuning); for methods that use random numbers,
   [seeds](design-forecasting.md#seeds); then [reporting](design-forecasting.md#reporting).
2. Evaluation, by what the compared methods predict: [mean-forecasts](evaluation.md#mean-forecasts),
   [median-forecasts](evaluation.md#median-forecasts), [quantile-forecasts](evaluation.md#quantile-forecasts),
   [prediction-intervals](evaluation.md#prediction-intervals) or [distribution-forecasts](evaluation.md#distribution-forecasts);
   methods that predict different things: [same-target](evaluation.md#same-target).
3. Many series: [aggregation](evaluation.md#aggregation), [many-series](evaluation.md#many-series).
4. A measure proposed because others used it: [precedent](evaluation.md#precedent).
5. Comparing methods: [significance-level](../inference/analysis.md#significance-level),
   [effect-sizes](../inference/analysis.md#effect-sizes), [multiple-tests](../inference/analysis.md#multiple-tests),
   [no-difference](../inference/analysis.md#no-difference).

### Regression study

1. Design, in this order: [task](design-machine-learning.md#task), [time-order](design-machine-learning.md#time-order) when the data have a time
   order, [test-set](design-machine-learning.md#test-set), [grouping](design-machine-learning.md#grouping),
   [cross-validation](design-machine-learning.md#cross-validation), [nested-cv](design-machine-learning.md#nested-cv), [leakage](design-machine-learning.md#leakage),
   [baselines](design-machine-learning.md#baselines), [tuning](design-machine-learning.md#tuning), [validation-overfitting](design-machine-learning.md#validation-overfitting),
   [information-criteria](design-machine-learning.md#information-criteria), [variable-selection](design-machine-learning.md#variable-selection),
   [comparisons](design-machine-learning.md#comparisons); for methods that use random numbers, [seeds](design-forecasting.md#seeds); then
   [reporting](design-machine-learning.md#reporting).
2. Evaluation, by what the models predict: [mean-forecasts](evaluation.md#mean-forecasts) (a predicted mean),
   [median-forecasts](evaluation.md#median-forecasts), [quantile-forecasts](evaluation.md#quantile-forecasts),
   [prediction-intervals](evaluation.md#prediction-intervals) or [distribution-forecasts](evaluation.md#distribution-forecasts);
   [same-target](evaluation.md#same-target).
3. Several data sets: [aggregation](evaluation.md#aggregation) (without a time order, scaled by the error of predicting
   the training mean or median), [many-series](evaluation.md#many-series); [precedent](evaluation.md#precedent).
4. Comparing models: as for forecasting, step 5.

### Classification study

1. Design: as for regression, step 1.
2. Evaluation: [class-probabilities](evaluation.md#class-probabilities), [same-target](evaluation.md#same-target).
3. Several data sets: [many-series](evaluation.md#many-series); [precedent](evaluation.md#precedent).
4. Comparing classifiers: as for forecasting, step 5.

## Studies

Research that tests these defaults, as claimset lab records on the `claimset/<study>` branches of this repository,
with their code in `claimset-code/`:

- `prediction-good-practice`: [Evaluating forecasts and classifiers: which measures, scoring rules and tests to use](https://entrylib.org/p/2026.000008)
- `measure-rankings`: [Which forecast does each error measure reward?](https://entrylib.org/p/2026.000009)
- `smape-target`: [What does sMAPE reward? An analytical and simulation study](https://entrylib.org/p/2026.000013)
- `mape-target`: [What does MAPE reward? An analytical and simulation study](https://entrylib.org/p/2026.000023);
  its code is on the branch `claude/mape-target`, not yet in `claimset-code/`
- `zero-bias`: [What error measures reward among forecasts that pass a bias check](https://entrylib.org/p/2026.000025);
  its code is on the branch `claude/zero-bias`, not yet in `claimset-code/`
- `bias-first`: discontinued on 2026-12-09 and restarted as `zero-bias`; none of its results is reported.
- `prediction-simulations`: in progress.
