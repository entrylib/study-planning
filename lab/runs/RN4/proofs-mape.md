# What forecast minimises MAPE: proofs

Proofs of the hypotheses H1 to H5 of the study mape-target (plans PL1 to PL3). Sections 2 to 5 carry over the proofs
first written and checked in the record of the study measure-rankings (`claimset-code/measure-rankings/proofs-mape.md`
at commit f70d5a2), with the conditions of H2 and H3 widened and the minor points of their independent check corrected;
section 1 is new. The wording points raised by the independent check of this file (AC3, checks CK1 to CK5 of the study's
record, on commit 9995c66) are corrected here; no statement or step of a proof changed.

## 0. Setting

An outcome $Y$ is a real random variable with $P(Y = 0) = 0$, and a forecast $f$ is a real number. The MAPE term
$|Y - f|/|Y|$ is then defined with probability one and non-negative, and the expected MAPE

$$M(f) = 100\,\mathrm E\!\left[\frac{|Y - f|}{|Y|}\right]$$

exists in $[0, \infty]$. Write $w = \mathrm E[1/|Y|] \in (0, \infty]$ and, for a set $A$, $W(A) = \mathrm E[\mathbf 1\{Y \in A\}/|Y|]$.
Sections 1 and 2 split every such outcome into two cases, $w < \infty$ and $w = \infty$.

## 1. The weighted median (H1)

### Statement

Let $w < \infty$. Then $M(f) < \infty$ for every $f$, $M$ is convex, and $f$ minimises $M$ if and only if

$$W\big((-\infty, f)\big) \le \frac w2 \quad\text{and}\quad W\big((f, \infty)\big) \le \frac w2,$$

that is, if $f$ is a median of $Y$ weighted by $1/|y|$. Such an $f$ exists, and the minimisers form a closed bounded
interval, often a single point.

### Proof

1. Finite. $|y - f| \le |y| + |f|$, so $|y - f|/|y| \le 1 + |f|/|y|$ and $M(f) \le 100\,(1 + |f|\,w) < \infty$.

2. Convex. For each $y \ne 0$, $f \mapsto |y - f|/|y|$ is convex, and an expectation of convex functions is convex.

3. One-sided derivatives. For $h > 0$, $(|y - f - h| - |y - f|)/h$ equals $+1$ when $y \le f$ and tends to $-1$ when
   $y > f$ (it is $-1$ once $h \le y - f$); its absolute value is at most 1. Divided by $|y|$, it is bounded by $1/|y|$,
   which is integrable, so by dominated convergence the right derivative of $M$ at $f$ is
   $$M'_+(f) = 100\,\big(W((-\infty, f]) - W((f, \infty))\big),$$
   and in the same way the left derivative is $M'_-(f) = 100\,\big(W((-\infty, f)) - W([f, \infty))\big)$.

4. Minimisers. A convex function of one variable that is finite everywhere is minimised at $f$ if and only if
   $M'_-(f) \le 0 \le M'_+(f)$: its difference quotients are non-decreasing, so $M(g) \ge M(f)$ for every $g > f$ if
   and only if $M'_+(f) \ge 0$, and for every $g < f$ if and only if $M'_-(f) \le 0$. With $W((-\infty, f)) + W([f, \infty)) = w$, the first is $W((-\infty, f)) \le w/2$; with
   $W((-\infty, f]) + W((f, \infty)) = w$, the second is $W((f, \infty)) \le w/2$.

5. Existence. $|y - f| \ge |f| - |y|$, so $M(f) \ge 100\,(|f|\,w - 1) \to \infty$ as $|f| \to \infty$. A finite convex
   function is continuous, so $M$ attains its minimum, and its set of minimisers is a closed bounded interval. $\square$

### Remarks

- Positive outcomes. When $Y > 0$, every weighted median is positive, and the weighted law is the law of $Y$ reweighted by
  $1/y$. For a lognormal $Y$ with $\ln Y \sim N(\mu, \sigma^2)$, the density times $1/y$ is proportional to the density of
  $N(\mu - \sigma^2, \sigma^2)$ in $\ln y$, so the weighted median is $e^{\mu - \sigma^2}$, below the median $e^\mu$. For a
  gamma $Y$ with shape $k > 1$ and scale $\theta$, $y^{k-1}e^{-y/\theta}/y = y^{k-2}e^{-y/\theta}$, so the weighted median
  is the median of a gamma with shape $k - 1$ and scale $\theta$; for $k \le 1$, $w = \infty$ and section 2 applies.
- Outcomes of both signs. A negative outcome weighs $1/|y|$ like a positive one; the target is wherever half of the weight
  lies on each side, and may be negative.
- The target need not be a single positive value. It is an interval when the weight below some interval and the weight
  above it are each exactly $w/2$: for $Y = \pm 1$ with probability $\frac12$ each, every $f \in [-1, 1]$ is a weighted
  median. It contains the forecast 0 when neither side of 0 carries more than $w/2$.
- An outcome equal to zero with positive probability makes the MAPE term infinite with that probability, for every
  forecast: no forecast is preferred. This is outside the setting of section 0.

## 2. The forecast 0 where $\mathrm E[1/|Y|] = \infty$ (H2)

### Statement

Let $w = \infty$. Then $M(0) = 100$, $M(f) = \infty$ for every $f \ne 0$, and the forecast 0 is the unique minimiser
of $M$.

### Proof

1. For $Y \ne 0$, $|Y - 0|/|Y| = 1$, so $M(0) = 100$.

2. Take $f \ne 0$ and $\varepsilon = |f|/2$. On $\{|Y| \ge \varepsilon\}$, $1/|Y| \le 1/\varepsilon$, so
   $W(\{|y| \ge \varepsilon\}) \le 1/\varepsilon$ and $W(\{|y| < \varepsilon\}) = w - W(\{|y| \ge \varepsilon\}) = \infty$.
   For $0 < |y| < \varepsilon$, $|y - f| \ge |f| - |y| > |f|/2$, so $|y - f|/|y| > |f|/(2|y|)$. The term is
   non-negative, so
   $$M(f) \ge 100\,\mathrm E\!\left[\frac{|Y - f|}{|Y|};\ |Y| < \varepsilon\right] \ge 50\,|f|\,W(\{|y| < \varepsilon\}) = \infty.$$

3. By 1 and 2, $M(0) = 100 < \infty = M(f)$ for every $f \ne 0$. $\square$

### Remarks

- When $w = \infty$. Only the outcomes next to 0 can make $w$ infinite, since $1/|Y| \le 1/\varepsilon$ wherever $|Y| \ge \varepsilon$. It holds
  wherever $Y$ has a density $p \ge \kappa > 0$ on $(0, \delta)$ or $(-\delta, 0)$, since then
  $w \ge \kappa\int_0^\delta dy/y = \infty$: so for every normal, Laplace and logistic outcome, and every uniform outcome
  whose support reaches 0. A density need not be bounded below: with $p(y) = C/(1 + \ln(1/y))$ on $(0, 1)$, the density
  falls to 0 at 0, yet $w = C\int_0^\infty du/(1 + u) = \infty$ (substituting $u = \ln(1/y)$). A density that falls to 0
  fast enough, such as $p(y) = 2y$ on $(0, 1)$, gives $w < \infty$, and section 1 applies.
- Where $Y$ has a continuous distribution function $F$ that is strictly increasing at 0, the forecast 0 is the quantile
  of $Y$ at level $F(0) = P(Y \le 0)$. Where $F$ is flat to the left of 0, as for the uniform on $[0, 200]$ ($F(0) = 0$),
  this sentence does not apply as written: there 0 is the lower end of the support.
- On a finite test set with no outcome equal to zero, the forecast 0 scores MAPE exactly 100, whatever the outcomes; on
  a test set the minimisers are those of section 4, and section 3 says how long test sets move towards 0.

## 3. Of two positive forecasts, MAPE prefers the smaller (H3)

### Statement

Let $w = \infty$, let $0 < f_2 < f_1$ be two forecasts, and for $y \ne 0$ let

$$D(y) = \frac{|y - f_1| - |y - f_2|}{|y|},$$

the difference of their MAPE terms (divided by 100).

1. $D(y) \ge -(f_1 - f_2)/f_1$ for every $y \ne 0$, with equality at $y = f_1$.
2. $\mathrm E[D(Y)] = +\infty$.
3. If $Y_1, Y_2, \dots$ are independent copies of $Y$, and $\mathrm{MAPE}_n(f)$ is the MAPE of $f$ on the test set
   $Y_1, \dots, Y_n$ (defined with probability one, as no outcome is zero with probability one), then
   $\mathrm{MAPE}_n(f_1) - \mathrm{MAPE}_n(f_2) \to +\infty$ with probability one, so
   $P(\mathrm{MAPE}_n(f_2) < \mathrm{MAPE}_n(f_1)) \to 1$ as $n \to \infty$.

### Proof

1. Split by the position of $y$.
   - $y < f_2$, $y \ne 0$: both $y - f_1$ and $y - f_2$ are negative, so $|y - f_1| - |y - f_2| = f_1 - f_2$ and
     $D(y) = (f_1 - f_2)/|y| > 0$. This range holds the outcomes of both signs next to 0.
   - $f_2 \le y \le f_1$: $D(y) = \big((f_1 - y) - (y - f_2)\big)/y = (f_1 + f_2)/y - 2$, which decreases in $y$ and so
     lies between $(f_2 - f_1)/f_1$, at $y = f_1$, and $(f_1 - f_2)/f_2$, at $y = f_2$.
   - $y > f_1$: $D(y) = \big((y - f_1) - (y - f_2)\big)/y = -(f_1 - f_2)/y$, in $\big(-(f_1 - f_2)/f_1, 0\big)$.

   In every range $D(y) \ge -(f_1 - f_2)/f_1$, with equality at $y = f_1$.

2. By 1, the negative part $D^- = \max(-D, 0)$ is at most $(f_1 - f_2)/f_1$, so $\mathrm E[D^-] < \infty$ and
   $\mathrm E[D] = \mathrm E[D^+] - \mathrm E[D^-]$ is defined in $(-\infty, +\infty]$. Every $y$ with $0 < |y| < f_2$
   has $y < f_2$, so $D(y) = (f_1 - f_2)/|y|$ there, and, as in step 2 of section 2 with $\varepsilon = f_2$,
   $$\mathrm E[D^+] \ge (f_1 - f_2)\,W(\{|y| < f_2\}) = \infty.$$
   So $\mathrm E[D] = +\infty$.

3. $\mathrm{MAPE}_n(f_1) - \mathrm{MAPE}_n(f_2) = \frac{100}{n}\sum_{t=1}^n D(Y_t)$. For $K > 0$ let $D_K = \min(D, K)$.
   It is bounded below by $-(f_1 - f_2)/f_1$ and above by $K$, so the strong law of large numbers gives
   $\frac1n \sum_t D_K(Y_t) \to \mathrm E[D_K]$ with probability one, and $\frac1n \sum_t D(Y_t) \ge \frac1n \sum_t D_K(Y_t)$.
   Over the countably many $K = 1, 2, \dots$ at once, with probability one,
   $\liminf_n \frac1n \sum_t D(Y_t) \ge \mathrm E[D_K]$ for every $K$. By monotone convergence,
   $\mathrm E[D_K] = \mathrm E[\min(D^+, K)] - \mathrm E[D^-] \to \infty$ as $K \to \infty$. So
   $\frac1n \sum_t D(Y_t) \to +\infty$ with probability one, which implies convergence in probability, and
   $P\big(\sum_t D(Y_t) > 0\big) \to 1$. $\square$

### Remarks

- Both forecasts have infinite expected MAPE (section 2), so the order between them is not a comparison of expected
  values; it is the sign of $\mathrm E[D]$, and, by 3, what long test sets do.
- The ranking is a strict order on the positive forecasts: the smaller always wins, so no positive forecast is
  preferred to every other, and the order points to the forecast 0, the minimiser of section 2. By symmetry, the
  larger of two negative forecasts wins in the same way.
- Only the outcomes next to 0 make $\mathrm E[D]$ infinite, and long test sets reach them slowly where they are rare.
  How long a test set must be is not part of the statement; the numerical checks show it for some cases.

## 4. The minimisers of MAPE on a test set (H4)

### Statement

Let $y_1, \dots, y_n$ be nonzero outcomes of either sign, $w_t = 1/|y_t|$ and $W = \sum_t w_t$. The MAPE of a forecast $f$,

$$\mathrm{MAPE}(f) = \frac{100}{n} \sum_{t=1}^n \frac{|y_t - f|}{|y_t|} = \frac{100}{n} \sum_{t=1}^n w_t\,|y_t - f|,$$

is a convex, piecewise linear function of $f$, and $f$ minimises it if and only if (with strict inequalities under the
sums: an outcome equal to $f$ counts on neither side)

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
exists; the set of minimisers of a continuous convex function is a closed interval. Its ends are outcomes: between two
consecutive corners the function is linear, so if it is minimised at an inner point of such a piece its slope there is
0 and the whole piece, up to the corners at both ends, is minimising. $\square$

### Remarks

- This is section 1 applied to the distribution that puts mass $1/n$ on each outcome: for it, $M(f) = \mathrm{MAPE}(f)$
  and $w = W/n < \infty$.
- The sign of an outcome enters only through its weight $1/|y_t|$: the statement is the same for positive outcomes,
  negative ones and both.
- The forecast 0 scores exactly 100 on every such test set (section 2), and is a minimiser only when it is a weighted
  median. An outcome next to 0 carries a large weight and pulls the weighted median towards it, so long test sets of
  outcomes with $w = \infty$ move their minimisers towards 0. In brief: for every $\varepsilon > 0$, the average weight
  of the outcomes in $(-\varepsilon, \varepsilon)$ tends to infinity with probability one (by the truncation argument of
  section 3, as $\mathrm E[1/|Y|;\ |Y| < \varepsilon] = \infty$), while that of the others stays below
  $1/\varepsilon$; so eventually more than half of the weight lies in $(-\varepsilon, \varepsilon)$, and the minimisers lie in
  $[-\varepsilon, \varepsilon]$. This is not part of H4.

## 5. The weighted median for symmetric outcomes with a small coefficient of variation (H5)

### Statement

Let $Y = \mu(1 + cZ)$ with $\mu > 0$ and $c > 0$, where $Z$ has mean 0, variance 1 and a density $h$ that is symmetric
about 0, continuous at 0, and $h(0) > 0$. Fix $\delta \in (0, 1)$. Let $m_c$ be a median, weighted by $1/y$, of the law
of $Y$ restricted to $Y > \delta\mu$: a value $m$ with

$$\mathrm E\!\left[\frac{\mathbf 1\{\delta\mu < Y < m\}}{Y}\right] = \frac12\,\mathrm E\!\left[\frac{\mathbf 1\{Y > \delta\mu\}}{Y}\right].$$

Then, whichever such value is taken,

$$\frac{m_c}{\mu} = 1 - c^2\,\frac{\mathrm E|Z|}{2h(0)} + o(c^2), \qquad c \to 0,$$

and for small $c$ the value is unique.

### Proof

Write $m = \mu(1 + ct)$ and $a = (1 - \delta)/c$, so that $Y > \delta\mu$ is $Z > -a$, and on it $1 + cZ > \delta$.
Multiplied by $\mu$, the defining equation is $G(t) = \frac12 G(\infty)$, with
$G(t) = \mathrm E\big[\mathbf 1\{-a < Z < t\}/(1 + cZ)\big]$. $G$ is continuous and non-decreasing, and $G(\infty)$ is
finite since $1/(1 + cZ) < 1/\delta$ on $Z > -a$, so solutions exist; $G(t) = 0$ for $t \le -a$, so every solution has
$t > -a$. For $z > -a$,

$$\frac{1}{1 + cz} = 1 - cz + c^2 R(z), \qquad R(z) = \frac{z^2}{1 + cz}, \qquad 0 \le R(z) \le \frac{z^2}{\delta}.$$

Let $H$ be the distribution function of $Z$, $\tau = P(Z \le -a)$ and $\eta_c = \mathrm E[Z^2;\ |Z| \ge a]$, which tends
to 0 as $c \to 0$ because $a \to \infty$ and $\mathrm E[Z^2] = 1$. By Chebyshev's and Markov's inequalities,
$\tau \le \eta_c/a^2 = O(c^2 \eta_c) = o(c^2)$ and $\mathrm E[|Z|;\ Z \le -a] \le \eta_c/a = o(c)$.

Substituting the expansion, for $t > -a$, $G(t) - \frac12 G(\infty) = T_1 - c\,T_2 + c^2 T_3$ with

$$T_1 = P(-a < Z < t) - \tfrac12 P(Z > -a) = H(t) - \tfrac12 - \tfrac12\tau,$$
$$T_2 = \mathrm E[Z;\ -a < Z < t] - \tfrac12\mathrm E[Z;\ Z > -a], \qquad T_3 = \mathrm E[R(Z);\ -a < Z < t] - \tfrac12\mathrm E[R(Z);\ Z > -a].$$

(i) The solutions $t_c$ tend to 0. $|T_2| \le \frac32\,\mathrm E|Z| \le \frac32$ and $|T_3| \le 2/\delta$, so at a solution
$H(t_c) - \frac12 = \frac12\tau + c\,T_2 - c^2 T_3 = O(c)$. $h$ is continuous at 0 with $h(0) > 0$, so it is positive
on a neighbourhood $(-\eta_0, \eta_0)$ of 0, and $H(\eta) - \frac12 > 0 > H(-\eta) - \frac12$ for every $\eta > 0$. As $H$
is non-decreasing, $|t_c| \ge \eta$ would keep $|H(t_c) - \frac12|$ above a positive constant, which $O(c)$ cannot match
for small $c$. So $t_c \to 0$, and the $o(\cdot)$ terms below hold whichever solution is taken.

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
$m_c/\mu = 1 + c\,t_c = 1 - c^2\,\mathrm E|Z|/(2h(0)) + o(c^2)$.

(iv) Uniqueness. Once $|t_c| < \eta_0$ for every solution, which holds for small $c$ by (i), $G$ is strictly increasing
on $(-\eta_0, \eta_0)$, where $h > 0$, so the equation has one solution there and so one in all. $\square$

### Remarks

- The cut-off is needed. The density of $Y$ at 0 is $h(1/c)/(\mu c)$; where $h$ is continuous and positive at $1/c$
  (every $c$ for the normal, Laplace and logistic shapes), it is bounded below next to 0, so $\mathrm E[1/|Y|] = \infty$:
  the positive outcomes have no weighted median, and over all outcomes the forecast 0 is MAPE's target (section 2). The
  cut-off's choice changes $m_c$ only through $\tau$ and the tail terms, which are $o(c^2)$; for the normal, Laplace and
  logistic shapes they are exponentially small in $1/c$, but at larger $c$ they are not, and $m_c$ then depends on
  $\delta$.
- Uniqueness. "The" weighted median in H5, and "the limit" of the test sets' minimisers, rest on (iv), which gives one
  value for small $c$ only. At larger $c$ a density $h$ with a gap can make the weighted median an interval; H5 is an
  asymptotic statement and claims nothing there.
- How small. With a high cut-off the asymptotic regime sets in late: for the normal with $\delta = 0.7$ and $c = 0.2$,
  $(1 - m_c/\mu)/c^2 \approx 0.40$, against its limit 1 (with $\delta = 0.5$ it is 0.99).
- What $m_c$ describes. By section 1, $m_c$ is the MAPE target of the law of $Y$ restricted to $Y > \delta\mu$. A test set
  drawn from that law is minimised by its weighted medians (section 4). Its weighted distribution function
  $\sum_t w_t\mathbf 1\{y_t \le x\}/\sum_t w_t$ converges at every $x$ with probability one, by the strong law of large
  numbers (the weights are below $1/(\delta\mu)$), and the population's crosses $\frac12$ strictly at $m_c$ for small
  $c$ (by (iv)), so the test set's minimisers converge to $m_c$. A test set of $n$ outcomes of $Y$ itself has no outcome
  at or below $\delta\mu$ with probability $(1 - \tau)^n$; for the normal with $c = 0.1$ and $\delta = 0.5$,
  $\tau = \Phi(-5) \approx 2.9 \times 10^{-7}$.
- The constant $\mathrm E|Z|/(2h(0))$: normal, $\sqrt{2/\pi}\big/\big(2/\sqrt{2\pi}\big) = 1$; Laplace with scale $b = 1/\sqrt2$,
  $b\big/\big(2 \cdot \frac{1}{2b}\big) = b^2 = 1/2$; uniform on $(-\sqrt3, \sqrt3)$,
  $\frac{\sqrt3}{2}\big/\frac{1}{\sqrt3} = 3/2$; logistic with scale $s = \sqrt3/\pi$, $2s\ln2\big/\frac{1}{2s} = 4s^2\ln 2 = 12\ln2/\pi^2 \approx 0.843$.
- The uniform exactly. For $Z$ uniform on $(-\sqrt3, \sqrt3)$ and $c < (1 - \delta)/\sqrt3$, $Y$ is uniform on
  $[L, U] = [\mu(1 - \sqrt3 c), \mu(1 + \sqrt3 c)]$ with no mass below the cut-off, and $\int_L^m dy/y = \int_m^U dy/y$
  gives $m_c = \sqrt{LU} = \mu\sqrt{1 - 3c^2}$, whose expansion is $\mu(1 - \frac32 c^2 + O(c^4))$.
- The order of the remainder. Under the stated conditions only $o(c^2)$ is proved. If $h$ is also Lipschitz next to 0
  (the normal, Laplace, logistic and uniform shapes), the same steps give $O(c^3)$: then $T_1 = h(0)t + O(t^2)$ with
  $t = O(c)$, while the other error terms of the equation in (iii) are $o(c^2)$, so $t_c = -c\,\mathrm E|Z|/(2h(0)) + O(c^2)$.
  For smoother shapes the remainder can be smaller; the numerical checks estimate its order.
