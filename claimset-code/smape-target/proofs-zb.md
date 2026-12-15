# Draft sections H57 and H58 of proofs.md (study smape-target)

Drafted here and copied into `claimset/smape-target/files/proofs.md` once checked. They re-derive two results of the
unpublished derivations of the study zero-bias (`claimset-code/zero-bias/proofs.md` at commit b793fca: Lemma A for sMAPE
and msMAPE, and Lemma D (2) with its table). Notation as in proofs.md: $s$ is the sMAPE term (H1), $w(y,f) = y/(y+f)^2$ its
weight (H5), and $s_\nu(y,f) = |f - y|/(f + \max\{y, \nu\})$ the msMAPE term of Smyl (2025) for $y \ge 0$, $f \ge 0$ and a
constant $\nu > 0$ (C20, proved in the second proof of proof-suilin.md).

## H57. Expected sMAPE and msMAPE have one-sided derivatives, with a kink at each positive atom of the actuals

*What it shows:* the derivative of expected sMAPE of H5 holds from each side at every positive forecast, also where the
actuals have an atom at the forecast, as counts do, and for msMAPE too. An atom at the forecast puts an upward kink in the
expected score; zero actuals put none. On positive forecasts zero actuals leave the slope of expected sMAPE unchanged
and add to that of msMAPE; they move sMAPE's target only through the jump of expected sMAPE at the zero forecast.

**Statement.** Let $f > 0$. For sMAPE let the actual $y$ be real; for msMAPE let $y \ge 0$ and $\nu > 0$. Write
$$\operatorname{sgn}^+_f(y) = \mathbf 1\{y \le f\} - \mathbf 1\{y > f\}, \qquad \operatorname{sgn}^-_f(y) = \mathbf 1\{y < f\} - \mathbf 1\{y \ge f\},$$
and let the weights be
$$a(y,f) = \begin{cases} 2w(y,f) & y > 0 \\ 0 & y \le 0 \end{cases}, \qquad a_\nu(y,f) = 2w(y,f)\,\mathbf 1\{y \ge \nu\} + \frac{\nu + y}{(f + \nu)^2}\,\mathbf 1\{y < \nu\}.$$
Let $L(f) = \mathrm E[s(y,f)]$ and $L_\nu(f) = \mathrm E[s_\nu(y,f)]$ (expected sMAPE and msMAPE without the factor 200).

- (a) $L$ and $L_\nu$ have one-sided derivatives at every $f > 0$:
  $L'_\pm(f) = \mathrm E[a(y,f)\operatorname{sgn}^\pm_f(y)]$, and the same for $L_\nu$ with $a_\nu$.
- (b) The right derivative exceeds the left by $2a(f,f)P(y = f)$, where $a(f,f) = 1/(2f)$, and $a_\nu(f,f) = 1/(2f)$ for
  $f \ge \nu$ and $1/(f + \nu)$ for $f < \nu$. So each is differentiable at $f$ exactly when $P(y = f) = 0$, and an atom
  at $f$ puts an upward kink in it there.
- (c) Where $P(y = f) = 0$, both one-sided derivatives at $g$ tend to the derivative at $f$ as $g \to f$. $L$ and $L_\nu$
  are continuous on $(0, \infty)$.
- (d) Zero actuals put no kink in either on $(0, \infty)$. There they add the constant $P(y = 0)$ to $L$ (C27), and so
  nothing to its derivative, and add $P(y = 0)\,\nu/(f + \nu)^2$ to the derivative of $L_\nu$. They change the sMAPE
  target only through the jump of $L$ at $f = 0$: $L(0) = 1 - P(y = 0)$, while $L(f) \to 1$ as $f \downarrow 0$. So for
  actuals $y \ge 0$ the sMAPE target is either the best positive forecast for the positive actuals alone, which zeros
  do not move, or 0, and it switches to 0 when zeros are frequent enough (C7; at shares of zeros from 0.343 to 0.468
  on the distributions of C13).

**Proof.** Fix $f > 0$ and $f_0 \in (0, f)$, and consider forecasts $g \ge f_0$. Write
$\operatorname{sgn}_g(y) = \mathbf 1\{y < g\} - \mathbf 1\{y > g\}$.

1. *The derivative of each term away from $y$.* For $g \ne y$ the term is differentiable in $g$ with derivative
   $a(y,g)\operatorname{sgn}_g(y)$, and $a_\nu(y,g)\operatorname{sgn}_g(y)$ for msMAPE:
   - sMAPE, $y > 0$: $\pm 2w(y,g)$, by H5 step 1: $-2w$ when $y > g$, $+2w$ when $y < g$.
   - sMAPE, $y \le 0$: the term is 1 for every $g > 0$ (H56), so its derivative is 0, which is $a = 0$.
   - msMAPE, $y \ge \nu$: the term is the sMAPE term (C20 (a)), with the same derivative.
   - msMAPE, $0 \le y < \nu$: the term is $|g - y|/(g + \nu)$ (C20 (b)). For $g > y$ it is $(g - y)/(g + \nu)$, with
     derivative $\big((g + \nu) - (g - y)\big)/(g + \nu)^2 = (\nu + y)/(g + \nu)^2$; for $g < y$ its negative.
2. *At $g = y$.* Each formula of step 1 extends continuously to $g = y$, so the term's right and left derivatives there
   are $a(y,y)$ and $-a(y,y)$ (with $a_\nu$ for msMAPE), the values of $a\operatorname{sgn}^+$ and $a\operatorname{sgn}^-$.
   At $y = g$, $a(g,g) = 2g/(2g)^2 = 1/(2g)$; $a_\nu(g,g) = 1/(2g)$ when $g \ge \nu$ and $(\nu + g)/(g + \nu)^2 = 1/(g + \nu)$
   when $g < \nu$.
3. *A bound uniform in $g \ge f_0$.* $(y + g)^2 \ge 4yg$ gives $2w(y,g) \le 1/(2g) \le 1/(2f_0)$ (H5 step 2); and for
   $0 \le y < \nu$, $(\nu + y)/(g + \nu)^2 < 2\nu/(g + \nu)^2 \le 1/(2g)$, as $(g + \nu)^2 \ge 4g\nu$. So
   $|a(y,g)| \le K$ and $|a_\nu(y,g)| \le K$ with $K = 1/(2f_0)$, for every $y$. Each term is continuous in $g$ and piecewise differentiable with at most one
   break, at $g = y$, so by the mean value theorem on each side of $y$ every one-sided difference quotient
   $\big(s(y, g + h) - s(y, g)\big)/h$, with $g, g + h \ge f_0$, is bounded by $K$ in absolute value; the same for $s_\nu$.
4. *(a).* As $h \downarrow 0$, the difference quotient at $f$ tends, for every $y$, to the term's right derivative,
   $a(y,f)\operatorname{sgn}^+_f(y)$: for $y \ne f$ by step 1, for $y = f$ by step 2. By step 3 and dominated convergence,
   $L'_+(f) = \mathrm E[a(y,f)\operatorname{sgn}^+_f(y)]$. As $h \uparrow 0$ (with $f + h \ge f_0$), in the same way,
   $L'_-(f) = \mathrm E[a(y,f)\operatorname{sgn}^-_f(y)]$. The same for $L_\nu$ with $a_\nu$.
5. *(b).* $\operatorname{sgn}^+_f(y) - \operatorname{sgn}^-_f(y)$ is 2 when $y = f$ and 0 otherwise, so
   $L'_+(f) - L'_-(f) = 2a(f,f)P(y = f)$, with $a(f,f)$ from step 2. As $a(f,f) > 0$, the two are equal exactly when
   $P(y = f) = 0$, and otherwise the right derivative is the larger: an upward kink.
6. *(c).* Let $P(y = f) = 0$ and $g \to f$, with $g \ge f_0$. For every $y \ne f$, $a(y,g) \to a(y,f)$ by continuity of
   $w$ and of $(\nu + y)/(g + \nu)^2$ in $g$, and $\operatorname{sgn}^\pm_g(y) = \operatorname{sgn}_f(y)$ once $g$ is close
   enough to $f$. So $a(y,g)\operatorname{sgn}^\pm_g(y) \to a(y,f)\operatorname{sgn}_f(y)$ almost surely, bounded by $K$, and
   the same with $a_\nu$;
   by dominated convergence both one-sided derivatives at $g$ tend to the derivative at $f$. Continuity: each term is
   continuous in $g > 0$ and lies in $[0, 1]$ (H4 for $s$, C20 (c) for $s_\nu$), so $L$ and $L_\nu$ are continuous on
   $(0, \infty)$ by dominated convergence.
7. *(d).* At $y = 0 < f$, $a(0, f) = 0$, and $a_\nu(0,f) = \nu/(f + \nu)^2$ with $\operatorname{sgn}^\pm_f(0) = +1$. A
   zero actual is never at $f > 0$, so it adds nothing to the jump of step 5. Its contribution to both one-sided
   derivatives is $0$ for $L$ and $P(y = 0)\,\nu/(f + \nu)^2$ for $L_\nu$. For $L$ this is C27: on $f > 0$ every zero
   actual scores 1, so the zeros add the constant $P(y = 0)$ to $L$, and its minimisers among positive forecasts are those
   for the positive actuals alone.
8. *(d), at $f = 0$.* $s(y, 0) = 1$ for $y \ne 0$ and $s(0, 0) = 0$ (H1), so $L(0) = 1 - P(y = 0)$. As $f \downarrow 0$,
   $s(y, f) \to 1$ for every $y \ne 0$ (for $y > 0$, $|y - f|/(y + f) \to 1$; for $y < 0$ the term is 1, H56) and
   $s(0, f) = 1$ for $f > 0$; the terms lie in $[0, 1]$, so $L(f) \to 1$ by dominated convergence. So $L$ jumps down by
   $P(y = 0)$ at $f = 0$. Now let $y \ge 0$ and $p_0 = P(y = 0)$. If $p_0 = 1$ the target is 0. Otherwise let
   $M(f) = \mathrm E[s(y,f) \mid y > 0]$: it is continuous on $(0, \infty)$ (part (c)), below 1 there, and tends to 1
   as $f \downarrow 0$ and as $f \to \infty$ (dominated convergence), so it attains its least value $s_+ < 1$, at one
   or more best positive forecasts, which by step 7 do not depend on the zeros. A negative forecast scores 1 on every
   actual $y \ge 0$ (C7), so $L = 1$ there, above $L(0)$. So the target is a best positive forecast, with score
   $p_0 + (1 - p_0)s_+$, or 0, with score $1 - p_0$: 0 when $p_0 > (1 - s_+)/(2 - s_+)$, a best positive forecast when
   $p_0 < (1 - s_+)/(2 - s_+)$, and both at equality, the condition of C7. With negative actuals the target can be
   negative (C11), so this last part is for $y \ge 0$.

So expected sMAPE and msMAPE have one-sided derivatives at every positive forecast, given by the weighted signs; they
differ only by an upward kink at each positive atom of the actuals, and are continuous on the positive forecasts. Zero actuals
change the slope of msMAPE there and not of sMAPE, which they move only through its jump at the zero forecast. ∎

## H58. How far msMAPE can be from sMAPE

*What it shows:* msMAPE and sMAPE differ in expectation by at most the probability of an actual below $\nu$. That bound
is not always small: on widely spread gamma actuals it can reach half the range of the term.

**Statement.** For actuals $y \ge 0$, a constant $\nu > 0$ and every forecast $f \ge 0$,
$$\big|\mathrm E[s_\nu(y,f)] - \mathrm E[s(y,f)]\big| \le P(y < \nu).$$
The bound is on the expected terms, not on the forecasts that minimise them; those coincide when every actual is at
least $\nu$ (C20 (a)). It is not always small: for actuals with mean 100 and $\nu = 1$, $P(y < 1)$ is 0.0100, 0.102,
0.247 and 0.496 for gamma actuals with coefficient of variation 1, 1.5, 2 and 3, while it is 0.0114 for lognormal and
0.00096 for inverse Gaussian actuals with coefficient of variation 3 (the table below).

**Proof.**

1. Where $y \ge \nu$, $s_\nu(y,f) = s(y,f)$ (C20 (a)).
2. Both terms lie in $[0, 1]$ (H4 for $s$, C20 (c) for $s_\nu$), so where $y < \nu$ they differ by at most 1.
3. So $|s_\nu(y,f) - s(y,f)| \le \mathbf 1\{y < \nu\}$ for every $y \ge 0$, and taking expectations,
   $|\mathrm E[s_\nu(y,f)] - \mathrm E[s(y,f)]| \le \mathrm E|s_\nu(y,f) - s(y,f)| \le P(y < \nu)$. Both expectations
   are finite, as the terms are bounded.

**How large the bound gets.** The numbers of the statement are read off this table. For actuals with mean 100 and $\nu = 1$, $P(y < 1)$ (gamma with shape $1/c^2$; lognormal
with $\sigma^2 = \ln(1 + c^2)$; inverse Gaussian with shape $100/c^2$; $c$ the coefficient of variation):

| actuals | $c = 0.5$ | 1 | 1.5 | 2 | 3 |
|---|---|---|---|---|---|
| gamma | $1.0\cdot10^{-7}$ | 0.0100 | 0.102 | 0.247 | 0.496 |
| lognormal | $9.3\cdot10^{-22}$ | $1.6\cdot10^{-7}$ | $1.1\cdot10^{-4}$ | 0.0014 | 0.0114 |
| inverse Gaussian | $3\cdot10^{-87}$ | $4\cdot10^{-23}$ | $4\cdot10^{-11}$ | $7\cdot10^{-7}$ | $9.6\cdot10^{-4}$ |

So msMAPE and sMAPE differ in expectation by at most the probability of an actual below $\nu$, which on gamma actuals
with a large coefficient of variation is about half. ∎
