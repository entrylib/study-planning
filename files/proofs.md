# What error measures reward under a bias tolerance: derivations (exploration)

Study `zero-bias`, question Q1, exploratory plan PL1. These are the derivations of the exploration of Q1, revision 13.

**How this revision is organised.** Section 1 shows that minimising any measure subject to a bias tolerance is a
regularisation towards the mean, and writes it in two forms: the constrained form (Ivanov regularisation: minimise the
loss subject to a bound on a regulariser) and the penalised form (Tikhonov regularisation: minimise the loss plus a weight
times a penalty). It says for which measures the two forms select the same forecasts, and what holds for every measure:
the small-tolerance result, the price in squared error, forecast paths and the grid of candidates. Section 2 then says what the
regularised problem minimises, one measure at a time: RMSE, MAE, MAPE, sMAPE and msMAPE. The lemmas, which only serve the
proofs, are in the appendix.

**History.** Revisions 1, 2 and 3 were each checked by an independent checker (checks 1, 2 and 3, reports in `check-1/`,
`check-2/` and `check-3/`), and the next revision corrected every gap and every false statement each check found.
Revisions 5 and 6 removed what the sMAPE entry (entrylib:2026.000013@v7) and the MAPE entry (entrylib:2026.000023@v2)
prove about the measures alone and cite their claims instead. Revision 7 reorganises the results around regularisation, at
the supervisor's request, and adds three results: that the bias tolerance regularises every measure towards the mean
(Result 1.1: its opening paragraph and items (1) and (4)), that the squared penalty corresponds to the constraint for the convex measures when $\delta > 0$ (Result 1.3),
and that a dead-zone penalty is exact for every measure (Result 1.4). It checks them numerically in
`regularisation.py`. Revision 7 was checked by a fourth independent checker (check 4, `check-4/report.md`), and revision
8 corrects every gap and every false statement that check found: it states the two forms' correspondence as what is
proved, one direction each way (Results 1.2, 1.3 and 1.10); it no longer says that the constrained target reaches the
measure's target when that lies $\mu$ or more away from $\mu$ (Result 1.1 (4)); it states the pinball forms of Section 2
with a level on each side of the mean; and it corrects the numbers of the table of Result 1.4 that came from a scan and
a rounding artefact in `regularisation.py`. The supervisor checked revision 8 and found the proofs fine. Revision 9 adds,
at the supervisor's request, two results that state the weighted quantile explicitly: for MAPE (Result 2.4) and for sMAPE
(Result 2.6), checked numerically in `quantiles.py`. The results after them are renumbered: revision 8's 2.4 and 2.5 are
now 2.5 and 2.7. Revisions 10 and 11, at the supervisor's request ("They should be all about test sets by design", then
"You don't need to mention the term "test set" at all"), state every result for the actuals themselves (§0, *Actuals*):
$F$ is their distribution function and $\mu$ their mean, and a result stated with the distribution the actuals are drawn
from is what many actuals give. No result changes. Revision 12, at the supervisor's request ("Extend msMAPE claims and
derivations to the negative actuals"), applies the formula of the msMAPE term to negative actuals as it stands (§0) and
extends every result on msMAPE to them: Lemma A, Results 1.4, 1.6, 1.8 and 1.9, Result 2.7 and Lemmas D and E. One
result is new, the direction of msMAPE on symmetric actuals (Result 2.7, by Lemma D (4)). One changes in kind: an actual
below $-\nu$ has a negative weight, so the weighted-quantile reading of Result 1.9 holds for msMAPE only when no actual
lies below $-\nu$. The extension is checked numerically in `msmape_negative.py`. Revision 12 was checked by a fifth
independent checker (check 5, `check-5/report.md`), which found no gap in a proof and two sentences worded too strongly.
Revision 13 corrects them: the bound of Lemma D (2) can fail with negative actuals, and holds when none lies below
$-2\nu$; and the actuals in $(-\nu, 0)$ are named among what separates msMAPE from sMAPE (Result 2.7). On the checker's
observation it also states Lemma D (4), and with it the direction on symmetric actuals, for every $\nu > 0$ and not only
for $\nu \le \mu$.

**Numbering.** The results are numbered by section. Revision 6 numbered them R1 to R10:

| revision 6 | revisions 7 to 9 |
|---|---|
| R1 | Result 1.1, items (2), (4) and (5) and the paragraphs after its proof |
| R2 | Result 1.6 |
| R3, R4, R5 | split by measure: Results 2.2, 2.3, 2.5 and 2.7, under "By actuals" |
| R6 | Result 1.7 |
| R7 | Result 1.8; its cases (a) to (e) in Section 2, under "Paths" |
| R8 (main part, L1 penalty) | Result 1.2 |
| R8 (squared penalty) | Result 1.3 |
| R8 (MAE and the pinball loss) | Result 2.2, "Penalised form" |
| R8 (b) | Result 1.9 |
| R8 (c) | Result 2.3, "Penalised form" and "Paths" |
| R8 (d) | Result 1.5 |
| R9 | Result 1.10 |
| R10 | Result 2.3, "On the grid, and many actuals" |

The results support the hypotheses of the record as listed at the end. The hypotheses that predict what the bias-first workflow
selects on $n$ actuals are tested by simulation in the confirmation. Notation as in the record's terms (TM1 to TM21). The formulas are checked
numerically by `explore.py` on the exploration settings (TM19) only, in the exploratory runs RN3, RN4 and RN6, by the
checkers' scripts in RN5, RN7 and RN8, by `regularisation.py`, and, for msMAPE on negative actuals, by
`msmape_negative.py`.

What MAPE rewards is cited from Svetunkov (2026), *What does MAPE reward?*, entrylib:2026.000023@v2 (record sources SR16
to SR20 and SR22 to SR30), and what sMAPE and msMAPE reward from Svetunkov (2026), *What does sMAPE reward?*,
entrylib:2026.000013@v7 (SR31 to SR38). A citation of a step of a claim's proof names the claim and its evidence object, as
in entrylib:2026.000023@v2#C1 (E9, S3).

## 0. Notation and standing assumptions

One symbol for one idea throughout.

- **Actuals.** Every result is about the actuals $y_1, \dots, y_n$. $y$ is one actual taken at random from them, $F$ its
  distribution function and $\mu = \mathrm E[y]$ its mean, finite and positive: for $n$ actuals, $F$ puts weight $1/n$ on
  each and $\mu = \bar y$ (Result 1.10). Where the actuals are drawn from a distribution, $F$ approaches its distribution
  function as $n$ grows, and a result stated with that distribution function is what many actuals give. In a forecast
  path, $y_t$ has $F_t$ and $\mu_t$, $t = 1, \dots, n$.
- **Forecasts.** A forecast $f$ is a number $f \ge 0$; the set of forecasts is $[0, \infty)$. Its bias is $f - \mu$ and
  its relative bias $(f - \mu)/\mu$.
- **Regulariser.** $R(f) = |f - \mu|/\mu$, the absolute relative bias.
- **Tolerance.** The bias tolerance $\delta \in [0, 1)$ admits the forecasts with $R(f) \le \delta$, the interval
  $A_\delta = [\mu(1-\delta), \mu(1+\delta)]$, all of them positive.
- **Expected measures.**
  - $L_{\mathrm{RMSE}}(f) = \mathrm E[(y-f)^2]$, used only where $\mathrm E[y^2] < \infty$. RMSE is a strictly increasing
    function of it, so the two rank forecasts alike.
  - $L_{\mathrm{MAE}}(f) = \mathrm E|y-f|$.
  - $L_{\mathrm{MAPE}}(f) = \mathrm E[|y-f|/|y|]$, used only where $\mathrm P(y = 0) = 0$; its derivative is used only where
    $\mathrm E[1/|y|] < \infty$.
  - $L_{\mathrm{sMAPE}}(f) = \mathrm E[s(y,f)]$, with the sMAPE term $s(y,f) = |y-f|/(|y|+|f|)$, set to 0 when $y = f = 0$.
  - $L_\nu(f) = \mathrm E[s_\nu(y,f)]$, for a constant $\nu > 0$, with the msMAPE term
    $s_\nu(y,f) = |f-y|/(f + \max\{y,\nu\})$ (entrylib:2026.000013@v7#D33, after Kolassa 2026, Definition 4). The
    cited definition states the term for $y \ge 0$. Here the same formula is applied to a negative actual as it stands:
    then $\max\{y,\nu\} = \nu$ and, since $f \ge 0 > y$,
    $$s_\nu(y,f) = \frac{f - y}{f + \nu} = 1 + \frac{|y| - \nu}{f + \nu} \qquad (y < 0).$$
    The term of an actual below $-\nu$ is above 1 at every forecast, and falls towards 1 as the forecast rises. Every
    term is at most $\max\{1, |y|/\nu\}$, so $L_\nu$ is finite at every forecast, because $\mathrm E|y| < \infty$.

  The constant factors of MAPE, sMAPE and msMAPE (100 or 200) change no ranking and are left out. $M$ names any of the
  five. Every $L_M$ is nonnegative.
- **Targets.** The target $m_M$ minimises $L_M$ over all forecasts. The constrained target $f^*_M(\delta)$ minimises $L_M$
  over $A_\delta$.
- **Penalised measure.** For a penalty $P \ge 0$ and a weight $\lambda \ge 0$, $L_M(f) + \lambda P(f)$, minimised over all
  forecasts. Three penalties are used: the L1 penalty $P = R$, the squared penalty $P = R^2$, and the dead-zone penalty
  $P = (R - \delta)_+$, where $x_+ = \max\{x, 0\}$. The dead-zone penalty is zero on $A_\delta$ and grows linearly outside
  it.
- **Weights.** For $M \ne$ RMSE, the weight $a_M(y,f)$ is:
  - $a_{\mathrm{MAE}} = 1$;
  - $a_{\mathrm{MAPE}} = 1/|y|$;
  - $a_{\mathrm{sMAPE}} = 2w(y,f)$, with $w(y,f) = y/(y+f)^2$ for $y > 0$ and $w(y,f) = 0$ for $y \le 0$ (the weight of
    entrylib:2026.000013@v7#C4);
  - $a_\nu = 2w(y,f)\mathbf 1\{y \ge \nu\} + (\nu+y)(f+\nu)^{-2}\mathbf 1\{y < \nu\}$.

  Every weight is nonnegative, with one exception: $a_\nu(y,f) < 0$ for an actual $y < -\nu$ (Result 2.7, "Negative
  actuals"). $\bar a_M(f) = \mathrm E[a_M(y,f)]$ is the expected weight.
- **Signs.** $\operatorname{sgn}_f(y) = \mathbf 1\{y < f\} - \mathbf 1\{y > f\}$, and the one-sided versions are
  $\operatorname{sgn}^+_f(y) = \mathbf 1\{y \le f\} - \mathbf 1\{y > f\}$ and
  $\operatorname{sgn}^-_f(y) = \mathbf 1\{y < f\} - \mathbf 1\{y \ge f\}$.
- **Reserved symbols.** $\kappa$ is the Lagrange multiplier of a constraint on the bias (the bias of a path in Result 1.8,
  the relative bias in Result 1.2, the percentage bias in Result 2.3). $\lambda \ge 0$ is the weight of a penalty. $c$ is
  the coefficient of variation. $\varsigma_M = \operatorname{sgn} L_M^{\prime}(\mu)$ is the direction in which a measure
  pulls at the mean.
- **Local minimum.** A point $x \ge 0$ is a local minimum of $L$ if $L(x) \le L(g)$ for every $g \ge 0$ near $x$. The point
  0 counts.

## 1. The bias tolerance is a regularisation towards the mean

### Result 1.1 (the constrained form)

The bias-first workflow, applied to the actuals, solves

$$\min_{f \ge 0} L_M(f) \quad\text{subject to}\quad R(f) = \frac{|f - \mu|}{\mu} \le \delta .$$

This is a regularisation in constrained form: a loss, $L_M$, minimised subject to a bound $\delta$ on a regulariser, $R$.
The regulariser is the absolute relative bias. It is zero only at $\mu$, so the regularisation is towards the mean, and
$\delta$ is its parameter. This holds for every measure, whatever the shape of $L_M$.

**Existence.** $A_\delta$ is a closed bounded interval of positive forecasts. On it, $L_M$ is continuous for RMSE (with
$\mathrm E[y^2] < \infty$, Lemma A (4)), MAE, MAPE (with $\mathrm E[1/|y|] < \infty$), sMAPE and msMAPE (Lemma A (3)). So a
constrained target exists.

**What the regularisation does.**
1. Every constrained target lies within $\delta\mu$ of $\mu$, and $\min_{A_\delta}L_M$ does not increase as $\delta$ grows,
   since $A_\delta$ grows.
2. At $\delta = 0$, $A_0 = \{\mu\}$: every measure's constrained target is $\mu$, wherever $L_M(\mu)$ is finite.
3. If a target $m_M$ lies in $A_\delta$, the constrained targets are the targets that lie in $A_\delta$: the regularisation
   is not active.
4. **Unimodal measures.** Let $L_M$ be finite on $[0,\infty)$ and unimodal: there is $m_M \ge 0$ with $L_M$ nonincreasing
   on $[0, m_M]$ and nondecreasing on $[m_M, \infty)$. By Lemma E, this holds when $L_M$ is continuous on $[0,\infty)$ and
   has exactly one local minimum $m_M$. Then
   $$\operatorname{clip}(m_M) = \min(\max(m_M, \mu(1-\delta)), \mu(1+\delta)) = \mu + \operatorname{sgn}(m_M - \mu)\,\min\{\delta\mu,\, |m_M - \mu|\}$$
   minimises $L_M$ over $A_\delta$, the only minimiser when $L_M$ is strictly monotone on each side of $m_M$. As $\delta$
   grows from 0, this constrained target moves monotonically from $\mu$ towards $m_M$, at distance
   $\min\{\delta\mu, |m_M - \mu|\}$ from $\mu$. It reaches $m_M$ at $\delta = |m_M - \mu|/\mu$ when that is below 1;
   otherwise it stays at the end of $A_\delta$ nearer $m_M$ for every $\delta < 1$ (check 4: sMAPE on $y = 10B$,
   $B \sim$ Bernoulli(0.3), has $\mu = 3$ and $m_M = 10$, and its constrained target is $\mu(1+\delta)$ for every
   $\delta < 1$). The tolerance shrinks the measure's target towards the mean, as a regularisation parameter does.
5. **Convex measures.** MAE, and MAPE with $\mathrm E[1/|y|] < \infty$, have expected values that are finite on
   $[0,\infty)$ and convex (for MAPE, entrylib:2026.000023@v2#C1, E9, S1 and S2). They are nonincreasing before their set
   of minimisers, an interval, and nondecreasing after it, so (4) holds with $m_M$ the minimiser nearest to $A_\delta$.

*Proof.* (1) to (3) follow from the definitions. (4): if $m_M \in A_\delta$, it minimises over the larger set. If
$m_M < \mu(1-\delta)$, $L_M$ is nondecreasing on $A_\delta$, so its left end minimises; symmetrically for the right end.
$\square$

**Where the regularisation says nothing.** When $\mathrm E[1/|y|] = \infty$ and $\mathrm P(y = 0) = 0$, expected MAPE is
infinite at every positive forecast (entrylib:2026.000023@v2#C3), every point of $A_\delta$ ties, and the constrained form
selects nothing in particular. What $n$ actuals drawn from such a distribution select is Result 2.3, "On the grid,
and many actuals". With $\mathrm P(y = 0) > 0$, the
MAPE term of a zero actual divides by 0, and MAPE is undefined.

**Several local minima.** Expected sMAPE and msMAPE can have several local minima (RN3: the normal mixture for sMAPE, both
Bernoulli settings for msMAPE). Then (4) does not apply: the constrained target is the best of the local minima of $L_M$
inside $A_\delta$ and the ends of $A_\delta$. (1) to (3) and Result 1.6 still hold.

**Other regularisers.** A different bound on the bias regularises towards a different point: the bound
$|\mathrm E[(f - y)/y]| \le \delta$ on the percentage bias (TM20), for positive actuals with $\mathrm E[1/y] < \infty$,
regularises towards the harmonic mean $1/\mathrm E[1/y]$, where the percentage bias is zero (Result 2.3). Its admissible
interval is $[(1-\delta), (1+\delta)]/\mathrm E[1/y]$. When $\mathrm E[1/y] = \infty$ the percentage bias is infinite at
every positive forecast, and no positive forecast is admissible.

### Result 1.2 (the penalised form with the Lagrangian penalty: convex measures)

The Lagrangian of the constrained form is
$$\mathcal L(f, \kappa) = L_M(f) + \kappa\,(R(f) - \delta), \qquad \kappa \ge 0 .$$
For a fixed $\kappa$, minimising it over $f$ is minimising the penalised measure with the L1 penalty, $L_M + \lambda R$,
with $\lambda = \kappa$: the constant $-\kappa\delta$ changes no minimiser. Equivalently, with one multiplier for each side
of $A_\delta$,
$\mathcal L = L_M(f) + \kappa_+\,(f - \mu(1+\delta)) + \kappa_-\,(\mu(1-\delta) - f)$, $\kappa_\pm \ge 0$, and complementary
slackness makes at most one of them positive when $\delta > 0$.

Let $L_M$ be convex (MAE, or MAPE with $\mathrm E[1/|y|] < \infty$) and $\delta > 0$. The problem is convex and $f = \mu$
is strictly feasible, so it has a Lagrange multiplier $\kappa \ge 0$, and every constrained target minimises the L1
penalised measure with weight $\lambda = \kappa$ (Boyd and Vandenberghe 2004, sections 5.2.3 and 5.5.2). Conversely, a
minimiser $f_\lambda$ of the penalised measure is a constrained target for $\delta' = R(f_\lambda)$: an admissible $f$ with
$L_M(f) < L_M(f_\lambda)$ would have a lower penalised value. When $\delta' \ge 1$, outside the range of §0, the admissible
set is $[0, \mu(1+\delta')]$, since forecasts are nonnegative, and the same argument applies. So for convex measures the
two forms correspond, one direction each way: every constrained target is a penalised minimiser at the weight
$\lambda = \kappa$, and every penalised minimiser is a constrained target for the tolerance $R(f_\lambda)$. The two sets
are equal when the constrained target is unique and so is the penalised minimiser at $\lambda = \kappa$, as in the
continuous examples below. They need not be equal otherwise. Check 4 gives MAE with $y \in \{0, 1, 2\}$ with
probabilities 0.5, 0.4 and 0.1, so $\mu = 0.6$, and $\delta = 0.3$: every forecast in $A_\delta = [0.42, 0.78]$ is a
constrained target, while the penalised minimisers are $[0, 1]$ at $\lambda = 0$ and $\{0.6\}$ for every $\lambda > 0$.

**The mean at a finite weight.** $L_M + \lambda R$ is convex. Its one-sided derivatives at $\mu$ are
$L_{M,+}^{\prime}(\mu) + \lambda/\mu$ and $L_{M,-}^{\prime}(\mu) - \lambda/\mu$. So $\mu$ minimises it exactly when
$\lambda \ge \mu\max\{L_{M,-}^{\prime}(\mu),\, -L_{M,+}^{\prime}(\mu)\}$. When $\mathrm P(y = \mu) = 0$, that is
$\lambda \ge \mu|L_M^{\prime}(\mu)|$. A large enough L1 penalty gives exactly the mean. $\square$

RMSE also is convex; its constrained target is $\mu$ for every $\delta$ and the multiplier is 0 (Result 2.1).

Numerically (`regularisation.py`), on lognormal actuals with $\mu = 100$, $c = 0.5$ and $\delta = 0.1$: the constrained
target of MAE and of MAPE is 90. The one weight that makes 90 a stationary point of the L1 penalised measure is 1.049 for
MAE and 0.466 for MAPE, and at that weight 90 is the global minimiser.

### Result 1.3 (the penalised form with the squared penalty)

The same admissible interval is $\{f : R(f)^2 \le \delta^2\}$, a convex constraint. Its Lagrangian,
$L_M(f) + \kappa(R(f)^2 - \delta^2)$, gives the penalised measure with the squared penalty, $L_M + \lambda R^2$.

1. Let $L_M$ be convex (MAE, or MAPE with $\mathrm E[1/|y|] < \infty$) and $\delta > 0$. Then $f = \mu$ is strictly
   feasible for the squared constraint, and every constrained target minimises $L_M + \lambda R^2$ for some $\lambda \ge 0$
   (Boyd and Vandenberghe 2004, sections 5.2.3 and 5.5.2). The converse holds as in Result 1.2.
2. When $\mathrm P(y = \mu) = 0$, $L_M + \lambda R^2$ has derivative $L_M^{\prime}(\mu)$ at $\mu$, since the squared penalty
   has derivative 0 there. So it is never minimised at $\mu$ when $L_M^{\prime}(\mu) \ne 0$, for any $\lambda$ and any
   measure, convex or not. It shrinks the target towards the mean without reaching it, and at $\delta = 0$, where $f = \mu$
   is not strictly feasible for $R^2 \le 0$, it has no equivalent weight when $L_M^{\prime}(\mu) \ne 0$. $\square$

Numerically (`regularisation.py`), in the example of Result 1.2, the one weight that makes 90 a stationary point of the
squared penalised measure is 5.25 for MAE and 2.33 for MAPE, and at that weight 90 is the global minimiser.

### Result 1.4 (the penalised form with the dead-zone penalty: every measure)

Let $M$ be any of the five measures, with $\mathrm E[y^2] < \infty$ for RMSE, $\mathrm P(y = 0) = 0$ and
$\mathrm E[1/|y|] < \infty$ for MAPE. Let $\delta \in [0, 1)$, let $f^*$ be a constrained target,
and take $\eta$ with $0 < \eta < \mu(1-\delta)$. Let $K$ be a Lipschitz constant of $L_M$ on
$J = [\mu(1-\delta) - \eta,\ \mu(1+\delta) + \eta]$, and
$$\bar\lambda = \mu\max\{K,\ L_M(f^*)/\eta\} .$$
Then for every $\lambda > \bar\lambda$, the minimisers over $f \ge 0$ of the penalised measure with the dead-zone penalty,
$$L_M(f) + \lambda\,(R(f) - \delta)_+ ,$$
are exactly the constrained targets. At $\delta = 0$ the dead-zone penalty is the L1 penalty, so for every measure, convex
or not, the L1 penalised measure with a large enough weight is minimised only at $\mu$.

The Lipschitz constants exist. With $g_0 = \mu(1-\delta) - \eta > 0$ the lower end of $J$:
- RMSE: $|L(f) - L(g)| = |f - g|\,|f + g - 2\mu|$, so $K = 2(\delta\mu + \eta)$;
- MAE: each term is 1-Lipschitz, $K = 1$;
- MAPE: each term is $1/|y|$-Lipschitz, $K = \mathrm E[1/|y|]$;
- sMAPE: for $f, g \ge g_0$,
  $|s(y,f) - s(y,g)| \le \frac{||y-f| - |y-g||}{|y|+f} + |y-g|\,\frac{|f-g|}{(|y|+f)(|y|+g)} \le \frac{2|f-g|}{|y|+f}$,
  since $|y - g| \le |y| + g$; so $K = 2/g_0$;
- msMAPE: write $m = \max\{y,\nu\}$. The same steps with $m$ in place of $|y|$ give, for $f, g \ge g_0$,
  $|s_\nu(y,f) - s_\nu(y,g)| \le \frac{|f-g|}{m+f}\big(1 + \frac{|y-g|}{m+g}\big)$. For $y \ge 0$,
  $|y - g| \le m + g$. For $y < 0$, $\frac{|y-g|}{m+g} = \frac{g+|y|}{g+\nu} \le 1 + \frac{(|y|-\nu)_+}{g_0+\nu}$. So
  $$K = \frac{1}{\nu+g_0}\Big(2 + \frac{\mathrm E[(-y-\nu)_+]}{g_0+\nu}\Big),$$
  which is finite because $\mathrm E|y| < \infty$, and is $2/(\nu+g_0)$ when no actual lies below $-\nu$.

*Proof.* On $A_\delta$ the penalty is zero, so the penalised measure equals $L_M$ there, and its minimum over $A_\delta$ is
$L_M(f^*)$, attained exactly at the constrained targets. Let $f \ge 0$ lie outside $A_\delta$, let $p$ be the end of
$A_\delta$ nearest to it, and let $d = |f - p| > 0$. Then $R(f) - \delta = d/\mu$.
- If $d \le \eta$, $f$ and $p$ lie in $J$, so $L_M(f) \ge L_M(p) - Kd \ge L_M(f^*) - Kd$, and the penalised value is at
  least $L_M(f^*) + (\lambda/\mu - K)\,d > L_M(f^*)$, since $\lambda > \mu K$.
- If $d > \eta$, then since $L_M \ge 0$ the penalised value is at least $\lambda d/\mu > \lambda\eta/\mu > L_M(f^*)$.

So every forecast outside $A_\delta$ has a penalised value above $L_M(f^*)$. This includes $f = 0$, where expected sMAPE
can jump (Lemma E): the second case uses only $L_M \ge 0$. $\square$

The dead-zone penalty is not the Lagrangian penalty of Result 1.2: it charges nothing for bias within the tolerance and
charges linearly for bias beyond it. It is the constraint itself, made soft. What makes it exact without convexity is that
it is zero on all of $A_\delta$, so it cannot move the minimiser inside $A_\delta$, while outside $A_\delta$ a large weight
outweighs any gain in $L_M$, which is bounded near $A_\delta$ by its slope and elsewhere by $L_M \ge 0$.

Numerically (`regularisation.py`), the smallest weight that gives the constrained target, computed as
$\max_f\,(L_M(f^*) - L_M(f))/(R(f) - \delta)$ over forecasts $f$ outside $A_\delta$ on a grid with points close to its
ends; every larger weight in the scan gives it too. Beside it, the bound $\bar\lambda$ with $\eta = \mu(1-\delta)/2$,
with $K$ the Lipschitz constant stated above and, in brackets, with $K$ the largest slope of the computed measure on $J$:

| example | $\delta$ | smallest weight | $\bar\lambda$ (largest slope) |
|---|---|---|---|
| MAE, lognormal, $\mu = 100$, $c = 0.5$ | 0.1 | 1.049 | 100.0 (85.4) |
| MAE, same | 0 | 18.67 | 100.0 (78.2) |
| MAPE, same | 0.1 | 0.466 | 1.25 (1.12) |
| MAPE, same | 0 | 0.652 | 1.25 (1.10) |
| sMAPE, mixture of Result 1.5 | 0.1 | 0.187 | 4.44 (1.13) |
| sMAPE, same | 0 | 0.170 | 4.00 (1.03) |

For MAE and MAPE at $\delta = 0.1$ the smallest weight equals the L1 weight of Result 1.2, $\mu|L_M^{\prime}(f^*)|$, as it
must for a convex measure. For MAE at $\delta = 0$ it is $\mu|L_{\mathrm{MAE}}^{\prime}(\mu)| = \mu|2F(\mu) - 1| = 18.67$
(Result 1.2). (Revision 7 reported 1.01, 18.64, 0.47, 0.66 and the bounds 100.0 and 1.56 for the $\delta = 0.1$ rows: the
first four came from a scan that accepted a minimiser within two grid steps of $f^*$, the last two from a pair of
near-duplicate grid points. Check 4 found both.)

### Result 1.5 (where the Lagrangian penalty fails: sMAPE and msMAPE)

Expected sMAPE and msMAPE need not be convex, and then the constrained form and the penalised form with the L1 penalty can
select different forecasts. Let $\delta > 0$ and let the constraint be active at the constrained target
$f^* = f^*_M(\delta) \ne \mu$, with $\mathrm P(y = f^*) = 0$.

Near $f^*$ the L1 penalty $\lambda R$ is linear, with slope $\pm\lambda/\mu$, and so is the squared penalty to first order.
So $f^*$ can minimise the L1 penalised measure only for the one weight that makes its derivative zero there,
$\lambda = \mu|L_M^{\prime}(f^*)|$, and the squared penalised measure only for $\lambda = \mu^2|L_M^{\prime}(f^*)|/(2|f^* - \mu|)$. At
that weight, $f^*$ is a stationary point, and a local minimum when $L_M$ is convex near $f^*$. But the penalised measure
can be lower at another local minimum of $L_M$ away from $\mu$. Then no weight reproduces the constrained target. The
dead-zone penalty of Result 1.4 does not have this problem.

An example from independent check 1 (`check-1/h18.py`, rerun as RN5):
- The actuals are $y \sim 0.55\,U[0.9,1.1] + 0.45\,U[9,11]$, so $\mu = 5.05$ and $L_{\mathrm{sMAPE}}^{\prime}(\mu) = -0.0097$.
- Expected sMAPE has local minima at $f \approx 1.03$ ($L = 0.381$) and $f \approx 9.58$ ($L = 0.459$).
- With $\delta = 0.1$, $f^* = 5.555$, and the only candidate weight of the L1 penalty is $\lambda = 0.0586$. The penalised
  measure is 0.516 at $f^*$ and 0.427 at $f = 1.034$.
- Over $\lambda \in [0, 2]$, $f^*$ is never its global minimiser. Check 2 recomputed the example with exact antiderivatives
  (`check-2/r8d_example.py`, RN7) and found the same numbers.
- The squared penalty happens to reproduce $f^*$ here: at its one candidate weight, 0.293, $f^*$ is the global minimiser
  (`regularisation.py`). It grows faster away from $\mu$, which here outweighs the far local minimum. Nothing guarantees
  this in general.
- The dead-zone penalty gives $f^*$ for every weight from 0.187 (Result 1.4).
- Every actual is at least 0.9, so by Lemma D (1) the same holds for msMAPE with $\nu \le 0.9$.

On the exploration settings (RN4), the L1 penalty fails also for msMAPE on Bernoulli(0.3) (every $\nu$), where the
penalised minimiser is near 0, and for sMAPE on the normal mixture, where it is near $1.2\mu$. $\square$

**So, for regularisation.** The bias tolerance regularises every measure towards the mean (Result 1.1). For RMSE, MAE and
MAPE the same regularisation is the L1 penalty on the relative bias, and for $\delta > 0$ also the squared penalty, each
with its own weight, in the sense of Result 1.2: every constrained target is a penalised minimiser and every penalised
minimiser is a constrained target for some tolerance (Results 1.2 and 1.3). For sMAPE and msMAPE it need not be either. For every measure it is the
dead-zone penalty with a large enough weight (Result 1.4).

### The five measures in the two forms

With $u = y - f$ and $q_\pm = (1 \pm \lambda/\mu)/2$:

| measure | constrained form: minimise, subject to $R(f) \le \delta$ | penalised form (in the sense of Result 1.2 for RMSE, MAE and MAPE; exactly for the dead-zone penalty) |
|---|---|---|
| RMSE | $\mathrm E[(y-f)^2]$ | any of the three penalties, any weight: the target $\mu$ is unchanged (Result 2.1) |
| MAE | $\mathrm E\lvert y-f\rvert$ | $\mathrm E\lvert y-f\rvert + \lambda R(f)$, equal for $f \le \mu$ to $2\,\mathrm E\rho_{q_+}(u)$ and for $f \ge \mu$ to $2\,\mathrm E\rho_{q_-}(u)$: a pinball loss on each side of $\mu$, at two levels (Result 2.2); also $\lambda R^2$ for $\delta > 0$, and $\lambda(R-\delta)_+$ |
| MAPE, $\mathrm E[1/\lvert y\rvert] < \infty$ | $\mathrm E[\lvert y-f\rvert/\lvert y\rvert]$ | $\mathrm E[\lvert y-f\rvert/\lvert y\rvert] + \lambda R(f)$, minimised at a quantile of the actuals weighted by $1/\lvert y\rvert$ (Result 2.4); also $\lambda R^2$ for $\delta > 0$, and $\lambda(R-\delta)_+$ |
| sMAPE | $\mathrm E[s(y,f)]$ | $\mathrm E[s(y,f)] + \lambda(R(f)-\delta)_+$ for a large weight; the L1 and squared penalties need not work (Result 1.5); every selected forecast is a quantile of the actuals weighted at the forecast itself (Result 2.6) |
| msMAPE | $\mathrm E[s_\nu(y,f)]$ | as sMAPE |

### Result 1.6 (a small tolerance is used in full)

Let $M \ne$ RMSE, with $\mathrm E[1/|y|] < \infty$ for MAPE. Let $\mathrm P(y = \mu) = 0$ and
$L_M^{\prime}(\mu) \ne 0$. Then there is $\delta_0 > 0$ such that, for every $\delta \in (0, \delta_0)$, the constrained
target is unique and equals $\mu(1 - \varsigma_M\delta)$: its relative bias is $-\varsigma_M\delta$.

Atoms of $y$ elsewhere, even near $\mu$, are allowed. For RMSE with $\mathrm E[y^2] < \infty$, the constrained target is
$\mu$ for every $\delta$ (Result 2.1).

*Proof.* By Lemma A (2), the one-sided derivatives of $L_M$ at $g$ tend to $L_M^{\prime}(\mu)$ as $g \to \mu$. So there is
$\eta > 0$ such that both have the sign $\varsigma_M$ on $[\mu - \eta, \mu + \eta]$. $L_M$ is continuous there (Lemma A
(3)), so by Lemma F it is strictly monotone on $[\mu-\eta,\mu+\eta]$. Take $\delta_0 = \eta/\mu$. Then $L_M$ is strictly
monotone on $A_\delta$, and its only minimiser there is the end where it is lower. $\square$

Conversely, let $\delta > 0$ and $\mathrm P(y = \mu) = 0$. Then $\mu$ minimises $L_M$ over $A_\delta$ only if
$L_M^{\prime}(\mu) = 0$, since $\mu$ is interior to $A_\delta$. For MAE this happens exactly when $F(\mu) = 1/2$: $\mu$ is then
a median, and minimises $L_{\mathrm{MAE}}$ everywhere.

Without $\mathrm P(y = \mu) = 0$ the converse fails. Poisson(4) has $F(4) = 0.63$, yet its mean 4 is its median and is the
constrained target of MAE, sMAPE and msMAPE ($\nu = 0.5$ and 1) for every $\delta$ checked, from 0.01 to 0.9 (RN3, and
`check-2/poisson_remark.py` in RN7). MAPE is excluded: $\mathrm P(y = 0) = e^{-4} = 0.018$, so it is infinite or undefined
at every forecast.

So with a small tolerance the regularisation is active for every measure except RMSE, and it is active in full: the
constrained target sits on the boundary of $A_\delta$, biased by the whole tolerance, unless the measure's derivative
happens to vanish at the mean. Section 2 gives the direction $\varsigma_M$ for each measure.

### Result 1.7 (the price of the tolerance, in squared error)

Let $M \ne$ RMSE meet the conditions of Result 1.6, and let $\delta < \delta_0$, so that
$f^* = f^*_M(\delta) = \mu(1 - \varsigma_M\delta)$. Then $\mathrm E[(y-f^*)^2] = \mathrm{Var}(y) + (\delta\mu)^2$ exactly
(when $\mathrm E[y^2] < \infty$), and:

- if $L_M^{\prime}$ is Lipschitz on a neighbourhood of $\mu$ (for example $L_M$ twice continuously differentiable there),
  $L_M(f^*) = L_M(\mu) - \delta\mu|L_M^{\prime}(\mu)| + O(\delta^2)$;
- under the conditions of Result 1.6 alone, $L_M(f^*) = L_M(\mu) - \delta\mu|L_M^{\prime}(\mu)| + o(\delta)$. This needs only
  that $L_M$ is differentiable at $\mu$: $L_M(\mu \pm \delta\mu) = L_M(\mu) \pm \delta\mu L_M^{\prime}(\mu) + o(\delta)$.

*Proof.* $L_M(f^*) - L_M(\mu) = \int_\mu^{f^*}L_M^{\prime}$. Here $L_M^{\prime}$ exists almost everywhere near $\mu$, with
$L_M$ absolutely continuous by Lemma A (1) and the bound in its proof. Its value is $-\varsigma_M\delta\mu L_M^{\prime}(\mu)$
plus $\int_\mu^{f^*}(L_M^{\prime} - L_M^{\prime}(\mu))$. That remainder is at most $\tfrac12 K(\delta\mu)^2$ under a Lipschitz
constant $K$, and $o(\delta)$ by Lemma A (2). The squared error is Lemma A (4). $\square$

Without the Lipschitz condition the remainder need not be $O(\delta^2)$. Independent check 1 gives an MAE example with
remainder exactly $\delta^{3/2}/3$.

So each measure gains to first order in $\delta$, while the squared error loses only to second order. RMSE rises by the
factor $\sqrt{1 + \delta^2/c^2}$: for $\delta = 0.05$ and $c = 0.5$, by 0.5%. The tolerance is nearly free in RMSE, and each
measure takes all of it.

### Result 1.8 (forecast paths: one multiplier for all periods)

Minimise $\mathcal L(f) = \sum_t L_{M,t}(f_t)$ over paths $f = (f_1, \dots, f_n)$ subject to
$|\sum_t (f_t - \mu_t)| \le \delta\sum_t\mu_t$. This is the constrained form for a path, with the regulariser
$|\sum_t (f_t - \mu_t)|/\sum_t\mu_t$, the absolute relative bias of the path.

Let $f^\circ$ be a local minimum (the problem may have none: the result says nothing then) with every $f^\circ_t > 0$ and
$\mathrm P(y_t = f^\circ_t) = 0$, with $\mathrm E[1/|y_t|] < \infty$ for MAPE and $\mathrm E[y_t^2] < \infty$ for RMSE
(the conventions of §0). By Lemma A, each $L_{M,t}$ is differentiable at $f^\circ_t$. Let
$\gamma_t = L_{M,t}^{\prime}(f^\circ_t)$.

Then there is one $\kappa \in \mathbb R$ with $\gamma_t = -\kappa$ for every $t$, and:
- $\kappa = 0$ if neither side of the constraint is active;
- $\kappa \ge 0$ if the upper side is active;
- $\kappa \le 0$ if the lower side is active.

When every $L_{M,t}$ is convex (RMSE, MAE, MAPE), these conditions are also sufficient: a feasible path that meets them is a
global minimum.

*Proof.* Write $S(f) = \sum_t f_t$. For a feasible direction $d$, meaning $f^\circ + \epsilon d$ is
feasible for small $\epsilon > 0$, local minimality gives
$0 \le \lim_{\epsilon\downarrow0}[\mathcal L(f^\circ + \epsilon d) - \mathcal L(f^\circ)]/\epsilon = \sum_t\gamma_t d_t$.

- If the constraint is not active, every $d$ is feasible, so $\gamma = 0$.
- If $S(f^\circ) = (1+\delta)\sum_t\mu_t$ with $\delta > 0$, every $d$ with $\sum_t d_t = 0$ is feasible together with $-d$, so
  $\gamma \perp \{d : \sum d_t = 0\}$, and $\gamma = -\kappa\mathbf 1$ for some $\kappa$. The direction $d = -e_t$ is
  feasible, which gives $\kappa \ge 0$.
- The lower side is symmetric.
- With $\delta = 0$ the constraint is the equality $S(f) = \sum_t\mu_t$, and $\kappa$ has either sign.

Sufficiency: by convexity, for every feasible $f$,
$\mathcal L(f) \ge \mathcal L(f^\circ) + \sum_t\gamma_t(f_t - f^\circ_t) = \mathcal L(f^\circ) - \kappa\,(S(f) - S(f^\circ))$.
The last term is $\ge 0$ by the sign of $\kappa$: if the upper side is active, $\kappa \ge 0$ and $S(f) \le S(f^\circ)$. $\square$

What the common multiplier means for each measure is in Section 2, under "Paths".

**A forecast at 0.** The result needs every forecast positive. At a local minimum with $f^\circ_t = 0$, period $t$ meets
only the one-sided condition $L_{M,t,+}^{\prime}(0) + \kappa \ge 0$, and the quantile statements of Section 2 can fail for
it. Check 2 gives an example for MAE (`check-2/h16_boundary.py`, RN7): $y_1 \sim 0.7\,U[-1,-0.5] + 0.3\,U[10,12]$,
$\mu_1 = 2.775$; $y_2 \sim 0.3\,U[0,2] + 0.7\,U[20,22]$, $\mu_2 = 15$; $\delta = 0.1$. The constrained target path is
$(0,\ 19.5525)$, with the upper side active and $\kappa = 0.4$. Period 2 is at level $F_2(19.5525) = 0.3 = (1-\kappa)/2$,
but period 1 is at $F_1(0) = 0.7$. It is the global minimum, by convexity and $L_{1,+}^{\prime}(0) + \kappa = 0.8 \ge 0$.

A constraint on the average bias of a path therefore does not make each forecast unbiased. It moves all of them by one common
multiplier, and the periods where the measure pulls hardest absorb the most bias.

### Result 1.9 (forecast paths: each forecast is a quantile of weighted actuals)

Let $M \ne$ RMSE, and let $f^\circ$ be a constrained target path of Result 1.8 with every forecast positive,
$\mathrm P(y_t = f^\circ_t) = 0$ and $0 < \bar a_{M,t}(f^\circ_t) < \infty$ in every period. For msMAPE, let
$\mathrm P(y_t < -\nu) = 0$ in every period, so that every weight is nonnegative. Let
$Q_{M,t,g}(x) = \mathrm E[a_M(y_t,g)\mathbf 1\{y_t \le x\}]/\bar a_{M,t}(g)$ be the distribution function of the actuals of
period $t$ weighted by $a_M(\cdot, g)$. Then, with the one multiplier $\kappa$ of Result 1.8,
$$Q_{M,t,f^\circ_t}(f^\circ_t) = \tfrac12\big(1 - \kappa/\bar a_{M,t}(f^\circ_t)\big) \quad\text{for every } t.$$
So each $f^\circ_t$ is a quantile of the weighted actuals at that level: a quantile, not the quantile, because
$Q_{M,t,f^\circ_t}$ can be flat at $f^\circ_t$.

*Proof.* By Lemma A, $L_{M,t}^{\prime}(g) = \mathrm E[a_M\mathbf 1\{y_t<g\}] - \mathrm E[a_M\mathbf 1\{y_t>g\}]
= \bar a_{M,t}(g)\,(2Q_{M,t,g}(g) - 1)$ when $\mathrm P(y_t = g) = 0$. Set this equal to $-\kappa$ (Result 1.8). $\square$

Positive forecasts are needed: in the example of Result 1.8 with a forecast at 0, period 1's forecast 0 is not a quantile
at level $(1-\kappa)/2 = 0.3$ of $y_1$, which is $-0.786$.

**Actuals below $-\nu$ under msMAPE.** The first-order condition
$\mathrm E[a_\nu(y_t,f^\circ_t)\operatorname{sgn}_{f^\circ_t}(y_t)] = -\kappa$ of Result 1.8 holds whatever the sign of the
weights. But with $\mathrm P(y_t < -\nu) > 0$ some weights are negative, the weighted actuals are not a distribution, and
the forecast is not a quantile of them. An actual below $-\nu$ lies below every forecast and still pulls the forecast up
(Result 2.7, "Negative actuals").

Without the constraint ($\kappa = 0$), each forecast is a median of its period's weighted actuals: the median for MAE, the
median weighted by $1/|y|$ for MAPE (entrylib:2026.000023@v2#C1), and the median weighted by $w(\cdot, f)$ for sMAPE
(entrylib:2026.000013@v7#C4). With the constraint active, each is a quantile of the same kind of weighted actuals, at a
level set by one multiplier shared by all periods. For a single distribution the identity is only a restatement of the
first-order condition; its content is the common multiplier across periods.

### Result 1.10 ($n$ actuals; the grid of candidates)

For $n$ actuals $y_1, \dots, y_n$, $F$ puts weight $1/n$ on each (§0), with mean $\bar y > 0$ and, for MAPE, every
$y_t \ne 0$. Then $\mu = \bar y$, $A_\delta$ is the interval $I = [\bar y(1-\delta), \bar y(1+\delta)]$, and $L_M(f)$ is the
mean of the measure's term over the actuals. Every result applies to such an $F$; what a step $F$ changes is the
following. Over all positive forecasts, the bias-first workflow is the measure regularised towards $\bar y$; it has the
same minimisers as the dead-zone penalised measure for a large enough weight; and for RMSE, MAE and MAPE (convex in the
forecast, for MAPE by entrylib:2026.000023@v2#C10) every constrained target minimises the L1 penalised measure at the
multiplier weight. That weight generally has other minimisers too: on $n$ actuals MAE and MAPE are piecewise linear, so
at the weight that makes a boundary target a minimiser the penalised measure is flat on the whole linear piece, which
extends outside $I$ (check 4, `check-4/testset.py`: on 200 actuals, $I = [88.82, 108.56]$ and the L1 penalised MAPE is
minimised on $[88.52, 88.84]$).

In practice the candidates are a grid. The candidates are a grid of constant forecasts with spacing $h > 0$, and $I$ contains at least one grid point. Let $\hat L$ be the value on the
actuals of RMSE (its mean squared error), MAE or MAPE as a function of the forecast $g$, and let $\mathcal X$ be the set of
minimisers of $\hat L$ over $I$: the minimisers of $\hat L$ in $I$ if any lie there, otherwise the end of $I$ nearest to
them.

Then every candidate the bias-first workflow can select, that is every grid point in $I$ minimising $\hat L$ among the grid
points in $I$, ties included, lies within $h$ of $\mathcal X$.

*Proof.* Let $g$ be a grid point in $I$ with distance more than $h$ from $\mathcal X$, and let $x \in \mathcal X$ be nearest to
it. The grid point $g'$ one step from $g$ towards $x$ lies strictly between $g$ and $x$, so in $I$. Write
$g' = \theta g + (1-\theta)x$ with $\theta \in (0,1)$. By convexity, $\hat L(g') \le \theta\hat L(g) + (1-\theta)\hat L(x)$.
Since $g \notin \mathcal X$, $\hat L(x) < \hat L(g)$, so $\hat L(g') < \hat L(g)$, and $g$ is not selected. $\square$

The selected forecast is therefore, up to the grid spacing, the target moved into the interval around $\bar y$.
Section 2 states the directions for each kind of actuals through the distribution the actuals are drawn from, which is
what many actuals give. A few actuals can differ, because their distribution function differs from the one they are
drawn from. How fast the frequency of the predicted direction grows with $n$ is what the simulation tests.

sMAPE and msMAPE are outside the grid result, because on $n$ actuals they need not be convex in $g$.

## 2. What the regularised measures minimise

Each measure in turn: what the constrained form selects, which penalised form selects the same and what that penalised
form minimises, the direction of the bias by kind of actuals, forecast paths and the grid of candidates.

### Result 2.1 (RMSE: the regularisation is never active)

- **Constrained form.** $L_{\mathrm{RMSE}}(f) = \mathrm{Var}(y) + (f-\mu)^2$ (Lemma A (4)) is minimised only at $\mu$, the
  point towards which the bias tolerance regularises. So $f^*_{\mathrm{RMSE}}(\delta) = \mu$ for every $\delta$, the
  constraint is never active, and its multiplier is 0.
- **Penalised form.** Every penalty used here is zero at $\mu$ and nonnegative, so $\mu$ minimises
  $L_{\mathrm{RMSE}} + \lambda P$ for every weight: the regularised RMSE is RMSE.
- **By actuals.** Unbiased on every distribution with $\mathrm E[y^2] < \infty$.
- **Paths.** The path of means is feasible and minimises each term, so it is the constrained target path, with $\kappa = 0$
  (Result 1.8).
- **On the grid.** The mean squared error of the actuals is minimised at $\bar y \in I$, so the selected forecast lies within $h$
  of $\bar y$ (Result 1.10).

The bias tolerance thus regularises every other measure towards the forecast RMSE would choose. Result 1.7 is the price of
not doing so fully: a constrained target $f^*$ costs $(f^* - \mu)^2 \le (\delta\mu)^2$ in expected squared error, and
$(\delta\mu)^2$ when the tolerance is used in full.

### Result 2.2 (MAE: the regularised MAE is a pinball loss)

- **Constrained form.** $L_{\mathrm{MAE}}$ is convex and its minimisers are the medians, so the constrained target is the
  median nearest to $A_\delta$, moved into $A_\delta$ (Result 1.1 (5)).
- **Penalised form.** For a weight $\lambda \le \mu$ and $u = y - f$:
  - for $f \le \mu$, $\lambda R(f) = (\lambda/\mu)(\mu - f) = (\lambda/\mu)\,\mathrm E[u]$, so
    $L_{\mathrm{MAE}}(f) + \lambda R(f) = \mathrm E\big[|u| + (\lambda/\mu)u\big] = 2\,\mathrm E\rho_{q_+}(u)$;
  - for $f \ge \mu$, likewise $L_{\mathrm{MAE}}(f) + \lambda R(f) = 2\,\mathrm E\rho_{q_-}(u)$;

  with $q_\pm = (1 \pm \lambda/\mu)/2$ and $\rho_q(u) = u\,(q - \mathbf 1\{u < 0\})$ the pinball loss. This uses the
  identity $|u| - \kappa u = 2\rho_{(1-\kappa)/2}(u)$ for $|\kappa| \le 1$: $|u| - \kappa u$ is $(1-\kappa)u$ for $u \ge 0$
  and $-(1+\kappa)u$ for $u < 0$. So MAE regularised towards the mean is a pinball loss on each side of $\mu$: at level
  $q_+$ below $\mu$ and $q_-$ above it. For a continuous $F$ with $F(\mu) > 1/2$, its minimiser is the quantile at level
  $\min\{q_+, F(\mu)\}$, which moves from $1/2$ to $F(\mu)$ as the weight grows to $\mu(2F(\mu) - 1)$; then it stays at
  $\mu$. The constrained form and this penalised form correspond in the sense of Result 1.2.
  For a continuous $F$ with median $m < \mu(1-\delta)$, the constrained target $\mu(1-\delta)$ is the quantile at level
  $F(\mu(1-\delta))$, between $1/2$ and $F(\mu)$: under the bias tolerance, MAE selects the minimiser of the expected
  pinball loss at that level; the multiplier weight gives the same level, $q_+ = F(\mu(1-\delta))$. (A weight above $\mu$ is
  never needed: the one-sided derivatives of $L_{\mathrm{MAE}}$ lie in $[-1, 1]$, so the multiplier weight, which for
  $\delta > 0$ is $\mu|L_{\mathrm{MAE}}^{\prime}(f^*)|$ or lies between $\mu$ times the one-sided derivatives at an atom,
  and for $\delta = 0$ is $\mu|L_{\mathrm{MAE}}^{\prime}(\mu)|$, is at most $\mu$.) $\square$
- **By actuals** (directions from Result 1.6 and Result 1.1 (4)):
  - *Right-skewed* (lognormal, gamma, inverse Gaussian). By Lemma B the median lies below $\mu$. The density is positive on
    $(0,\infty)$, so $L_{\mathrm{MAE}}$ is strictly increasing above the median, and $f^*_{\mathrm{MAE}}(\delta) = \mu(1-\delta)$
    for every $\delta \le 1 - \text{median}/\mu$. For lognormal actuals the median is $\mu(1+c^2)^{-1/2}$, so the
    tolerance used in full, $1 - (1+c^2)^{-1/2}$, grows with $c$ (entrylib:2026.000023@v2#C4). For the gamma and the
    inverse Gaussian the growth with $c$ is not shown here.
  - *Symmetric* ($y = \mu + U$, $U$ symmetric about 0 and continuous, negative actuals included: normal, Laplace, uniform,
    logistic). If $\mu$ is the only median, $F(\mu - \varepsilon) < 1/2 < F(\mu+\varepsilon)$ for every $\varepsilon > 0$,
    then $\mu$ is the only minimiser of $L_{\mathrm{MAE}}$, and $f^*_{\mathrm{MAE}}(\delta) = \mu$ for every $\delta$: the
    regularisation is not active.
  - *Intermittent* ($y = BZ$, $B \sim$ Bernoulli($p$), $0 < p < 1$, independent of $Z \ge z_{\min} > 0$,
    $\mathrm P(Z = \mu) = 0$; in the brief $Z = 1 + W$, $W$ negative binomial, $z_{\min} = 1$). Then $\mu = p\,\mathrm E[Z]$
    and $L_{\mathrm{MAE}}^{\prime}(\mu) = 2[(1-p) + pF_Z(\mu)] - 1$. When $\mu < z_{\min}$ it is $1 - 2p$, so MAE selects
    $\mu(1-\delta)$ for $p < 1/2$ and $\mu(1+\delta)$ for $p > 1/2$, for small $\delta$. With $\mu < z_{\min}$, the case
    $p > 1/2$ needs $\mathrm E[Z] < z_{\min}/p < 2z_{\min}$. In the brief, $\mathrm E[Z] \ge 2 = 2z_{\min}$, so there only
    $p < 1/2$ occurs with $\mu < z_{\min}$.
- **Paths.** With continuous $F_t$, at a constrained target path with positive forecasts, $F_t(f_t) = (1-\kappa)/2$ for every
  $t$ (Results 1.8 and 1.9): a path of quantiles at one level. When the path of medians is not feasible, the level solves
  $\sum_t F_t^{-1}(q) = (1\pm\delta)\sum_t\mu_t$ on the active side. At $\delta = 0$, the path of means is the constrained
  target if and only if $F_t(\mu_t)$ is the same for all $t$ (by sufficiency in Result 1.8); otherwise the selected path has
  zero average bias and nonzero bias in some periods. A forecast at 0 can break the common level (Result 1.8).
- **On the grid.** Result 1.10: within $h$ of the median of the actuals moved into $I$.

### Result 2.3 (MAPE: a quantile of the actuals weighted by $1/|y|$, and a regularisation towards the harmonic mean)

Throughout, $\mathrm P(y = 0) = 0$; on intermittent actuals ($\mathrm P(y = 0) > 0$) the MAPE term of a zero actual divides
by 0, and MAPE is undefined. Let $G$ be the distribution function of the actuals weighted by $1/|y|$. By
entrylib:2026.000023@v2#C1 (E9, S3), $L_{\mathrm{MAPE}}^{\prime}(f) = \mathrm E[1/|y|]\,(2G(f) - 1)$ where
$\mathrm P(y = f) = 0$, and the forecasts of all signs that minimise expected MAPE are the medians of $G$; over
nonnegative forecasts, their nonnegative part, or 0 when every median of $G$ is negative (entrylib:2026.000023@v2#C12).

- **Constrained form.** With $\mathrm E[1/|y|] < \infty$, $L_{\mathrm{MAPE}}$ is finite and convex, so the constrained
  target is the median of $G$ nearest to $A_\delta$, moved into $A_\delta$ (Result 1.1 (5)). With
  $\mathrm E[1/|y|] = \infty$, every positive forecast has infinite expected MAPE, and only the actuals drawn decide (below).
- **Penalised form, relative bias.** By Result 1.2 the constrained form selects the same forecasts as
  $L_{\mathrm{MAPE}} + \lambda R$. Where $\mathrm P(y = f) = 0$ and $f \ne \mu$, its derivative is
  $\mathrm E[1/|y|](2G(f) - 1) \pm \lambda/\mu$ (upper sign for $f > \mu$). So a minimiser $f$ that is positive, differs
  from $\mu$ and has $\mathrm P(y = f) = 0$ satisfies $G(f) = \tfrac12\big(1 \mp \lambda/(\mu\,\mathrm E[1/|y|])\big)$: a
  quantile of the actuals weighted by $1/|y|$ (Result 2.4 states this in full). For
  $\lambda \ge \mu|L_{\mathrm{MAPE}}^{\prime}(\mu)|$ the minimiser is $\mu$ itself (Result 1.2). The penalty
  is not weighted by $1/|y|$ as the measure is, so the regularised MAPE is not itself a pinball loss.
- **Penalised form, percentage bias.** For positive actuals with $\mathrm E[1/y] < \infty$ and $G$ continuous at the
  forecasts considered:
  - The percentage pinball loss $\mathrm E[\rho_q(y - f)/y]$ has derivative
    $\mathrm E[(\mathbf 1\{y<f\} - q)/y] = \mathrm E[1/y](G(f) - q)$, so it is minimised where $G(f) = q$. The constrained
    target of MAPE is its minimiser at $q = G(f^*_{\mathrm{MAPE}}(\delta))$.
  - With the percentage bias (TM20) as the regulariser, $R_{\%}(f) = |\mathrm E[(f - y)/y]| = |f\,\mathrm E[1/y] - 1|$, the
    penalty is weighted as the measure is. For $\lambda \le 1$, on the side where $f\,\mathrm E[1/y] \ge 1$,
    $\lambda R_{\%}(f) = -\lambda\,\mathrm E[u/y]$,
    so $L_{\mathrm{MAPE}}(f) + \lambda R_{\%}(f) = \mathrm E[(|u| - \lambda u)/y] = 2\,\mathrm E[\rho_{(1-\lambda)/2}(u)/y]$,
    by the identity of Result 2.2 divided by $y > 0$; the other side gives level $(1+\lambda)/2$. MAPE regularised by the
    percentage bias is exactly a percentage pinball loss on each side of the harmonic mean, at the two levels
    $(1 \mp \lambda)/2$.
  - It regularises towards the harmonic mean $1/\mathrm E[1/y]$, where the percentage bias is zero. That lies below $\mu$
    for every positive $y$ that is not constant, by Jensen's inequality: a forecast with zero percentage bias is biased
    downwards. Lognormal: $\mathrm E[1/y] = (1+c^2)/\mu$, so the harmonic mean is $\mu/(1+c^2)$. Inverse Gaussian:
    $\mathrm E[1/y] = 1/\mu + 1/(\phi\mu)$ with $1/\phi = c^2$, the same. Gamma with $c < 1$: $\mu(1 - c^2)$. For these
    families the downward bias grows with $c$. It need not for every distribution: independent check 1 gives two
    two-point distributions where it does not.
- **By actuals:**
  - *Right-skewed*, when $\mathrm E[1/y] < \infty$: always for the lognormal and the inverse Gaussian, and for the gamma
    when $c < 1$. By Lemma B the median of $G$, $m_{\mathrm{MAPE}}$, lies below $\mu$, and
    $f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every $\delta \le 1 - m_{\mathrm{MAPE}}/\mu$. Lognormal:
    $m_{\mathrm{MAPE}} = \mu(1+c^2)^{-3/2}$, so the tolerance used in full grows with $c$. Gamma with $c < 1$:
    $m_{\mathrm{MAPE}} = \mu c^2 q_{1/2}(1/c^2 - 1)$, with $q_{1/2}(a)$ the median of the gamma with shape $a$ and scale 1
    (entrylib:2026.000023@v2#C4); for the gamma and the inverse Gaussian the growth with $c$ is not shown here. For the gamma with $c \ge 1$, $\mathrm E[1/y] = \infty$: the target is 0
    (entrylib:2026.000023@v2#C3), and on many actuals MAPE uses the whole tolerance downwards (below).
  - *Uniform* with $c < 1/\sqrt3$: the target is unique and equals $\mu\sqrt{1-3c^2}$, below $\mu$
    (entrylib:2026.000023@v2#C11), so $f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every $\delta \le 1 - \sqrt{1-3c^2}$.
  - *Density positive at 0* (normal, Laplace and logistic at every CV, and uniform with $c \ge 1/\sqrt3$):
    $\mathrm E[1/|y|] = \infty$, MAPE's target is the forecast 0 (entrylib:2026.000023@v2#C3), and every point of
    $A_\delta$ ties at $\infty$. The distribution the actuals are drawn from then says nothing; any $n$ actuals
    still have a finite MAPE, and on many actuals MAPE selects the lowest admissible candidate (below).
- **Paths.** Under the bias constraint, at a constrained target path with positive forecasts and continuous $G_t$,
  $G_t(f_t) = \tfrac12(1 - \kappa/\mathrm E[1/|y_t|])$ (Results 1.8 and 1.9): one multiplier, but a level that varies with
  $\mathrm E[1/|y_t|]$. The levels differ between two periods exactly when $\kappa \ne 0$ and their $\mathrm E[1/|y_t|]$
  differ. When the path of MAPE targets is feasible, it is the constrained target, $\kappa = 0$, and every level is 1/2.

  Under a constraint on the average percentage bias of the path instead, $|\frac1n\sum_t\mathrm E[(f_t - y_t)/y_t]| \le \delta$,
  for positive actuals with $\mathrm E[1/y_t] < \infty$ and continuous $G_t$, the level is the same in every period. The
  constraint is $|\sum_t e_t f_t - n| \le n\delta$ with $e_t = \mathrm E[1/y_t]$. Every local minimum under it has every
  forecast positive (shown below). So the argument of Result 1.8, with the vector $\mathbf 1$ replaced by $e = (e_t)_t$,
  gives one $\kappa$ with $L_{\mathrm{MAPE},t}^{\prime}(f_t) = -\kappa e_t$ for every $t$, that is
  $e_t(2G_t(f_t) - 1) = -\kappa e_t$, so $G_t(f_t) = (1-\kappa)/2$: one level for every period. So the percentage bias is the
  constraint that fits MAPE, as the bias fits MAE.

  *Every forecast is positive.* Let $f$ be a local minimum with $f_{t_0} = 0$ for some $t_0$. By Lemma A (5), the right
  derivative of $L_{\mathrm{MAPE},t_0}$ at 0 is $-e_{t_0} < 0$, whether or not the actuals are bounded away from 0.
  - If the upper side of the constraint is not active, raising $f_{t_0}$ a little keeps the path feasible and lowers
    $\mathcal L$. This contradicts local minimality.
  - If the upper side is active, $\sum_t e_tf_t = n(1+\delta) > 0$, so some $f_s > 0$. Take any such $s$. The direction that
    raises $f_{t_0}$ by $\epsilon/e_{t_0}$ and lowers $f_s$ by $\epsilon/e_s$ keeps $\sum_t e_tf_t$ fixed, so it is feasible
    for small $\epsilon > 0$. Its derivative is $-1 - (2G_s(f_s) - 1) = -2G_s(f_s)$, so local minimality needs
    $G_s(f_s) = 0$. Then $y_s > f_s$ almost surely, so $e_sf_s = \mathrm E[f_s/y_s] < 1$. That holds for every $s$ with
    $f_s > 0$, and $e_tf_t = 0$ for the others, so $\sum_t e_tf_t < n \le n(1+\delta)$. The upper side is not active, a
    contradiction.
  - With $\delta = 0$ the constraint is $\sum_t e_tf_t = n$, and the second argument applies unchanged. $\square$
- **On the grid, and many actuals.** With every $y_t \ne 0$, Result 1.10: within $h$ of the MAPE minimiser of the actuals
  moved into $I$. Where
  $\mathrm E[1/|y|] = \infty$, the following holds.

  *MAPE where $\mathrm E[1/|y|]$ is infinite: the whole tolerance, downwards.* Let $y_1, \dots, y_n$ be independent copies
  of an actual $y$ with finite mean $\mu > 0$, $\mathrm P(y = 0) = 0$ and $\mathrm E[1/|y|] = \infty$: for example normal,
  Laplace or logistic actuals at every CV, uniform actuals with $c \ge 1/\sqrt3$, and gamma actuals with $c \ge 1$. Let
  $\delta \in (0, 1)$, and let the candidates be a regular grid $\{a + kh : k \in \mathbb Z\}$ with spacing
  $0 < h < 2\delta\mu$. Then, with probability tending to 1 as $n \to \infty$, $I$ contains a grid point, the MAPE of the
  actuals is strictly increasing on $I$, and the bias-first workflow under MAPE selects the smallest grid point in $I$: its
  relative bias against $\bar y$ lies in $[-\delta, -\delta + h/\bar y)$.

  *Proof.* Let $f_1 = \mu(1-\delta)/2 > 0$ and $f_2 = f_1/2$. Write $\hat L_n$ for the MAPE of the $n$ actuals.
  - By entrylib:2026.000023@v2#C2, $\mathrm P(\hat L_n(f_2) < \hat L_n(f_1)) \to 1$.
  - On that event, every minimiser $x$ of $\hat L_n$ is below $f_1$. Otherwise $f_2 < f_1 \le x$, and by convexity
    (entrylib:2026.000023@v2#C10) $\hat L_n(f_1) \le \max\{\hat L_n(f_2), \hat L_n(x)\} = \hat L_n(f_2)$, since
    $\hat L_n(x) \le \hat L_n(f_2)$. This contradicts $\hat L_n(f_2) < \hat L_n(f_1)$.
  - By the strong law of large numbers, $\bar y \to \mu$ almost surely, so $\mathrm P(\bar y(1-\delta) > f_1) \to 1$, and
    $\mathrm P(2\delta\bar y > h) \to 1$, since $2\delta\mu > h$. A closed interval longer than $h$ contains a point of the
    grid.
  - On these events, every minimiser of $\hat L_n$ lies below $I$. A convex function is strictly increasing to the right
    of its set of minimisers, so $\hat L_n$ is strictly increasing on $I$, and the smallest grid point $g$ in $I$ is the
    only one selected.
  - $g - h$ is a grid point below $g \le \bar y(1+\delta)$ and not in $I$, so $g - h < \bar y(1-\delta)$. Hence
    $\bar y(1-\delta) \le g < \bar y(1-\delta) + h$. $\square$

  The grid condition is needed. With normal actuals, $\mu = 100$, $c = 0.5$, $\delta = 0.1$ and the grid $50 + 100\mathbb Z$
  ($h = 100 > 2\delta\mu = 20$), $I \approx [90, 110]$ contains no grid point in every simulated draw of actuals, and nothing is
  selected (`check-3/h33_grid.py`, RN8).

  The limit can be slow. On normal and Laplace actuals with $c = 0.25$ or $0.33$, the median of the MAPE minimiser
  over draws of 10000 actuals is still between 0.79 and 0.94 of the mean (entrylib:2026.000023@v2#C9,
  simulated). On actuals whose MAPE minimiser $\hat m_n$ lies inside $I$, a tolerance $\delta > 1 - \hat m_n/\bar y$ is not
  used in full: by Result 1.10 the selected forecast is $\hat m_n$, up to $h$. With the median minimiser at 0.79 to 0.94 of
  the mean, that happens for $\delta$ above about 0.06 to 0.21. Check 3 found the same on normal actuals with $c = 0.25$,
  $\delta = 0.1$ and $h = 1$ (`check-3/h33_grid.py`, RN8): the share of draws selecting the smallest grid point in $I$
  was 0.175, 0.02 and 0.015 at $n = 100$, 1000 and 10000. The share first falls as $n$ grows, while the minimiser
  settles near the weighted median of the actuals away from 0, which lies at about $\mu(1 - c^2)$ for normal actuals
  (entrylib:2026.000023@v2#C5, constant 1), inside $I$ when $c^2 < \delta$. It rises towards 1 only for far more actuals
  than any in practice. How often the full tolerance is used at a given $n$, $c$ and $\delta$ is for the simulation.

### Result 2.4 (MAPE: the selected forecast is a quantile of the actuals weighted by $1/|y|$)

Let $\mathrm P(y = 0) = 0$ and $e = \mathrm E[1/|y|] < \infty$, and let $G$ be the distribution function of the actuals
weighted by $1/|y|$: $G(x) = \mathrm E[\mathbf 1\{y \le x\}/|y|]/e$. These weights do not depend on the forecast, so $G$ is
one fixed distribution: the actuals with the small ones counted more. Every forecast that MAPE selects, with or without the
bias tolerance and under each penalty, is a quantile of $G$. The tolerance and the penalties change only the level.

1. **No tolerance.** The targets are the medians of $G$, level $1/2$ (entrylib:2026.000023@v2#C1), moved onto
   $[0,\infty)$ (C12).
2. **Under the bias tolerance.** Let the constraint be active at a constrained target $f^* > 0$ with
   $\mathrm P(y = f^*) = 0$, and let $\kappa = \mu|L_{\mathrm{MAPE}}^{\prime}(f^*)| \ge 0$ be its multiplier (Result 1.2).
   Then $f^*$ is a quantile of $G$ at level $G(f^*) = \tfrac12\big(1 + \kappa/(\mu e)\big)$ at the lower end,
   $f^* = \mu(1-\delta)$, and $\tfrac12\big(1 - \kappa/(\mu e)\big)$ at the upper end. When the medians of $G$ lie below
   $\mu(1-\delta)$ (the right-skewed actuals of Result 2.3), the constrained target is the quantile of $G$ at level
   $G(\mu(1-\delta))$, above $1/2$.
3. **L1 penalty.** A minimiser $f > 0$, $f \ne \mu$, with $\mathrm P(y = f) = 0$ is a quantile of $G$ at level
   $\tfrac12\big(1 \mp \lambda/(\mu e)\big)$, the upper sign when $f > \mu$. Let $G$ be continuous and strictly increasing on
   $(0, \mu]$, with median $m_G \in (0, \mu)$. Then the minimiser is unique and equals
   $$f_\lambda = \min\{G^{-1}(q_\lambda),\ \mu\}, \qquad q_\lambda = \tfrac12\big(1 + \lambda/(\mu e)\big):$$
   the level rises linearly with the weight, from $1/2$, and the forecast reaches $\mu$ at
   $\lambda = \mu e\,(2G(\mu) - 1) = \mu L_{\mathrm{MAPE}}^{\prime}(\mu)$ and stays there.
4. **Squared penalty.** A minimiser $f > 0$, $f \ne \mu$, with $\mathrm P(y = f) = 0$ is a quantile of $G$ at level
   $\tfrac12\big(1 - 2\lambda(f - \mu)/(\mu^2 e)\big)$. The level depends on how far the forecast is from the mean, so
   under the conditions of (3) the minimiser is the unique solution in $(m_G, \mu)$ of that equation; it rises towards
   $\mu$ as $\lambda$ grows and reaches it only in the limit.
5. **Dead-zone penalty.** Inside $A_\delta$ the penalty is zero, so a median of $G$ inside $A_\delta$ is selected; above
   the weight $\bar\lambda$ of Result 1.4 the selected forecast is the constrained target of (2).
6. **Percentage-bias penalty** (positive actuals). The level is $\tfrac12(1 \mp \lambda)$ (Result 2.3): it depends neither
   on the forecast nor on $e$, and on a path it is the same in every period.

*Proof.* (1) is cited. In (2) to (4), $L_{\mathrm{MAPE}}$ is differentiable at $f$ with
$L_{\mathrm{MAPE}}^{\prime}(f) = e\,(2G(f) - 1)$ (entrylib:2026.000023@v2#C1, E9, S3). At an active lower end the
constrained target needs $L_{\mathrm{MAPE}}^{\prime}(f^*) \ge 0$, and $\kappa/\mu = L_{\mathrm{MAPE}}^{\prime}(f^*)$ gives
the level; the upper end is symmetric. A minimiser of a penalised measure with $f \ne \mu$ has derivative zero: with the L1
penalty $e(2G(f) - 1) \pm \lambda/\mu = 0$, and with the squared penalty $e(2G(f) - 1) + 2\lambda(f - \mu)/\mu^2 = 0$.
For the unique minimiser in (3): the penalised measure is convex; on $(0, \mu)$ its derivative $e(2G(f) - 1) - \lambda/\mu$
is strictly increasing, and it is zero at $G^{-1}(q_\lambda)$ if that is below $\mu$; above $\mu$ its derivative is at least
$e(2G(\mu) - 1) > 0$, since $G(\mu) > G(m_G) = 1/2$. So the minimiser is $G^{-1}(q_\lambda)$ when $q_\lambda < G(\mu)$, and
the kink $\mu$ otherwise. In (4), the derivative $e(2G(f) - 1) - 2\lambda(\mu - f)/\mu^2$ is strictly increasing on
$(0, \mu]$, negative at $m_G$ and equal to $e(2G(\mu) - 1) > 0$ at $\mu$, so it has one zero in $(m_G, \mu)$, which tends
to $\mu$ as $\lambda \to \infty$ and never reaches it. (5) is Result 1.4. (6) is Result 2.3. $\square$

So for MAPE the bias tolerance never changes what is being estimated, the distribution of the actuals weighted by
$1/|y|$; it only moves the forecast up that distribution, from its median towards the level at which it reaches the mean.

Numerically (`quantiles.py`), lognormal actuals with $\mu = 100$ and $c = 0.5$: $e = 0.0125$, the median of $G$ is 71.55
and $G(\mu) = 0.761$.
- Under the tolerance, $\delta$ = 0.05, 0.1 and 0.2 give $f^*$ = 95, 90 and 80, quantiles of $G$ at levels 0.726, 0.686
  and 0.593, with $\kappa$ = 0.564, 0.466 and 0.233; from $\delta = 0.285$ the median of $G$, 71.55, is admissible and is
  selected.
- With the L1 penalty, weights 0.2, 0.466 and 0.6 select 78.71, 90.00 and 96.97, the quantiles of $G$ at the levels 0.58,
  0.686 and 0.74 that (3) predicts; from the weight $\mu e(2G(\mu) - 1) = 0.652$ the forecast is the mean.
- With the squared penalty, weights 0.5, 2.33, 10 and 100 select 79.07, 90.00, 97.00 and 99.68, at levels 0.584, 0.686,
  0.740 and 0.759, each the solution of (4).

### Result 2.5 (sMAPE: regularised only by the dead-zone penalty in general)

- **Constrained form.** Expected sMAPE need not be convex or unimodal, so the constrained target is the best of the local
  minima inside $A_\delta$ and the ends of $A_\delta$ (Result 1.1). For a small tolerance it is $\mu(1 - \varsigma\delta)$,
  with $\varsigma = \operatorname{sgn} L_{\mathrm{sMAPE}}^{\prime}(\mu)$ (Result 1.6), where
  $L_{\mathrm{sMAPE}}^{\prime}(f) = 2\,\mathrm E[w(y,f)\operatorname{sgn}_f(y)]$, whose zero is the first-order condition of
  entrylib:2026.000013@v7#C4 (E22, S3).
- **Penalised form.** The L1 and squared penalties need not select the constrained target (Result 1.5). The dead-zone
  penalty does, for every weight above $\bar\lambda$ (Result 1.4): regularised sMAPE is
  $L_{\mathrm{sMAPE}}(f) + \lambda(R(f) - \delta)_+$, sMAPE where the tolerance allows and sMAPE plus a linear charge on the
  excess bias where it does not. At $\delta = 0$ this is the L1 penalty, and a large enough weight gives exactly $\mu$.
- **By actuals:**
  - *Right-skewed* (lognormal, gamma, inverse Gaussian). By Lemma B, $L_{\mathrm{sMAPE}}^{\prime}(\mu)$ is $(2\mu)^{-1}$
    times a positive expectation, so $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1-\delta)$ for $\delta < \delta_0$: too low. For
    lognormal actuals the sMAPE target is the median (entrylib:2026.000013@v7#C5), but that $L_{\mathrm{sMAPE}}$ is
    monotone between the median and $\mu$ is not shown, so only a small enough tolerance is shown to be used in full.
  - *Symmetric* ($y = \mu + U$ as in Result 2.2, negative actuals included). By symmetry,
    $\mathrm E[w(\mu+U,\mu)\mathbf 1\{U<0\}] = \mathrm E[w(\mu-U,\mu)\mathbf 1\{U>0\}]$, so
    $$L_{\mathrm{sMAPE}}^{\prime}(\mu) = 2\,\mathrm E\big[\big(w(\mu-U,\mu) - w(\mu+U,\mu)\big)\mathbf 1\{U>0\}\big] < 0$$
    since $\mathrm P(U > 0) = 1/2$ and $w(\mu - u, \mu) < w(\mu + u, \mu)$ for every $u > 0$. For $u \ge \mu$ the left side
    is 0, since actuals at or below 0 have weight 0 (entrylib:2026.000013@v7#C27). For $0 < u < \mu$, write the two actuals
    as ratios to the forecast, $r_- = 1 - u/\mu$ and $r_+ = 1 + u/\mu$. Then $1/r_- > r_+ > 1$, because $r_-r_+ < 1$. The
    weight is the same for $r$ and $1/r$ and falls strictly as $r$ moves away from 1 (entrylib:2026.000013@v7#C4, E22, S5).
    So the weight at $r_-$, which equals the weight at $1/r_-$, is below the weight at $r_+$. By Result 1.6,
    $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1+\delta)$ for $\delta < \delta_0$: sMAPE rewards a forecast above the mean on
    every symmetric distribution, at every CV.
  - *Intermittent* ($y = BZ$ as in Result 2.2). Zeros have weight 0, so
    $L_{\mathrm{sMAPE}}^{\prime}(\mu) = 2p\,\mathrm E[w(Z,\mu)\operatorname{sgn}_\mu(Z)]$. When $\mu < z_{\min}$, every
    positive actual lies above $\mu$, so $L_{\mathrm{sMAPE}}^{\prime}(\mu) = -2p\,\mathrm E[w(Z,\mu)] < 0$, and
    $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1+\delta)$ for $\delta < \delta_0$: too high, whatever the share of zeros.
- **Paths.** At a local minimum with positive forecasts and no atom at $f_t$, $L_{\mathrm{sMAPE},t}^{\prime}(f_t) = -\kappa$
  for every $t$ (Result 1.8), and each forecast is a quantile of its period's actuals weighted by $w(\cdot, f_t)$ at level
  $\tfrac12(1 - \kappa/\bar a_{\mathrm{sMAPE},t}(f_t))$ (Result 1.9). The weights are evaluated at the forecast itself, so the
  condition is a fixed point, and it is necessary but not sufficient, since sMAPE is not convex. Result 2.6 gives the same
  form for a constant forecast, under the tolerance and under each penalty.
- **On the grid.** On $n$ actuals sMAPE need not be convex, so the grid result of Result 1.10 does not apply; the dead-zone
  equivalence of Result 1.4 does, over all positive forecasts.

### Result 2.6 (sMAPE: the selected forecast is a quantile of the actuals weighted at the forecast itself)

For a forecast $f > 0$, weight each actual by $w(y,f) = y/(y+f)^2$ for $y > 0$ and 0 for $y \le 0$ (the weight of
entrylib:2026.000013@v7#C4), let $Q_f(x) = \mathrm E[w(y,f)\mathbf 1\{y \le x\}]/\mathrm E[w(y,f)]$ be the distribution
function of the actuals so weighted, and $\bar a(f) = 2\,\mathrm E[w(y,f)]$, assuming $\mathrm P(y > 0) > 0$. The weight is
largest for actuals equal to the forecast and falls as they move away from it, by the same factor for an actual $r$ times
the forecast and one $1/r$ times it; actuals at or below 0 get none. By Lemma A, where $\mathrm P(y = f) = 0$,
$$L_{\mathrm{sMAPE}}^{\prime}(f) = \bar a(f)\,\big(2Q_f(f) - 1\big).$$
Every forecast $f > 0$ with $\mathrm P(y = f) = 0$ that sMAPE selects is a quantile of $Q_f$, the actuals weighted at that
forecast:

1. **No tolerance.** Every target, and every local minimum, satisfies $Q_f(f) = 1/2$: it is a median of the actuals
   weighted at itself (entrylib:2026.000013@v7#C4).
2. **Under the bias tolerance.** Let the constraint be active at a constrained target $f^*$ and let
   $\kappa = \mu|L_{\mathrm{sMAPE}}^{\prime}(f^*)| \ge 0$. Then $Q_{f^*}(f^*) = \tfrac12\big(1 - \kappa/(\mu\bar a(f^*))\big)$
   at the upper end $f^* = \mu(1+\delta)$ and $\tfrac12\big(1 + \kappa/(\mu\bar a(f^*))\big)$ at the lower end. At the upper
   end, where sMAPE would go higher (symmetric and intermittent actuals, Result 2.5), the forecast lies below its own
   weighted median.
3. **L1 penalty.** A minimiser $f \ne \mu$ satisfies $Q_f(f) = \tfrac12\big(1 \mp \lambda/(\mu\bar a(f))\big)$, the upper
   sign when $f > \mu$.
4. **Squared penalty.** A minimiser $f \ne \mu$ satisfies $Q_f(f) = \tfrac12\big(1 - 2\lambda(f - \mu)/(\mu^2\bar a(f))\big)$.
5. **Dead-zone penalty.** Inside $A_\delta$, a minimiser is a local minimum of $L_{\mathrm{sMAPE}}$, so (1) holds, or an end
   of $A_\delta$, so (2) holds for it; above the weight $\bar\lambda$ of Result 1.4 the selected forecast is the
   constrained target of (2).

*Proof.* Each is the first-order condition at $f$: in (1) $L_{\mathrm{sMAPE}}^{\prime}(f) = 0$; in (2) the one-sided
condition at an active end, with $\kappa/\mu = |L_{\mathrm{sMAPE}}^{\prime}(f^*)|$ and the sign of the end; in (3) and (4)
the derivative of the penalised measure is zero, $\bar a(f)(2Q_f(f) - 1) \pm \lambda/\mu = 0$ and
$\bar a(f)(2Q_f(f) - 1) + 2\lambda(f - \mu)/\mu^2 = 0$. (5) is Result 1.4 with (1) and (2). $\square$

Three things separate this from MAPE (Result 2.4):
- **The weights move with the forecast.** $Q_f$ is a different distribution at each forecast, so the condition is a fixed
  point, $f$ at a given level of the actuals weighted at $f$, not a quantile read off one distribution.
- **The condition is necessary, not sufficient.** sMAPE need not be convex, so several forecasts can meet the same
  condition, and the one selected is the best of them. This is how the penalised forecast jumps: with the L1 penalty it
  stays near sMAPE's own target and then moves to the mean at once (Result 1.5).
- **The quantile is local.** Actuals far from the forecast, or at or below 0, count little or nothing, so the level is a
  level among the actuals near the forecast.

Numerically (`quantiles.py`), on the mixture of Result 1.5 ($\mu = 5.05$):
- Without the tolerance the target is 1.028, at level 0.500 of the actuals weighted at it.
- Under the tolerance, $\delta$ = 0.05, 0.1 and 0.3 select the upper end, 5.301, 5.555 and 6.563, at levels 0.419, 0.408
  and 0.370, below 1/2, with $\kappa$ = 0.054, 0.059 and 0.069.
- With the L1 penalty, weights 0.03 to 0.16 select 1.030 to 1.040, at levels 0.509 to 0.547, each equal to the level (3)
  predicts; from 0.17 the forecast is the mean.
- With the squared penalty, weight 0.1 selects 1.040 (level 0.547); weights 0.293, 0.5 and 1.5 select 5.555, 5.327 and
  5.136, at levels 0.408, 0.418 and 0.426, each equal to the level (4) predicts.
- At the L1 weight 0.0586, the constrained target 5.555 meets the condition of (3) (level 0.4075, predicted 0.4076), but
  its penalised value, 0.516, is above that of the selected forecast 1.032, 0.427.

### Result 2.7 (msMAPE: as sMAPE, with the zeros pulling down)

The formula of the msMAPE term is applied to negative actuals as it stands (§0).

- **Negative actuals.** A negative actual lies below every forecast $f > 0$. Its term is $(f-y)/(f+\nu)$, with derivative
  $a_\nu(y,f) = (\nu+y)/(f+\nu)^2$ in $f$.
  - An actual in $(-\nu, 0)$ pulls the forecast down, as a zero does, but less.
  - An actual equal to $-\nu$ has the term 1 at every forecast, and pulls nowhere.
  - An actual below $-\nu$ pulls the forecast up: its term is above 1, and falls towards 1 as the forecast rises. The
    further below $-\nu$ it lies, the harder it pulls.

  Under sMAPE every negative actual has the term 1 at every positive forecast and pulls nowhere
  (entrylib:2026.000013@v7#C27). So on actuals that can be negative, msMAPE differs from sMAPE in two further ways:
  beside the pull of the actuals in $[0, \nu)$ towards zero, the actuals in $(-\nu, 0)$ pull down too, and the actuals
  below $-\nu$ pull upwards. And msMAPE is no longer bounded by 1: $L_\nu(f) \le 1 + \mathrm E[(-y-\nu)_+]/(f+\nu)$.
- **Relation to sMAPE** (Lemma D). If $\mathrm P(y < \nu) = 0$, msMAPE equals sMAPE at every forecast, and everything in
  Results 2.5 and 2.6 hold for it. Otherwise, for $y \ge 0$, the two expected measures differ by at most
  $\mathrm P(y < \nu)$, which is not always small, and the direction at the mean can differ. With negative actuals the
  bound can fail. The two terms of a negative actual differ by $(|y| - \nu)/(f+\nu)$, which is at most 1 in size for
  $y \ge -2\nu$ and is not bounded below that. So the bound holds when no actual lies below $-2\nu$, and can fail
  otherwise: for $y \in \{-30, 230\}$ with probability 1/2 each and $\nu = 10$, the two expected measures differ by 1 at
  $f = 0$, and $\mathrm P(y < \nu) = 1/2$ (check 5).
- **Constrained and penalised forms.** As sMAPE: not convex in general; the dead-zone penalty is exact (Result 1.4), the
  L1 penalty can fail (Result 1.5: the mixture example for $\nu \le 0.9$, and Bernoulli(0.3) on the exploration settings).
- **By actuals:**
  - *Right-skewed*, with $\nu \le \mu/3$. By Lemma D (3), $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu) > 0$, so
    by Result 1.6 $f^*_\nu(\delta) = \mu(1-\delta)$ for $\delta$ below its own $\delta_0$. This follows from the direction of
    the pull at the mean, not from msMAPE being equal to sMAPE.
  - *Intermittent* ($y = BZ$ as in Result 2.2) with $\nu \le z_{\min}$:
    $L_\nu^{\prime}(\mu) = L_{\mathrm{sMAPE}}^{\prime}(\mu) + (1-p)\,\nu/(\mu+\nu)^2$. The zeros pull down. msMAPE selects
    $\mu(1-\delta)$ when $(1-p)\nu/(\mu+\nu)^2 > -L_{\mathrm{sMAPE}}^{\prime}(\mu)$, and $\mu(1+\delta)$ when the reverse
    holds, for small $\delta$. *Proof.* By Lemma A: the positive actuals are at least $z_{\min} \ge \nu$, so their weight is
    the sMAPE weight; a zero actual lies below $\mu$ and has weight $\nu/(\mu+\nu)^2$. The direction follows from Result
    1.6. $\square$ (With $p = 1$ there are no zeros, $y = Z \ge z_{\min} \ge \nu$, and msMAPE is sMAPE by Lemma D (1).)
  - *Symmetric* ($y = \mu + U$ as in Result 2.2, negative actuals included), with any $\nu > 0$. By symmetry, as for
    sMAPE in Result 2.5,
    $$L_\nu^{\prime}(\mu) = \mathrm E\big[\big(a_\nu(\mu-U,\mu) - a_\nu(\mu+U,\mu)\big)\mathbf 1\{U>0\}\big] < 0,$$
    since $\mathrm P(U > 0) = 1/2$ and $a_\nu(\mu - u, \mu) < a_\nu(\mu + u, \mu)$ for every $u > 0$ (Lemma D (4)). By
    Result 1.6, $f^*_\nu(\delta) = \mu(1+\delta)$ for $\delta < \delta_0$: msMAPE rewards a forecast above the mean on
    every symmetric distribution, at every CV and for every $\nu$, as sMAPE does. Of two actuals equally far from the
    mean, the one above always has the larger weight. An actual below $-\nu$ has a negative weight: it pulls upwards
    too.
- **Weighted quantile.** As Result 2.6, with the weight $a_\nu$ of §0 in place of $2w$, when no actual lies below
  $-\nu$: actuals below $\nu$, zeros included, count with weight $(\nu + y)/(f + \nu)^2$, so zeros enter the weighted
  actuals and pull the quantile down. With actuals below $-\nu$ the first-order condition holds but is not a quantile
  (Result 1.9, "Actuals below $-\nu$ under msMAPE").
- **Paths and the grid.** As sMAPE, with the weight $a_\nu$.

## 3. Summary

### Directions (small $\delta$)

| actuals | RMSE | MAE | MAPE | sMAPE | msMAPE |
|---|---|---|---|---|---|
| right-skewed (lognormal, gamma, inverse Gaussian) | $\mu$ | $\mu(1-\delta)$ | $\mu(1-\delta)$; gamma with $c \ge 1$: $\bar y(1-\delta)$ on many actuals | $\mu(1-\delta)$ | $\mu(1-\delta)$ for $\nu \le \mu/3$ |
| symmetric (normal, Laplace, uniform) | $\mu$ | $\mu$ | uniform with $c < 1/\sqrt3$: $\mu(1-\delta)$; normal, Laplace, uniform with $c \ge 1/\sqrt3$: $\bar y(1-\delta)$ on many actuals | $\mu(1+\delta)$ | $\mu(1+\delta)$ |
| intermittent $BZ$, $\mu < z_{\min}$ | $\mu$ | $\mu(1-\delta)$ if $p<1/2$; $\mu(1+\delta)$ if $p>1/2$ (needs $\mathrm E[Z] < 2z_{\min}$) | undefined | $\mu(1+\delta)$ | sign of the sum in Result 2.7, for $\nu \le z_{\min}$ |

### Results and the hypotheses they support

| result | hypotheses |
|---|---|
| 1.1 | H30 (items (4) and (5)), H39 (the opening paragraph and items (1), (2) and (4); it corrects H36) |
| 1.2, 1.3 | H38 (which corrects H25) |
| 1.4 | H54 (which corrects H37: msMAPE on any actuals) |
| 1.5 | H18 |
| 1.6 | H53 (which corrects H21: msMAPE on any actuals) |
| 1.7 | H23 |
| 1.8 | H31 |
| 1.9 | H55 (which corrects H32: under msMAPE, no actual below $-\nu$) |
| 1.10 | H28 |
| 2.2 | H3, H9, H22, H31 (MAE paths) |
| 2.3 | H4, H8, H27, H31 (MAPE paths), H34 |
| 2.4 | H40 |
| 2.5 | H5, H7, H10 |
| 2.6 | H41 |
| 2.7 | H11, H29, H56 (symmetric actuals) |

## Appendix: lemmas

### Lemma A (one-sided derivatives of the expected measures)

Let $M \ne$ RMSE, $f > 0$, and $\mathrm E[1/|y|] < \infty$ when $M = $ MAPE.

1. $L_M$ has one-sided derivatives at $f$:
   $$L_{M,+}^{\prime}(f) = \mathrm E[a_M(y,f)\operatorname{sgn}^+_f(y)], \qquad L_{M,-}^{\prime}(f) = \mathrm E[a_M(y,f)\operatorname{sgn}^-_f(y)].$$
   They differ by $2a_M(f,f)\,\mathrm P(y = f) \ge 0$, so $L_M$ is differentiable at $f$ exactly when $\mathrm P(y=f) = 0$
   (or $a_M(f,f) = 0$). There, $L_M^{\prime}(f) = \mathrm E[a_M(y,f)\operatorname{sgn}_f(y)]$.
2. If $\mathrm P(y = f) = 0$, both one-sided derivatives at $g$ tend to $L_M^{\prime}(f)$ as $g \to f$.
3. $L_M$ is continuous on $(0, \infty)$.
4. RMSE: $L_{\mathrm{RMSE}}(f) = \mathrm{Var}(y) + (f-\mu)^2$, with derivative $2(f - \mu)$, when $\mathrm E[y^2] < \infty$.
5. MAPE at $f = 0$: with $\mathrm P(y = 0) = 0$ and $\mathrm E[1/|y|] < \infty$, (1) holds at $f = 0$ too, so
   $L_{\mathrm{MAPE},+}^{\prime}(0) = \mathrm E[\operatorname{sgn}^+_0(y)/|y|]$; for positive actuals it is $-\mathrm E[1/y]$.
   This is entrylib:2026.000023@v2#C1 (E9, S3), which gives the one-sided derivatives of expected MAPE at every real
   forecast.

In particular, $L_{\mathrm{MAE}}^{\prime}(f) = 2F(f) - 1$, $L_{\mathrm{MAPE}}^{\prime}(f) = \mathrm E[1/|y|]\,(2G(f) - 1)$
(entrylib:2026.000023@v2#C1, E9, S3), and $L_{\mathrm{sMAPE}}^{\prime}(f) = 2\,\mathrm E[w(y,f)\operatorname{sgn}_f(y)]$.

*Proof.* **MAPE** is entrylib:2026.000023@v2#C1 (E9): expected MAPE is finite (S1) and convex (S2) on all real forecasts,
and its one-sided derivatives at every $f$, $f = 0$ included, are
$W((-\infty, f]) - W((f, \infty))$ and $W((-\infty, f)) - W([f, \infty))$ with $W(A) = \mathrm E[\mathbf 1\{y \in A\}/|y|]$
(S3). These are (1) and (5); they differ by $2\,\mathrm P(y = f)/|f|$. A finite convex function is continuous (3), and its
one-sided derivatives tend to the derivative at a point where it is differentiable (2).

**sMAPE and msMAPE** are entrylib:2026.000013@v7#C29: (a) gives (1) with the weights $a_{\mathrm{sMAPE}}$ and $a_\nu$ of §0,
(b) the difference of the two sides, and (c) gives (2) and (3).

**msMAPE with negative actuals.** The cited claim is for $y \ge 0$. For any real actual, (1) to (3) follow in the same
way, by dominated convergence. Each term $s_\nu(y,g)$ is continuous in $g \ge 0$. At every $g > 0$ it has the one-sided
derivatives $a_\nu(y,g)\operatorname{sgn}^\pm_g(y)$: for $y \ge \nu$ it is the sMAPE term of a positive actual; for
$y < \nu$ it is $|g-y|/(g+\nu)$, with derivative $(\nu+y)/(g+\nu)^2$ where $g > y$ and minus that where $g < y$. For all
$g \ge 0$, $|a_\nu(y,g)| \le C(y) = (2\nu + (|y|-\nu)_+)/\nu^2$: $2y/(g+y)^2 \le 2/\nu$ for $y \ge \nu$, and
$|\nu+y|/(g+\nu)^2 \le (\nu+|y|)/\nu^2$ for $y < \nu$. So each term is $C(y)$-Lipschitz in $g$, and
$\mathrm E[C(y)] < \infty$ because $\mathrm E|y| < \infty$. Hence the difference quotients are dominated, which gives
(1); $a_\nu(y,g)\operatorname{sgn}^\pm_g(y) \to a_\nu(y,f)\operatorname{sgn}_f(y)$ as $g \to f$ for every $y \ne f$,
which gives (2); and $L_\nu$ is $\mathrm E[C(y)]$-Lipschitz on $[0,\infty)$, which gives (3), at 0 included. The two
sides in (1) differ by $2a_\nu(f,f)\mathrm P(y=f)$, and $a_\nu(f,f) > 0$ for $f > 0$.

**MAE.** Each term $|y - g|$ is continuous in $g$, with one-sided derivatives $\operatorname{sgn}^\pm_g(y)$ and difference
quotients bounded by 1, and is bounded by $|y| + g$. Dominated convergence gives (1), (2) where $\mathrm P(y = f) = 0$, and
(3).

(4) The bias-variance identity. $\square$

So a positive atom $y = x$ puts an upward kink in $L_M$ at $f = x$, of size $2a_M(x,x)\mathrm P(y = x)$. Zero actuals put no
kink in expected sMAPE or msMAPE on $(0, \infty)$; they add nothing to the derivative of expected sMAPE, and
$\mathrm P(y = 0)\,\nu/(f+\nu)^2 > 0$ to that of expected msMAPE: under msMAPE they pull a positive forecast down
(entrylib:2026.000013@v7#C29 (d)). A negative actual $y$ puts no kink either, and adds $(\nu+y)/(f+\nu)^2$ times its
probability to the derivative of expected msMAPE: positive for $y > -\nu$ and negative for $y < -\nu$ (Result 2.7).

### Lemma B (actuals whose log ratio to the mean is heavier below)

Let $y > 0$ and let $z = \ln(y/\mu)$ have a density $p$ with $p(-t) \ge p(t)$ for every $t > 0$, strictly on a set of
positive measure. Let $\omega : \mathbb R \to (0, \infty)$ satisfy $\omega(-t) \ge \omega(t)$ for $t > 0$ and
$\mathrm E[\omega(z)] < \infty$. Then $\mathrm E[\omega(z)\,(\mathbf 1\{z < 0\} - \mathbf 1\{z > 0\})] > 0$.

*Proof.* The expectation is $\int_0^\infty [\omega(-t)p(-t) - \omega(t)p(t)]\,\mathrm dt$, whose integrand is at least
$\omega(t)(p(-t) - p(t)) \ge 0$, and positive on a set of positive measure. $\square$

At $f = \mu$, $\operatorname{sgn}_\mu(y) = \mathbf 1\{z<0\} - \mathbf 1\{z>0\}$ almost surely, and by Lemma A:
- $L_{\mathrm{MAE}}^{\prime}(\mu)$ is the expectation of Lemma B with $\omega = 1$.
- $L_{\mathrm{MAPE}}^{\prime}(\mu)$ is $\mu^{-1}$ times it with $\omega(z) = e^{-z}$.
- $L_{\mathrm{sMAPE}}^{\prime}(\mu)$ is $(2\mu)^{-1}$ times it with $\omega(z) = \operatorname{sech}^2(z/2)$, since
  $w(y,\mu) = \mu^{-1}e^{z}/(1+e^{z})^2 = (4\mu)^{-1}\operatorname{sech}^2(z/2)$ is even in $z$.

So under the condition of Lemma B all three are positive (MAPE when $\mathrm E[1/y] < \infty$).

**The right-skewed families of the brief meet the condition.** With $r(t) = p(-t)/p(t)$:

- lognormal, $\ln y \sim N(\ell, \sigma^2)$: $z \sim N(-\sigma^2/2, \sigma^2)$, and $r(t) = e^{t}$;
- gamma with shape $k$: $p(z) \propto e^{kz}\exp(-ke^{z})$, and $r(t) = \exp\{2k(\sinh t - t)\}$;
- inverse Gaussian with mean $\mu$ and shape $\phi\mu$: $(y/\mu - 1)^2/(y/\mu) = 2\cosh z - 2$, so
  $p(z) \propto e^{-z/2}\exp\{-\phi(\cosh z - 1)\}$, and $r(t) = e^{t}$.

In each, $r(t) > 1$ for every $t > 0$. $\square$

### Lemma C (withdrawn in revision 5)

Lemma C compared the sMAPE weights of a pair of actuals symmetric about the forecast. It follows from the shape of the
weight that entrylib:2026.000013@v7#C4 states and proves (E22, S5), and is now derived from it where it is used, in
Result 2.5.

### Lemma D (msMAPE beside sMAPE)

In (1) to (3), let $y \ge 0$. (4) is for any real actuals.

1. If $\mathrm P(y < \nu) = 0$, then $L_\nu(f) = L_{\mathrm{sMAPE}}(f)$ for every $f \ge 0$ (entrylib:2026.000013@v7#C20 (a)).
   So the two have the same minimisers over $A_\delta$ too: the same constrained target for every $\delta$.
2. For every $f \ge 0$, $|L_\nu(f) - L_{\mathrm{sMAPE}}(f)| \le \mathrm P(y < \nu)$ (entrylib:2026.000013@v7#C30). The bound
   is on the expected measures, not on their constrained targets, and it is not always small: with mean 100 and $\nu = 1$,
   $\mathrm P(y < 1)$ is 0.10 for gamma actuals with CV 1.5 and 0.50 with CV 3 (C30). So msMAPE is not the same as sMAPE
   on right-skewed actuals with a large CV, and where the simulation computes msMAPE is a choice of its plan.
3. If $\nu \le \mu/3$ and $\mathrm P(y = \mu) = 0$, then $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu)$, with equality
   only when $\mathrm P(y < \nu) = 0$. With negative actuals, (2) can fail (Result 2.7), and in (3) the difference of the two
   slopes gains the term $\mathrm E[(\nu+y)\mathbf 1\{y<0\}]/(\mu+\nu)^2$, which can have either sign.
4. For every $\nu > 0$ and every real $y < \mu$, $a_\nu(y, \mu) < a_\nu(2\mu - y, \mu)$: of two actuals equally far
   from the mean, the one above has the larger weight at a forecast equal to the mean.

*Proof of (3).* By Lemma A, $L_\nu^{\prime}(\mu) - L_{\mathrm{sMAPE}}^{\prime}(\mu) = \mathrm E[\mathbf 1\{y < \nu\}\,d(y)]$ with
$d(y) = (\nu+y)/(\mu+\nu)^2 - 2w(y, \mu)$, because actuals below $\nu \le \mu/3$ lie below $\mu$ and have sign $+1$.
- For $y = 0$, $d(0) = \nu/(\mu+\nu)^2 > 0$.
- For $0 < y < \nu$, over the positive denominator $(\mu+\nu)^2(y+\mu)^2$, the numerator of $d(y)$ is
  $(\nu+y)(y+\mu)^2 - 2y(\mu+\nu)^2 = (y - \nu)\,(y^2 + 2(\mu+\nu)y - \mu^2)$. The first factor is negative. The second
  increases in $y \ge 0$, and at $y = \nu$ it equals $3\nu^2 + 2\mu\nu - \mu^2 = (3\nu - \mu)(\nu+\mu) \le 0$, so it is
  negative on $[0,\nu)$.

Hence $d > 0$ on $[0,\nu)$. $\square$

*Proof of (4).* First let $\nu \le \mu$. The actual above, $2\mu - y > \mu \ge \nu$, has the sMAPE weight
$a_\nu(2\mu-y,\mu) = 2w(2\mu-y,\mu) = 2(2\mu-y)/(3\mu-y)^2 > 0$.
- For $\nu \le y < \mu$, $a_\nu(y,\mu) = 2w(y,\mu)$, and $w(y,\mu) < w(2\mu-y,\mu)$ by the step of Result 2.5,
  *Symmetric*, with $u = \mu - y \in (0,\mu)$.
- For $y \le -\nu$, $a_\nu(y,\mu) = (\nu+y)/(\mu+\nu)^2 \le 0$.
- For $-\nu < y < \nu$, $a_\nu(y,\mu) = (\nu+y)/(\mu+\nu)^2$. Both weights scale by $1/k$ when $y$, $\mu$ and $\nu$
  are multiplied by $k > 0$, so take $\mu = 1$ and $t = \nu \in (0, 1]$. Over the positive denominator
  $(1+t)^2(3-y)^2$, the difference $a_\nu(2-y,1) - a_\nu(y,1)$ has the numerator
  $$P(y) = 2(2-y)(1+t)^2 - (t+y)(3-y)^2 .$$
  At $y = t$, $P(t) = 2\big[(2-t)(1+t)^2 - t(3-t)^2\big] = 4(1-t)^3 \ge 0$. Its derivative is
  $P^{\prime}(y) = -2(1+t)^2 - (3-y)(3-3y-2t)$. For $y < t \le 1$, $3 - y > 0$. If $3 - 3y - 2t \ge 0$, then
  $P^{\prime}(y) < 0$. Otherwise $y > 1 - 2t/3$, so $0 < 3 - y < 2 + 2t/3$ and $0 < 3y + 2t - 3 < 5t - 3$, and
  $(3-y)(3y+2t-3) < (2+2t/3)(5t-3) = 2(1+t)^2 - (8 - 4t - 4t^2/3) < 2(1+t)^2$, because $8 - 4t - 4t^2/3 \ge 8/3$ for
  $t \le 1$; again $P^{\prime}(y) < 0$. So $P$ is strictly decreasing on $(-\infty, t]$, and $P(y) > P(t) \ge 0$ for
  every $y < t$.

Now let $\nu > \mu$, and again take $\mu = 1$ and $t = \nu > 1$. The actual below, $y < 1 < t$, has the weight
$(t+y)/(1+t)^2$.
- For $y \le -t$, this weight is at most 0, and the actual above has a positive weight.
- For $y > 2 - t$, the actual above, $2 - y < t$, is below $\nu$ too. Its weight is $(t+2-y)/(1+t)^2$, which is larger
  because $2 - y > y$.
- For $-t < y \le 2 - t$, the actual above is at least $\nu$ and has the sMAPE weight, so the difference of the two
  weights has the numerator $P(y)$ above. At $y = 2 - t$, $P(2-t) = 2t(1+t)^2 - 2(1+t)^2 = 2(t-1)(1+t)^2 > 0$. For
  $y \le 2 - t$, $3 - y \ge 1 + t > 0$. If $3 - 3y - 2t \ge 0$, then $P^{\prime}(y) < 0$. Otherwise $y > 1 - 2t/3$, so
  $0 < 3 - y < 2 + 2t/3$ and $0 < 3y + 2t - 3 \le 3 - t$, and
  $(3-y)(3y+2t-3) < (2+2t/3)(3-t) = 6 - 2t^2/3 < 8 < 2(1+t)^2$; again $P^{\prime}(y) < 0$. So $P(y) \ge P(2-t) > 0$.
  $\square$

### Lemma E (a single local minimum gives a unimodal measure)

Let $L$ be continuous on $[0,\infty)$, with a limit $\ell = \lim_{f\to\infty}L(f)$ (possibly $+\infty$) such that either
$\ell = \sup_{f\ge0}L(f)$, or $L(f) < \ell$ for every large enough $f$. Let $L$ have exactly one local minimum $m \ge 0$.
Then $L$ is nonincreasing on $[0, m]$ and nondecreasing on $[m, \infty)$.

*Proof.*

*Left side.* Suppose $a < b \le m$ with $L(a) < L(b)$. The minimum of $L$ on $[0, b]$ is attained, at some $x_0$ with
$L(x_0) \le L(a) < L(b)$, so $x_0 < b$. Then $x_0$ is a local minimum of $L$ on $[0,\infty)$, and $x_0 < m$. This
contradicts uniqueness.

*Right side.* Suppose $m \le a < b$ with $L(a) > L(b)$. There is a point $c \ge b$ with $L(c) \le L(b)$ and
$L(c) < \ell$: if $L(b) < \ell$, take $c = b$; otherwise $\ell \le L(b) < L(a) \le \sup L$, so the second form of the
condition holds, and a large enough $c$ has $L(c) < \ell \le L(b)$. Since $L(c) < \ell$, there is $T > c$ with
$L(T) > L(c)$. The minimum of $L$ on $[a, T]$ is at most $L(c) < \min\{L(a), L(T)\}$, so it is attained at an
interior point $x_1 \in (a, T)$. That point is a local minimum other than $m$. $\square$

The condition at infinity holds for all five measures: $L \to \infty$ for RMSE, MAE and MAPE, and for sMAPE, and for
msMAPE with $y \ge 0$, $L \le 1$ with $L(f) \to 1$ as $f \to \infty$, since each term tends to 1. For msMAPE with
negative actuals, $L_\nu$ can exceed 1 (Result 2.7), and the second form holds: $L_\nu(f) \to 1$, and
$f\,(L_\nu(f) - 1) \to -(\mu + \mathrm E\max\{y,\nu\}) < 0$, so $L_\nu(f) < 1$ for every large enough $f$. (For
$y \ge \nu$, $f(s_\nu - 1) \to -2y$; for $y < \nu$, $f(s_\nu - 1) = -f(y+\nu)/(f+\nu) \to -(y+\nu)$ once $f > y$; both
are bounded by $2|y| + 3\nu$, so the limit passes under the expectation.)

Continuity on $[0,\infty)$:
- RMSE, MAE and msMAPE are continuous at 0 (for msMAPE, entrylib:2026.000013@v7#C20 (c); with negative actuals,
  Lemma A, "msMAPE with negative actuals").
- MAPE is continuous at 0 where $\mathrm E[1/|y|] < \infty$: it is finite and convex on all real forecasts
  (entrylib:2026.000023@v2#C1, E9, S1 and S2).
- Expected sMAPE jumps at 0 when $\mathrm P(y = 0) > 0$: there $L(0) = \mathrm P(y \ne 0)$ and $L(0^+) = 1$.

$A_\delta$ lies in $(0,\infty)$, so for Result 1.1 the measures are taken on $[0,\infty)$ with $L(0)$ replaced by $L(0^+)$,
where the two differ.

The condition excludes an infimum that is approached but not attained. On $(0,\infty)$ alone, a measure can have a single
local minimum and still not be unimodal. Independent check 1 gives the example of msMAPE with $\nu = 1$ and $y \in \{0, 100\}$
with probabilities 0.9 and 0.1. With 0 included, it has two local minima, 0 and 100.

### Lemma F (a positive one-sided slope gives strict monotonicity)

Let $L$ be continuous on an interval $J$, with one-sided derivatives at every interior point, all positive. Then $L$ is
strictly increasing on $J$. The same holds with "negative" and "decreasing".

*Proof.* *Interior points.* Suppose $a < b$ are interior points of $J$ with $L(b) \le L(a)$. The right derivative at $a$ is
positive, so $L > L(a)$ just to the right of $a$. Let $x_0 = \inf\{x \in (a, b] : L(x) \le L(a)\}$. Then $a < x_0 \le b$,
so $x_0$ is interior; $L(x_0) = L(a)$ by continuity, and $L > L(a)$ on $(a, x_0)$. So $(L(x_0) - L(x))/(x_0 - x) < 0$ for
$x \in (a, x_0)$, and the left derivative at $x_0$ is at most 0. This is a contradiction.

*Any points.* Let $a < b$ in $J$, endpoints allowed, and take interior points $a < a' < b' < b$. For interior $x \in (a, a')$,
$L(x) < L(a')$, so $L(a) = \lim_{x \downarrow a}L(x) \le L(a')$ by continuity; likewise $L(b) \ge L(b')$. With the interior
case, $L(a) \le L(a') < L(b') \le L(b)$. $\square$

## References

- Boyd, S. and Vandenberghe, L. (2004). *Convex Optimization*. Cambridge University Press.
  https://web.stanford.edu/~boyd/cvxbook/
- Kolassa, S. (2026). The symmetric mean absolute percentage error: unnecessary or dangerous. *Forecasting* 8(2), 24.
  doi:10.3390/forecast8020024 (Definition 4: msMAPE).
- Svetunkov, I. (2026). What does sMAPE reward? An analytical and simulation study. EntryLib, entrylib:2026.000013@v7
  (D33, C4 with its proof E22, C5, C9, C20, C27, C29, C30).
- Svetunkov, I. (2026). What does MAPE reward? An analytical and simulation study. EntryLib, entrylib:2026.000023@v2
  (C1 with its proof E9, C2, C3, C4, C5, C9, C10, C11, C12).
