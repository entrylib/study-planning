# The bias-first workflow: derivations (exploratory draft)

Study `bias-first`, question Q1, hypotheses H1 to H11, exploratory plan PL1. These are first drafts of the proofs, written
before any formal plan: each will be checked by the supervisor and by an independent checker before a formal plan decides
it. Notation as in the record's terms (TM1 to TM18).

## 0. Notation and standing assumptions

- $y$ is one actual with distribution function $F$ and mean $\mu = \mathrm E[y]$, finite and positive. In a forecast path,
  $y_t$ has $F_t$ and $\mu_t$.
- $f$ is a fixed forecast. The bias of $f$ is $f - \mu$, its relative bias $(f-\mu)/\mu$.
- A bias tolerance $\delta \in [0, 1)$ defines the admissible interval $A_\delta = [\mu(1-\delta), \mu(1+\delta)]$; with
  $\delta < 1$ every admissible forecast is positive.
- The expected measures, for $M \in \{\mathrm{RMSE}, \mathrm{MAE}, \mathrm{MAPE}, \mathrm{sMAPE}\}$:
  $L_{\mathrm{RMSE}}(f) = \mathrm E[(y-f)^2]$, $L_{\mathrm{MAE}}(f) = \mathrm E|y-f|$,
  $L_{\mathrm{MAPE}}(f) = \mathrm E[|y-f|/|y|]$, $L_{\mathrm{sMAPE}}(f) = \mathrm E[s(y,f)]$ with $s(y,f) = |y-f|/(|y|+|f|)$.
  RMSE is a strictly increasing function of the mean squared error, so it ranks forecasts as $L_{\mathrm{RMSE}}$ does.
- The target $m_M$ minimises $L_M$ over all forecasts; the constrained target $f^*_M(\delta)$ minimises $L_M$ over
  $A_\delta$.

## 1. Two lemmas

### Lemma A (derivatives of the expected measures)

Most of this lemma is earlier work: part 4 is the derivative proved in entrylib:2026.000013 (claim C4, its proof E22,
steps S1 to S3), with the actuals at or below zero contributing nothing by its claim C27; parts 2 and 3 restate what
underlies its claim C8 (MAE targets a median, MAPE the $(-1)$-median); part 1 is the bias-variance identity. What this
study adds is the continuity statement, which H2 needs, and part 5 for msMAPE.

Let $f > 0$ and $\mathrm P(y = f) = 0$.

1. $L_{\mathrm{RMSE}}^{\prime}(f) = 2(f - \mu)$, when $\mathrm E[y^2] < \infty$.
2. $L_{\mathrm{MAE}}^{\prime}(f) = \mathrm P(y < f) - \mathrm P(y > f) = 2F(f) - 1$.
3. $L_{\mathrm{MAPE}}^{\prime}(f) = \mathrm E\big[(\mathbf 1\{y<f\} - \mathbf 1\{y>f\})/|y|\big]$, when
   $\mathrm E[1/|y|] < \infty$. For positive actuals this is $\mathrm E[1/y]\,(2G(f) - 1)$, where $G$ is the distribution
   function of the $(-1)$-weighted law $\mathrm dG(y) = y^{-1}\mathrm dF(y)/\mathrm E[1/y]$, whose median is the
   $(-1)$-median, MAPE's target (entrylib:2026.000013, C8).
4. $L_{\mathrm{sMAPE}}^{\prime}(f) = 2\,\mathrm E\big[w(y,f)\,(\mathbf 1\{0<y<f\} - \mathbf 1\{y>f\})\big]$ with
   $w(y,f) = y/(y+f)^2$ for $y > 0$ (entrylib:2026.000013, C4 and C27).
5. For actuals $y \ge 0$ and a constant $\nu > 0$, the msMAPE term is $s_\nu(y,f) = |f-y|/(f + \max\{y, \nu\})$
   (entrylib:2026.000013, C20, after Kolassa 2026, Definition 4), and
   $$L_{\nu}^{\prime}(f) = \mathrm E\Big[\big(2w(y,f)\,\mathbf 1\{y \ge \nu\} + \tfrac{\nu + y}{(f+\nu)^2}\,\mathbf 1\{y < \nu\}\big)\,
   (\mathbf 1\{y<f\} - \mathbf 1\{y>f\})\Big].$$

Each derivative is continuous at every $f$ with $\mathrm P(y=f) = 0$.

*Proof.* (1): $\mathrm E[(y-f)^2] = \mathrm{Var}(y) + (f-\mu)^2$. (2) and (3): $|y-f|$ has derivative
$\mathbf 1\{y<f\} - \mathbf 1\{y>f\}$ in $f$ except at $y = f$; the difference quotients are bounded by 1 (by $1/|y|$ for
MAPE), which is integrable, so differentiation under the expectation is justified by dominated convergence, and the
exceptional set $\{y = f\}$ has probability 0. (4): as in entrylib:2026.000013, E22, S1 to S3; for $y \le 0$ and $f > 0$,
$s(y,f) = 1$, constant in $f$ (its C27). (5): where $y \ge \nu$, $s_\nu = s$ (its C20 (a)), with the derivative of part 4.
Where $y < \nu$, $s_\nu = |f - y|/(f + \nu)$: for $f > y$ it is $(f-y)/(f+\nu)$ with derivative $(\nu + y)/(f+\nu)^2$, and for
$f < y$ it is $(y-f)/(f+\nu)$ with derivative $-(\nu+y)/(f+\nu)^2$. Both are bounded by $2/\nu$, so dominated convergence
applies. Continuity: each integrand is bounded and continuous in $f$ except where $y = f$, which has probability 0, so the
expectation is continuous by dominated convergence. $\square$

On a set of counts or any distribution with atoms, $L_{\mathrm{MAE}}$, $L_{\mathrm{sMAPE}}$ and $L_\nu$ have kinks at the
atoms and are continuously differentiable between them. Unlike sMAPE, msMAPE lets a zero actual pull a positive forecast
down: its contribution to $L_\nu^{\prime}(f)$ is $\nu/(f+\nu)^2 > 0$.

### Lemma B (actuals whose log ratio to the mean is heavier below)

Let $y > 0$ and let $z = \ln(y/\mu)$ have a density $p$ with $p(-t) \ge p(t)$ for every $t > 0$, with strict inequality on a
set of positive measure. Let $\omega : \mathbb R \to (0, \infty)$ satisfy $\omega(-t) \ge \omega(t)$ for $t > 0$ and
$\mathrm E[\omega(z)] < \infty$. Then
$$\mathrm E\big[\omega(z)\,(\mathbf 1\{z < 0\} - \mathbf 1\{z > 0\})\big] > 0.$$

*Proof.* The expectation is $\int_0^\infty [\omega(-t)\,p(-t) - \omega(t)\,p(t)]\,\mathrm dt$. Its integrand is at least
$\omega(t)\,(p(-t) - p(t)) \ge 0$, and positive on a set of positive measure, because $\omega(t) > 0$. $\square$

At $f = \mu$, $\mathbf 1\{y<\mu\} - \mathbf 1\{y>\mu\} = \mathbf 1\{z<0\} - \mathbf 1\{z>0\}$, and by Lemma A:

- MAE: $L_{\mathrm{MAE}}^{\prime}(\mu)$ is the expectation of Lemma B with $\omega = 1$;
- MAPE: $L_{\mathrm{MAPE}}^{\prime}(\mu) = \mu^{-1}$ times the expectation with $\omega(z) = e^{-z}$, and
  $\omega(-t) = e^{t} > e^{-t} = \omega(t)$;
- sMAPE: $w(y, \mu) = \mu^{-1} e^{z}/(1+e^{z})^2 = (4\mu)^{-1}\operatorname{sech}^2(z/2)$, an even function of $z$, so
  $L_{\mathrm{sMAPE}}^{\prime}(\mu) = (2\mu)^{-1}$ times the expectation with $\omega(z) = \operatorname{sech}^2(z/2)$.

So under the condition of Lemma B, $L_M^{\prime}(\mu) > 0$ for MAE, for sMAPE, and for MAPE when $\mathrm E[1/y] < \infty$.

**msMAPE pulls down at least as hard as sMAPE when $\nu \le \mu/3$.** By Lemma A (5),
$L_\nu^{\prime}(\mu) - L_{\mathrm{sMAPE}}^{\prime}(\mu) = \mathrm E\big[\mathbf 1\{y < \nu\}\,d(y)\big]$ with
$d(y) = (\nu+y)/(\mu+\nu)^2 - 2y/(y+\mu)^2$ for $0 \le y < \nu$ (such actuals lie below $\mu$, so the sign factor is $+1$).
Over the positive common denominator $(\mu+\nu)^2(y+\mu)^2$, the numerator is
$$(\nu+y)(y+\mu)^2 - 2y(\mu+\nu)^2 = (y - \nu)\,\big(y^2 + 2(\mu+\nu)y - \mu^2\big).$$
For $0 \le y < \nu$ the first factor is negative. The second is increasing in $y \ge 0$, so it is negative on $[0, \nu)$ when
it is at most 0 at $y = \nu$: $3\nu^2 + 2\mu\nu - \mu^2 = (3\nu - \mu)(\nu + \mu) \le 0$, that is $\nu \le \mu/3$. Then
$d(y) > 0$ on $[0, \nu)$ and $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu)$, with equality only when
$\mathrm P(y < \nu) = 0$. $\square$

**The three right-skewed families satisfy Lemma B's condition.** With $r(t) = p(-t)/p(t)$:

- Lognormal, $\ln y \sim N(m, \sigma^2)$: $\mu = e^{m + \sigma^2/2}$, so $z \sim N(-\sigma^2/2, \sigma^2)$ and
  $r(t) = \exp\{[(t + \sigma^2/2)^2 - (t - \sigma^2/2)^2]/(2\sigma^2)\} = e^{t}$.
- Gamma with shape $k$ and scale $\theta$: $\mu = k\theta$ and $x = y/\mu$ has density proportional to $x^{k-1}e^{-kx}$, so
  $p(z) \propto e^{kz}\exp(-ke^{z})$ and $r(t) = \exp\{k(e^{t} - e^{-t}) - 2kt\} = \exp\{2k(\sinh t - t)\} > 1$.
- Inverse Gaussian with mean $\mu$ and shape $\lambda$, $\phi = \lambda/\mu$: $x = y/\mu$ has density proportional to
  $x^{-3/2}\exp\{-\phi(x-1)^2/(2x)\}$, and $(x-1)^2/x = 2\cosh z - 2$, so
  $p(z) \propto e^{-z/2}\exp\{-\phi(\cosh z - 1)\}$ and $r(t) = e^{t}$.

In each case $r(t) > 1$ for every $t > 0$. $\square$

## 2. One distribution

### H1 (the constrained target is the target moved into the admissible interval)

Let $L_M$ be finite with a single local minimum $m_M$: nonincreasing on $(0, m_M]$ and nondecreasing on $[m_M, \infty)$.
If $m_M \in A_\delta$, it minimises $L_M$ over $A_\delta$. If $m_M < \mu(1-\delta)$, $A_\delta$ lies where $L_M$ is
nondecreasing, so its left end $\mu(1-\delta)$ is a minimiser; symmetrically, if $m_M > \mu(1+\delta)$, the right end is.
In each case $\min(\max(m_M, (1-\delta)\mu), (1+\delta)\mu)$ minimises $L_M$ over $A_\delta$; it is the only minimiser when
$L_M$ is strictly monotone on each side of $m_M$.

- RMSE: $L_{\mathrm{RMSE}}(f) = \mathrm{Var}(y) + (f-\mu)^2$ has its only minimum at $\mu \in A_\delta$, so
  $f^*_{\mathrm{RMSE}}(\delta) = \mu$ for every $\delta$.
- MAE and MAPE: $|y - f|$ and $|y-f|/|y|$ are convex in $f$, so their expectations are convex wherever finite. A convex
  function is nonincreasing before its set of minimisers (an interval) and nondecreasing after it, so the argument above
  applies with $m_M$ the point of that interval nearest to $A_\delta$.
- $\delta = 0$: $A_0 = \{\mu\}$, so the constrained target of every measure is $\mu$, whatever its target. $\square$

### H2 (a small tolerance is used in full)

Let $L_M$ be continuously differentiable near $\mu$ with $L_M^{\prime}(\mu) \ne 0$. By continuity there is an $\eta > 0$
such that $L_M^{\prime}$ has the sign of $L_M^{\prime}(\mu)$ on $[\mu - \eta, \mu + \eta]$; let $\delta_0 = \eta/\mu$. For
$\delta \in (0, \delta_0)$, $L_M$ is strictly monotone on $A_\delta$, so its only minimiser there is the end of $A_\delta$
on the side where $L_M$ is lower: $\mu(1-\delta)$ if $L_M^{\prime}(\mu) > 0$, $\mu(1+\delta)$ if $L_M^{\prime}(\mu) < 0$.
Its relative bias is $-\delta\operatorname{sgn} L_M^{\prime}(\mu)$.

Conversely, if $\mu$ minimises $L_M$ over $A_\delta$ with $\delta > 0$, then $\mu$ is an interior point of $A_\delta$ and
$L_M^{\prime}(\mu) = 0$. By Lemma A, $L_{\mathrm{RMSE}}^{\prime}(\mu) = 0$ always, and $L_{\mathrm{MAE}}^{\prime}(\mu) = 0$
exactly when $F(\mu) = 1/2$. $\square$

By Lemma A, the condition holds for MAE, MAPE (with $\mathrm E[1/|y|] < \infty$) and sMAPE whenever $y$ has no atom near
$\mu$; for counts, whenever $\mu$ is not itself a possible value.

### H3, H4, H5 (right-skewed actuals: MAE, MAPE and sMAPE all forecast too low)

By Lemma B, for lognormal, gamma and inverse Gaussian actuals $L_M^{\prime}(\mu) > 0$ for MAE and sMAPE, and for MAPE
whenever $\mathrm E[1/y] < \infty$: always for the lognormal and the inverse Gaussian ($\mathrm E[1/y] = 1/\mu + 1/\lambda$),
and for the gamma exactly when $k > 1$ (for $k \le 1$, $\mathrm E[1/y] = \infty$ and expected MAPE is infinite for every
positive forecast).

- **H3 (MAE).** $L_{\mathrm{MAE}}^{\prime}(\mu) = 2F(\mu) - 1 > 0$ means the median lies below $\mu$. $L_{\mathrm{MAE}}$ is
  convex, so by H1 $f^*_{\mathrm{MAE}}(\delta) = \max(\text{median}, \mu(1-\delta))$: it is $\mu(1-\delta)$ for every
  $\delta \le 1 - \text{median}/\mu$.
- **H4 (MAPE).** $L_{\mathrm{MAPE}}^{\prime}(\mu) = \mathrm E[1/y](2G(\mu) - 1) > 0$ means the $(-1)$-median lies below
  $\mu$; by convexity and H1, $f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every
  $\delta \le 1 - (-1)\text{-median}/\mu$.
- **H5 (sMAPE).** $L_{\mathrm{sMAPE}}^{\prime}(\mu) > 0$, and these distributions are continuous, so by Lemma A and H2
  $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1-\delta)$ for every $\delta < \delta_0$.
- **msMAPE (proposed H12).** With $\nu \le \mu/3$, $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu) > 0$ by the
  paragraph after Lemma B, and $L_\nu$ is continuously differentiable near $\mu$ by Lemma A (5), so by H2
  $f^*_{\nu}(\delta) = \mu(1-\delta)$ for every $\delta$ below its own $\delta_0$. $\square$

In terms of the coefficient of variation $c$, for the lognormal ($1 + c^2 = e^{\sigma^2}$): median $= \mu(1+c^2)^{-1/2}$;
the $(-1)$-weighted law is lognormal with log-mean $m - \sigma^2$, so the $(-1)$-median is $\mu(1+c^2)^{-3/2}$; and the
sMAPE target is the median (entrylib:2026.000013, C5). For the gamma ($k = 1/c^2$), the $(-1)$-weighted law is the gamma with
shape $k - 1$ and the same scale. For the inverse Gaussian, $c^2 = \mu/\lambda$.

### H6 (symmetric actuals: MAE is unbiased)

For $y = \mu(1 + cZ)$ with $Z$ normal, Laplace or uniform, symmetric about 0, the median of $y$ is $\mu$ and is the only
minimiser of $L_{\mathrm{MAE}}$ (the density is positive at $\mu$). By H1, $f^*_{\mathrm{MAE}}(\delta) = \mu$ for every
$\delta$ and every $c$, negative actuals included. $\square$

### H7 (uniform actuals: MAPE forecasts too low)

For $c < 1/\sqrt3$, $y$ is uniform on $(\mu(1-a), \mu(1+a))$ with $a = c\sqrt3 < 1$. The $(-1)$-weighted law has density
proportional to $1/y$ there, so $G(f) = \ln\{f/(\mu(1-a))\}/\ln\{(1+a)/(1-a)\}$, and $G(\mu) > 1/2$ is
$2\ln\{1/(1-a)\} > \ln\{(1+a)/(1-a)\}$, that is $1 > (1+a)(1-a) = 1 - a^2$, which holds. Solving $G = 1/2$ gives the
$(-1)$-median $\mu\sqrt{1 - a^2} = \mu\sqrt{1 - 3c^2}$, the geometric mean of the ends of the support. By convexity and H1,
$f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every $\delta \le 1 - \sqrt{1 - 3c^2}$. $\square$

For normal and Laplace actuals the density is positive at 0, so $\mathrm E[1/|y|] = \infty$ and expected MAPE is infinite for
every forecast: the bias-first workflow with MAPE has no constrained target there.

### H8 (the price of the tolerance)

Let $L_M$ be twice continuously differentiable near $\mu$, $L_M^{\prime}(\mu) \ne 0$, and $\delta < \delta_0$ of H2, so
that $f^* = \mu(1 - \delta s)$ with $s = \operatorname{sgn} L_M^{\prime}(\mu)$. By Taylor's theorem,
$L_M(f^*) = L_M(\mu) - \delta\mu\,s\,L_M^{\prime}(\mu) + \tfrac12 L_M^{\prime\prime}(\xi)(\delta\mu)^2$ for some $\xi$ between
$\mu$ and $f^*$, and $s\,L_M^{\prime}(\mu) = |L_M^{\prime}(\mu)|$. With $\mathrm E[y^2] < \infty$,
$\mathrm E[(y - f^*)^2] = \mathrm{Var}(y) + (\delta\mu)^2$, which exceeds $\mathrm E[(y-\mu)^2]$ by exactly $(\delta\mu)^2$.
$\square$

In relative terms, RMSE rises by the factor $\sqrt{1 + \delta^2/c^2}$, with $c$ the coefficient of variation: for
$\delta = 0.05$ and $c = 0.5$, by 0.5%.

## 3. Forecast paths (H9)

The problem is to minimise $\sum_t L_{M,t}(f_t)$ subject to $|\sum_t (f_t - \mu_t)| \le \delta\sum_t\mu_t$. The constraint
is two linear inequalities (one linear equality when $\delta = 0$), so the Karush-Kuhn-Tucker conditions are necessary at
every local minimum of a differentiable objective, with no further constraint qualification (linear constraints satisfy
the Abadie constraint qualification), and sufficient when the objective is convex (Boyd and Vandenberghe 2004, chapter 5). They state that there is one $\nu \in \mathbb R$, the same for all $t$, with
$$L_{M,t}^{\prime}(f_t) + \nu = 0 \quad\text{for every } t,$$
where $\nu = 0$ if neither side of the constraint is active, $\nu > 0$ only if the upper side is, and $\nu < 0$ only if the
lower side is. With continuous $F_t$, Lemma A gives:

- (a) RMSE: $2(f_t - \mu_t) + \nu = 0$; the path of means is admissible and minimises each term, so it is the constrained
  target, with $\nu = 0$.
- (b) MAE: $2F_t(f_t) - 1 = -\nu$, so $F_t(f_t) = q$ with $q = (1-\nu)/2$ the same for all $t$: a path of quantiles at one
  level. If the path of medians is admissible, $\nu = 0$ and $q = 1/2$; otherwise $q$ solves
  $\sum_t F_t^{-1}(q) = (1 \pm \delta)\sum_t \mu_t$ on the active side.
- (c) MAPE: $\mathrm E[1/y_t](2G_t(f_t) - 1) = -\nu$, so $G_t(f_t) = \tfrac12(1 - \nu/\mathrm E[1/y_t])$: one multiplier,
  but a level that differs between periods whose $\mathrm E[1/y_t]$ differ. (The record's H9 writes $\lambda$ for $-\nu$.)
- (d) sMAPE: $L_{\mathrm{sMAPE},t}^{\prime}(f_t) = -\nu$ for every $t$ at every local minimum with positive $f_t$ (necessity
  needs no convexity).
- (e) With $\delta = 0$ and MAE, the path of means is admissible; by sufficiency it is the constrained target if and only if
  the conditions hold there, $2F_t(\mu_t) - 1 = -\nu$ for every $t$, that is, $F_t(\mu_t)$ is the same for all $t$.
  Otherwise the constrained target satisfies $\sum_t (f_t - \mu_t) = 0$ with $f_t \ne \mu_t$ for some $t$. $\square$

With $\delta > 0$ the same argument shows the path of means is MAE's constrained target only if $F_t(\mu_t) = 1/2$ for every
$t$, since $\nu = 0$ when the constraint is not active.

## 4. Regularisation (H10)

Let $L_M$ be convex and $\delta > 0$. The constrained problem, minimise $L_M(f)$ subject to $|f - \mu|/\mu \le \delta$, is
convex and $f = \mu$ satisfies the constraint strictly (Slater's condition), so there is a multiplier $\lambda^* \ge 0$ for
which every constrained target minimises $L_M(f) + \lambda^*(|f-\mu|/\mu - \delta)$ over all $f$, that is, the L1
penalised measure with $\lambda = \lambda^*$ (Boyd and Vandenberghe 2004, chapter 5). Conversely, if $f_\lambda$
minimises the L1 penalised measure for some $\lambda \ge 0$ and $\delta' = |f_\lambda - \mu|/\mu$, then $f_\lambda$ is a
constrained target for $\delta'$: an admissible $f$ with $L_M(f) < L_M(f_\lambda)$ would give
$L_M(f) + \lambda|f-\mu|/\mu \le L_M(f) + \lambda\delta' < L_M(f_\lambda) + \lambda\delta'$.

- L1 penalty: $P(f) = L_M(f) + \lambda|f - \mu|/\mu$ is convex, and $\mu$ minimises it if and only if
  $0 \in \partial P(\mu) = L_M^{\prime}(\mu) + (\lambda/\mu)[-1, 1]$, that is $\lambda \ge \mu|L_M^{\prime}(\mu)|$.
- Squared penalty: $Q(f) = L_M(f) + \lambda((f - \mu)/\mu)^2$ has $Q^{\prime}(\mu) = L_M^{\prime}(\mu)$, so $\mu$ is not a
  minimiser for any $\lambda$ when $L_M^{\prime}(\mu) \ne 0$ (this needs no convexity).
- Pinball: with $u = y - f$, $|u| + \kappa(f - y) = |u| - \kappa u$, which is $(1-\kappa)u$ for $u \ge 0$ and
  $-(1+\kappa)u$ for $u < 0$; and $2\rho_q(u)$ with $q = (1-\kappa)/2$ is $2qu = (1-\kappa)u$ for $u \ge 0$ and
  $2(q - 1)u = -(1+\kappa)u$ for $u < 0$. $\square$

At the constrained target with an active constraint, $\lambda^* = \mu|L_M^{\prime}(f^*_M(\delta))|$; as $\delta \to 0$ it
tends to the L1 threshold $\mu|L_M^{\prime}(\mu)|$.

## 5. A test set (H11)

On a test set, every candidate is a constant forecast $g$, so its bias is $g - \bar y$, and it is admissible when
$g \in [\bar y(1-\delta), \bar y(1+\delta)]$. For RMSE, MAE and MAPE the test-set value is a convex function $\hat L(g)$ (for
RMSE, a strictly increasing function of a convex one). Let $\hat m$ be the point of the set of minimisers of $\hat L$ nearest
to the admissible interval, and $c = \min(\max(\hat m, (1-\delta)\bar y), (1+\delta)\bar y)$. On the admissible interval
$\hat L$ is nonincreasing below $c$ and nondecreasing above it (the argument of H1), so over the admissible candidates it is
lowest at the largest candidate at or below $c$ or at the smallest candidate at or above $c$ (whichever exists, or the
lower of the two). Each lies within one grid spacing of $c$, so the selected forecast's relative bias against $\mu$,
$(g - \mu)/\mu$, differs from $(c - \mu)/\mu$ by at most the grid spacing over $\mu$. $\square$

sMAPE is excluded: its value on a test set is not convex in the forecast (entrylib:2026.000013, TM17 of its record).

## References

- Boyd, S. and Vandenberghe, L. (2004). *Convex Optimization*. Cambridge University Press.
  https://web.stanford.edu/~boyd/cvxbook/
- Kolassa, S. (2026). doi:10.3390/forecast8020024 (Definition 4: msMAPE), as cited by entrylib:2026.000013.
- Svetunkov, I. (2026). What does sMAPE reward? An analytical and simulation study. EntryLib, entrylib:2026.000013.
