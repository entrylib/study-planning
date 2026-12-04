# The target of MAPE where outcomes reach zero

## Statement

Let $Y$ be a real random variable with $P(Y = 0) = 0$, and for a forecast $f \in \mathbb R$ let

$$M(f) = 100\,\mathrm E\!\left[\frac{|Y - f|}{|Y|}\right],$$

the expected MAPE of $f$, a value in $[0, \infty]$.

1. $M(0) = 100$.
2. Suppose there are $\delta > 0$, $\kappa > 0$ and an interval $I$, either $(0, \delta)$ or $(-\delta, 0)$, on which $Y$ has a density $p$ with $p(y) \ge \kappa$ for every $y \in I$. Then $M(f) = \infty$ for every $f \ne 0$.
3. Under the condition of 2, the forecast 0 is the unique minimiser of $M$.

## Proof

The term $|Y - f| / |Y|$ is defined with probability one, since $P(Y = 0) = 0$, and is non-negative, so its expectation exists in $[0, \infty]$.

1. For $Y \ne 0$, $|Y - 0| / |Y| = 1$. So $M(0) = 100$.

2. Take $f \ne 0$ and let $\varepsilon = \min(\delta, |f|/2) > 0$, and $J = \{y \in I : |y| < \varepsilon\}$, an interval of length $\varepsilon$ with an endpoint at 0. For $y \in J$, $|y - f| \ge |f| - |y| > |f| - |f|/2 = |f|/2$, so
$$\frac{|y - f|}{|y|} > \frac{|f|}{2|y|}.$$
The term is non-negative, so dropping the outcomes outside $J$ can only lower the expectation, and
$$\mathrm E\!\left[\frac{|Y - f|}{|Y|}\right] \ge \int_J \frac{|y - f|}{|y|}\,p(y)\,dy \ge \frac{\kappa\,|f|}{2} \int_0^{\varepsilon} \frac{dy}{y} = \infty,$$
where the last integral is over $|y|$, which runs over $(0, \varepsilon)$ on $J$. So $M(f) = \infty$.

3. By 1 and 2, $M(0) = 100 < \infty = M(f)$ for every $f \ne 0$. $\square$

## Remarks

- The condition of 2 holds wherever $Y$ has a density that is continuous at 0 with $p(0) > 0$, or that has a positive one-sided limit at 0. A density that tends to 0 at 0 need not meet it: with $p(y) = 2y$ on $(0, 1)$, every forecast has a finite expected MAPE. On the symmetric outcomes of a widening spread of PL6 it holds for every normal and Laplace setting and for the uniforms with $a \ge 1$: on $[0, 200]$ ($a = 1$) the density is $1/200$ on $(0, 200)$, and on $[-73.2, 273.2]$ ($a = \sqrt 3$) it is $1/346.4$ on both sides of 0. The uniforms with $a < 1$ put no mass within $100(1 - a)$ of 0, every forecast has a finite expected MAPE there, and the statement does not apply.
- Where $Y$ has a continuous distribution function $F$ that is strictly increasing at 0, the forecast 0 is the quantile of $Y$ at level $F(0) = P(Y \le 0)$. On the uniform on $[0, 200]$, $F(0) = 0$ and 0 is the lower end of the support.
- On a finite test set with no outcome equal to zero, the forecast 0 scores MAPE exactly 100, whatever the outcomes.
