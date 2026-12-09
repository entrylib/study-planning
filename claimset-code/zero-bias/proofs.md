# What error measures reward under a bias tolerance: derivations (exploration)

Study `zero-bias`, question Q1, exploratory plan PL1. These are drafts of the derivations, written in the exploration of Q1.
The results R1 to R12 are what the derivations suggest; each is to be stated as a hypothesis from this exploration and
decided by proof, checked by the supervisor and by an independent checker. Notation as in the record's terms (TM1 to
TM19). Every formula is checked numerically by `explore.py`, on the exploration settings (TM19) only.

## 0. Notation and standing assumptions

- $y$ is one actual with distribution function $F$ and mean $\mu = \mathrm E[y]$, finite and positive. In a forecast path,
  $y_t$ has $F_t$ and $\mu_t$.
- $f$ is a fixed forecast. Its bias is $f - \mu$ and its relative bias $(f - \mu)/\mu$.
- The bias tolerance $\delta \in [0, 1)$ admits the forecasts of $A_\delta = [\mu(1-\delta), \mu(1+\delta)]$; with
  $\delta < 1$ every admissible forecast is positive.
- The expected measures: $L_{\mathrm{RMSE}}(f) = \mathrm E[(y-f)^2]$, $L_{\mathrm{MAE}}(f) = \mathrm E|y-f|$,
  $L_{\mathrm{MAPE}}(f) = \mathrm E[|y-f|/|y|]$, $L_{\mathrm{sMAPE}}(f) = \mathrm E[s(y,f)]$ with the sMAPE term
  $s(y,f) = |y-f|/(|y|+|f|)$, and, for actuals $y \ge 0$ and a constant $\nu > 0$, $L_\nu(f) = \mathrm E[s_\nu(y,f)]$ with
  the msMAPE term $s_\nu(y,f) = |f-y|/(f + \max\{y,\nu\})$ (entrylib:2026.000013@v6#D33, after Kolassa 2026, Definition 4).
  RMSE is a strictly increasing function of $L_{\mathrm{RMSE}}$, so the two rank forecasts alike. The constant factors of
  MAPE, sMAPE and msMAPE (100 or 200) change no ranking and are left out.
- The target $m_M$ minimises $L_M$ over all forecasts; the constrained target $f^*_M(\delta)$ minimises it over $A_\delta$.
- $w(y,f) = y/(y+f)^2$ for $y > 0$, and $w(y, f) = 0$ for $y \le 0$: the weight of entrylib:2026.000013@v6#C4.
- $\operatorname{sgn}_f(y) = \mathbf 1\{y < f\} - \mathbf 1\{y > f\}$.

## 1. Lemmas

### Lemma A (derivatives of the expected measures)

Parts 2 to 4 are earlier work, cited and not proved again: part 4 is the derivative of expected sMAPE of
entrylib:2026.000013@v6#C4, with the actuals at or below zero contributing nothing by its C27; parts 2 and 3 underlie its C8
(MAE targets a median, MAPE the median of the actuals weighted by $1/y$). Part 1 is the bias-variance identity. What is new
here is part 5, for msMAPE, and the continuity statement, which R2 needs.

Let $f > 0$ and $\mathrm P(y = f) = 0$.

1. $L_{\mathrm{RMSE}}^{\prime}(f) = 2(f - \mu)$, when $\mathrm E[y^2] < \infty$.
2. $L_{\mathrm{MAE}}^{\prime}(f) = \mathrm E[\operatorname{sgn}_f(y)] = 2F(f) - 1$.
3. $L_{\mathrm{MAPE}}^{\prime}(f) = \mathrm E[\operatorname{sgn}_f(y)/|y|]$, when $\mathrm E[1/|y|] < \infty$. For positive
   actuals this is $\mathrm E[1/y]\,(2G(f) - 1)$, where $G$ is the distribution function of the law
   $\mathrm dG(y) = y^{-1}\mathrm dF(y)/\mathrm E[1/y]$, whose median is MAPE's target (entrylib:2026.000013@v6#C8).
4. $L_{\mathrm{sMAPE}}^{\prime}(f) = 2\,\mathrm E[w(y,f)\operatorname{sgn}_f(y)]$ (entrylib:2026.000013@v6#C4, C27).
5. For actuals $y \ge 0$,
   $$L_\nu^{\prime}(f) = \mathrm E\Big[\big(2w(y,f)\,\mathbf 1\{y \ge \nu\} + \tfrac{\nu + y}{(f+\nu)^2}\,\mathbf 1\{y < \nu\}\big)
   \operatorname{sgn}_f(y)\Big].$$

Each derivative is continuous at every $f$ with $\mathrm P(y=f) = 0$.

*Proof.* (1): $\mathrm E[(y-f)^2] = \mathrm{Var}(y) + (f-\mu)^2$. (2), (3): $|y-f|$ has derivative $\operatorname{sgn}_f(y)$
in $f$ except at $y = f$; its difference quotients are bounded by 1 (by $1/|y|$ for MAPE), which is integrable, so dominated
convergence lets the derivative pass under the expectation, and $\{y = f\}$ has probability 0. (4): entrylib:2026.000013@v6,
proof of C4; for $y \le 0 < f$, $s(y,f) = 1$, constant in $f$ (its C27). (5): where $y \ge \nu$, $s_\nu = s$
(entrylib:2026.000013@v6#C20 (a)), with the derivative of part 4. Where $y < \nu$, $s_\nu = |f - y|/(f + \nu)$: for $f > y$ it is
$(f-y)/(f+\nu)$, with derivative $(\nu + y)/(f+\nu)^2$, and for $f < y$ it is $(y-f)/(f+\nu)$, with derivative
$-(\nu+y)/(f+\nu)^2$. Both are bounded by $2/\nu$, so dominated convergence applies. Continuity: each integrand is bounded,
and continuous in $f$ except where $y = f$, which has probability 0, so its expectation is continuous by dominated
convergence. $\square$

With atoms (counts, zeros), $L_{\mathrm{MAE}}$, $L_{\mathrm{sMAPE}}$ and $L_\nu$ have kinks at the atoms and are continuously
differentiable between them. A zero actual adds nothing to $L_{\mathrm{sMAPE}}^{\prime}$ but adds $\nu/(f+\nu)^2 > 0$ to
$L_\nu^{\prime}$: under msMAPE zeros pull a positive forecast down, under sMAPE they do not pull at all.

### Lemma B (actuals whose log ratio to the mean is heavier below)

Let $y > 0$ and let $z = \ln(y/\mu)$ have a density $p$ with $p(-t) \ge p(t)$ for every $t > 0$, strictly on a set of
positive measure. Let $\omega : \mathbb R \to (0, \infty)$ satisfy $\omega(-t) \ge \omega(t)$ for $t > 0$ and
$\mathrm E[\omega(z)] < \infty$. Then $\mathrm E[\omega(z)\,(\mathbf 1\{z < 0\} - \mathbf 1\{z > 0\})] > 0$.

*Proof.* The expectation is $\int_0^\infty [\omega(-t)p(-t) - \omega(t)p(t)]\,\mathrm dt$, whose integrand is at least
$\omega(t)(p(-t) - p(t)) \ge 0$, and positive on a set of positive measure. $\square$

At $f = \mu$, $\operatorname{sgn}_\mu(y) = \mathbf 1\{z<0\} - \mathbf 1\{z>0\}$, and by Lemma A: $L_{\mathrm{MAE}}^{\prime}(\mu)$ is the
expectation of Lemma B with $\omega = 1$; $L_{\mathrm{MAPE}}^{\prime}(\mu)$ is $\mu^{-1}$ times it with $\omega(z) = e^{-z}$;
and, since $w(y,\mu) = \mu^{-1}e^{z}/(1+e^{z})^2 = (4\mu)^{-1}\operatorname{sech}^2(z/2)$ is even in $z$,
$L_{\mathrm{sMAPE}}^{\prime}(\mu)$ is $(2\mu)^{-1}$ times it with $\omega(z) = \operatorname{sech}^2(z/2)$. So under the
condition of Lemma B all three are positive (MAPE when $\mathrm E[1/y] < \infty$).

**The right-skewed families of the brief meet the condition.** With $r(t) = p(-t)/p(t)$:

- lognormal, $\ln y \sim N(m, \sigma^2)$: $z \sim N(-\sigma^2/2, \sigma^2)$, and $r(t) = e^{t}$;
- gamma with shape $k$: $p(z) \propto e^{kz}\exp(-ke^{z})$, and $r(t) = \exp\{2k(\sinh t - t)\}$;
- inverse Gaussian with shape $\lambda$, $\phi = \lambda/\mu$: $(y/\mu - 1)^2/(y/\mu) = 2\cosh z - 2$, so
  $p(z) \propto e^{-z/2}\exp\{-\phi(\cosh z - 1)\}$, and $r(t) = e^{t}$.

In each, $r(t) > 1$ for every $t > 0$. $\square$

### Lemma C (sMAPE weights a symmetric pair more above the mean)

For $0 < u$, $w(\mu - u, \mu) < w(\mu + u, \mu)$.

*Proof.* For $u \ge \mu$, $w(\mu - u, \mu) = 0 < w(\mu+u,\mu)$. For $0 < u < \mu$, compare
$(\mu-u)/(2\mu-u)^2$ with $(\mu+u)/(2\mu+u)^2$ by cross-multiplying with positive denominators:
$(\mu-u)(2\mu+u)^2 = 4\mu^3 - 3\mu u^2 - u^3$ and $(\mu+u)(2\mu-u)^2 = 4\mu^3 - 3\mu u^2 + u^3$, whose difference is
$-2u^3 < 0$. $\square$

### Lemma D (msMAPE beside sMAPE)

Let $y \ge 0$.

1. If $\mathrm P(y < \nu) = 0$, then $L_\nu = L_{\mathrm{sMAPE}}$ for every $f > 0$, and the two have the same target and the
   same constrained target for every $\delta$ (entrylib:2026.000013@v6#C20 (a)).
2. For every $f > 0$, $|L_\nu(f) - L_{\mathrm{sMAPE}}(f)| \le \mathrm P(y < \nu)$.
3. If $\nu \le \mu/3$ and $\mathrm P(y = \mu) = 0$, then $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu)$, with equality
   only when $\mathrm P(y < \nu) = 0$.

*Proof.* (1): $s_\nu = s$ wherever $y \ge \nu$. (2): the two terms differ only where $y < \nu$, and both lie in $[0, 1]$
(entrylib:2026.000013@v6#C20 (c), and $0 \le s \le 1$), so their difference there is at most 1 in absolute value.
(3): by Lemma A (4, 5), $L_\nu^{\prime}(\mu) - L_{\mathrm{sMAPE}}^{\prime}(\mu) = \mathrm E[\mathbf 1\{y < \nu\}\,d(y)]$ with
$d(y) = (\nu+y)/(\mu+\nu)^2 - 2w(y, \mu)$, because actuals below $\nu \le \mu/3$ lie below $\mu$ and have sign $+1$. For
$y = 0$, $d(0) = \nu/(\mu+\nu)^2 > 0$. For $0 < y < \nu$, over the positive denominator $(\mu+\nu)^2(y+\mu)^2$, the
numerator of $d(y)$ is $(\nu+y)(y+\mu)^2 - 2y(\mu+\nu)^2 = (y - \nu)\,(y^2 + 2(\mu+\nu)y - \mu^2)$. The first factor is
negative. The second increases in $y \ge 0$ and at $y = \nu$ equals $3\nu^2 + 2\mu\nu - \mu^2 = (3\nu - \mu)(\nu+\mu) \le 0$,
so it is negative on $[0,\nu)$. Hence $d > 0$ on $[0,\nu)$. $\square$

The constant in part 2 is the probability of an actual below $\nu$; for the strictly positive continuous distributions of
the brief with $\nu \le 1$ and mean 100 or more it is negligible, which is why msMAPE is computed only where actuals are
zero (the intermittent settings), and recorded as equal to sMAPE elsewhere.

## 2. One distribution

### R1 (the constrained target is the target moved into the admissible interval)

Let $L_M$ be finite with a single local minimum $m_M$: nonincreasing on $(0, m_M]$, nondecreasing on $[m_M, \infty)$. Then
$\operatorname{clip}(m_M) = \min(\max(m_M, \mu(1-\delta)), \mu(1+\delta))$ minimises $L_M$ over $A_\delta$, and is the only
minimiser when $L_M$ is strictly monotone on each side of $m_M$.

*Proof.* If $m_M \in A_\delta$ it minimises over the larger set. If $m_M < \mu(1-\delta)$, $L_M$ is nondecreasing on
$A_\delta$, so its left end minimises; symmetrically for the right end. $\square$

- RMSE: $L_{\mathrm{RMSE}}(f) = \mathrm{Var}(y) + (f-\mu)^2$ is minimised only at $\mu \in A_\delta$:
  $f^*_{\mathrm{RMSE}}(\delta) = \mu$ for every $\delta$.
- MAE and MAPE: their expectations are convex (as means of convex functions of $f$), so nonincreasing before their set of
  minimisers and nondecreasing after it; R1 holds with $m_M$ the minimiser nearest to $A_\delta$.
- $\delta = 0$: $A_0 = \{\mu\}$, so every measure's constrained target is $\mu$, whatever its target.

R1 needs one local minimum. Expected sMAPE can have more than one (the normal mixture of the exploration settings has two);
then the constrained target is the best of the minimisers of $L_M$ on $A_\delta$ and its ends, and R2 still holds.

### R2 (a small tolerance is used in full)

Let $L_M$ be continuously differentiable near $\mu$ with $L_M^{\prime}(\mu) \ne 0$. Then there is $\delta_0 > 0$ such that for
every $\delta \in (0, \delta_0)$ the only constrained target is the end of $A_\delta$ where $L_M$ is lower, with relative
bias $-\delta\operatorname{sgn} L_M^{\prime}(\mu)$. Conversely, $\mu$ minimises $L_M$ over $A_\delta$ with $\delta > 0$ only if
$L_M^{\prime}(\mu) = 0$: always for RMSE; for MAE exactly when $F(\mu) = 1/2$.

*Proof.* By continuity $L_M^{\prime}$ keeps the sign of $L_M^{\prime}(\mu)$ on $[\mu-\eta, \mu+\eta]$ for some $\eta > 0$; take
$\delta_0 = \eta/\mu$. Then $L_M$ is strictly monotone on $A_\delta$. Conversely, $\mu$ is interior to $A_\delta$, so a
minimum there has zero derivative. $\square$

So under the bias-first workflow with a small tolerance, every measure except RMSE selects a forecast biased by the full
tolerance, unless its derivative happens to vanish at the mean. The direction is the sign of $L_M^{\prime}(\mu)$, which the
next results give.

### R3 (right-skewed actuals: MAE, MAPE, sMAPE and msMAPE forecast too low)

For lognormal, gamma and inverse Gaussian actuals, by Lemma B:

- MAE: the median lies below $\mu$, and $f^*_{\mathrm{MAE}}(\delta) = \mu(1-\delta)$ for every
  $\delta \le 1 - \text{median}/\mu$ (R1).
- MAPE, when $\mathrm E[1/y] < \infty$ (always for the lognormal and inverse Gaussian; for the gamma when $k > 1$, that is
  CV $< 1$): the $1/y$-weighted median lies below $\mu$, and $f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every
  $\delta \le 1 - m_{\mathrm{MAPE}}/\mu$. For the gamma with $k \le 1$ expected MAPE is infinite for every positive forecast
  (entrylib:2026.000013@v6#C8 (c)).
- sMAPE: $L_{\mathrm{sMAPE}}^{\prime}(\mu) > 0$, so by R2 $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1-\delta)$ for $\delta < \delta_0$.
- msMAPE with $\nu \le \mu/3$: by Lemma D (3), $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu) > 0$, and the same
  holds.

In the coefficient of variation $c$: for the lognormal, median $\mu(1+c^2)^{-1/2}$, MAPE target $\mu(1+c^2)^{-3/2}$ and
sMAPE target the median (entrylib:2026.000013@v6#C5); for the gamma, $k = 1/c^2$, and the $1/y$-weighted law is the gamma with
shape $k-1$ and the same scale; for the inverse Gaussian, $c^2 = \mu/\lambda$. So the thresholds below which the tolerance
is used in full grow with $c$.

### R4 (symmetric actuals: MAE is unbiased, sMAPE forecasts too high, MAPE too low or undefined)

Let $y = \mu + U$ with $U$ symmetric about 0, continuous, not identically 0 (normal, Laplace, uniform, logistic, and the
symmetric mixture, negative actuals included).

- MAE: $F(\mu) = 1/2$, and with a positive density at $\mu$ the median $\mu$ is the only minimiser:
  $f^*_{\mathrm{MAE}}(\delta) = \mu$ for every $\delta$ (R1).
- sMAPE: by symmetry $\mathrm E[w(\mu+U,\mu)\mathbf 1\{U<0\}] = \mathrm E[w(\mu-U,\mu)\mathbf 1\{U>0\}]$, so
  $$L_{\mathrm{sMAPE}}^{\prime}(\mu) = 2\,\mathrm E\big[\big(w(\mu-U,\mu) - w(\mu+U,\mu)\big)\mathbf 1\{U>0\}\big] < 0$$
  by Lemma C. By R2, $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1+\delta)$ for $\delta < \delta_0$: sMAPE rewards the forecast above
  the mean on every symmetric distribution, at every CV.
- MAPE, uniform with $c < 1/\sqrt3$: the support is $(\mu(1-a), \mu(1+a))$, $a = c\sqrt3$;
  $G(f) = \ln\{f/(\mu(1-a))\}/\ln\{(1+a)/(1-a)\}$; $G(\mu) > 1/2$ because $1 > 1-a^2$; the MAPE target is
  $\mu\sqrt{1-3c^2}$, and $f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every $\delta \le 1 - \sqrt{1-3c^2}$.
- MAPE, normal and Laplace (and uniform with $c \ge 1/\sqrt3$, and logistic): the density is positive at 0, so
  $\mathrm E[1/|y|] = \infty$ and expected MAPE is infinite for every forecast, at every CV. Infinite expectations can still
  rank forecasts, and a test set without actuals near zero has a target of its own that depends on the CV. Neither result is
  published, and neither belongs to this study: both are being added to entrylib:2026.000009 in a new version, by a study of
  its own. This part of R4 is completed by citing that version once it is published. Until then MAPE on symmetric actuals
  that can be zero or negative is left open here.
- msMAPE is defined for $y \ge 0$ only, and is not applied where actuals can be negative. $\square$

### R5 (intermittent actuals: the zeros decide the direction)

Let $y = BZ$ with $B \sim$ Bernoulli($p$), $0 < p < 1$, independent of $Z \ge z_{\min} > 0$ (in the brief,
$Z = 1 + W$, $W$ negative binomial, $z_{\min} = 1$). Then $\mu = p\,\mathrm E[Z]$, and let $\mathrm P(Z = \mu) = 0$.

- MAE: $L_{\mathrm{MAE}}^{\prime}(\mu) = 2[(1-p) + pF_Z(\mu)] - 1$. When $\mu < z_{\min}$ it is $1 - 2p$: MAE pulls down for
  $p < 1/2$ and up for $p > 1/2$.
- sMAPE: zeros add nothing (Lemma A (4)), so $L_{\mathrm{sMAPE}}^{\prime}(\mu) = 2p\,\mathrm E[w(Z,\mu)\operatorname{sgn}_\mu(Z)]$.
  When $\mu < z_{\min}$ every positive actual lies above $\mu$, so $L_{\mathrm{sMAPE}}^{\prime}(\mu) < 0$ and
  $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1+\delta)$ for $\delta < \delta_0$: sMAPE forecasts too high, whatever the share of zeros.
- msMAPE with $\nu \le z_{\min}$: $L_\nu^{\prime}(\mu) = L_{\mathrm{sMAPE}}^{\prime}(\mu) + (1-p)\,\nu/(\mu+\nu)^2$. The zeros pull
  down; msMAPE forecasts too low when $(1-p)\nu/(\mu+\nu)^2 > -L_{\mathrm{sMAPE}}^{\prime}(\mu)$, too high when the reverse holds.
  With $p = 1$ and $\nu \le z_{\min}$, msMAPE is sMAPE (Lemma D (1)).
- MAPE: zero actuals make it infinite or undefined for every forecast (entrylib:2026.000013@v6#C8 (c)).
- RMSE: unbiased, as everywhere.

*Proof.* $F(\mu) = (1-p) + pF_Z(\mu)$, and $F_Z(\mu) = 0$ when $\mu < z_{\min}$. For sMAPE, Lemma A (4) with
$w(0, f) = 0$. For msMAPE, Lemma A (5): the positive actuals are at least $z_{\min} \ge \nu$, so they contribute the sMAPE
derivative; a zero actual lies below $\mu$ and contributes $\nu/(\mu+\nu)^2$. $\square$

### R6 (the price of the tolerance)

Let $L_M$ be twice continuously differentiable near $\mu$, $L_M^{\prime}(\mu) \ne 0$, and $\delta < \delta_0$, so that
$f^* = \mu(1-\delta s)$ with $s = \operatorname{sgn}L_M^{\prime}(\mu)$. Then
$L_M(f^*) = L_M(\mu) - \delta\mu|L_M^{\prime}(\mu)| + O(\delta^2)$, while $\mathrm E[(y-f^*)^2] = \mathrm{Var}(y) + (\delta\mu)^2$.

*Proof.* Taylor's theorem with remainder $\tfrac12L_M^{\prime\prime}(\xi)(\delta\mu)^2$, and Lemma A (1). $\square$

The measure gains to first order in $\delta$; the squared error loses only to second order. RMSE rises by the factor
$\sqrt{1 + \delta^2/c^2}$: for $\delta = 0.05$ and $c = 0.5$, by 0.5%. So the tolerance is nearly free in RMSE, and each
measure takes all of it.

## 3. Forecast paths (R7)

Minimise $\sum_t L_{M,t}(f_t)$ subject to $|\sum_t (f_t - \mu_t)| \le \delta\sum_t\mu_t$. The constraint is linear, so the
Karush-Kuhn-Tucker conditions are necessary at every local minimum of a differentiable objective, and sufficient when it is
convex (Boyd and Vandenberghe 2004, chapter 5): there is one multiplier $\kappa \in \mathbb R$, the same for every period,
with
$$L_{M,t}^{\prime}(f_t) + \kappa = 0 \quad\text{for every } t,$$
$\kappa = 0$ if neither side of the constraint is active, $\kappa > 0$ only if the upper side is, $\kappa < 0$ only if the
lower side is. With continuous $F_t$, by Lemma A:

- (a) RMSE: the path of means is admissible and minimises each term; it is the constrained target, $\kappa = 0$.
- (b) MAE: $F_t(f_t) = (1-\kappa)/2$, the same for all $t$: a path of quantiles at one level. When the path of medians is
  not admissible the level solves $\sum_t F_t^{-1}(q) = (1\pm\delta)\sum_t\mu_t$ on the active side.
- (c) MAPE: $G_t(f_t) = \tfrac12(1 - \kappa/\mathrm E[1/y_t])$: one multiplier, but a level that differs between periods whose
  $\mathrm E[1/y_t]$ differ.
- (d) sMAPE, msMAPE: $L_{M,t}^{\prime}(f_t) = -\kappa$ for every $t$, at every local minimum with positive forecasts.
- (e) With $\delta = 0$ and MAE, the path of means is the constrained target if and only if $F_t(\mu_t)$ is the same for
  all $t$. Otherwise the selected path has zero average bias and nonzero bias in some periods. $\square$

A constraint on the average bias of a path therefore does not make each forecast unbiased: it moves all of them by one
common multiplier, and the periods where the measure pulls hardest absorb the most bias.

## 4. Regularisation (R8)

Let $L_M$ be convex and $\delta > 0$. Minimising $L_M(f)$ subject to $|f - \mu|/\mu \le \delta$ is a convex problem with a
strictly feasible point ($f = \mu$), so there is $\lambda^* \ge 0$ for which every constrained target minimises the L1
penalised measure $L_M(f) + \lambda^*|f-\mu|/\mu$ (Boyd and Vandenberghe 2004, chapter 5); conversely a minimiser
$f_\lambda$ of the penalised measure is a constrained target for $\delta' = |f_\lambda - \mu|/\mu$.

- L1 penalty (LASSO-like): $\mu$ minimises $L_M(f) + \lambda|f-\mu|/\mu$ if and only if
  $0 \in L_M^{\prime}(\mu) + (\lambda/\mu)[-1,1]$, that is $\lambda \ge \mu|L_M^{\prime}(\mu)|$: a large enough L1 penalty gives
  exactly the mean.
- Squared penalty (ridge-like): $L_M(f) + \lambda((f-\mu)/\mu)^2$ has derivative $L_M^{\prime}(\mu)$ at $\mu$, so it is never
  minimised at $\mu$ when $L_M^{\prime}(\mu) \ne 0$, for any $\lambda$: it shrinks the target towards the mean without
  reaching it.
- For MAE, the penalty that is linear in the bias, $\mathrm E|y-f| + \kappa(f - \mu)$, equals $2\,\mathrm E[\rho_q(y - f)] +
  \kappa(\mathrm E y - \mu)$ with $q = (1-\kappa)/2$, by the identity $|u| + \kappa(f - y) = 2\rho_q(u)$ for $u = y - f$:
  the Lagrangian of MAE under a bias constraint is the pinball loss, which is R7 (b).

*Proof.* As in the statement: Slater's condition and Lagrange duality; the subgradient of the L1 term at $\mu$ is
$(\lambda/\mu)[-1,1]$; $|u| - \kappa u$ is $(1-\kappa)u$ for $u \ge 0$ and $-(1+\kappa)u$ for $u < 0$, which is
$2\rho_q(u)$. $\square$

### R8 (b): under a bias constraint, a weighted median becomes a weighted quantile

By Lemma A, the derivative of each of MAE, MAPE, sMAPE and msMAPE has the form
$L_M^{\prime}(f) = \mathrm E[a_M(y,f)\operatorname{sgn}_f(y)]$ with a weight $a_M \ge 0$: $a_{\mathrm{MAE}} = 1$,
$a_{\mathrm{MAPE}} = 1/|y|$, $a_{\mathrm{sMAPE}} = 2w(y,f)$, and
$a_\nu = 2w(y,f)\mathbf 1\{y \ge \nu\} + \tfrac{\nu+y}{(f+\nu)^2}\mathbf 1\{y<\nu\}$. Let $A_M(f) = \mathrm E[a_M(y,f)]$,
finite and positive, and let $Q_{M,f}(x) = \mathrm E[a_M(y,f)\mathbf 1\{y \le x\}]/A_M(f)$ be the distribution function of the
actuals weighted by $a_M(\cdot, f)$. Where $\mathrm P(y = f) = 0$,
$$L_M^{\prime}(f) = A_M(f)\,\big(2Q_{M,f}(f) - 1\big),$$
so the condition $L_M^{\prime}(f) + \kappa = 0$ of R7 (for one distribution, $\kappa = -L_M^{\prime}(f^*)$) is
$$Q_{M,f}(f) = \tfrac12\big(1 - \kappa/A_M(f)\big).$$
Without the constraint ($\kappa = 0$) the target is a median of the weighted actuals: the median (MAE), the median weighted
by $1/y$ (MAPE, entrylib:2026.000013@v6#C8), the median weighted by $w$ (sMAPE, its C4). With the constraint active it is a
quantile of the same weighted actuals, at a level set by the multiplier. For MAE and MAPE the weights do not depend on $f$,
so the weighted law is fixed ($F$, and $G$ with $A_{\mathrm{MAPE}} = \mathrm E[1/y]$). For sMAPE and msMAPE they do, and the
condition is a fixed point in $f$.

*Proof.* $\mathrm E[a_M\operatorname{sgn}_f(y)] = \mathrm E[a_M\mathbf 1\{y<f\}] - \mathrm E[a_M\mathbf 1\{y>f\}]
= A_M(f)\,(2Q_{M,f}(f) - 1)$ when $\mathrm P(y = f) = 0$. $\square$

### R8 (c): the losses whose minimisers these are

- MAE: the pinball loss at level $q = (1-\kappa)/2$ (R8).
- MAPE: for positive actuals with $\mathrm E[1/y] < \infty$, the percentage pinball loss
  $\mathrm E[\rho_q(y - f)/y]$ has derivative $\mathrm E[(\mathbf 1\{y<f\} - q)/y] = \mathrm E[1/y]\,(G(f) - q)$, so it is minimised
  where $G(f) = q$. The constrained target of MAPE is therefore its minimiser at $q = G(f^*_{\mathrm{MAPE}}(\delta))$.
- MAPE under a constraint on the percentage bias (TM20), $|\mathrm E[(f - y)/y]| \le \delta$, instead of the bias: the
  Lagrangian term $|u|/y + \kappa(f - y)/y$ is $2\rho_q(u)/y$ with $q = (1-\kappa)/2$, by the identity of R8 divided by
  $y > 0$. On a path, with the average percentage bias $\frac1n\sum_t\mathrm E[(f_t - y_t)/y_t]$ constrained, the conditions are
  $\mathrm E[1/y_t](2G_t(f_t) - 1) + \kappa\,\mathrm E[1/y_t] = 0$, that is $G_t(f_t) = (1-\kappa)/2$, the same level for every
  period. Under the bias constraint the level is $\tfrac12(1 - \kappa/\mathrm E[1/y_t])$ and differs between periods (R7 (c)).
  So the percentage bias is the constraint that fits MAPE, as the bias fits MAE.
  But it centres the admissible forecasts elsewhere: $\mathrm E[(f-y)/y] = f\,\mathrm E[1/y] - 1$ is zero at the harmonic
  mean $1/\mathrm E[1/y]$, which lies below $\mu$ for every nondegenerate positive $y$ (Jensen's inequality). A forecast with
  zero percentage bias is biased downwards, the more so the larger the CV.
- sMAPE and msMAPE: their weights move with $f$, and no loss is known here whose minimiser is the quantile of R8 (b).

### R8 (d): for sMAPE and msMAPE the link to the L1 penalty is local

The duality argument of R8 needs $L_M$ convex. Expected sMAPE and msMAPE need not be convex (R1, RN3: two or three local
minima on the exploration settings). With the constraint active at $f^*$ and $\lambda^* = \mu|L_M^{\prime}(f^*)|$, $f^*$ is a
stationary point of the L1 penalised measure, and a local minimum of it when $L_M^{\prime\prime}(f^*) > 0$. But the penalised
measure can be lower at another local minimum of $L_M$, away from $\mu$, where the penalty does not outweigh the gain; then no
$\lambda$ reproduces the constrained target, and the bias-first workflow and the L1 penalised measure select different
forecasts. The squared penalty is never minimised at $\mu$ for any measure with $L_M^{\prime}(\mu) \ne 0$, with or without
convexity (R8).

## 5. A test set (R9)

On a test set every candidate is a constant forecast $g$, with bias $g - \bar y$ and relative bias $(g - \bar y)/\bar y$;
it is admissible when $g \in [\bar y(1-\delta), \bar y(1+\delta)]$. For RMSE, MAE and MAPE the test-set value is a convex
function of $g$ (for RMSE, an increasing function of one), so by the argument of R1 the selected candidate is within one
grid spacing of the clipped minimiser of the test-set value. The relative bias of the selected forecast against $\mu$ is
then the clip of the test-set target into $[\bar y(1-\delta), \bar y(1+\delta)]$, which differs from $\mu$ also by
$\bar y - \mu$. sMAPE and msMAPE are excluded from this argument: their test-set values need not be convex in $g$.

This result links the derivations to the simulation of the second question: on test sets, the measures are predicted to
select forecasts at the end of the admissible interval that R2 to R5 give, with a frequency growing with $n$.

## Summary of directions (small $\delta$)

| actuals | RMSE | MAE | MAPE | sMAPE | msMAPE |
|---|---|---|---|---|---|
| right-skewed (lognormal, gamma, inverse Gaussian) | $\mu$ | $\mu(1-\delta)$ | $\mu(1-\delta)$ or infinite | $\mu(1-\delta)$ | = sMAPE (Lemma D) |
| symmetric (normal, Laplace, uniform) | $\mu$ | $\mu$ | uniform: $\mu(1-\delta)$; normal, Laplace: open (R4) | $\mu(1+\delta)$ | not defined for negative actuals |
| intermittent $BZ$, $\mu < z_{\min}$ | $\mu$ | $\mu(1-\delta)$ if $p<1/2$, $\mu(1+\delta)$ if $p>1/2$ | undefined | $\mu(1+\delta)$ | sign of R5's sum |

## References

- Boyd, S. and Vandenberghe, L. (2004). *Convex Optimization*. Cambridge University Press.
  https://web.stanford.edu/~boyd/cvxbook/
- Kolassa, S. (2026). The symmetric mean absolute percentage error: unnecessary or dangerous. *Forecasting* 8(2), 24.
  doi:10.3390/forecast8020024 (Definition 4: msMAPE).
- Svetunkov, I. (2026). What does sMAPE reward? An analytical and simulation study. EntryLib, entrylib:2026.000013@v6
  (D33, C4, C5, C8, C20, C27).
