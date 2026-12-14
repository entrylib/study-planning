# What error measures reward under a bias tolerance: derivations (exploration)

Study `zero-bias`, question Q1, exploratory plan PL1. These are the derivations of the exploration of Q1, revision 5.
Revision 1 was checked by an independent checker (check 1, `check-1/report.md`), and revision 2 corrected every gap and
every false statement that check found. Revision 2 was checked by a second independent checker, with no access to the first
report (check 2, `check-2/report.md`), and revision 3 corrected every gap and every false statement that check found. A
third independent checker checked what revision 3 and the MAPE citations changed (check 3, `check-3/report.md`), and this
revision 4 corrected every gap and every false statement that check found. Revision 5 removes what the sMAPE entry
(entrylib:2026.000013@v6) and the MAPE entry (entrylib:2026.000023@v1) already prove, and cites their claims and proofs
instead: the term derivatives and bounds of Lemma A for MAPE and sMAPE, Lemma A (5), Lemma C, Lemma D (1), and the MAPE
targets of R3. The
results R1 to R10 (with Lemmas A, B and D to F) support the hypotheses H1 to H19, H29 and H33 of the record; the hypotheses that predict
what a test set selects are tested by simulation in the confirmation. Notation as in the record's terms (TM1 to TM20). The
formulas are checked numerically by `explore.py`, on the exploration settings (TM19) only, in the exploratory runs RN3, RN4
and RN6 of the record, and by the checkers' scripts in RN5, RN7 and RN8.

What MAPE rewards is cited from Svetunkov (2026), *What does MAPE reward?*, entrylib:2026.000023@v1 (record sources SR16
to SR20), and what sMAPE and msMAPE reward from Svetunkov (2026), *What does sMAPE reward?*, entrylib:2026.000013@v6. A
citation of a step of a claim's proof names the claim and its evidence object, as in entrylib:2026.000023@v1#C1 (E9, S3).
New here are the one-sided derivatives at atoms and for msMAPE below $\nu$, Lemmas B, D (2, 3), E and F, and the results
R1 to R10.

## 0. Notation and standing assumptions

One symbol for one idea throughout.

- **Actuals.** $y$ is one actual with distribution function $F$ and mean $\mu = \mathrm E[y]$, finite and positive. In a
  forecast path, $y_t$ has $F_t$ and $\mu_t$, $t = 1, \dots, n$.
- **Forecasts.** A forecast $f$ is a number $f \ge 0$; the set of forecasts is $[0, \infty)$. Its bias is $f - \mu$ and
  its relative bias $(f - \mu)/\mu$.
- **Tolerance.** The bias tolerance $\delta \in [0, 1)$ admits the forecasts of $A_\delta = [\mu(1-\delta), \mu(1+\delta)]$,
  all of them positive.
- **Expected measures.**
  - $L_{\mathrm{RMSE}}(f) = \mathrm E[(y-f)^2]$, used only where $\mathrm E[y^2] < \infty$. RMSE is a strictly increasing
    function of it, so the two rank forecasts alike.
  - $L_{\mathrm{MAE}}(f) = \mathrm E|y-f|$.
  - $L_{\mathrm{MAPE}}(f) = \mathrm E[|y-f|/|y|]$, used only where $\mathrm P(y = 0) = 0$; its derivative is used only where
    $\mathrm E[1/|y|] < \infty$.
  - $L_{\mathrm{sMAPE}}(f) = \mathrm E[s(y,f)]$, with the sMAPE term $s(y,f) = |y-f|/(|y|+|f|)$, set to 0 when $y = f = 0$.
  - $L_\nu(f) = \mathrm E[s_\nu(y,f)]$, for actuals $y \ge 0$ and a constant $\nu > 0$, with the msMAPE term
    $s_\nu(y,f) = |f-y|/(f + \max\{y,\nu\})$ (entrylib:2026.000013@v6#D33, after Kolassa 2026, Definition 4).

  The constant factors of MAPE, sMAPE and msMAPE (100 or 200) change no ranking and are left out. $M$ names any of the
  five.
- **Targets.** The target $m_M$ minimises $L_M$ over all forecasts. The constrained target $f^*_M(\delta)$ minimises $L_M$
  over $A_\delta$.
- **Weights.** For $M \ne$ RMSE, the weight $a_M(y,f) \ge 0$ is:
  - $a_{\mathrm{MAE}} = 1$;
  - $a_{\mathrm{MAPE}} = 1/|y|$;
  - $a_{\mathrm{sMAPE}} = 2w(y,f)$, with $w(y,f) = y/(y+f)^2$ for $y > 0$ and $w(y,f) = 0$ for $y \le 0$ (the weight of
    entrylib:2026.000013@v6#C4);
  - $a_\nu = 2w(y,f)\mathbf 1\{y \ge \nu\} + (\nu+y)(f+\nu)^{-2}\mathbf 1\{y < \nu\}$.

  $\bar a_M(f) = \mathrm E[a_M(y,f)]$ is the expected weight.
- **Signs.** $\operatorname{sgn}_f(y) = \mathbf 1\{y < f\} - \mathbf 1\{y > f\}$, and the one-sided versions are
  $\operatorname{sgn}^+_f(y) = \mathbf 1\{y \le f\} - \mathbf 1\{y > f\}$ and
  $\operatorname{sgn}^-_f(y) = \mathbf 1\{y < f\} - \mathbf 1\{y \ge f\}$.
- **Reserved symbols.** $\kappa$ is the Lagrange multiplier of a constraint on the bias (the bias of a path in R7, the
  relative bias in R8, the percentage bias in R8 (c)). $\lambda \ge 0$ is the weight of a penalty. $c$ is the coefficient of variation. $\varsigma_M = \operatorname{sgn}
  L_M^{\prime}(\mu)$ is the direction in which a measure pulls at the mean.
- **Local minimum.** A point $x \ge 0$ is a local minimum of $L$ if $L(x) \le L(g)$ for every $g \ge 0$ near $x$. The point
  0 counts.

## 1. Lemmas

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
   This is entrylib:2026.000023@v1#C1 (E9, S3), which gives the one-sided derivatives of expected MAPE at every real
   forecast.

In particular, $L_{\mathrm{MAE}}^{\prime}(f) = 2F(f) - 1$, and
$L_{\mathrm{MAPE}}^{\prime}(f) = \mathrm E[1/|y|]\,(2G(f) - 1)$, where $G$ is the distribution function of the actuals
weighted by $1/|y|$ (entrylib:2026.000023@v1#C1, E9, S3). With $\mathrm P(y = 0) = 0$, the forecasts of all signs that minimise expected MAPE are exactly the
medians of $G$ (entrylib:2026.000023@v1#C1). Forecasts here are $f \ge 0$, so MAPE's target is that set moved onto
$[0, \infty)$: its nonnegative part, or 0 when every median of $G$ is negative. For example, with $y = -1$ or $10$ with
probability 1/2 each, the median of $G$ is $-1$ and the target is 0 (`check-3/h1_mape_negative.py`, RN8). And
$L_{\mathrm{sMAPE}}^{\prime}(f) = 2\,\mathrm E[w(y,f)\operatorname{sgn}_f(y)]$, whose zero is the first-order condition of
entrylib:2026.000013@v6#C4; for positive actuals with no atom at $f$ this formula is that claim's proof (E22, S3).

*Proof.* **MAPE** is entrylib:2026.000023@v1#C1 (E9): expected MAPE is finite (S1) and convex (S2) on all real forecasts,
and its one-sided derivatives at every $f$, $f = 0$ included, are
$W((-\infty, f]) - W((f, \infty))$ and $W((-\infty, f)) - W([f, \infty))$ with $W(A) = \mathrm E[\mathbf 1\{y \in A\}/|y|]$
(S3). These are (1) and (5); they differ by $2\,\mathrm P(y = f)/|f|$. A finite convex function is continuous (3), and its
one-sided derivatives tend to the derivative at a point where it is differentiable (2).

For the other measures, fix $f_0 \in (0, f)$ and consider $g \ge f_0$. Each term is continuous in $g$, and for $g \ne y$ its
derivative in $g$ is $a_M(y,g)\operatorname{sgn}_g(y)$, bounded uniformly in $g \ge f_0$ by an integrable function:
- **MAE:** $\operatorname{sgn}_g(y)$, bounded by 1.
- **sMAPE, $y > 0$:** $\pm2w(y,g)$, with $w(y,g) \le 1/(4g) \le 1/(4f_0)$ (entrylib:2026.000013@v6#C4, E22, S1 and S2).
- **sMAPE, $y \le 0 < g$:** the term is 1 for every $g > 0$ (entrylib:2026.000013@v6#C27), so its derivative is 0.
- **msMAPE, $y \ge \nu$:** the term is the sMAPE term (entrylib:2026.000013@v6#C20 (a)).
- **msMAPE, $y < \nu$:** the term is $|g-y|/(g+\nu)$ (C20 (b)), with derivative $\pm(\nu+y)/(g+\nu)^2$, at most
  $2\nu/\nu^2 = 2/\nu$ in size.

At $g = y$ the two one-sided derivatives of the term are $\pm a_M(y,y)$. By the mean value theorem on each side of $y$, the
difference quotients are bounded by the same integrable function.

(1) Dominated convergence on the one-sided difference quotients gives the one-sided derivatives. Their difference is the
contribution of $\{y = f\}$, where $\operatorname{sgn}^+_f - \operatorname{sgn}^-_f = 2$.

(2) As $g \to f$, $a_M(y,g)\operatorname{sgn}^\pm_g(y) \to a_M(y,f)\operatorname{sgn}_f(y)$ for every $y \ne f$. That is
almost surely when $\mathrm P(y=f) = 0$, under the same bound, so dominated convergence applies.

(3) For MAE, each term is bounded by $|y| + g$; for sMAPE and msMAPE by 1 (entrylib:2026.000013@v6#C9 and C20 (c)).
Dominated convergence gives continuity.

(4) The bias-variance identity. $\square$

A positive atom $y = x$ puts an upward kink in $L_M$ at $f = x$ for MAE, MAPE, sMAPE and msMAPE: the derivative jumps by
$2a_M(x,x)\mathrm P(y = x) > 0$. A zero actual puts no kink in $L_M$ on $(0,\infty)$: its sMAPE term is 1 and its msMAPE
term $f/(f+\nu)$ is smooth there. Under msMAPE a zero actual pulls a positive forecast down, adding $\nu/(f+\nu)^2 > 0$ to the
derivative. Under sMAPE it does not pull at all.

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
weight that entrylib:2026.000013@v6#C4 states and proves (E22, S5), and is now derived from it where it is used, in R4.

### Lemma D (msMAPE beside sMAPE)

Let $y \ge 0$.

1. If $\mathrm P(y < \nu) = 0$, then $L_\nu(f) = L_{\mathrm{sMAPE}}(f)$ for every $f \ge 0$. So the two have the same target
   and the same constrained target for every $\delta$ (entrylib:2026.000013@v6#C20 (a)).
2. For every $f \ge 0$, $|L_\nu(f) - L_{\mathrm{sMAPE}}(f)| \le \mathrm P(y < \nu)$.
3. If $\nu \le \mu/3$ and $\mathrm P(y = \mu) = 0$, then $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu)$, with equality
   only when $\mathrm P(y < \nu) = 0$.

*Proof.* (1) is entrylib:2026.000013@v6#C20 (a), with the constrained target added: the two functions are equal, so they
have the same minimisers over $A_\delta$ too.

(2): The two terms differ only where $y < \nu$ (C20 (a)), and both lie in $[0, 1]$ (C20 (c), and
entrylib:2026.000013@v6#C9).

(3): By Lemma A, $L_\nu^{\prime}(\mu) - L_{\mathrm{sMAPE}}^{\prime}(\mu) = \mathrm E[\mathbf 1\{y < \nu\}\,d(y)]$ with
$d(y) = (\nu+y)/(\mu+\nu)^2 - 2w(y, \mu)$, because actuals below $\nu \le \mu/3$ lie below $\mu$ and have sign $+1$.
- For $y = 0$, $d(0) = \nu/(\mu+\nu)^2 > 0$.
- For $0 < y < \nu$, over the positive denominator $(\mu+\nu)^2(y+\mu)^2$, the numerator of $d(y)$ is
  $(\nu+y)(y+\mu)^2 - 2y(\mu+\nu)^2 = (y - \nu)\,(y^2 + 2(\mu+\nu)y - \mu^2)$. The first factor is negative. The second
  increases in $y \ge 0$, and at $y = \nu$ it equals $3\nu^2 + 2\mu\nu - \mu^2 = (3\nu - \mu)(\nu+\mu) \le 0$, so it is
  negative on $[0,\nu)$.

Hence $d > 0$ on $[0,\nu)$. $\square$

Part 2 bounds the difference of the expected measures, not the difference of their constrained targets. The two coincide
only under part 1.

The bound is not always small. For the brief's distributions with mean 100 and $\nu = 1$:

| actuals | CV 0.5 | CV 1 | CV 1.5 | CV 2 | CV 3 |
|---|---|---|---|---|---|
| gamma | $10^{-7}$ | 0.010 | 0.10 | 0.25 | 0.50 |
| lognormal | $10^{-21}$ | $1.6\cdot10^{-7}$ | $1.1\cdot10^{-4}$ | 0.0014 | 0.011 |
| inverse Gaussian | $<10^{-80}$ | $<10^{-20}$ | $4\cdot10^{-11}$ | $7\cdot10^{-7}$ | 0.001 |

So msMAPE is not the same as sMAPE on right-skewed actuals with a large CV. Where the simulation computes msMAPE is a choice
of its plan.

### Lemma E (a single local minimum gives a unimodal measure)

Let $L$ be continuous on $[0,\infty)$, with $\lim_{f\to\infty}L(f) = \sup_{f\ge0}L(f)$ (possibly $+\infty$), and with exactly
one local minimum $m \ge 0$. Then $L$ is nonincreasing on $[0, m]$ and nondecreasing on $[m, \infty)$.

*Proof.*

*Left side.* Suppose $a < b \le m$ with $L(a) < L(b)$. The minimum of $L$ on $[0, b]$ is attained, at some $x_0$ with
$L(x_0) \le L(a) < L(b)$, so $x_0 < b$. Then $x_0$ is a local minimum of $L$ on $[0,\infty)$, and $x_0 < m$. This
contradicts uniqueness.

*Right side.* Suppose $m \le a < b$ with $L(a) > L(b)$. Since $L(b) < L(a) \le \sup L = \lim_{f\to\infty} L(f)$, there is
$T > b$ with $L(T) > L(b)$. The minimum of $L$ on $[a, T]$ is at most $L(b) < \min\{L(a), L(T)\}$, so it is attained at an
interior point $x_1 \in (a, T)$. That point is a local minimum other than $m$. $\square$

The condition at infinity holds for all five measures: $L \to \infty$ for RMSE, MAE and MAPE, and for sMAPE and msMAPE
$L \le 1$ with $L(f) \to 1$ as $f \to \infty$, since each term tends to 1.

Continuity on $[0,\infty)$:
- RMSE, MAE and msMAPE are continuous at 0 (for msMAPE, entrylib:2026.000013@v6#C20 (c)).
- MAPE is continuous at 0 where $\mathrm E[1/|y|] < \infty$: it is finite and convex on all real forecasts
  (entrylib:2026.000023@v1#C1, E9, S1 and S2).
- Expected sMAPE jumps at 0 when $\mathrm P(y = 0) > 0$: there $L(0) = \mathrm P(y \ne 0)$ and $L(0^+) = 1$.

$A_\delta$ lies in $(0,\infty)$, so for R1 the measures are taken on $[0,\infty)$ with $L(0)$ replaced by $L(0^+)$, where
the two differ.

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

## 2. One distribution

### R1 (the constrained target is the target moved into the admissible interval)

Let $L_M$ be finite on $[0,\infty)$ and unimodal: there is $m_M \ge 0$ with $L_M$ nonincreasing on $[0, m_M]$ and
nondecreasing on $[m_M, \infty)$. By Lemma E, this holds when $L_M$ is continuous on $[0,\infty)$ and has exactly one local
minimum $m_M$.

Then $\operatorname{clip}(m_M) = \min(\max(m_M, \mu(1-\delta)), \mu(1+\delta))$ minimises $L_M$ over $A_\delta$. It is the
only minimiser when $L_M$ is strictly monotone on each side of $m_M$.

*Proof.* If $m_M \in A_\delta$, it minimises over the larger set. If $m_M < \mu(1-\delta)$, $L_M$ is nondecreasing on
$A_\delta$, so its left end minimises; symmetrically for the right end. $\square$

- RMSE (with $\mathrm E[y^2] < \infty$): $L_{\mathrm{RMSE}}(f) = \mathrm{Var}(y) + (f-\mu)^2$ is minimised only at
  $\mu \in A_\delta$, so $f^*_{\mathrm{RMSE}}(\delta) = \mu$ for every $\delta$.
- MAE, and MAPE with $\mathrm E[1/|y|] < \infty$: their expected values are finite on $[0,\infty)$ and convex (for MAPE,
  entrylib:2026.000023@v1#C1, E9, S1 and S2). So they are nonincreasing before their set of minimisers, an
  interval, and nondecreasing after it. R1 holds with $m_M$ the minimiser nearest to $A_\delta$. When
  $\mathrm E[1/|y|] = \infty$ and $\mathrm P(y = 0) = 0$, expected MAPE is infinite at every positive forecast and MAPE's
  target is 0 (entrylib:2026.000023@v1#C3); every point of $A_\delta$ ties, and R1 says nothing. What a test set selects
  then is R10. With $\mathrm P(y = 0) > 0$, the MAPE term of a zero actual divides by 0, and MAPE is undefined.
- $\delta = 0$: $A_0 = \{\mu\}$, so every measure's constrained target is $\mu$, wherever $L_M(\mu)$ is finite.

Expected sMAPE and msMAPE can have several local minima (RN3: the normal mixture for sMAPE, both Bernoulli settings for
msMAPE). Then R1 does not apply. The constrained target is the best of the local minima of $L_M$ inside $A_\delta$ and the
ends of $A_\delta$, and R2 still holds.

### R2 (a small tolerance is used in full)

Let $M \ne$ RMSE, with $\mathrm E[1/|y|] < \infty$ for MAPE and $y \ge 0$ for msMAPE. Let $\mathrm P(y = \mu) = 0$ and
$L_M^{\prime}(\mu) \ne 0$. Then there is $\delta_0 > 0$ such that, for every $\delta \in (0, \delta_0)$, the constrained
target is unique and equals $\mu(1 - \varsigma_M\delta)$: its relative bias is $-\varsigma_M\delta$.

Atoms of $y$ elsewhere, even near $\mu$, are allowed.

For RMSE with $\mathrm E[y^2] < \infty$, the constrained target is $\mu$ for every $\delta$ (R1).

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

So under the bias-first workflow with a small tolerance, every measure except RMSE selects a forecast biased by the full
tolerance, unless its derivative happens to vanish at the mean. The direction $\varsigma_M$ is given by the next results.

### R3 (right-skewed actuals: MAE, MAPE, sMAPE and msMAPE forecast too low)

For lognormal, gamma and inverse Gaussian actuals, by Lemma B:

- **MAE.** The median lies below $\mu$. The density is positive on $(0,\infty)$, so $L_{\mathrm{MAE}}$ is strictly increasing
  above the median, and $f^*_{\mathrm{MAE}}(\delta) = \mu(1-\delta)$ for every $\delta \le 1 - \text{median}/\mu$ (R1).
- **MAPE**, when $\mathrm E[1/y] < \infty$: always for the lognormal and the inverse Gaussian, and for the gamma when
  $k > 1$, that is $c < 1$. The $1/y$-weighted median $m_{\mathrm{MAPE}}$ lies below $\mu$, and
  $f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every $\delta \le 1 - m_{\mathrm{MAPE}}/\mu$. For the gamma with $k \le 1$,
  $\mathrm E[1/y] = \infty$: expected MAPE is infinite for every positive forecast and the target is 0
  (entrylib:2026.000023@v1#C3), and on long test sets MAPE uses the whole tolerance downwards (R10).
- **sMAPE.** $L_{\mathrm{sMAPE}}^{\prime}(\mu) > 0$, so by R2 $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1-\delta)$ for
  $\delta < \delta_0$.
- **msMAPE** with $\nu \le \mu/3$ (H29). By Lemma D (3), $L_\nu^{\prime}(\mu) \ge L_{\mathrm{sMAPE}}^{\prime}(\mu) > 0$. So by R2
  $f^*_\nu(\delta) = \mu(1-\delta)$ for $\delta$ below its own $\delta_0$. This follows from the direction of the pull at
  the mean, not from msMAPE being equal to sMAPE, which Lemma D does not give.

In the coefficient of variation $c$:
- **Lognormal.** The median is $\mu(1+c^2)^{-1/2}$ and the MAPE target $\mu(1+c^2)^{-3/2}$ (entrylib:2026.000023@v1#C4). So the tolerances that MAE
  and MAPE use in full, $1 - \text{median}/\mu$ and $1 - m_{\mathrm{MAPE}}/\mu$, grow with $c$. The sMAPE target is also
  the median (entrylib:2026.000013@v6#C5), but that $L_{\mathrm{sMAPE}}$ is monotone between the median and $\mu$ is not
  shown. So for sMAPE only a small enough tolerance is shown to be used in full (R2).
- **Gamma.** $k = 1/c^2$. The MAPE target is $\mu c^2 q_{1/2}(1/c^2 - 1)$ for $c < 1$, with $q_{1/2}(a)$ the median of the
  gamma with shape $a$ and scale 1 (entrylib:2026.000023@v1#C4).
- **Inverse Gaussian.** $c^2 = 1/\phi$.

For the gamma and the inverse Gaussian, the growth with $c$ is not shown here.

### R4 (symmetric actuals: MAE is unbiased, sMAPE forecasts too high)

Let $y = \mu + U$ with $U$ symmetric about 0, continuous and not identically 0, negative actuals included. Examples are the
normal, Laplace, uniform and logistic distributions, and the symmetric mixture.

- **MAE.** Let $F(\mu - \varepsilon) < 1/2 < F(\mu+\varepsilon)$ for every $\varepsilon > 0$; that is, $\mu$ is the only
  median. Then $\mu$ is the only minimiser of the convex $L_{\mathrm{MAE}}$, and $f^*_{\mathrm{MAE}}(\delta) = \mu$ for every
  $\delta$ (R1).
- **sMAPE.** By symmetry, $\mathrm E[w(\mu+U,\mu)\mathbf 1\{U<0\}] = \mathrm E[w(\mu-U,\mu)\mathbf 1\{U>0\}]$, so
  $$L_{\mathrm{sMAPE}}^{\prime}(\mu) = 2\,\mathrm E\big[\big(w(\mu-U,\mu) - w(\mu+U,\mu)\big)\mathbf 1\{U>0\}\big] < 0$$
  since $\mathrm P(U > 0) = 1/2$ and $w(\mu - u, \mu) < w(\mu + u, \mu)$ for every $u > 0$. For $u \ge \mu$ the left side is
  0, since actuals at or below 0 have weight 0 (entrylib:2026.000013@v6#C27). For $0 < u < \mu$, write the two actuals as
  ratios to the forecast, $r_- = 1 - u/\mu$ and $r_+ = 1 + u/\mu$. Then $1/r_- > r_+ > 1$, because $r_-r_+ < 1$. The weight
  is the same for $r$ and $1/r$ and falls strictly as $r$ moves away from 1 (entrylib:2026.000013@v6#C4, E22, S5). So the
  weight at $r_-$, which equals the weight at $1/r_-$, is below the weight at $r_+$: $w(\mu - u, \mu) < w(\mu + u, \mu)$.
  By R2,
  $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1+\delta)$ for $\delta < \delta_0$. sMAPE rewards a forecast above the mean on every
  symmetric distribution, at every CV.
- **MAPE, uniform with $c < 1/\sqrt3$.** The support is $(\mu(1-\alpha), \mu(1+\alpha))$, $\alpha = c\sqrt3 < 1$, and
  $G(f) = \ln\{f/(\mu(1-\alpha))\}/\ln\{(1+\alpha)/(1-\alpha)\}$. $G(\mu) > 1/2$, because $1/(1-\alpha) > 1+\alpha$. The
  MAPE target is $\mu\sqrt{1-3c^2}$, and $f^*_{\mathrm{MAPE}}(\delta) = \mu(1-\delta)$ for every
  $\delta \le 1 - \sqrt{1-3c^2}$.
  This agrees with entrylib:2026.000023@v1#C1 (the target is the $1/|y|$-weighted median) and with its C5 for small $c$:
  $\sqrt{1-3c^2} = 1 - \tfrac32c^2 + O(c^4)$, its constant for the uniform being 3/2.
- **MAPE, density positive at 0** (normal, Laplace and logistic at every CV, and uniform with $c \ge 1/\sqrt3$).
  $\mathrm E[1/|y|] = \infty$, so expected MAPE is infinite for every positive forecast, and MAPE's target is the forecast 0
  (entrylib:2026.000023@v1#C3). Every point of $A_\delta$ ties at $\infty$, so the population result says nothing about the
  bias-first workflow. On test sets it does: by R10, with probability tending to 1 as the test set grows, MAPE selects the
  lowest admissible candidate, using the whole tolerance downwards, at every CV.
- **msMAPE** is defined for $y \ge 0$ only, and is not applied where actuals can be negative. $\square$

### R5 (intermittent actuals: the zeros decide the direction)

Let $y = BZ$ with $B \sim$ Bernoulli($p$), $0 < p < 1$, independent of $Z \ge z_{\min} > 0$. (In the brief, $Z = 1 + W$,
$W$ negative binomial, $z_{\min} = 1$.) Then $\mu = p\,\mathrm E[Z]$. Let $\mathrm P(Z = \mu) = 0$; other atoms of $Z$ are
allowed (R2).

- **MAE.** $L_{\mathrm{MAE}}^{\prime}(\mu) = 2[(1-p) + pF_Z(\mu)] - 1$. When $\mu < z_{\min}$ it is $1 - 2p$, so MAE pulls
  down for $p < 1/2$ and up for $p > 1/2$. With $\mu < z_{\min}$, the case $p > 1/2$ needs
  $\mathrm E[Z] < z_{\min}/p < 2z_{\min}$. In the brief, $\mathrm E[Z] \ge 2 = 2z_{\min}$, so there only $p < 1/2$ occurs
  with $\mu < z_{\min}$.
- **sMAPE.** Zeros have weight 0, so $L_{\mathrm{sMAPE}}^{\prime}(\mu) = 2p\,\mathrm E[w(Z,\mu)\operatorname{sgn}_\mu(Z)]$; the
  factor $p$ is included. When $\mu < z_{\min}$, every positive actual lies above $\mu$, so
  $L_{\mathrm{sMAPE}}^{\prime}(\mu) = -2p\,\mathrm E[w(Z,\mu)] < 0$, and $f^*_{\mathrm{sMAPE}}(\delta) = \mu(1+\delta)$ for
  $\delta < \delta_0$. sMAPE forecasts too high, whatever the share of zeros.
- **msMAPE** with $\nu \le z_{\min}$: $L_\nu^{\prime}(\mu) = L_{\mathrm{sMAPE}}^{\prime}(\mu) + (1-p)\,\nu/(\mu+\nu)^2$. The zeros
  pull down. msMAPE forecasts too low (relative bias $-\delta$) when $(1-p)\nu/(\mu+\nu)^2 > -L_{\mathrm{sMAPE}}^{\prime}(\mu)$,
  and too high when the reverse holds. (The case $p = 1$, with no zeros, lies outside this setting. There
  $y = Z \ge z_{\min} \ge \nu$, and msMAPE is sMAPE by Lemma D (1).)
- **MAPE.** The MAPE term of a zero actual divides by 0, so MAPE is undefined on intermittent actuals.
- **RMSE** is unbiased, as everywhere.

*Proof.* $F(\mu) = (1-p) + pF_Z(\mu)$, and $F_Z(\mu) = 0$ when $\mu < z_{\min}$. For sMAPE, Lemma A with $w(0, f) = 0$. For
msMAPE, Lemma A: the positive actuals are at least $z_{\min} \ge \nu$, so their weight is the sMAPE weight; a zero actual lies
below $\mu$ and has weight $\nu/(\mu+\nu)^2$. The directions follow from R2, which needs only $\mathrm P(y = \mu) = 0$.
$\square$

### R6 (the price of the tolerance)

Let $M \ne$ RMSE meet the conditions of R2 ($\mathrm P(y = \mu) = 0$, $\mathrm E[1/|y|] < \infty$ for MAPE, $y \ge 0$ for
msMAPE, $L_M^{\prime}(\mu) \ne 0$), so that $L_M^{\prime}(\mu)$ exists. Let $\delta < \delta_0$ of R2, and write
$f^* = f^*_M(\delta) = \mu(1 - \varsigma_M\delta)$. Then
$\mathrm E[(y-f^*)^2] = \mathrm{Var}(y) + (\delta\mu)^2$ exactly (when $\mathrm E[y^2] < \infty$), and:

- if $L_M^{\prime}$ is Lipschitz on a neighbourhood of $\mu$ (for example $L_M$ twice continuously differentiable there),
  $L_M(f^*) = L_M(\mu) - \delta\mu|L_M^{\prime}(\mu)| + O(\delta^2)$;
- under R2's conditions alone, $L_M(f^*) = L_M(\mu) - \delta\mu|L_M^{\prime}(\mu)| + o(\delta)$. This needs only that $L_M$
  is differentiable at $\mu$: $L_M(\mu \pm \delta\mu) = L_M(\mu) \pm \delta\mu L_M^{\prime}(\mu) + o(\delta)$.

*Proof.* $L_M(f^*) - L_M(\mu) = \int_\mu^{f^*}L_M^{\prime}$. Here $L_M^{\prime}$ exists almost everywhere near $\mu$, with
$L_M$ absolutely continuous by Lemma A (1) and the bound in its proof. Its value is $-\varsigma_M\delta\mu L_M^{\prime}(\mu)$
plus $\int_\mu^{f^*}(L_M^{\prime} - L_M^{\prime}(\mu))$. That remainder is at most $\tfrac12 K(\delta\mu)^2$ under a Lipschitz
constant $K$, and $o(\delta)$ by Lemma A (2). The squared error is Lemma A (4). $\square$

Without the Lipschitz condition the remainder need not be $O(\delta^2)$. Independent check 1 gives an MAE example with
remainder exactly $\delta^{3/2}/3$.

So the measure gains to first order in $\delta$, while the squared error loses only to second order. RMSE rises by the
factor $\sqrt{1 + \delta^2/c^2}$: for $\delta = 0.05$ and $c = 0.5$, by 0.5%. The tolerance is nearly free in RMSE, and each
measure takes all of it.

## 3. Forecast paths (R7)

Minimise $\mathcal L(f) = \sum_t L_{M,t}(f_t)$ over paths $f = (f_1, \dots, f_n)$ subject to
$|\sum_t (f_t - \mu_t)| \le \delta\sum_t\mu_t$.

Let $f^\circ$ be a local minimum (the problem may have none: R7 says nothing then) with every $f^\circ_t > 0$ and
$\mathrm P(y_t = f^\circ_t) = 0$, with $\mathrm E[1/|y_t|] < \infty$ for MAPE, $\mathrm E[y_t^2] < \infty$ for RMSE and $y_t \ge 0$
for msMAPE (the conventions of §0, which H14 takes as given). By Lemma A,
each $L_{M,t}$ is differentiable at $f^\circ_t$. Let $\gamma_t = L_{M,t}^{\prime}(f^\circ_t)$.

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

With continuous $F_t$, by Lemma A, at a local minimum as above (every forecast positive):

- **(a) RMSE.** The path of means is feasible and minimises each term, so it is the constrained target, with $\kappa = 0$.
- **(b) MAE.** $F_t(f_t) = (1-\kappa)/2$, the same for all $t$: a path of quantiles at one level. When the path of medians
  is not feasible, the level solves $\sum_t F_t^{-1}(q) = (1\pm\delta)\sum_t\mu_t$ on the active side.
- **(c) MAPE.** With $G_t$ the distribution function of the actuals of period $t$ weighted by $1/|y_t|$,
  $G_t(f_t) = \tfrac12(1 - \kappa/\mathrm E[1/|y_t|])$: one multiplier, but a level that varies with
  $\mathrm E[1/|y_t|]$. The levels differ between two periods exactly when $\kappa \ne 0$ and their $\mathrm E[1/|y_t|]$
  differ.
  When the path of MAPE targets is feasible, it is the constrained target, $\kappa = 0$, and every level is 1/2.
- **(d) sMAPE and msMAPE.** $L_{M,t}^{\prime}(f_t) = -\kappa$ for every $t$, at every local minimum with positive forecasts
  and no atom at $f_t$. These measures are not convex, so this condition is necessary but not sufficient.
- **(e) $\delta = 0$ and MAE.** The path of means is the constrained target if and only if $F_t(\mu_t)$ is the same for all
  $t$ (by sufficiency). Otherwise the selected path has zero average bias and nonzero bias in some periods.

**A forecast at 0.** R7 needs every forecast positive. At a local minimum with $f^\circ_t = 0$, period $t$ meets only the
one-sided condition $L_{M,t,+}^{\prime}(0) + \kappa \ge 0$, and (b) and (c) can fail for it. Check 2 gives an example for MAE
(`check-2/h16_boundary.py`, RN7): $y_1 \sim 0.7\,U[-1,-0.5] + 0.3\,U[10,12]$, $\mu_1 = 2.775$;
$y_2 \sim 0.3\,U[0,2] + 0.7\,U[20,22]$, $\mu_2 = 15$; $\delta = 0.1$. The constrained target path is $(0,\ 19.5525)$, with
the upper side active and $\kappa = 0.4$. Period 2 is at level $F_2(19.5525) = 0.3 = (1-\kappa)/2$, but period 1 is at
$F_1(0) = 0.7$. It is the global minimum, by convexity and $L_{1,+}^{\prime}(0) + \kappa = 0.8 \ge 0$.

A constraint on the average bias of a path therefore does not make each forecast unbiased. It moves all of them by one common
multiplier, and the periods where the measure pulls hardest absorb the most bias.

## 4. Regularisation (R8)

Let $L_M$ be convex (MAE, or MAPE with $\mathrm E[1/|y|] < \infty$) and $\delta > 0$. Minimising $L_M(f)$ subject to
$|f - \mu|/\mu \le \delta$ is a convex problem with a strictly feasible point ($f = \mu$). So it has a Lagrange multiplier
$\kappa \ge 0$, and every constrained target minimises the L1 penalised measure $L_M(f) + \lambda|f-\mu|/\mu$ with weight
$\lambda = \kappa$ (Boyd and Vandenberghe 2004, sections 5.2.3 and 5.5.2). Conversely, a minimiser $f_\lambda$ of the
penalised measure is a constrained target for $\delta' = |f_\lambda - \mu|/\mu$: an admissible $f$ with
$L_M(f) < L_M(f_\lambda)$ would have a lower penalised value. When $\delta' \ge 1$, outside the range of §0, the admissible
set is $[0, \mu(1+\delta')]$, since forecasts are nonnegative, and the same argument applies.

- **L1 penalty (LASSO-like).** $L_M(f) + \lambda|f-\mu|/\mu$ is convex. Its one-sided derivatives at $\mu$ are
  $L_{M,+}^{\prime}(\mu) + \lambda/\mu$ and $L_{M,-}^{\prime}(\mu) - \lambda/\mu$. So $\mu$ minimises it exactly when
  $\lambda \ge \mu\max\{L_{M,-}^{\prime}(\mu),\, -L_{M,+}^{\prime}(\mu)\}$. When $\mathrm P(y = \mu) = 0$, that is
  $\lambda \ge \mu|L_M^{\prime}(\mu)|$. A large enough L1 penalty gives exactly the mean.
- **Squared penalty (ridge-like).** When $\mathrm P(y=\mu) = 0$, $L_M(f) + \lambda((f-\mu)/\mu)^2$ has derivative
  $L_M^{\prime}(\mu)$ at $\mu$. So it is never minimised at $\mu$ when $L_M^{\prime}(\mu) \ne 0$, for any $\lambda$, and for any
  measure, convex or not. It shrinks the target towards the mean without reaching it.
- **MAE and the pinball loss.** For $|\kappa| \le 1$ and $q = (1-\kappa)/2 \in [0, 1]$, the Lagrangian term of MAE under a bias
  constraint, $|u| + \kappa(f - y)$ with $u = y - f$, equals $2\rho_q(u)$, where $\rho_q$ is the pinball loss. Indeed
  $|u| - \kappa u$ is $(1-\kappa)u$ for $u \ge 0$ and $-(1+\kappa)u$ for $u < 0$. $\square$

### R8 (b): under a bias constraint, the target is a quantile of the weighted actuals

Let $M \ne$ RMSE, and let $f^\circ$ be a constrained target path of R7 with every forecast positive, $f^\circ_t > 0$,
$\mathrm P(y_t = f^\circ_t) = 0$ and $0 < \bar a_{M,t}(f^\circ_t) < \infty$ in every period. Let
$Q_{M,t,g}(x) = \mathrm E[a_M(y_t,g)\mathbf 1\{y_t \le x\}]/\bar a_{M,t}(g)$ be the distribution function of the actuals of
period $t$ weighted by $a_M(\cdot, g)$. Then, with the one multiplier $\kappa$ of R7,
$$Q_{M,t,f^\circ_t}(f^\circ_t) = \tfrac12\big(1 - \kappa/\bar a_{M,t}(f^\circ_t)\big) \quad\text{for every } t.$$
So each $f^\circ_t$ is a quantile of the weighted actuals at that level: a quantile, not the quantile, because
$Q_{M,t,f^\circ_t}$ can be flat at $f^\circ_t$.

*Proof.* By Lemma A, $L_{M,t}^{\prime}(g) = \mathrm E[a_M\mathbf 1\{y_t<g\}] - \mathrm E[a_M\mathbf 1\{y_t>g\}]
= \bar a_{M,t}(g)\,(2Q_{M,t,g}(g) - 1)$ when $\mathrm P(y_t = g) = 0$. Set this equal to $-\kappa$ (R7). $\square$

Positive forecasts are needed: in the example of R7 with a forecast at 0, period 1's forecast 0 is not a quantile at level
$(1-\kappa)/2 = 0.3$ of $y_1$, which is $-0.786$.

What this says:
- **Without the constraint** ($\kappa = 0$), each forecast is a median of its period's weighted actuals: the median for MAE,
  the median weighted by $1/|y|$ for MAPE (entrylib:2026.000023@v1#C1), and the median
  weighted by $w(\cdot, f)$ for sMAPE (entrylib:2026.000013@v6#C4).
- **With the constraint active**, each is a quantile of the same kind of weighted actuals, at a level set by one multiplier
  shared by all periods.
- **MAE.** The level is the same in every period.
- **MAPE.** The weights do not depend on the forecast, but the level varies with $\bar a_{M,t} = \mathrm E[1/|y_t|]$.
- **sMAPE and msMAPE.** The weights are evaluated at the forecast itself, so the condition is a fixed point.
- **One period.** For a single distribution the identity is only a restatement of the first-order condition. Its content is
  the common multiplier across periods.

### R8 (c): MAPE, the percentage pinball loss and the percentage bias

Let the actuals be positive with $\mathrm E[1/y_t] < \infty$, and $G_t$ continuous at the forecasts considered.

- **Percentage pinball loss.** $\mathrm E[\rho_q(y - f)/y]$ has derivative $\mathrm E[(\mathbf 1\{y<f\} - q)/y]
  = \mathrm E[1/y](G(f) - q)$. So it is minimised where $G(f) = q$. The constrained target of MAPE is its minimiser at
  $q = G(f^*_{\mathrm{MAPE}}(\delta))$.
- **Percentage-bias constraint.** Constrain the average percentage bias (TM20) of a path,
  $|\frac1n\sum_t\mathrm E[(f_t - y_t)/y_t]| \le \delta$, instead of the bias. The Lagrangian term $|u|/y + \kappa(f-y)/y$ is
  $2\rho_q(u)/y$ with $q = (1-\kappa)/2$, by the identity of R8 divided by $y > 0$. The constraint is
  $|\sum_t e_t f_t - n| \le n\delta$ with $e_t = \mathrm E[1/y_t]$. Every local minimum under this constraint has every
  forecast positive (shown below). So the argument of R7, with the vector $\mathbf 1$ replaced by $e = (e_t)_t$, gives one
  $\kappa$ with $L_{\mathrm{MAPE},t}^{\prime}(f_t) = -\kappa e_t$ for every $t$. That is,
  $e_t(2G_t(f_t) - 1) = -\kappa e_t$, so $G_t(f_t) = (1-\kappa)/2$: one level for every period. Under the bias
  constraint the level varies with $\mathrm E[1/y_t]$ (R7 (c)). So the percentage bias is the constraint that fits MAPE, as
  the bias fits MAE.
- **Every forecast is positive.** Let $f$ be a local minimum with $f_{t_0} = 0$ for some $t_0$. By Lemma A (5), the right
  derivative of $L_{\mathrm{MAPE},t_0}$ at 0 is $-e_{t_0} < 0$, whether or not the actuals are bounded away from 0.
  - If the upper side of the constraint is not active, raising $f_{t_0}$ a little keeps the path feasible and lowers
    $\mathcal L$. This contradicts local minimality.
  - If the upper side is active, $\sum_t e_tf_t = n(1+\delta) > 0$, so some $f_s > 0$. Take any such $s$. The direction that
    raises $f_{t_0}$ by $\epsilon/e_{t_0}$ and lowers $f_s$ by $\epsilon/e_s$ keeps $\sum_t e_tf_t$ fixed, so it is feasible
    for small $\epsilon > 0$. Its derivative is $-1 - (2G_s(f_s) - 1) = -2G_s(f_s)$, so local minimality needs
    $G_s(f_s) = 0$. Then $y_s > f_s$ almost surely, so $e_sf_s = \mathrm E[f_s/y_s] < 1$. That holds for every $s$ with
    $f_s > 0$, and $e_tf_t = 0$ for the others, so $\sum_t e_tf_t < n \le n(1+\delta)$. The upper side is not active, a
    contradiction.
  - With $\delta = 0$ the constraint is $\sum_t e_tf_t = n$, and the second argument applies unchanged.
- **Where it centres the forecasts.** $\mathrm E[(f-y)/y] = f\,\mathrm E[1/y] - 1$ is zero at the harmonic mean
  $1/\mathrm E[1/y]$. That lies below $\mu$ for every positive $y$ that is not constant, by Jensen's inequality. A forecast
  with zero percentage bias is biased downwards.
  - Lognormal: $\mathrm E[1/y] = (1+c^2)/\mu$, so the harmonic mean is $\mu/(1+c^2)$.
  - Inverse Gaussian: $\mathrm E[1/y] = 1/\mu + 1/(\phi\mu)$ with $1/\phi = c^2$, the same.
  - Gamma with $c < 1$: $\mu(1 - c^2)$.

  For these families the downward bias grows with $c$. It need not for every distribution: independent check 1 gives two
  two-point distributions where it does not.

### R8 (d): for sMAPE and msMAPE the link to the L1 penalty can fail

The duality argument of R8 needs $L_M$ convex, and expected sMAPE and msMAPE need not be. Let the constraint be active at
the constrained target $f^* = f^*_M(\delta) \ne \mu$, with $\mathrm P(y = f^*) = 0$.

Near $f^*$ the penalty $\lambda|f - \mu|/\mu$ is linear, with slope $\pm\lambda/\mu$. So $f^*$ can minimise the penalised
measure only if its derivative there is zero, that is, only for the weight $\lambda = \mu|L_M^{\prime}(f^*)|$. At that weight,
$f^*$ is a stationary point, and a local minimum when $L_M$ is convex near $f^*$. But the penalised measure can be lower at
another local minimum of $L_M$ away from $\mu$. Then no $\lambda$ reproduces the constrained target, and the bias-first
workflow and the L1 penalised measure select different forecasts.

An example from independent check 1 (`check-1/h18.py`, rerun as RN5):
- The actuals are $y \sim 0.55\,U[0.9,1.1] + 0.45\,U[9,11]$, so $\mu = 5.05$ and $L_{\mathrm{sMAPE}}^{\prime}(\mu) = -0.0097$.
- Expected sMAPE has local minima at $f \approx 1.03$ ($L = 0.381$) and $f \approx 9.58$ ($L = 0.459$).
- With $\delta = 0.1$, $f^* = 5.555$, and the only candidate weight is $\lambda = 0.0586$. The penalised measure is 0.516 at $f^*$ and 0.427 at
  $f = 1.034$.
- Over $\lambda \in [0, 2]$, $f^*$ is never its global minimiser. Check 2 recomputed the example with exact antiderivatives
  (`check-2/r8d_example.py`, RN7) and found the same numbers.
- Every actual is at least 0.9, so by Lemma D (1) the same holds for msMAPE with $\nu \le 0.9$.

On the exploration settings (RN4): msMAPE on Bernoulli(0.3) (every $\nu$), where the penalised minimiser is near 0, and sMAPE
on the normal mixture, where it is near $1.2\mu$. $\square$

## 5. A test set (R9)

Take a test set of actuals $y_1, \dots, y_n$ with $\bar y > 0$; for MAPE, every $y_t \ne 0$. The candidates are a grid of
constant forecasts with spacing $h > 0$, and the admissible interval $I = [\bar y(1-\delta), \bar y(1+\delta)]$ contains at
least one grid point.

Let $\hat L$ be the test-set value of RMSE (its mean squared error), MAE or MAPE as a function of the forecast $g$. Each is
convex (for MAPE, entrylib:2026.000023@v1#C10). Let $\mathcal X$ be the set of minimisers of $\hat L$ over $I$: the minimisers of $\hat L$ in $I$ if any lie there,
otherwise the end of $I$ nearest to them.

Then every candidate the bias-first workflow can select, that is every grid point in $I$ minimising $\hat L$ among the grid
points in $I$, ties included, lies within $h$ of $\mathcal X$.

*Proof.* Let $g$ be a grid point in $I$ with distance more than $h$ from $\mathcal X$, and let $x \in \mathcal X$ be nearest to
it. The grid point $g'$ one step from $g$ towards $x$ lies strictly between $g$ and $x$, so in $I$. Write
$g' = \theta g + (1-\theta)x$ with $\theta \in (0,1)$. By convexity, $\hat L(g') \le \theta\hat L(g) + (1-\theta)\hat L(x)$.
Since $g \notin \mathcal X$, $\hat L(x) < \hat L(g)$, so $\hat L(g') < \hat L(g)$, and $g$ is not selected. $\square$

The selected forecast is therefore, up to the grid spacing, the test-set target moved into the interval around $\bar y$. Its
relative bias against $\mu$ differs from the population result of R1 to R5 for two reasons: the test-set target differs from
the population target, and $\bar y$ differs from $\mu$. How fast the frequency of the predicted direction grows with $n$ is
what the simulation tests.

sMAPE and msMAPE are outside this result, because their test-set values need not be convex in $g$.

### R10 (MAPE where $\mathrm E[1/|y|]$ is infinite: the whole tolerance, downwards)

Let $y_1, \dots, y_n$ be independent copies of an actual $y$ with finite mean $\mu > 0$, $\mathrm P(y = 0) = 0$ and
$\mathrm E[1/|y|] = \infty$: for example normal, Laplace or logistic actuals at every CV, uniform actuals with
$c \ge 1/\sqrt3$, and gamma actuals with $c \ge 1$. Let $\delta \in (0, 1)$, and let the candidates be a regular grid
$\{a + kh : k \in \mathbb Z\}$ with spacing $0 < h < 2\delta\mu$. Then, with probability tending to 1 as $n \to \infty$,
$I = [\bar y(1-\delta), \bar y(1+\delta)]$ contains a grid point, the test-set MAPE is strictly increasing on $I$, and the
bias-first workflow under MAPE selects the smallest grid point in $I$: its relative bias against $\bar y$ lies in
$[-\delta, -\delta + h/\bar y)$.

*Proof.* Let $f_1 = \mu(1-\delta)/2 > 0$ and $f_2 = f_1/2$. Write $\hat L_n$ for the test-set MAPE.
- By entrylib:2026.000023@v1#C2, $\mathrm P(\hat L_n(f_2) < \hat L_n(f_1)) \to 1$.
- On that event, every minimiser $x$ of $\hat L_n$ is below $f_1$. Otherwise $f_2 < f_1 \le x$, and by convexity
  (entrylib:2026.000023@v1#C10) $\hat L_n(f_1) \le \max\{\hat L_n(f_2), \hat L_n(x)\} = \hat L_n(f_2)$, since
  $\hat L_n(x) \le \hat L_n(f_2)$. This contradicts $\hat L_n(f_2) < \hat L_n(f_1)$.
- By the strong law of large numbers, $\bar y \to \mu$ almost surely, so $\mathrm P(\bar y(1-\delta) > f_1) \to 1$, and
  $\mathrm P(2\delta\bar y > h) \to 1$, since $2\delta\mu > h$. A closed interval longer than $h$ contains a point of the
  grid.
- On these events, every minimiser of $\hat L_n$ lies below $I$. A convex function is strictly increasing to the right of its
  set of minimisers, so $\hat L_n$ is strictly increasing on $I$, and the smallest grid point $g$ in $I$ is the only one
  selected.
- $g - h$ is a grid point below $g \le \bar y(1+\delta)$ and not in $I$, so $g - h < \bar y(1-\delta)$. Hence
  $\bar y(1-\delta) \le g < \bar y(1-\delta) + h$. $\square$

The grid condition is needed. With normal actuals, $\mu = 100$, $c = 0.5$, $\delta = 0.1$ and the grid $50 + 100\mathbb Z$
($h = 100 > 2\delta\mu = 20$), $I \approx [90, 110]$ contains no grid point in every simulated test set, and nothing is
selected (`check-3/h33_grid.py`, RN8).

The limit can be slow. On normal and Laplace actuals with $c = 0.25$ or $0.33$, the median of the test-set MAPE minimiser
over test sets of 10000 actuals is still between 0.79 and 0.94 of the mean (entrylib:2026.000023@v1#C9, simulated). On a
test set whose minimiser $\hat m_n$ lies inside $I$, a tolerance $\delta > 1 - \hat m_n/\bar y$ is not used in full: by R9
the selected forecast is $\hat m_n$, up to $h$. With the median minimiser at 0.79 to 0.94 of the mean, that happens for
$\delta$ above about 0.06 to 0.21. Check 3 found the same on normal actuals with $c = 0.25$, $\delta = 0.1$ and $h = 1$
(`check-3/h33_grid.py`, RN8): the share of test sets selecting the smallest grid point in $I$ was 0.175, 0.02 and 0.015 at
$n = 100$, 1000 and 10000. The share first falls as $n$ grows, while the test-set minimiser settles near the weighted
median of the actuals away from 0, which lies at about $\mu(1 - c^2)$ for normal actuals (entrylib:2026.000023@v1#C5,
constant 1), inside $I$ when $c^2 < \delta$. It rises towards 1 only at test sets far larger than any in practice. How often
the full tolerance is used at a given $n$, $c$ and $\delta$ is for the simulation.

## Summary of directions (small $\delta$)

| actuals | RMSE | MAE | MAPE | sMAPE | msMAPE |
|---|---|---|---|---|---|
| right-skewed (lognormal, gamma, inverse Gaussian) | $\mu$ | $\mu(1-\delta)$ | $\mu(1-\delta)$; gamma with $c \ge 1$: $\bar y(1-\delta)$ on long test sets (R10) | $\mu(1-\delta)$ | $\mu(1-\delta)$ for $\nu \le \mu/3$ (R3) |
| symmetric (normal, Laplace, uniform) | $\mu$ | $\mu$ | uniform with $c < 1/\sqrt3$: $\mu(1-\delta)$; normal, Laplace, uniform with $c \ge 1/\sqrt3$: $\bar y(1-\delta)$ on long test sets (R10) | $\mu(1+\delta)$ | not defined for negative actuals |
| intermittent $BZ$, $\mu < z_{\min}$ | $\mu$ | $\mu(1-\delta)$ if $p<1/2$; $\mu(1+\delta)$ if $p>1/2$ (needs $\mathrm E[Z] < 2z_{\min}$) | undefined | $\mu(1+\delta)$ | sign of R5's sum, for $\nu \le z_{\min}$ |

## References

- Boyd, S. and Vandenberghe, L. (2004). *Convex Optimization*. Cambridge University Press.
  https://web.stanford.edu/~boyd/cvxbook/
- Kolassa, S. (2026). The symmetric mean absolute percentage error: unnecessary or dangerous. *Forecasting* 8(2), 24.
  doi:10.3390/forecast8020024 (Definition 4: msMAPE).
- Svetunkov, I. (2026). What does sMAPE reward? An analytical and simulation study. EntryLib, entrylib:2026.000013@v6
  (D33, C4 with its proof E22, C5, C9, C20, C27).
- Svetunkov, I. (2026). What does MAPE reward? An analytical and simulation study. EntryLib, entrylib:2026.000023@v1
  (C1 with its proof E9, C2, C3, C4, C5, C9, C10).
