# The target of MAPE: where outcomes reach zero, on a test set, and for symmetric outcomes

## 1. Statement

Let $Y$ be a real random variable with $P(Y = 0) = 0$, and for a forecast $f \in \mathbb R$ let

$$M(f) = 100\,\mathrm E\!\left[\frac{|Y - f|}{|Y|}\right],$$

the expected MAPE of $f$, a value in $[0, \infty]$.

1. $M(0) = 100$.
2. Suppose there are $\delta > 0$, $\kappa > 0$ and an interval $I$, either $(0, \delta)$ or $(-\delta, 0)$, on which $Y$ has a density $p$ with $p(y) \ge \kappa$ for every $y \in I$. Then $M(f) = \infty$ for every $f \ne 0$.
3. Under the condition of 2, the forecast 0 is the unique minimiser of $M$.

## 2. Proof

The term $|Y - f| / |Y|$ is defined with probability one, since $P(Y = 0) = 0$, and is non-negative, so its expectation exists in $[0, \infty]$.

1. For $Y \ne 0$, $|Y - 0| / |Y| = 1$. So $M(0) = 100$.

2. Take $f \ne 0$ and let $\varepsilon = \min(\delta, |f|/2) > 0$, and $J = \{y \in I : |y| < \varepsilon\}$, an interval of length $\varepsilon$ with an endpoint at 0. For $y \in J$, $|y - f| \ge |f| - |y| > |f| - |f|/2 = |f|/2$, so
$$\frac{|y - f|}{|y|} > \frac{|f|}{2|y|}.$$
The term is non-negative, so dropping the outcomes outside $J$ can only lower the expectation, and
$$\mathrm E\!\left[\frac{|Y - f|}{|Y|}\right] \ge \int_J \frac{|y - f|}{|y|}\,p(y)\,dy \ge \frac{\kappa\,|f|}{2} \int_0^{\varepsilon} \frac{dy}{y} = \infty,$$
where the last integral is over $|y|$, which runs over $(0, \varepsilon)$ on $J$. So $M(f) = \infty$.

3. By 1 and 2, $M(0) = 100 < \infty = M(f)$ for every $f \ne 0$. $\square$

## 3. Remarks

- The condition of 2 holds wherever $Y$ has a density that is continuous at 0 with $p(0) > 0$, or that has a positive one-sided limit at 0. A density that tends to 0 at 0 need not meet it: with $p(y) = 2y$ on $(0, 1)$, every forecast has a finite expected MAPE. On the symmetric outcomes of a widening spread of PL6 it holds for every normal and Laplace setting and for the uniforms with $a \ge 1$: on $[0, 200]$ ($a = 1$) the density is $1/200$ on $(0, 200)$, and on $[-73.2, 273.2]$ ($a = \sqrt 3$) it is $1/346.4$ on both sides of 0. The uniforms with $a < 1$ put no mass within $100(1 - a)$ of 0, every forecast has a finite expected MAPE there, and the statement does not apply.
- Where $Y$ has a continuous distribution function $F$ that is strictly increasing at 0, the forecast 0 is the quantile of $Y$ at level $F(0) = P(Y \le 0)$. On the uniform on $[0, 200]$, $F(0) = 0$ and 0 is the lower end of the support.
- On a finite test set with no outcome equal to zero, the forecast 0 scores MAPE exactly 100, whatever the outcomes.

## 4. Of two positive forecasts, MAPE prefers the smaller (H2 of PL8)

### Statement

Let $Y$ be as in Statement 2 of section 1: $P(Y = 0) = 0$, and $Y$ has a density $p \ge \kappa > 0$ on an interval $I$, either
$(0, \delta)$ or $(-\delta, 0)$. Let $0 < f_2 < f_1$ be two forecasts, and for $y \ne 0$ let

$$D(y) = \frac{|y - f_1| - |y - f_2|}{|y|},$$

the difference of their MAPE terms (divided by 100).

1. $D(y) \ge -(f_1 - f_2)/f_1$ for every $y \ne 0$.
2. $\mathrm E[D(Y)] = +\infty$.
3. If $Y_1, Y_2, \dots$ are independent copies of $Y$, and $\mathrm{MAPE}_n(f)$ is the MAPE of $f$ on the test set
   $Y_1, \dots, Y_n$, then $\mathrm{MAPE}_n(f_1) - \mathrm{MAPE}_n(f_2) \to +\infty$ with probability one, so
   $P(\mathrm{MAPE}_n(f_2) < \mathrm{MAPE}_n(f_1)) \to 1$ as $n \to \infty$.

### Proof

1. Split by the position of $y$.
   - $y < f_2$, $y \ne 0$: both $y - f_1$ and $y - f_2$ are negative, so $|y - f_1| - |y - f_2| = f_1 - f_2$ and
     $D(y) = (f_1 - f_2)/|y| > 0$. This range holds the outcomes of both signs next to 0.
   - $f_2 \le y \le f_1$: $D(y) = \big((f_1 - y) - (y - f_2)\big)/y = (f_1 + f_2)/y - 2$, which decreases in $y$ and so
     lies between $(f_2 - f_1)/f_1$, at $y = f_1$, and $(f_1 - f_2)/f_2$, at $y = f_2$.
   - $y > f_1$: $D(y) = \big((y - f_1) - (y - f_2)\big)/y = -(f_1 - f_2)/y$, in $\big(-(f_1 - f_2)/f_1, 0\big)$.

   In every range $D(y) \ge -(f_1 - f_2)/f_1$.

2. By 1, the negative part $D^- = \max(-D, 0)$ is at most $(f_1 - f_2)/f_1$, so $\mathrm E[D^-] < \infty$ and
   $\mathrm E[D] = \mathrm E[D^+] - \mathrm E[D^-]$ is defined in $(-\infty, +\infty]$. Let
   $\varepsilon = \min(\delta, f_2) > 0$ and $J = \{y \in I : |y| < \varepsilon\}$. Every $y \in J$ has $y < f_2$, so
   $D(y) = (f_1 - f_2)/|y|$ there, and, as in step 2 of section 2,
   $$\mathrm E[D^+] \ge \int_J \frac{f_1 - f_2}{|y|}\,p(y)\,dy \ge \kappa\,(f_1 - f_2) \int_0^{\varepsilon} \frac{dy}{y} = \infty.$$
   So $\mathrm E[D] = +\infty$.

3. $\mathrm{MAPE}_n(f_1) - \mathrm{MAPE}_n(f_2) = \frac{100}{n}\sum_{t=1}^n D(Y_t)$, defined with probability one. For $K > 0$
   let $D_K = \min(D, K)$. It is bounded below by $-(f_1 - f_2)/f_1$ and above by $K$, so the strong law of large numbers gives
   $\frac1n \sum_t D_K(Y_t) \to \mathrm E[D_K]$ with probability one, and $\frac1n \sum_t D(Y_t) \ge \frac1n \sum_t D_K(Y_t)$.
   Over the countably many $K = 1, 2, \dots$ at once, with probability one,
   $\liminf_n \frac1n \sum_t D(Y_t) \ge \mathrm E[D_K]$ for every $K$. By monotone convergence,
   $\mathrm E[D_K] = \mathrm E[\min(D^+, K)] - \mathrm E[D^-] \to \infty$ as $K \to \infty$. So
   $\frac1n \sum_t D(Y_t) \to +\infty$ with probability one, which implies convergence in probability, and
   $P\big(\sum_t D(Y_t) > 0\big) \to 1$. $\square$

### Remarks

- Both forecasts have infinite expected MAPE (section 1, Statement 2), so the order between them is not a comparison of expected
  values; it is the sign of $\mathrm E[D]$, and, by 3, what long test sets do.
- The ranking is a strict order on the positive forecasts: the smaller always wins, so no positive forecast is
  preferred to every other, and the order points to the forecast 0, the minimiser of section 1, Statement 3.
- Only the outcomes next to 0 make $\mathrm E[D]$ infinite. Long test sets reach them slowly where the density at 0 is
  small: the convergence in 3 can need very many outcomes, and before that a test set behaves as on positive outcomes.

## 5. The minimisers of MAPE on a test set (H3 of PL8)

### Statement

Let $y_1, \dots, y_n$ be nonzero outcomes of either sign, $w_t = 1/|y_t|$ and $W = \sum_t w_t$. The MAPE of a forecast $f$,

$$\mathrm{MAPE}(f) = \frac{100}{n} \sum_{t=1}^n \frac{|y_t - f|}{|y_t|} = \frac{100}{n} \sum_{t=1}^n w_t\,|y_t - f|,$$

is a convex, piecewise linear function of $f$, and $f$ minimises it if and only if

$$\sum_{t:\,y_t < f} w_t \le \frac W2 \quad\text{and}\quad \sum_{t:\,y_t > f} w_t \le \frac W2,$$

that is, if $f$ is a median of the outcomes weighted by $1/|y_t|$. Such an $f$ exists; the minimisers form a single
outcome or a closed interval between two outcomes.

### Proof

Each term $w_t |y_t - f|$ is convex and piecewise linear in $f$, with slope $-w_t$ for $f < y_t$ and $+w_t$ for
$f > y_t$, so the sum is convex and piecewise linear, with corners at the outcomes. Its right and left derivatives at
$f$ are $\frac{100}{n}$ times

$$\sum_{y_t \le f} w_t - \sum_{y_t > f} w_t = W - 2\sum_{y_t > f} w_t, \qquad \sum_{y_t < f} w_t - \sum_{y_t \ge f} w_t = 2\sum_{y_t < f} w_t - W.$$

A convex function of one variable is minimised at $f$ if and only if its left derivative there is $\le 0$ and its right
derivative is $\ge 0$, which are the two conditions. $\mathrm{MAPE}(f) \to \infty$ as $|f| \to \infty$, so a minimiser
exists; the set of minimisers of a convex function is an interval, closed because the function is continuous, and its
ends are corners of the function, so outcomes. $\square$

### Remarks

- The sign of an outcome enters only through its weight $1/|y_t|$: the statement is the same for positive outcomes,
  negative ones and both. For positive outcomes it is the empirical form of C8 (c) of entrylib:2026.000013 and of
  C32 of entrylib:2026.000008 (the median of order $-1$).
- The forecast 0 scores exactly 100 on every such test set (the third remark of section 3), and is a minimiser only when it is a
  weighted median. An outcome next to 0 carries a large weight and pulls the weighted median towards it; that is how
  section 4 acts on long test sets.

## 6. The weighted median for symmetric outcomes with a small coefficient of variation (H4 of PL8)

### Statement

Let $Y = \mu(1 + cZ)$ with $\mu > 0$ and $c > 0$, where $Z$ has mean 0, variance 1 and a density $h$ that is symmetric
about 0, continuous at 0, and $h(0) > 0$. Fix $\delta \in (0, 1)$. Let $m_c$ be a median, weighted by $1/y$, of the law
of $Y$ restricted to $Y > \delta\mu$: a value $m$ with

$$\mathrm E\!\left[\frac{\mathbf 1\{\delta\mu < Y < m\}}{Y}\right] = \frac12\,\mathrm E\!\left[\frac{\mathbf 1\{Y > \delta\mu\}}{Y}\right].$$

Then, whichever such value is taken,

$$\frac{m_c}{\mu} = 1 - c^2\,\frac{\mathrm E|Z|}{2h(0)} + o(c^2), \qquad c \to 0.$$

### Proof

Write $m = \mu(1 + ct)$ and $a = (1 - \delta)/c$, so that $Y > \delta\mu$ is $Z > -a$, and on it $1 + cZ > \delta$.
Divided by $1/\mu$, the defining equation is $G(t) = \frac12 G(\infty)$, with
$G(t) = \mathrm E\big[\mathbf 1\{-a < Z < t\}/(1 + cZ)\big]$. $G$ is continuous and non-decreasing, and $G(\infty)$ is
finite since $1/(1 + cZ) < 1/\delta$ on $Z > -a$, so solutions exist. For $z > -a$,

$$\frac{1}{1 + cz} = 1 - cz + c^2 R(z), \qquad R(z) = \frac{z^2}{1 + cz}, \qquad 0 \le R(z) \le \frac{z^2}{\delta}.$$

Let $H$ be the distribution function of $Z$, $\tau = P(Z \le -a)$ and $\eta_c = \mathrm E[Z^2;\ |Z| \ge a]$, which tends
to 0 as $c \to 0$ because $a \to \infty$ and $\mathrm E[Z^2] = 1$. By Chebyshev's and Markov's inequalities,
$\tau \le \eta_c/a^2 = O(c^2 \eta_c) = o(c^2)$ and $\mathrm E[|Z|;\ Z \le -a] \le \eta_c/a = o(c)$.

Substituting the expansion, $G(t) - \frac12 G(\infty) = T_1 - c\,T_2 + c^2 T_3$ with

$$T_1 = P(-a < Z < t) - \tfrac12 P(Z > -a) = H(t) - \tfrac12 - \tfrac12\tau,$$
$$T_2 = \mathrm E[Z;\ -a < Z < t] - \tfrac12\mathrm E[Z;\ Z > -a], \qquad T_3 = \mathrm E[R(Z);\ -a < Z < t] - \tfrac12\mathrm E[R(Z);\ Z > -a].$$

(i) The solutions $t_c$ tend to 0. $|T_2| \le 2\,\mathrm E|Z| \le 2$ and $|T_3| \le 2/\delta$, so at a solution
$H(t_c) - \frac12 = \frac12\tau + c\,T_2 - c^2 T_3 = O(c)$. $h$ is continuous at 0 with $h(0) > 0$, so it is positive
on a neighbourhood of 0, and $H(\eta) - \frac12 > 0 > H(-\eta) - \frac12$ for every $\eta > 0$. As $H$ is
non-decreasing, $|t_c| \ge \eta$ would keep $|H(t_c) - \frac12|$ above a positive constant, which $O(c)$ cannot match
for small $c$. So $t_c \to 0$.

(ii) The terms along $t = t_c \to 0$.
- $T_1$: by symmetry $H(0) = \frac12$, and $H(t) - \frac12 = \int_0^t h(z)\,dz = h(0)\,t + o(t)$ by continuity of
  $h$ at 0 alone (no derivative of $h$ is used). So $T_1 = h(0)\,t + o(t) + o(c^2)$.
- $T_2$: $\mathrm E[Z;\ Z < 0] = -\frac12\mathrm E|Z|$ by symmetry, and $|\int_0^t z\,h(z)\,dz| \le \frac12 t^2 \sup_{|z| \le |t|} h(z) = O(t^2)$,
  since $h$ is bounded near 0. With $\mathrm E[Z] = 0$, $\mathrm E[Z;\ Z > -a] = -\mathrm E[Z;\ Z \le -a] = o(c)$, and
  $\mathrm E[Z;\ -a < Z < t] = -\frac12\mathrm E|Z| + O(t^2) + o(c)$. So $T_2 = -\frac12\mathrm E|Z| + O(t^2) + o(c)$.
- $T_3 = \frac12\big(\mathrm E[R(Z);\ -a < Z < t] - \mathrm E[R(Z);\ Z \ge t]\big)$. As $c \to 0$ and $t \to 0$,
  $R(z)\mathbf 1\{-a < z < t\} \to z^2\mathbf 1\{z < 0\}$ and $R(z)\mathbf 1\{z \ge t\} \to z^2\mathbf 1\{z > 0\}$ for
  every $z \ne 0$, both dominated by $z^2/\delta$, so by dominated convergence the two expectations tend to
  $\mathrm E[Z^2;\ Z < 0] = \mathrm E[Z^2;\ Z > 0] = \frac12$, and $T_3 \to 0$.

(iii) The equation $T_1 - c\,T_2 + c^2 T_3 = 0$ at $t = t_c$ is therefore

$$h(0)\,t_c + o(t_c) + \tfrac12 c\,\mathrm E|Z| + O(c\,t_c^2) + o(c^2) = 0.$$

Since $t_c \to 0$, $o(t_c) + O(c\,t_c^2) = o(t_c)$, so $t_c\,(h(0) + o(1)) = -\frac12 c\,\mathrm E|Z| + o(c^2)$, which gives
$t_c = O(c)$ and then $t_c = -c\,\mathrm E|Z|/(2h(0)) + o(c)$. Hence
$m_c/\mu = 1 + c\,t_c = 1 - c^2\,\mathrm E|Z|/(2h(0)) + o(c^2)$. $\square$

### Remarks

- The cut-off is needed. The density of $Y$ at 0 is $h(1/c)/(\mu c)$; where $h$ is continuous and positive at $1/c$
  (every $c$ for the normal, Laplace and logistic shapes), it is bounded below next to 0, and then $\mathrm E[\mathbf 1\{Y > 0\}/Y] = \infty$: the positive outcomes have no weighted median, and over all outcomes
  the forecast 0 is MAPE's target (section 1, Statement 3). The cut-off's choice changes $m_c$ only through $\tau$ and the tail terms,
  which are $o(c^2)$; for the normal, Laplace and logistic shapes they are exponentially small in $1/c$, but at larger
  $c$ they are not, and $m_c$ then depends on $\delta$.
- What $m_c$ describes. A test set drawn from $Y$ restricted to $Y > \delta\mu$ is minimised by its weighted medians
  (section 5). Its weighted distribution function $\sum_t w_t\mathbf 1\{y_t \le x\}/\sum_t w_t$ converges at every $x$
  with probability one, by the strong law of large numbers (the weights are below $1/(\delta\mu)$), so where the
  population's weighted distribution function crosses $\frac12$ strictly at $m_c$, the test set's minimisers converge to
  $m_c$. A test set of $n$ outcomes of $Y$ itself has no outcome at or below $\delta\mu$ with probability $(1 - \tau)^n$;
  for the normal with $c = 0.1$ and $\delta = 0.5$, $\tau = \Phi(-5) \approx 2.9 \times 10^{-7}$.
- The constant $\mathrm E|Z|/(2h(0))$: normal, $\sqrt{2/\pi}\big/\big(2/\sqrt{2\pi}\big) = 1$; Laplace with scale $b = 1/\sqrt2$,
  $b\big/\big(2 \cdot \frac{1}{2b}\big) = b^2 = 1/2$; uniform on $(-\sqrt3, \sqrt3)$,
  $\frac{\sqrt3}{2}\big/\frac{1}{\sqrt3} = 3/2$; logistic with scale $s = \sqrt3/\pi$, $2s\ln2\big/\frac{1}{2s} = 4s^2\ln 2 = 12\ln2/\pi^2 \approx 0.843$.
- The uniform exactly. For $Z$ uniform on $(-\sqrt3, \sqrt3)$ and $c < (1 - \delta)/\sqrt3$, $Y$ is uniform on
  $[L, U] = [\mu(1 - \sqrt3 c), \mu(1 + \sqrt3 c)]$ with no mass below the cut-off, and $\int_L^m dy/y = \int_m^U dy/y$
  gives $m_c = \sqrt{LU} = \mu\sqrt{1 - 3c^2}$, whose expansion is $\mu(1 - \frac32 c^2 + O(c^4))$.
- The order of the remainder. Under the stated conditions only $o(c^2)$ is proved. If $h$ is also Lipschitz next to 0
  and $\mathrm E|Z|^3 < \infty$ (the normal, Laplace, logistic and uniform shapes), the same steps give $O(c^3)$:
  then $T_1 = h(0)t + O(t^2)$, $\tau = O(c^3)$, $\mathrm E[|Z|;\ Z \le -a] = O(c^2)$ and, pairing $z$ with $-z$,
  $T_3 = O(c) + O(t)$, so $t_c = -c\,\mathrm E|Z|/(2h(0)) + O(c^2)$.
