# Draft: the simulation question and its plan (for discussion, not yet recorded)

Study `zero-bias`. This is a draft to agree with the supervisor before anything enters the record. Once agreed, it is
written as a claimset draft (`--draft sim`: the question, its terms, the hypotheses and the plan), shown with
`claimset lab draft show sim`, and recorded with the supervisor's words. Choices marked **[S]** are the supervisor's to
make; each comes with a proposal. The rest are proposals that follow from the brief (NT1), the derivations (proofs.md,
revision 11) or good practice, with the source named.

The structure follows ADEMP (aims, data-generating mechanisms, estimands, methods, performance measures), with the Monte
Carlo standard error reported with each estimate (Morris, White and Crowther 2019; study-planning
`inference/design#simulation-studies`).

## 1. The question (Q2, in confirmation)

> For each measure $M$ and tolerance $\delta$, the bias-first workflow defines a functional $T_{M,\delta}$ of the
> distribution function of the actuals: the minimiser of the expected measure $L_M$ over the forecasts within $\delta$ of the mean. On $n$
> actuals drawn from the distributions of the brief, where does the statistic $T_{M,\delta}(F_n)$ lie in its admissible
> interval (at the lower end, inside, or at the upper end), and how often is that where $T_{M,\delta}$ of the
> distribution they are drawn from lies, as $n$ grows?

Q1 stays in exploration: the derivations are its result. Q2 starts in confirmation because the derivations give its
hypotheses a basis (PL1's analysis already says so). *Agreed by the supervisor.*

**Terms.** Every result of proofs.md is about a distribution function of the actuals (TM1) and the constrained target
it has for each measure: that target is the functional $T_{M,\delta}$. The simulation names three things.
- A **draw** is one set of $n$ actuals drawn independently from one setting of section 3. $F_n$ is its distribution
  function (weight $1/n$ on each actual), $\bar y$ its mean and $I = [\bar y(1-\delta), \bar y(1+\delta)]$ its admissible
  interval.
- The **statistic** is $T_{M,\delta}(F_n)$, the constrained target of the draw. It is computed on the grid of candidate
  forecasts: the candidate the bias-first workflow keeps, which is within $h$ of the statistic for RMSE, MAE and MAPE
  (Result 1.10).
- The **setting's value** is $T_{M,\delta}(F)$, with $F$ the distribution function of the setting (the constrained target
  $f^*_M(\delta)$ of proofs.md). The derivations give its position; the hypotheses say that the statistic's position
  approaches it as $n$ grows.

The study does not choose a forecasting method. It asks what statistic each measure, constrained by the bias tolerance,
computes from the actuals, and where that statistic lies.

*Agreed by the supervisor: no separate notion of a test set ("You don't need to mention the
term "test set" at all").*

Q2 has two parts, both on the same draws. **Part A** (sections 3 to 8) confirms the directions: where the statistic lies
in $I$, and how that depends on $n$. **Part B** (section 9) confirms numerically, on each draw, the results
that are not about directions: the regularisation forms, the paths and the weighted quantiles. Its figures are the ones
the claims will show.

## 2. Aims

1. **Confirm the directions** that Section 2 of proofs.md derives (Results 2.1 to 2.7, with the small-tolerance result
   1.6) for each kind of actuals: for each $n$, where in $I$ the statistic lies.
2. **Estimate how fast** the statistic reaches the position of the setting's value: the share of draws on which the
   statistic lies where the setting's value lies, for each $n$.
3. **Estimate MAPE where expected MAPE is infinite** (normal, Laplace, uniform with $c \ge 1/\sqrt3$, gamma with
   $c \ge 1$): there the setting's value is not defined, and Result 2.3 says the statistic settles slowly. This is an
   estimate, not a test.
4. **Estimate the price in RMSE** of each measure's statistic (Result 1.7).
5. **Confirm numerically, on each draw, the proved results that part A does not test** (part B): the constrained target
   and its price (Results 1.1, 1.6, 1.7), the penalised forms (1.2 to 1.5), the paths (1.8, 1.9), the quantile forms of
   MAE, MAPE, sMAPE and msMAPE (2.2, 2.4, 2.6, 2.7), and msMAPE beside sMAPE (Result 2.7, Lemma D), and draw the figures
   that illustrate them in the claims. The supervisor asked for this so that each of these claims is shown, not only
   proved.

## 3. Data-generating mechanisms

The families are fixed by the brief (NT1 (5)). The mean is 100 for the continuous families. None of the exploration
settings (TM19) is used, so every draw is new data.

| family | parameters | settings |
|---|---|---|
| normal, Laplace | $c \in \{0.1, 0.25, 0.5, 1\}$, negative actuals kept | 8 |
| uniform | $c \in \{0.1, 0.25, 0.5, 1\}$ (support reaches 0 at $c = 1/\sqrt3$), negatives kept | 4 |
| lognormal | $c \in \{0.25, 0.75, 1, 1.5\}$ (not 0.5: section 10) | 4 |
| gamma, inverse Gaussian | $c \in \{0.25, 0.5, 1, 1.5\}$ | 8 |
| bimodal | (a) $0.5\,N(50, 15^2) + 0.5\,N(150, 15^2)$; (b) $0.7\,N(80, 10^2) + 0.3\,N(147, 15^2)$ (mean 100.1) | 2 |
| intermittent $y = BZ$ | $p \in \{0.1, \dots, 0.9, 1\}$; $Z = 1 + W$, $W$ negative binomial, size 2, $\mathrm E[Z] \in \{2, 5, 10\}$ | 30 |

*Agreed by the supervisor ("Accept section 3").* The brief says only "bimodal". (a) is symmetric, so sMAPE should
forecast above the mean (Result 2.5). (b) is asymmetric, with the setting's value computed per measure. Both differ from
the exploration mixture (means 60 and 140, sd 10).

## 4. Methods: the bias-first workflow on each draw

- **Number of actuals:** $n \in \{6, 12, 100, 1000, 10000\}$: 6 is the fewest, 12 a year of monthly data, and 10000 a
  large pool. Result 2.3 shows that MAPE needs very large $n$, which is why 10000 is in the grid. *Agreed by the
  supervisor* ("Let's make the min n=6. And add 12, which is common on monthly data").
- **Tolerance:** $\delta \in \{0.01, 0.025, 0.05, 0.1\}$, from a strict tolerance to a loose one. *Agreed.*
- **All-zero draws are skipped** (*agreed by the supervisor*: "yes to skipping all-zero test sets"). On an intermittent
  setting a draw can have every actual 0; then $\bar y = 0$, $I = \{0\}$, sMAPE and msMAPE are $0/0$ and MAPE is
  undefined. Such a draw is skipped for every measure, counted, and reported per setting. The shares are then shares of
  the draws with at least one nonzero actual, and the tables say so. The chance of an all-zero draw is $(1-p)^n$: 0.53 for
  $p = 0.1$, $n = 6$, and 0.28 for $n = 12$, so those cells rest on fewer draws (about 470 and 720 of 1000), with a
  larger Monte Carlo standard error (at most 0.023 and 0.019).
- **Candidates:** a regular grid of constant forecasts $\{kh : k = 0, 1, \dots\}$ with $h$ one thousandth of the
  setting's mean. Result 2.3's grid condition needs $h$ below twice $\delta$ times the mean, so every interval $I$ holds
  about 20 grid points or more.
- **Selection:** keep the candidates in $I$. Among them, choose the one with the lowest value of the measure on the
  actuals, the lowest candidate if there is a tie. Do this for each measure: RMSE, MAE, MAPE (only when no actual is 0),
  sMAPE, and msMAPE with $\nu \in \{0.1, 0.5, 1\}$.
- **msMAPE, computed only where it differs from sMAPE (NT1 (6)).** On a draw with every actual at least $\nu$, the two are
  equal at every candidate (Lemma D (1)), so the statistic is the same. msMAPE is computed on every draw with
  nonnegative actuals, and for each setting the share of draws on which it equals sMAPE exactly is reported (the
  equivalence the brief asks to record). msMAPE is reported separately only where that share is below 1: in practice the
  intermittent settings with $p < 1$, and right-skewed settings with a large CV. *Agreed by the supervisor.*
- **Repetitions:** $R = 1000$ draws per setting and $n$. The largest Monte Carlo standard error of a share is
  $\sqrt{0.25/1000} = 0.016$, and 0.0095 for a share of 0.9. *Agreed by the supervisor* ("Accept R and msMAPE"). The same
  draws serve every $\delta$ and every measure (common random numbers), so differences between measures are not seed
  noise.
- **Seeds:** one fixed seed per setting, derived from the setting's index, recorded in the plan.

Size: 56 settings × 5 values of $n$ × 1000 repetitions = 280,000 draws. Each is scored by 7 measures (msMAPE once for
each $\nu$) on about 200 candidates. That is minutes to tens of minutes, vectorised.

## 5. The prediction, fixed before any actual is drawn

For every setting, $\delta$ and measure, the setting's value $T_{M,\delta}(F)$ is computed and written to
`predictions.json`, which the plan hashes as its data. It is computed from the setting's distribution by quadrature, or by
exact sums for the intermittent settings. The file records its position: lower end of the admissible interval, inside, or
upper end. Where expected MAPE is infinite, it records "none". The computation uses the proved results only through the
measures' definitions: it minimises the measure over the interval directly. It is recorded as an exploratory run before
the plan. It draws no actuals, so it reveals nothing about the simulation's outcome.

For each family, what proofs.md predicts at small $\delta$, and the file checks it setting by setting:

| actuals | RMSE | MAE | MAPE | sMAPE | msMAPE |
|---|---|---|---|---|---|
| right-skewed | inside (at $\bar y$) | lower end | lower end ($c < 1$ for gamma) | lower end | lower end ($\nu$ at most a third of the mean) |
| symmetric | inside | inside | uniform $c < 1/\sqrt3$: lower end; else none (estimate) | upper end | not computed (negatives) |
| intermittent, $p < 1$ | inside | lower end if $p < 1/2$, else from the file | undefined | upper end | sign of Result 2.7's sum |
| bimodal | inside | from the file | from the file | from the file | where $y \ge 0$, from the file |

## 6. Hypotheses (Q2)

*Agreed by the supervisor:* each is recorded with `--basis exploration`, `--prompted-by` the Q1 hypotheses it restates
(for S1: H3, H9, H22; S2: H4, H8, H34; S3: H5, H7, H10; S4: H11, H29; S5 to S9: the Q1 hypotheses of the results named),
and `--new-data` saying what is new: draws with fresh seeds, from settings Q1 never drew actuals from (NT26). The
derivations are the exploration, and the simulations are the confirmation; the claimset shows the chain from Q1 to Q2.

S1 to S4 each say the same thing for one measure: *in every setting where the prediction file places the setting's value
at an end of its admissible interval, the statistic lies at that end of $I$ on a share of draws that rises towards 1 as
$n$ grows; and where it places it inside, the statistic lies inside $I$ on such a share.*

- **S1 MAE** (Results 1.6, 2.2): right-skewed: lower end; symmetric: inside; intermittent: per the file.
- **S2 MAPE, where $\mathrm E[1/|y|] < \infty$** (Results 1.6, 2.3): right-skewed, and uniform with $c < 1/\sqrt3$: lower
  end.
- **S3 sMAPE** (Results 1.6, 2.5): right-skewed: lower end; symmetric and intermittent: upper end.
- **S4 msMAPE** (Results 1.6, 2.7): right-skewed with $\nu$ at most a third of the mean: lower end; intermittent: the side
  Result 2.7's sum gives.
- **RMSE** gets no hypothesis. Its statistic is $\bar y$, and by Result 1.10 the candidate kept is within $h$ of it on every draw. That is
  checked as a diagnostic (any draw where it fails is a code error).

## 7. Performance measures and the decision rule

For each setting, $\delta$, $n$ and measure:
- the share of draws selecting the lower end, inside, and the upper end, each with its Monte Carlo standard error;
- the mean relative bias of the statistic against $\bar y$ and against the setting's mean, each with its Monte
  Carlo standard error;
- the ratio of the statistic's RMSE on the actuals to that of $\bar y$ (Aim 4).

All of these are estimands of an estimation plan, reported as tables (aims 2 to 4).

The hypotheses S1 to S4 are decided at $n = 10000$, on the settings the file places at an end or inside, by a fixed
rule. **[S]** The rule and its thresholds. Proposal (deterministic, on the Monte Carlo estimates):
- **supported:** in every such setting, the share at the predicted position is at least 0.9;
- **not supported:** in some such setting, the share at the opposite end is at least 0.5;
- otherwise **inconclusive**.

The 0.9 threshold is not from the literature; it is a choice of what "rises towards 1" must reach at $n = 10000$. The
alternative is a frequentist rule on each share (a one-sided test that it exceeds 0.5, Holm-corrected across settings),
with the significance level yours to choose (study-planning `inference/analysis#significance-level`, `#multiple-tests`).

Two cases are excluded from the decision, and the plan declares them as exclusions:
- **Near-ties:** settings where the setting's value lies within $h$ of an end of the admissible interval. There the
  position is not determined at the grid's resolution, so the share there is not a test of the position.
- **Settings outside a result's conditions:** for example MAPE with zeros, or msMAPE with negative actuals.

## 8. Diagnostics every run reports

- the number of draws where the candidate kept for RMSE is more than $h$ from $\bar y$ (must be 0);
- the number of draws where $I$ held no grid point (must be 0, by the grid condition);
- the number of all-zero draws skipped, per setting and $n$;
- the number of draws per setting with a zero actual (MAPE not computed) and with an actual below $\nu$ (msMAPE
  computed);
- the number of ties broken.

## 9. Part B: numerical confirmation on each draw, with the figures

**What is computed.** On each draw, with its own $\bar y$ and $I$, the quantities each result describes are computed from
the definitions alone: the value of each measure on the actuals at a forecast, and each forecast by minimising over a
fine grid of forecasts and then refining with a bounded scalar minimiser, as `quantiles.py` does. Then each is compared
with what the result says for those actuals. No formula of proofs.md enters the computation of the forecasts, only the
comparison. The actuals' distribution function $F$ is a step function, and so is $G$, the actuals weighted by $1/|y_t|$.
A quantile at level $q$ is then any $f$ with $F(f^-) \le q \le F(f)$, and the comparisons use that form.

**Which draws.** The first 100 draws of part A for each setting and $n$: 28,000 draws, each with the four tolerances and
a grid of weights $\lambda$ for each penalty. **[S]** 100 per setting and $n$. They come from settings Q1 drew no actuals
from (NT26), with fresh seeds, so every comparison is on new data.

| hypothesis | results | what is compared, on every draw where the conditions hold |
|---|---|---|
| **S5** constrained target | 1.1, 1.6, 1.7 | $f^*$ exists and lies in $I$; it is at the end of $I$ that the sign of the measure's slope at $\bar y$ names, for every $\delta$ below the bound of Result 1.6 for those actuals; its price in mean squared error over $\bar y$ is at most $(\delta\bar y)^2$ |
| **S6** penalised forms | 1.2 to 1.5, 1.8 | for RMSE, MAE and MAPE: $f^*$ minimises the L1 and squared penalised measures at the weights of Results 1.2 and 1.3 (one of the minimisers, Result 1.10); for every measure: the dead-zone forecast equals $f^*$ for every $\lambda > \bar\lambda$; $R(f_\lambda)$ is nonincreasing in $\lambda$ for all three penalties |
| **S7** MAE and MAPE quantiles | 2.2, 2.4, 1.9 | the forecast each problem selects is the quantile the result names: of $F$ at level $\min\{q_+, F(\bar y)\}$ (MAE); of $G$ at the level given by $\delta$, by $\lambda$ for the L1 penalty, and by $\lambda$ for the squared penalty (MAPE) |
| **S8** sMAPE quantiles | 2.6, 1.9 | at the forecast each problem selects, the weighted distribution function meets the level the result names; the condition is necessary, not sufficient: the figure also marks every other forecast that meets it |
| **S9** msMAPE | 2.7, Lemma D, 1.4 | (a) on a draw with every actual at least $\nu$, the msMAPE forecasts equal the sMAPE forecasts under the rule and under each penalty; on every draw the two measures differ by at most the share of actuals below $\nu$, at every forecast; (b) intermittent, $\nu \le z_{\min}$: the target is at the end that the sign of Result 2.7's sum names, for $\delta$ below the bound of Result 1.6; (c) right-skewed, $\nu \le \bar y/3$: the lower end; (d) the weighted quantile with the weight $a_\nu$ (zeros included), as in S8; (e) the dead-zone penalty is exact above $\bar\lambda$ for each $\nu$ |

Each has the same basis as S1 to S4. S9 runs on every draw with nonnegative actuals, for $\nu \in \{0.1, 0.5, 1\}$: on
the draws with every actual at least $\nu$ for (a), which records the equivalence the brief asks for (NT1 (6)), and on
the others for (b) to (e).

**Decision rule.** **[S]** The tolerance $\tau$. Proposed: $\tau = 10^{-4}$, relative to $\bar y$ for forecasts and
absolute for levels and shares. That is coarse enough for the refinement error, and fine enough that a wrong level would
be seen (the levels in `quantiles.py` differ by at least $10^{-2}$). A hypothesis is supported if every comparison agrees
within $\tau$ on every draw, and every inequality holds up to $\tau$. Otherwise it is not supported, and each draw where
it fails is reported, as an error in a proof or in the code, to be found before anything else is reported.

**The sMAPE jump** (Result 1.5): on which draws the L1 path of sMAPE or msMAPE jumps is not known in advance. Part B
counts them, per setting and $n$, and figure 3 shows one.

**The figures**: each from one draw of 100 actuals per family (lognormal $c = 1$, normal $c = 0.25$, uniform $c = 0.25$,
bimodal (b) and intermittent $p = 0.3$, $\mathrm E[Z] = 5$, wherever the measure is defined), the first of the setting.
**[S]** These settings and $n = 100$.

1. *Constrained target against $\delta$*: $f^*(\delta)/\bar y - 1$ for the five measures, with the lines $\pm\delta$ (S5).
2. *Price in mean squared error against $\delta$*, with the bound $(\delta\bar y)^2$ (S5).
3. *Penalised paths*: $R(f_\lambda)$ against $\lambda$ for the L1, squared and dead-zone penalties, with $\bar\lambda$
   marked, for each measure (S6). The sMAPE panel shows a draw where the path jumps.
4. *MAPE as a weighted quantile*: the step function $G$, with the forecasts the rule, the L1 penalty and the squared
   penalty select marked at their levels (S7).
5. *MAE as a quantile*: the same for $F$ (S7).
6. *sMAPE as a weighted quantile*: the weighted distribution function at $f$ and the named level, against $f$. They meet at
   every forecast that meets the condition, and the selected one is marked (S8).
7. *msMAPE beside sMAPE on intermittent actuals*: the mean over the 100 draws of $f^*(\delta)/\bar y - 1$ against $p$,
   for sMAPE and msMAPE with $\nu = 0.1, 0.5, 1$, at $\delta = 0.05$ and $n = 100$, one panel for each
   $\mathrm E[Z] \in \{2, 5, 10\}$. The $p$ at which the sign of Result 2.7's sum changes is marked for each $\nu$; at
   $p = 1$ the curves meet (S9 (a), (b)).
8. *How far msMAPE is from sMAPE*: on each draw, the largest gap between the two measures over $I$ against the share of
   actuals below $\nu$, below the line of equality (S9 (a)).
9. *msMAPE as a weighted quantile*: as figure 6, intermittent $p = 0.3$, $\mathrm E[Z] = 5$, for each $\nu$, with the weight
   the zeros carry shown (S9 (d)).

Figure 3 has an msMAPE panel for each $\nu$ (S9 (e)). Figure 1 shows msMAPE with $\nu = 1$ beside the other measures.

## 10. What Q1 has already seen of these distributions

*Recorded, as agreed:* TM19 is corrected, and NT26 lists what Q1 used of the brief's families. Q1 drew actuals from one
of them only: lognormal with $c = 0.5$ (check 4, `check-4/testset.py`, 200 and 2000 actuals, $\delta = 0.1$). Section 3
therefore uses $c = 0.75$ in its place, and every draw of Q2 is new data. Q1 also computed values of the distributions
themselves for several of the families (checks 1 and 2); those enter only the prediction file of section 5, which states
the settings' values.

## 11. Open decisions for the supervisor

1. ~~Q2 starts in confirmation (section 1).~~ Agreed. Part B is added (section 9).
2. ~~The CV grids and the two bimodal mixtures (section 3).~~ Agreed.
3. ~~The numbers of actuals $n$ and the tolerances $\delta$ (section 4).~~ Agreed: $n \in \{6, 12, 100, 1000, 10000\}$,
   all-zero draws skipped.
4. ~~$R = 1000$, and the msMAPE rule (section 4).~~ Agreed.
5. ~~The basis of the hypotheses (section 6).~~ Agreed: `--basis exploration`, prompted by the Q1 hypotheses, with
   `--new-data`.
6. The decision rule for S1 to S4: the deterministic 0.9 / 0.5 rule, or a frequentist test with your significance level
   (section 7).
7. Part B: the tolerance $\tau$, 100 draws per setting and $n$, and the figures' settings and $n = 100$ (section 9).
8. ~~The note on TM19's scope, and lognormal $c = 0.75$ in place of 0.5 (section 10).~~ Agreed and recorded (NT26).

## Reference

- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. doi:10.1002/sim.8086
