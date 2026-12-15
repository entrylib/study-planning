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
hypotheses a basis (PL1's analysis already says so). **[S]** Agree that Q2 starts in confirmation.

## 2. Aims

1. **Confirm the directions** that Section 2 of proofs.md derives for one distribution (Results 2.1 to 2.7, with the
   small-tolerance result 1.6) on finite test sets, where the selected forecast is chosen on the test set, around
   $\bar y$, not around $\mu$.
2. **Estimate how fast** the test set reaches the population answer: the share of test sets that put the selected
   forecast where the population constrained target lies, at each test-set length.
3. **Estimate MAPE where expected MAPE is infinite** (normal, Laplace, uniform with $c \ge 1/\sqrt3$, gamma with
   $c \ge 1$): the population says nothing there, and Result 2.3 says the limit is slow. This is an estimate, not a test.
4. **Estimate the price in RMSE** of each measure's selected forecast (Result 1.7) on test sets.

Out of scope, and said so in the claimset: forecast paths (Results 1.8, 1.9), regularisation (Results 1.2 to 1.5),
weighted quantiles (Results 2.4, 2.6). They are proved, not simulated. **[S]** Agree, or name any of them to simulate.

## 3. Data-generating mechanisms

The families are fixed by the brief (NT1 (5)). The parameters within them are proposals. The mean is $\mu = 100$ for the
continuous families. None of the exploration settings (TM19) is used, so every test set is new data.

| family | parameters | settings |
|---|---|---|
| normal, Laplace | $c \in \{0.1, 0.25, 0.5, 1\}$, negative actuals kept | 8 |
| uniform | $c \in \{0.1, 0.25, 0.5, 1\}$ (support reaches 0 at $c = 1/\sqrt3$), negatives kept | 4 |
| lognormal, gamma, inverse Gaussian | $c \in \{0.25, 0.5, 1, 1.5\}$ | 12 |
| bimodal | (a) $0.5\,N(50, 15^2) + 0.5\,N(150, 15^2)$; (b) $0.7\,N(80, 10^2) + 0.3\,N(147, 15^2)$ (mean 100.1) | 2 |
| intermittent $y = BZ$ | $p \in \{0.1, \dots, 0.9, 1\}$; $Z = 1 + W$, $W$ negative binomial, size 2, $\mathrm E[Z] \in \{2, 5, 10\}$ | 30 |

**[S]** The CV grids, and the two bimodal mixtures. The brief says only "bimodal". (a) is symmetric, so sMAPE should
forecast above the mean (Result 2.5). (b) is asymmetric, with the population answer computed per measure. Both differ from
the exploration mixture (means 60 and 140, sd 10).

## 4. Methods: the bias-first workflow on a test set

- **Test set:** $n$ independent draws. **[S]** $n \in \{20, 100, 1000, 10000\}$, from a short holdout to a large pooled
  one. Result 2.3 shows that MAPE needs very large $n$, which is why 10000 is in the grid.
- **Tolerance:** **[S]** $\delta \in \{0.01, 0.025, 0.05, 0.1\}$, from a strict tolerance to a loose one.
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
  the intermittent settings with $p < 1$, and right-skewed settings with a large CV. **[S]** Agree.
- **Repetitions:** $R = 1000$ test sets per setting and $n$. The largest Monte Carlo standard error of a share is
  $\sqrt{0.25/1000} = 0.016$, and 0.0095 for a share of 0.9. **[S]** $R$; 1000 is proposed. The same test sets serve every
  $\delta$ and every measure (common random numbers), so differences between measures are not seed noise.
- **Seeds:** one fixed seed per setting, derived from the setting's index, recorded in the plan.

Size: 56 settings × 4 lengths × 1000 repetitions = 224,000 test sets. Each is scored by 8 measures on at most 200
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

Each is recorded with `--basis theory`: the derivations of Q1 (proofs.md, the results named), checked by four
independent checkers and the supervisor. **[S]** The basis. Each says the same thing for one measure: *in every setting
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
- the number of test sets per setting with a zero actual (MAPE not computed) and with an actual below $\nu$ (msMAPE
  computed);
- the number of ties broken.

## 9. Open decisions for the supervisor

1. Q2 starts in confirmation, and paths and regularisation stay proved only (sections 1 and 2).
2. The CV grids and the two bimodal mixtures (section 3).
3. The test-set lengths $n$ and the tolerances $\delta$ (section 4).
4. $R = 1000$, and the msMAPE rule (section 4).
5. The basis of the hypotheses (section 6).
6. The decision rule: the deterministic 0.9 / 0.5 rule, or a frequentist test with your significance level (section 7).

## Reference

- Morris, T. P., White, I. R., and Crowther, M. J. (2019). Using simulation studies to evaluate statistical methods.
  *Statistics in Medicine*, 38(11), 2074–2102. doi:10.1002/sim.8086
