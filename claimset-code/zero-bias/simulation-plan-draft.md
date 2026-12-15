# Draft: the simulation question and its plan (for discussion, not yet recorded)

Study `zero-bias`. This is a draft to agree with the supervisor before anything enters the record. Once agreed, it is
written as a claimset draft (`--draft sim`: the question, its terms, the hypotheses and the plan), shown with
`claimset lab draft show sim`, and recorded with the supervisor's words. Choices marked **[S]** are the supervisor's to
make; each comes with a proposal. The rest are proposals that follow from the brief (NT1), the derivations (proofs.md,
revision 9) or good practice, with the source named.

The structure follows ADEMP (aims, data-generating mechanisms, estimands, methods, performance measures), with the Monte
Carlo standard error reported with each estimate (Morris, White and Crowther 2019; study-planning
`inference/design#simulation-studies`).

## 1. The question (Q2, in confirmation)

> On simulated test sets drawn from the distributions of the brief, where does the bias-first workflow put its selected
> forecast for each of RMSE, MAE, MAPE, sMAPE and msMAPE: at the lower end of the admissible interval, inside it, or at
> its upper end, and how often does that agree with the population constrained target derived in Q1, as the test set
> grows?

Q1 stays in exploration: the derivations are its result. Q2 starts in confirmation because the derivations give its
hypotheses a basis (PL1's analysis already says so). *Agreed by the supervisor.*

Q2 has two parts. **Part A** (sections 3 to 8) simulates test sets and confirms the directions. **Part B** (section 9)
confirms numerically, on the same distributions, the results that are proved but are not about directions: the
regularisation forms, the paths and the weighted quantiles. Its figures are the ones the claims will show.

## 2. Aims

1. **Confirm the directions** that Section 2 of proofs.md derives for one distribution (Results 2.1 to 2.7, with the
   small-tolerance result 1.6) on finite test sets, where the selected forecast is chosen on the test set, around
   $\bar y$, not around $\mu$.
2. **Estimate how fast** the test set reaches the population answer: the share of test sets that put the selected
   forecast where the population constrained target lies, at each test-set length.
3. **Estimate MAPE where expected MAPE is infinite** (normal, Laplace, uniform with $c \ge 1/\sqrt3$, gamma with
   $c \ge 1$): the population says nothing there, and Result 2.3 says the limit is slow. This is an estimate, not a test.
4. **Estimate the price in RMSE** of each measure's selected forecast (Result 1.7) on test sets.

5. **Confirm numerically the proved results that part A does not test** (part B): the constrained target and its price
   (Results 1.1, 1.6, 1.7), the penalised forms (1.2 to 1.5), the paths (1.8, 1.9), and the quantile forms of MAE, MAPE,
   sMAPE and msMAPE (2.2, 2.4, 2.6, 2.7), msMAPE beside sMAPE (Result 2.7, Lemma D), and draw the figures that illustrate them in the claims. The supervisor asked
   for this so that each of these claims is shown, not only proved.

## 3. Data-generating mechanisms

The families are fixed by the brief (NT1 (5)). The parameters within them are proposals. The mean is $\mu = 100$ for the
continuous families. None of the exploration settings (TM19) is used, so every test set is new data.

| family | parameters | settings |
|---|---|---|
| normal, Laplace | $c \in \{0.1, 0.25, 0.5, 1\}$, negative actuals kept | 8 |
| uniform | $c \in \{0.1, 0.25, 0.5, 1\}$ (support reaches 0 at $c = 1/\sqrt3$), negatives kept | 4 |
| lognormal | $c \in \{0.25, 0.75, 1, 1.5\}$ (not 0.5: section 10) | 4 |
| gamma, inverse Gaussian | $c \in \{0.25, 0.5, 1, 1.5\}$ | 8 |
| bimodal | (a) $0.5\,N(50, 15^2) + 0.5\,N(150, 15^2)$; (b) $0.7\,N(80, 10^2) + 0.3\,N(147, 15^2)$ (mean 100.1) | 2 |
| intermittent $y = BZ$ | $p \in \{0.1, \dots, 0.9, 1\}$; $Z = 1 + W$, $W$ negative binomial, size 2, $\mathrm E[Z] \in \{2, 5, 10\}$ | 30 |

*Agreed by the supervisor ("Accept section 3").* The CV grids, and the two bimodal mixtures. The brief says only "bimodal". (a) is symmetric, so sMAPE should
forecast above the mean (Result 2.5). (b) is asymmetric, with the population answer computed per measure. Both differ from
the exploration mixture (means 60 and 140, sd 10).

## 4. Methods: the bias-first workflow on a test set

- **Test set:** $n$ independent draws, $n \in \{6, 12, 100, 1000, 10000\}$: 6 is the shortest holdout, 12 a year of
  monthly data, and 10000 a large pooled test set. Result 2.3 shows that MAPE needs very large $n$, which is why 10000 is
  in the grid. *Agreed by the supervisor* ("Let's make the min n=6. And add 12, which is common on monthly data").
- **Tolerance:** $\delta \in \{0.01, 0.025, 0.05, 0.1\}$, from a strict tolerance to a loose one. *Agreed.*
- **All-zero test sets are skipped** (*agreed by the supervisor*: "yes to skipping all-zero test sets"). On an
  intermittent setting a test set can have every actual 0; then $\bar y = 0$, $I = \{0\}$, sMAPE and msMAPE are $0/0$ and
  MAPE is undefined. Such a test set is skipped for every measure, counted, and reported per setting. The shares are then
  shares of the test sets with at least one nonzero actual, and the tables say so. The chance of an all-zero test set is
  $(1-p)^n$: 0.53 for $p = 0.1$, $n = 6$, and 0.28 for $n = 12$, so those cells rest on fewer test sets (about 470 and
  720 of 1000), with a larger Monte Carlo standard error (at most 0.023 and 0.019).
- **Candidates:** a regular grid of constant forecasts $\{kh : k = 0, 1, \dots\}$ with $h = \mu/1000$. Result 2.3's grid
  condition needs $h < 2\delta\mu$. Here $h = 0.001\mu$ and $2\delta\mu \ge 0.02\mu$, so every interval $I$ holds at least
  20 grid points.
- **Selection:** keep the candidates with $|g - \bar y| \le \delta\bar y$. Among them, choose the one with the lowest
  test-set measure, the lowest candidate if there is a tie. Do this for each measure: RMSE, MAE, MAPE (only when no actual
  is 0), sMAPE, and msMAPE with $\nu \in \{0.1, 0.5, 1\}$.
- **msMAPE, computed only where it differs from sMAPE (NT1 (6)).** On a test set with every actual at least $\nu$, the two
  are equal at every candidate (Lemma D (1)), so the selected forecast is the same. Proposal: compute msMAPE on every test
  set with nonnegative actuals, and report for each setting the share of test sets on which it equals sMAPE exactly (the
  equivalence the brief asks to record). Report msMAPE separately only where that share is below 1. In practice that is
  the intermittent settings with $p < 1$, and right-skewed settings with a large CV. *Agreed by the supervisor.*
- **Repetitions:** $R = 1000$ test sets per setting and $n$. The largest Monte Carlo standard error of a share is
  $\sqrt{0.25/1000} = 0.016$, and 0.0095 for a share of 0.9. *Agreed by the supervisor* ("Accept R and msMAPE"). The same test sets serve every
  $\delta$ and every measure (common random numbers), so differences between measures are not seed noise.
- **Seeds:** one fixed seed per setting, derived from the setting's index, recorded in the plan.

Size: 56 settings × 5 lengths × 1000 repetitions = 280,000 test sets. Each is scored by 7 measures (msMAPE once for each $\nu$) on about 200
candidates. That is minutes to tens of minutes, vectorised.

## 5. The prediction, fixed before any test set is drawn

For every setting, $\delta$ and measure, the population constrained target $f^*_M(\delta)$ is computed and written to
`predictions.json`, which the plan hashes as its data. It is computed by quadrature, or by exact sums for the
intermittent settings. The file records its position: lower end of $A_\delta$, inside, or upper end. Where expected MAPE is
infinite, it records "none". The computation uses the proved results only through the measures' definitions: it minimises
$L_M$ over $A_\delta$ directly. It is recorded as an exploratory run before the plan, on the brief's distributions. It
draws no test set, so it reveals nothing about the simulation's outcome.

For each family, what proofs.md predicts at small $\delta$, and the file checks it setting by setting:

| actuals | RMSE | MAE | MAPE | sMAPE | msMAPE |
|---|---|---|---|---|---|
| right-skewed | inside (at $\bar y$) | lower end | lower end ($c < 1$ for gamma) | lower end | lower end ($\nu \le \mu/3$) |
| symmetric | inside | inside | uniform $c < 1/\sqrt3$: lower end; else none (estimate) | upper end | not computed (negatives) |
| intermittent, $p < 1$ | inside | lower end if $p < 1/2$, else from the file | undefined | upper end | sign of Result 2.7's sum |
| bimodal | inside | from the file | from the file | from the file | where $y \ge 0$, from the file |

## 6. Hypotheses (Q2)

*Agreed by the supervisor: the first option, `--basis exploration`.* The two truthful options (lab record rule L40; the tool writes the hypothesis's origin from it):

- **Proposed: `--basis exploration`**, `--prompted-by` the Q1 hypotheses each one restates (for S1: H3, H9, H22;
  S2: H4, H8, H34; S3: H5, H7, H10; S4: H11, H29; S5 to S9: the Q1 hypotheses of the results named), with `--new-data`
  saying what is new: test sets drawn with fresh seeds, from settings Q1 never drew a test set from (NT26). This matches
  how the study was agreed: the derivations are the exploration, and the simulations are the confirmation. The
  claimset then shows the chain from Q1 to Q2, and a reader sees that the hypotheses are the study's own.
- **`--basis theory`**, `--basis-ref` NT24 and the Q1 hypotheses, `--basis-text` "proved in Q1 (proofs.md, revision 9),
  checked by four independent checks and by the supervisor". Also true, since the hypotheses follow from proofs and
  not from patterns in runs. But it presents a theory the study derived itself as if it came from outside, and
  `claimset lab next` already lists those Q1 hypotheses as having come out of the exploration of Q1.

Each says the same thing for one measure: *in every setting
where the prediction file places $f^*_M(\delta)$ at an end of $A_\delta$, the selected forecast lies at that end of $I$ on
a share of test sets that rises towards 1 as $n$ grows; and where it places $f^*_M(\delta)$ inside, the selected forecast
lies inside $I$ on such a share.*

- **S1 MAE** (Results 1.6, 2.2): right-skewed: lower end; symmetric: inside; intermittent: per the file.
- **S2 MAPE, where $\mathrm E[1/|y|] < \infty$** (Results 1.6, 2.3): right-skewed, and uniform with $c < 1/\sqrt3$: lower
  end.
- **S3 sMAPE** (Results 1.6, 2.5): right-skewed: lower end; symmetric and intermittent: upper end.
- **S4 msMAPE** (Results 1.6, 2.7): right-skewed with $\nu \le \mu/3$: lower end; intermittent: the side Result 2.7's
  sum gives.
- **RMSE** gets no hypothesis. By Result 1.10 the selected forecast is within $h$ of $\bar y$ on every test set. That is
  checked as a diagnostic (any test set where it fails is a code error).

## 7. Performance measures and the decision rule

For each setting, $\delta$, $n$ and measure:
- the share of test sets selecting the lower end, inside, and the upper end, each with its Monte Carlo standard error;
- the mean relative bias of the selected forecast against $\bar y$ and against $\mu$, each with its Monte Carlo standard
  error;
- the ratio of the selected forecast's test-set RMSE to that of $\bar y$ (Aim 4).

All of these are estimands of an estimation plan, reported as tables (aims 2 to 4).

The hypotheses are decided at the largest $n$, on the settings the file places at an end or inside, by a fixed rule.
**[S]** The rule and its thresholds. Proposal (deterministic, on the Monte Carlo estimates):
- **supported:** in every such setting, the share at the predicted position is at least 0.9;
- **not supported:** in some such setting, the share at the opposite end is at least 0.5;
- otherwise **inconclusive**.

The 0.9 threshold is not from the literature; it is a choice of what "rises towards 1" must reach at $n = 10000$. The
alternative is a frequentist rule on each share (a one-sided test that it exceeds 0.5, Holm-corrected across settings),
with the significance level yours to choose (study-planning `inference/analysis#significance-level`, `#multiple-tests`).

Two cases are excluded from the decision, and the plan declares them as exclusions:
- **Near-ties:** settings where the population target lies within $h$ of an end of $A_\delta$. There the position is not
  determined at the grid's resolution, so the share there is not a test of the position.
- **Settings outside a result's conditions:** for example MAPE with zeros, or msMAPE with negative actuals.

## 8. Diagnostics every run reports

- the number of test sets where RMSE's selected forecast is more than $h$ from $\bar y$ (must be 0);
- the number of test sets where $I$ held no grid point (must be 0, by the grid condition);
- the number of all-zero test sets skipped, per setting and $n$;
- the number of test sets per setting with a zero actual (MAPE not computed) and with an actual below $\nu$ (msMAPE
  computed);
- the number of ties broken.

## 9. Part B: numerical confirmation of the proved results, with the figures

**What is computed.** For each setting of section 3 where a result's conditions hold, the population quantities each
result describes are computed directly from the definitions: the measure $L_M$ by quadrature (exact sums for the
intermittent settings), and each forecast by minimising over a fine grid and then refining with a bounded scalar
minimiser, as `quantiles.py` does. Then each computed quantity is compared with what the result says. No formula from
proofs.md enters the computation of the forecasts, only the comparison. No test set is drawn: these are properties of the
distribution, so there is no Monte Carlo error.

**[S]** Also show each figure on one test set of length 1000, beside the population curve? Proposed: no. The proved
results are about the distribution, and on a test set the weighted quantiles are of a step function, which shows ties
and not the result. Result 1.10's statement for test sets is already checked in part A (the RMSE diagnostic).

| hypothesis | results | what is compared, in every setting where the conditions hold |
|---|---|---|
| **S5** constrained target | 1.1, 1.6, 1.7 | $f^*_M(\delta)$ exists and lies in $A_\delta$; at an end for every $\delta$ below the bound of Result 1.6; its RMSE price is at most $(\delta\mu)^2$ |
| **S6** penalised forms | 1.2 to 1.5, 1.8 | for RMSE, MAE and MAPE: the L1 and squared forecasts equal $f^*$ at the weights of Results 1.2 and 1.3; for every measure: the dead-zone forecast equals $f^*$ for every $\lambda > \bar\lambda$; $R(f_\lambda)$ is nonincreasing in $\lambda$ for all three penalties |
| **S7** MAE and MAPE quantiles | 2.2, 2.4, 1.9 | the forecast each problem selects equals the quantile the result names: of $F$ at level $\min\{q_+, F(\mu)\}$ (MAE); of $G$ at the level given by $\delta$, by $\lambda$ for the L1 penalty, and by $\lambda$ for the squared penalty (MAPE) |
| **S8** sMAPE quantiles | 2.6, 1.9 | at the forecast each problem selects, $Q_f(f)$ equals the level the result names; and the condition is necessary, not sufficient: the figure also marks every other forecast that meets it |

| **S9** msMAPE | 2.7, Lemma D, 1.4 | (a) where $\mathrm P(y < \nu) = 0$ (intermittent with $p = 1$), the msMAPE forecasts equal the sMAPE forecasts under the rule and under each penalty; elsewhere $|L_\nu(f) - L_{\mathrm{sMAPE}}(f)| \le \mathrm P(y < \nu)$ at every forecast; (b) intermittent, $\nu \le z_{\min}$: the target is at the end that the sign of Result 2.7's sum names, for $\delta$ below the bound of Result 1.6; (c) right-skewed, $\nu \le \mu/3$: the lower end; (d) the weighted quantile with the weight $a_\nu$ (zeros included), as in S8; (e) the dead-zone penalty is exact above $\bar\lambda$ for each $\nu$ |

Each has the same basis as S1 to S4.

**Data part B reuses.** A deterministic computation run again is the same data as the run that suggested the
hypothesis, whatever the seed (lab record, *New data*). Q1 computed the sign of the derivative at the mean, which is what
S5 uses to place the target at an end, for gamma and inverse Gaussian at CVs 0.5 and 1, lognormal at CV 1 (checks 1 and
2), and normal, Laplace and uniform at CV 1 (check 1; NT26). Those 8 settings are left out of S5's decision and reported
as exploratory, and the claim says so (*agreed by the supervisor*). Every other comparison of part B (the weights of the penalties,
$\bar\lambda$, the quantile levels, the msMAPE gap) was computed in Q1 only on the exploration settings and on lognormal
at CV 0.5, which section 3 no longer contains, so it is new data. S9 runs on every setting with nonnegative actuals and
$\mathrm P(y < \nu) > 0$, for $\nu \in \{0.1, 0.5, 1\}$, and on the intermittent settings with $p = 1$ for (a): the
equivalence the brief asks to record (NT1 (6)) is then shown both on test sets (part A) and in the population.

**Decision rule.** **[S]** The tolerance $\tau$. Proposed: $\tau = 10^{-4}$, relative to $\mu$ for forecasts and absolute
for levels and probabilities. That is coarse enough for quadrature and refinement errors, and fine enough that a wrong
level would be seen (the levels in `quantiles.py` differ by at least $10^{-2}$). A hypothesis is supported if every
comparison agrees within $\tau$, and every inequality holds up to $\tau$. Otherwise it is not supported, and the
disagreement is reported as an error in a proof or in the code, to be found before anything else is reported.

**The sMAPE jump** (Result 1.5): on which of the brief's settings the L1 path of sMAPE or msMAPE jumps is not known in
advance. Part B reports the settings where it does. If there are none, the figure uses the mixture of Result 1.5, labelled
as an exploration setting (TM19). In that case it illustrates a proved result and is not new data.

**The figures** (one panel per family: lognormal $c = 1$, normal $c = 0.25$, uniform $c = 0.25$, bimodal (b) and
intermittent $p = 0.3$, $\mathrm E[Z] = 5$, wherever the measure is defined). **[S]** These representative settings.

1. *Constrained target against $\delta$*: $f^*_M(\delta)/\mu - 1$ for the five measures, with the lines $\pm\delta$ (S5).
2. *Price in RMSE against $\delta$*, with the bound $(\delta\mu)^2$ (S5).
3. *Penalised paths*: $R(f_\lambda)$ against $\lambda$ for the L1, squared and dead-zone penalties, with $\bar\lambda$
   marked, for each measure (S6). The sMAPE panel shows the jump, if any.
4. *MAPE as a weighted quantile*: the distribution function of $G$, with the forecasts the rule, the L1 penalty and the
   squared penalty select marked at their levels, against $\delta$ or $\lambda$ (S7).
5. *MAE as a quantile*: the same for $F$ (S7).
6. *sMAPE as a weighted quantile*: $Q_f(f)$ and the named level against $f$. The curves cross at every forecast that
   meets the condition, and the selected one is marked (S8).
7. *msMAPE beside sMAPE on intermittent actuals*: $f^*(\delta)/\mu - 1$ against $p$, for sMAPE and msMAPE with
   $\nu = 0.1, 0.5, 1$, at $\delta = 0.05$, one panel for each $\mathrm E[Z] \in \{2, 5, 10\}$. The $p$ at which the sign of
   Result 2.7's sum changes is marked for each $\nu$: there the target moves from the upper end to the lower end. At
   $p = 1$ the curves meet (S9 (a), (b)).
8. *How far msMAPE is from sMAPE*: the largest $|L_\nu - L_{\mathrm{sMAPE}}|$ over $A_\delta$ against $\mathrm P(y < \nu)$, one
   point for each setting and $\nu$, below the line of equality (S9 (a)).
9. *msMAPE as a weighted quantile*: as figure 6, intermittent $p = 0.3$, $\mathrm E[Z] = 5$, for each $\nu$, with the weight
   the zeros carry shown (S9 (d)).

Figure 3 has an msMAPE panel for each $\nu$ (S9 (e)). Figure 1 shows msMAPE with $\nu = 1$ beside the other measures.

## 10. What Q1 has already seen of these distributions

*Recorded, as agreed:* TM19 is corrected (TM19.R2), and NT26 lists what Q1 used of the brief's families and the
consequence for this plan. What it says:

- **Population computations on the brief's families:** checks 1 and 2 computed population signs for lognormal, gamma,
  inverse Gaussian, normal, Laplace and uniform actuals at several CVs (`check-1/signs.py`, `check-2/signs_check.py`).
  `regularisation.py` and `quantiles.py` used lognormal with $c = 0.5$. These are population values: the kind of thing
  section 5's prediction file computes. They draw no test set, so they reveal nothing about part A's outcome. But part B
  is a population computation, so for part B they are not new data. Section 3 shares the CVs 0.1, 0.5 and 1 with those
  scripts. Part B is a check of proved identities, so this does not weaken it, but it should be stated.
- **Test sets:** check 4 drew test sets of length 200 and 2000 from lognormal $c = 0.5$ and applied the workflow with
  $\delta = 0.1$ (`check-4/testset.py`). Proposed: replace lognormal $c = 0.5$ in section 3 by $c = 0.75$, so part A draws
  no test set from a distribution whose test-set outcome has been seen.

Section 3's lognormal grid is now $\{0.25, 0.75, 1, 1.5\}$.

## 11. Open decisions for the supervisor

1. ~~Q2 starts in confirmation (section 1).~~ Agreed. Part B is added (section 9).
2. ~~The CV grids and the two bimodal mixtures (section 3).~~ Agreed.
3. ~~The test-set lengths $n$ and the tolerances $\delta$ (section 4).~~ Agreed: $n \in \{6, 12, 100, 1000, 10000\}$,
   all-zero test sets skipped.
4. ~~$R = 1000$, and the msMAPE rule (section 4).~~ Agreed.
5. ~~The basis of the hypotheses (section 6).~~ Agreed: `--basis exploration`, prompted by the Q1 hypotheses, with
   `--new-data`; the 8 settings Q1 computed are left out of S5's decision.
6. The decision rule: the deterministic 0.9 / 0.5 rule, or a frequentist test with your significance level (section 7).
7. Part B: the tolerance $\tau$, population only or also one test set, the representative settings for the figures,
   and the msMAPE demonstrations S9 and figures 7 to 9
   (section 9).
8. ~~The note on TM19's scope, and lognormal $c = 0.75$ in place of 0.5 (section 10).~~ Agreed and recorded (TM19.R2, NT26).

## Reference

- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. doi:10.1002/sim.8086
