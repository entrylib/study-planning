# Check 5: msMAPE with negative actuals (revision 12 of `zero-bias/proofs.md`)

Independent check of the revision-12 material only. Every step was redone by hand, the algebra was repeated in sympy
and in exact rational arithmetic, and the analytic claims were tested numerically on actuals of my own choosing
(mean 100): normal, Laplace, uniform and logistic with coefficient of variation 0.3 to 1.5; two-point and four-point
distributions with very negative values (`{-900: .1, 211.11: .9}`, `{-50: .6, 325: .4}`, `{-1e6: 1e-4, 200.02}`,
`{-400: .2, 5: .3, 150: .3, 667.5: .2}`, `{-30: .3, 0: .3, 90: .2, 455: .2}`); atoms at exactly $-\nu$, 0, $\nu/2$
and $\nu$; shifted exponentials; $\nu$ from 1 to 100 (= $\mu$); forecasts down to 0.

**Result.** No false statement of substance and no gap in a proof. Two sentences are worded more strongly, or less
completely, than what is true (listed at the end). All six scripts end with `ALL CHECKS PASSED`.

**What I did not verify.**
- `msmape_negative.py` (the file's own numerical check) was neither run nor read; my scripts import nothing from the
  repository.
- Of the cited entry entrylib:2026.000013@v7 I read the statements of D33, C27, C29 and C30 only. They say what the
  file cites them for (D33 and C29 state the msMAPE term for $y \ge 0$; C30 is for $y \ge 0$; C27 gives the term 1 for
  actuals at or below zero). I did not check their proofs, nor C4 and C20, nor Kolassa (2026), Definition 4.
- The numerical checks are on finite grids and finitely many distributions. The path results (1.8, 1.9) were computed
  for two periods only.
- Nothing outside the nine items was checked (in particular not the sMAPE statements with negative actuals, which are
  older).

---

## 1. Section 0: the $L_\nu$ bullet and the sign of the weights — verified

- For $y < 0 \le f$: $\max\{y,\nu\} = \nu$ and $|f-y| = f + |y|$, so $s_\nu = (f-y)/(f+\nu) = 1 + (|y|-\nu)/(f+\nu)$
  (sympy, `c1` S1a).
- For $y < -\nu$ the excess $(|y|-\nu)/(f+\nu)$ is positive and strictly decreasing in $f$, with limit 0: the term is
  above 1 at every forecast and falls towards 1.
- Term bound $s_\nu \le \max\{1, |y|/\nu\}$: for $y \ge \nu$, $|f-y| \le f+y$; for $0 \le y < \nu$,
  $|f-y| \le \max\{f,y\} \le f+\nu$; for $-\nu \le y < 0$ the excess is $\le 0$; for $y < -\nu$ the term is largest at
  $f = 0$, where it is $|y|/\nu$. So $L_\nu(f) \le 1 + \mathrm E|y|/\nu < \infty$.
- Weights: for $y < \nu$, $a_\nu = (\nu+y)/(f+\nu)^2$, negative exactly for $y < -\nu$, zero at $y = -\nu$; for
  $y \ge \nu$ it is $2y/(y+f)^2 > 0$. $a_\nu$ is continuous in $y$ at $y = \nu$ (both forms give $2\nu/(\nu+f)^2$).
- Numbers (`c2`): the bound holds on 2.1 million $(y,f)$ points for each of $\nu$ = 1, 10, 100, with ratio exactly 1
  at $f = 0$, $y < -\nu$ (it is sharp); 5000 exact-rational cases confirm "above 1, strictly falling" for $y < -\nu$
  and "equal to 1" at $y = -\nu$. Example of a large but finite value: `{-900: .1, 211.11: .9}`, $\nu = 1$:
  $L_\nu(0) = 90.9$.

## 2. Result 1.4, the msMAPE Lipschitz constant and the proof — verified

- With $m = \max\{y,\nu\}$: $|s_\nu(f) - s_\nu(g)| \le \frac{||y-f|-|y-g||}{m+f} + |y-g|\,\big|\frac1{m+f}-\frac1{m+g}\big|
  \le \frac{|f-g|}{m+f}\big(1 + \frac{|y-g|}{m+g}\big)$. Correct.
- $y \ge 0$: $|y-g| \le y+g \le m+g$. $y < 0$: $\frac{|y-g|}{m+g} = \frac{g+|y|}{g+\nu} = 1 + \frac{|y|-\nu}{g+\nu}
  \le 1 + \frac{(|y|-\nu)_+}{g_0+\nu}$ for $g \ge g_0$. With $1/(m+f) \le 1/(\nu+g_0)$ and $(|y|-\nu)_+ = (-y-\nu)_+$
  for $y<0$ (and $(-y-\nu)_+ = 0$ for $y \ge 0$), taking expectations gives the displayed $K$. It is a Lipschitz
  constant on all of $[g_0, \infty)$, hence on $J$. Finite because $\mathrm E|y| < \infty$; equal to $2/(\nu+g_0)$ when
  $\mathrm P(y<-\nu) = 0$.
- The proof of Result 1.4 uses only: a constrained target exists (continuity on $A_\delta$, Lemma A (3)), $L_M(f^*)$
  finite, $K$ Lipschitz on $J$, and $L_M \ge 0$. None depends on the sign of the actuals. $L_\nu(f^*)$ may now exceed
  1, which the bound $\bar\lambda = \mu\max\{K, L_M(f^*)/\eta\}$ already allows for.
- Numbers (`c3`): the four per-term inequalities on 4.8 million random $(y,f,g)$ with $f,g \ge g_0$: no violation
  (largest left/right ratio 1.000000 for the first, 0.999998 for the final bound). On 11 distributions $\times$ 3
  values of $\nu$ $\times$ $\delta \in \{0, 0.1, 0.5, 0.9\}$ (132 cases, $\eta = \mu(1-\delta)/2$) the largest one-sided
  slope of $L_\nu$ on $J$ is at most $0.896\,K$ (worst case `{-1e6: 1e-4, 200.02}`, $\nu = 1$, $\delta = 0.9$:
  slope 2.787, $K = 3.111$). In all 132 cases the minimisers of the dead-zone penalised msMAPE over a grid of
  forecasts in $[0, 10^7]$, at weights $1.0001\bar\lambda$ and $3\bar\lambda$, are exactly the constrained targets,
  and the smallest working weight is below $\bar\lambda$ (e.g. `{-900: .1, 211.11: .9}`, $\nu = 10$, $\delta = 0.1$:
  $L_\nu(f^*) = 1.125 > 1$, $K = 0.0658$, $\bar\lambda = 6.58$, smallest weight 0.987).
- Remark, not a gap: $K$ is loose by design (the derivative bound $\mathrm E|a_\nu|$ would be smaller).

## 3. Results 1.6 and 1.8 without "$y \ge 0$ for msMAPE" — verified

- Result 1.6 uses Lemma A (2) and (3) at and near $\mu$, and Lemma F. Result 1.8 uses differentiability of each
  $L_{M,t}$ at $f^\circ_t > 0$ with $\mathrm P(y_t = f^\circ_t) = 0$ (Lemma A (1)); the directional derivative of a sum
  of functions of one variable each, differentiable at the point, is $\sum_t \gamma_t d_t$. Neither proof uses the
  sign of the actuals; all they need is what the new paragraph of Lemma A supplies (item 6). The convexity
  (sufficiency) part of 1.8 is claimed for RMSE, MAE and MAPE only.
- Numbers (`c4`). Result 1.6: 13 distributions $\times$ 3 values of $\nu$ (39 cases, none with an atom at $\mu$; one
  with atoms at 99.9 and 100.1): for $\delta = 10^{-5}$ and $10^{-4}$ the minimiser over $A_\delta$ is unique, at
  $\mu(1 - \varsigma\delta)$, and $L_\nu$ is strictly monotone on $A_\delta$ in every case. Negative actuals do
  change $\varsigma$: for $-20 + \mathrm{Exp}(120)$ and $\nu = 1$, $L_\nu'(\mu) = -2.9\cdot10^{-5}$ while
  $L_{\mathrm{sMAPE}}'(\mu) = +1.1\cdot10^{-4}$. Result 1.8: 4 two-period settings $\times$ $\delta \in \{0, 0.05, 0.3\}$
  with actuals below $-\nu$: at the computed constrained target path the two derivatives agree to $2\cdot10^{-8}$,
  $\kappa \ge 0$ on an active upper side, $\kappa \le 0$ on an active lower side, $\kappa = 0$ ($|\kappa| < 10^{-10}$)
  when neither is active, and no feasible path nearby is lower.

## 4. Result 1.9: the condition $\mathrm P(y_t < -\nu) = 0$ and the paragraph on actuals below $-\nu$ — verified

- With $\mathrm P(y_t < -\nu) = 0$ every weight is $\ge 0$ almost surely, and with $0 < \bar a < \infty$ (assumed)
  $Q$ is a distribution function. The identity is $L' = \mathrm E[a\mathbf 1\{y<g\}] - \mathrm E[a\mathbf 1\{y>g\}]
  = \bar a(2Q(g) - 1)$ when $\mathrm P(y = g) = 0$. An actual equal to $-\nu$ has weight 0, which is harmless.
  ($\bar a > 0$ is in fact automatic under $\mathrm P(y<-\nu)=0$: $\mu > 0$ puts mass on $y > 0$.)
- The paragraph is correct: the first-order condition $\mathrm E[a_\nu\operatorname{sgn}] = -\kappa$ holds for any
  sign of the weights, but with negative weights $Q$ is not monotone.
- Numbers (`c4`): with actuals in $(-\nu, 0)$ and none below $-\nu$ (uniform $[-8, 208]$ and $[-9, 129]$, $\nu = 10$),
  $Q_t$ is a distribution function and $Q_t(f_t) = (1-\kappa/\bar a_t)/2$ to six decimals (e.g. $\delta = 0.05$:
  levels 0.445 and 0.464). With actuals below $-\nu$ (normal $c = 1.5$ and Laplace $c = 1$): the same equation holds
  as algebra, but $Q$ dips to $-1.06$ and the "level" of period 1 is $-0.39$; for `{-900: .1, 211.11: .9}`,
  $\nu = 1$, $f = 100$, $\bar a = -0.0049 < 0$ and "$Q(f)$" $= 1.80$. Not a quantile, as the text says.

## 5. Result 2.7 — verified, with two imprecise sentences

- **Negative actuals.** All correct: term $(f-y)/(f+\nu)$, derivative $(\nu+y)/(f+\nu)^2$; an actual in $(-\nu,0)$
  has a positive weight below that of a zero ($\nu/(f+\nu)^2$); $y = -\nu$ has the term 1 at every forecast;
  $y < -\nu$ has a negative weight, larger in size the further below. The sMAPE term of a negative actual is 1 at
  every positive forecast. The bound $L_\nu(f) \le 1 + \mathrm E[(-y-\nu)_+]/(f+\nu)$ holds (each term with $y<0$ is
  $\le 1 + (|y|-\nu)_+/(f+\nu)$, each term with $y \ge 0$ is $\le 1$); `c5`: largest $L$ minus bound $4\cdot10^{-16}$
  over 23 distributions, 5 values of $\nu$ and 10 forecasts; $L_\nu > 1$ occurs (normal $c = 1.5$, $\nu = 10$:
  $L_\nu(0) = 3.00$).
  - *Imprecise:* the closing sentence names, as what separates msMAPE from sMAPE, the pull of the actuals in
    $[0,\nu)$ and the upward pull of the actuals below $-\nu$. It leaves out the actuals in $(-\nu, 0)$, which pull
    down under msMAPE and not at all under sMAPE (the first sub-bullet says so). E.g. $y = -4$, $\nu = 10$,
    $f = 100$: msMAPE weight 0.000496, sMAPE weight 0.
- **Relation to sMAPE.** The two terms of a negative actual differ by $(|y|-\nu)/(f+\nu)$: correct, and unbounded in
  $|y|$.
  - *Imprecise:* "With negative actuals the bound fails". It *can* fail. Pointwise $|s_\nu - s| \le \mathbf 1\{y<\nu\}$
    for every $y \ge -2\nu$ and $f \ge 0$ (for $-2\nu \le y < 0$ the difference is $||y|-\nu|/(f+\nu) \le 1$), so the
    bound of Lemma D (2) still holds whenever $\mathrm P(y < -2\nu) = 0$. Numbers ($\nu = 10$, sup over $f$ of
    $|L_\nu - L_{\mathrm{sMAPE}}|$ against $\mathrm P(y<\nu) = 0.5$): `{-15: .5, 215: .5}` 0.25, holds;
    `{-20: .5, 220: .5}` 0.50, holds with equality; `{-30: .5, 230: .5}` 1.00, fails. Of 30 cases tried, 17 fail and
    each of those has $\mathrm P(y<-2\nu) > 0$.
- **Symmetric, $\nu \le \mu$.** $L_\nu'(\mu) = \mathrm E[a_\nu\mathbf 1\{U<0\}] - \mathrm E[a_\nu\mathbf 1\{U>0\}]$, and
  the symmetry of $U$ turns the first expectation into $\mathrm E[a_\nu(\mu-U,\mu)\mathbf 1\{U>0\}]$: the displayed
  formula (no factor 2, since $a_\nu$ already contains it). The integrand is negative for every $U > 0$ by Lemma D
  (4), integrable ($|a_\nu| \le C(y)$), and $\mathrm P(U>0) = 1/2$, so $L_\nu'(\mu) < 0$. $\mathrm P(y = \mu) = 0$ by
  continuity, so Result 1.6 applies and gives $\mu(1+\delta)$ for $\delta < \delta_0$. The closing description of
  the three cases of the lower actual is correct ($(\nu+y)/(\mu+\nu)^2 < 2\nu/(\mu+\nu)^2$ on $(-\nu,\nu)$).
  Numbers (`c5`): 16 distributions (normal, Laplace, uniform, logistic; $c$ = 0.3, 0.5, 1, 1.5) $\times$
  $\nu \in \{1, 10, 33.3, 50, 100\}$: the formula equals $L_\nu'(\mu)$ to $10^{-12}$, $L_\nu'(\mu) < 0$ in all 80
  cases (closest to zero $-4.8\cdot10^{-5}$, uniform $c = 0.3$), and $L_\nu$ is strictly decreasing on $A_\delta$ for
  $\delta = 10^{-4}$ and $10^{-3}$. Symmetric two-point actuals $\mu \mp u$, $u$ from 1 to $10^6$: negative too.
- **Weighted quantile.** With no actual below $-\nu$ the weights are nonnegative and Result 2.6 carries over with
  $a_\nu$; `c5` T5: $Q_f$ is a distribution function and $L_\nu'(f) = \bar a(f)(2Q_f(f)-1)$ to $10^{-13}$ for actuals
  that include $-\nu$, $(-\nu,0)$ and 0. With actuals below $-\nu$: item 4.

## 6. Lemma A, "msMAPE with negative actuals", and the last sentence of the closing paragraph — verified

- Each term is continuous in $g \ge 0$ (denominator $\ge \nu$). One-sided derivatives $a_\nu\operatorname{sgn}^\pm_g$:
  sympy gives $\pm(\nu+y)/(g+\nu)^2$ on the two sides of $y$ for $y < \nu$ and $2y/(g+y)^2$ for $y \ge \nu$; at
  $g = y$ the right one takes $\operatorname{sgn}^+ = 1$ and the left one $\operatorname{sgn}^- = -1$.
- $|a_\nu(y,g)| \le C(y)$: for $y \ge \nu$, $2y/(g+y)^2 \le 2/y \le 2/\nu \le C(y)$; for $y < \nu$,
  $|\nu+y|/(g+\nu)^2 \le (\nu+|y|)/\nu^2 \le C(y)$ (equality when $|y| > \nu$, $g = 0$). A continuous, piecewise
  $C^1$ function with derivative bounded by $C(y)$ is $C(y)$-Lipschitz, and $\mathrm E[C] \le 2/\nu +
  \mathrm E|y|/\nu^2 < \infty$. Dominated convergence then gives (1); the pointwise convergence
  $a_\nu(y,g)\operatorname{sgn}^\pm_g(y) \to a_\nu(y,f)\operatorname{sgn}_f(y)$ for $y \ne f$ gives (2) when
  $\mathrm P(y=f)=0$; and $L_\nu$ is $\mathrm E[C]$-Lipschitz on $[0,\infty)$, which gives (3) and continuity at 0.
  $a_\nu(f,f) = 1/(2f)$ or $1/(f+\nu)$, positive.
- Last sentence: a negative atom lies below every $f > 0$, so it never meets the forecast: no kink, and it adds
  $(\nu+y)/(f+\nu)^2$ times its probability, positive for $y > -\nu$ and negative for $y < -\nu$.
- Numbers (`c2`): 10 distributions $\times$ 3 values of $\nu$, forecasts from 0.001 to 1000 and every positive atom:
  formula against one-sided second-order finite differences, largest deviation $2.6\cdot10^{-8}$; kink minus
  $2a_\nu(f,f)\mathrm P(y=f)$ at most $1.7\cdot10^{-18}$ (e.g. at the atom $f = \nu = 10$: right $+0.013278$, left
  $-0.006722$, kink 0.020000); atom $y = -900$ ($p = 0.1$), $\nu = 10$: no kink at any $f$, contribution
  $-0.007355$ at $f = 100$; $|a_\nu| \le C$ on 2.1 million points per $\nu$ (ratio reaches 1.000000);
  $|L(f)-L(g)| \le \mathrm E[C]|f-g|$ on all sampled pairs including $f = 0$ (largest ratio 0.82).

## 7. Lemma D: item (3)'s added sentence, item (4) and its proof — verified, with the same imprecision as in item 5

- **(3), added sentence.** For $y < 0$ the sMAPE weight is 0, so $d(y) = (\nu+y)/(\mu+\nu)^2$ there, and the slope
  difference is the old expectation over $[0,\nu)$ plus $\mathrm E[(\nu+y)\mathbf 1\{y<0\}]/(\mu+\nu)^2$. `c5` T3:
  the decomposition is exact to $10^{-12}$ on 30 cases and the extra term takes both signs (e.g. uniform $[-8,208]$:
  $-1.1\cdot10^{-5}$ at $\nu = 1$, $+1.8\cdot10^{-5}$ at $\nu = 10$). "(2) fails" should read "can fail" (item 5).
- **(4).** Every step checked in sympy (`c1`):
  - the actual above has $a_\nu = 2(2\mu-y)/(3\mu-y)^2 > 0$, since $2\mu - y > \mu \ge \nu$;
  - $\nu \le y < \mu$: $w(\mu+u,\mu) - w(\mu-u,\mu) = 2u^3/((2\mu+u)^2(2\mu-u)^2) > 0$ for $0 < u < \mu$ (a direct
    confirmation of the cited step of Result 2.5);
  - $y \le -\nu$: $a_\nu(y,\mu) \le 0 <$ the weight above;
  - $-\nu < y < \nu$: both weights scale by $1/k$; with $\mu = 1$, $t = \nu$, the difference times
    $(1+t)^2(3-y)^2$ is $P(y) = 2(2-y)(1+t)^2 - (t+y)(3-y)^2$; $P(t) = 2[(2-t)(1+t)^2 - t(3-t)^2] = 4(1-t)^3 \ge 0$;
    $P'(y) = -2(1+t)^2 - (3-y)(3-3y-2t)$; if $3-3y-2t \ge 0$ then $P' \le -2(1+t)^2 < 0$; otherwise
    $1 - 2t/3 < y < t$ gives $0 < 3-y < 2+2t/3$ and $0 < 3y+2t-3 < 5t-3$, the product of two positive numbers each
    below its bound is below $(2+2t/3)(5t-3) = 2(1+t)^2 - (8-4t-4t^2/3)$, and $8-4t-4t^2/3$ is decreasing on $[0,1]$
    with value $8/3$ at $t = 1$; so $P' < -8/3 < 0$. Hence $P$ is strictly decreasing on $(-\infty,t]$ and
    $P(y) > P(t) \ge 0$ for $y < t$: the strictness holds also at $t = 1$ ($\nu = \mu$), where $P(t) = 0$.
  - The cases cover every $y < \mu$; at $\nu = \mu$ the first case is empty.
- Numbers (`c1`): about 406 000 values of $y$ from $-10^8$ to $\mu - 0.01$ for each of nine ratios $\nu/\mu$ from
  $10^{-4}$ to 1: smallest difference $2.5\cdot10^{-15} > 0$ (at $y = 99.99$); 43 exact-rational edge cases
  ($y = -\nu$, $y = \nu^-$, $y = \nu$, $\nu = \mu$, $y = \mu - 10^{-12}$) and 20 000 random exact-rational cases, with
  $y$ as close to $\mu$ as $10^{-15}$: all strictly positive; $P'(y) \le -4$ on a grid of $y \le t$ (the second case
  occurs only for $t > 3/5$).

## 8. Lemma E — verified

- **Statement and "Right side".** If $L(b) < \ell$, $c = b$ works. Otherwise $\ell \le L(b) < L(a) \le \sup L$, so
  $\ell < \sup L$, the first form fails, the second must hold, and a large $c \ge b$ has $L(c) < \ell \le L(b)$.
  Since $L \to \ell > L(c)$ there is $T > c$ with $L(T) > L(c)$. On $[a,T]$ the minimum is at most
  $L(c) < \min\{L(a), L(T)\}$, so it is attained in the open interval, at a local minimum $x_1 > a \ge m$. Correct,
  also for $\ell = +\infty$.
- **Condition at infinity for msMAPE with negative actuals.** Each term tends to 1 and is dominated by
  $\max\{1,|y|/\nu\}$, so $L_\nu \to 1$. For $f > y$: $f(s_\nu - 1) = -f(y+m)/(f+m)$ with $m = \max\{y,\nu\}$, which
  tends to $-2y$ for $y \ge \nu$ and to $-(y+\nu)$ for $y < \nu$, that is to $-(y + \max\{y,\nu\})$. Domination: for
  $f > y$, $|f(s_\nu-1)| \le |y| + m \le 2|y| + \nu$; for $f \le y$ (then $y \ge 0$), $|f(s_\nu-1)| =
  f(m+2f-y)/(f+m) \le m + 2f - y \le 2y + \nu$. So $2|y| + 3\nu$ dominates for every $f \ge 0$, and the limit is
  $-(\mu + \mathrm E\max\{y,\nu\}) < 0$ because $\mu > 0$ and $\max\{y,\nu\} \ge \nu > 0$. Hence $L_\nu(f) < 1$ for
  large $f$: the second form.
- Numbers (`c6`): the domination bound on 3.5 million random $(y,\nu,f)$, largest ratio 0.999994; on 9 distributions
  $\times$ 3 values of $\nu$, $f(L_\nu - 1)$ at $f = 10^{10}$ equals the stated limit to four decimals (e.g. normal
  $c = 1.5$, $\nu = 10$: $-225.3009$ against $-225.3009$); where $\sup L_\nu > 1$ (19 of the 27 cases; e.g. 3.00 for
  that normal) $L_\nu$ is below 1 from a finite forecast on (44.6 there). The lemma itself on 200 000 random
  continuous functions: of 34 827 with one local minimum and the condition, 10 738 under the second form only, all are
  unimodal; without the condition none of 47 169 is. Five msMAPE examples with negative actuals have one local
  minimum, are unimodal, and their constrained target is the clipped target for $\delta$ = 0.05, 0.3, 0.9.

## 9. Summary table, symmetric actuals, msMAPE: "$\mu(1+\delta)$ for $\nu \le \mu$" — verified

It is Result 2.7, *Symmetric*, under the table's heading "small $\delta$" (item 5: 80 cases, all with
$L_\nu'(\mu) < 0$ and the target at the upper end for $\delta = 10^{-4}$ and $10^{-3}$).

---

## Observations (neither gaps nor false statements)

- **The condition $\nu \le \mu$ is sufficient, not necessary.** Lemma D (4) holds for every $\nu > 0$. For
  $t = \nu/\mu > 1$ (with $\mu = 1$, $y < 1$): if $y \le -t$ the lower weight is $\le 0$; if $2 - y < t$ both actuals
  are below $\nu$ and the weights are $(t+y)/(1+t)^2 < (t+2-y)/(1+t)^2$; if $y \le 2 - t$ the same $P$ applies with
  $P(2-t) = 2(t-1)(1+t)^2 > 0$ and $P' < 0$ on $y \le 2-t$ (in the case $3-3y-2t < 0$ the product is below
  $(2+2t/3)(3-t) = 6 - 2t^2/3 < 8 \le 2(1+t)^2$). Both identities are in `c1` (N3a, N3b); 20 000 random
  exact-rational cases with $\nu/\mu$ up to 1001 show no violation; and $L_\nu'(\mu) < 0$ for all 16 symmetric
  distributions at $\nu$ = 101, 150, 300, 1000, $10^5$ (`c5` T6). So Result 2.7 *Symmetric* and the Summary row could
  drop "$\nu \le \mu$".
- **$\delta_0$ is small on symmetric actuals with a small CV.** The first zero of $L_\nu'$ above $\mu$ bounds
  $\delta_0$: at $c = 0.3$ it lies at $\mu(1+0.0031)$ to $\mu(1+0.0054)$ for $\nu \le \mu/2$ (Laplace, logistic, normal,
  uniform), and at $\mu(1+0.010)$ to $\mu(1+0.031)$ for $\nu = \mu$; at $c = 0.5$ at $\mu(1+0.017)$ to
  $\mu(1+0.084)$. A tolerance of 1% to 5% is then not used in full there: the constrained target is that interior
  minimum. The text says "for $\delta < \delta_0$" and the table "small $\delta$", so nothing is false; the same holds
  for sMAPE.
- Result 1.7 is not on the revision's list, but its proof also goes through for msMAPE with negative actuals (it
  needs Lemma A and the Lipschitz bound $C(y)$ only).

## Gaps and false statements

No gap in a proof and no false statement of substance was found. Two sentences are imprecise as worded:

1. **Result 2.7, "Relation to sMAPE", and Lemma D (3): "With negative actuals the bound fails" / "(2) fails".** Read
   as a statement about all actuals with negative values, this is false: the bound
   $|L_\nu - L_{\mathrm{sMAPE}}| \le \mathrm P(y<\nu)$ still holds whenever no actual lies below $-2\nu$, because then
   $|s_\nu - s| \le \mathbf 1\{y<\nu\}$ pointwise. Example: $y \in \{-15, 215\}$ with probability 1/2 each, $\nu = 10$:
   $\sup_f|L_\nu - L_{\mathrm{sMAPE}}| = 0.25 \le 0.5$. It fails for $y \in \{-30, 230\}$: 1.00 > 0.5. Correct wording:
   the bound *can* fail (it holds when $\mathrm P(y < -2\nu) = 0$).
2. **Result 2.7, "Negative actuals", closing sentence.** It lists what separates msMAPE from sMAPE on actuals that can
   be negative as the pull of the actuals in $[0,\nu)$ and the upward pull of the actuals below $-\nu$, and omits the
   actuals in $(-\nu, 0)$, which pull down under msMAPE and have no pull under sMAPE (as the bullet's first sub-item
   says). Example: $y = -4$, $\nu = 10$, $f = 100$: msMAPE weight $6/110^2 = 0.000496$, sMAPE weight 0.

## Scripts

All in `check-5/`, run with `python3 -I <script>` or together by `run.sh`; each is self-contained (numpy, scipy, sympy
only), deterministic, and takes under 15 seconds.

- `c1_lemmaD_symbolic.py` — sympy: the $y<0$ form of the term and its derivative, every algebraic step of the proof
  of Lemma D (4), the factorisation in (3), the pointwise limits of Lemma E; grids and exact rationals for (4),
  including $y = \pm\nu$, $\nu = \mu$, $y \to \mu$, and $\nu > \mu$.
- `c2_section0_lemmaA.py` — the term bound $\max\{1,|y|/\nu\}$, the sign of the weights, the weight bound $C(y)$,
  the one-sided derivative formula against finite differences (atoms at $-\nu$, 0, $\nu$ and at the forecast),
  the kink size, Lemma A (2), and the Lipschitz constant $\mathrm E[C]$ on $[0,\infty)$.
- `c3_result_1_4.py` — the per-term inequalities behind $K$, $K$ against the largest slope of $L_\nu$ on $J$, and
  the exactness of the dead-zone penalty above $\bar\lambda$ (132 cases).
- `c4_results_1_6_1_8_1_9.py` — the small-tolerance target of Result 1.6; two-period constrained target paths with
  the common multiplier and its sign (Result 1.8); the weighted-quantile identity with and without actuals below
  $-\nu$ (Result 1.9).
- `c5_result_2_7_summary.py` — the bound on $L_\nu$, msMAPE against sMAPE and where the bound of Lemma D (2) fails
  or holds, the extra slope term of Lemma D (3), the direction on symmetric actuals for $\nu \le \mu$ (and beyond),
  the size of $\delta_0$, and the weighted quantile with nonnegative weights.
- `c6_lemmaE.py` — the domination bound $2|y| + 3\nu$, the limit of $f(L_\nu(f)-1)$, the two forms of the condition
  at infinity, Lemma E on random functions, and unimodal msMAPE examples with the clip formula.
