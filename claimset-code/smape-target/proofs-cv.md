# Proofs of the two results on actuals at or below zero and on the coefficient of variation

Draft for the study smape-target (record on the branch `claimset/smape-target`), to be merged into `proofs.md` as two
new sections once checked. Notation as in `proofs.md`: the sMAPE term of an actual $y$ and a forecast $f$ is
$s(y,f) = \frac{|y-f|}{|y|+|f|}$ (with $s = 0$ where $y = f = 0$), between 0 and 1; expected sMAPE is
$200\,\mathrm E[s(Y,f)]$; the weight of a positive actual at a positive forecast is $w(y,f) = \frac{y}{(y+f)^2}$.

## H56. Actuals at or below zero exert no pull

**Statement.** Let $Y$ have any distribution. For every forecast $f > 0$,
$$\mathrm E[s(Y,f)] = P(Y \le 0) + \mathrm E[s(Y,f)\,\mathbf 1\{Y > 0\}].$$
So among positive forecasts, those with the lowest expected sMAPE are those that minimise
$\mathrm E[s(Y,f)\,\mathbf 1\{Y > 0\}]$, and, when $P(Y > 0) > 0$, these are the positive forecasts with the lowest
expected sMAPE under the distribution of $Y$ given $Y > 0$.

**Proof.** Let $f > 0$ and $y \le 0$. Then $|y - f| = f - y = f + |y| = |y| + |f|$ and $|y| + |f| \ge f > 0$, so
$s(y,f) = 1$ (this is C7's case of an actual of the opposite sign, or zero). Splitting the expectation on $\{Y \le 0\}$
and $\{Y > 0\}$ gives the identity. The first term does not depend on $f$, so the two functions of $f$ have the same
minimisers over $f > 0$. When $P(Y > 0) > 0$,
$\mathrm E[s(Y,f)\,\mathbf 1\{Y > 0\}] = P(Y > 0)\,\mathrm E[s(Y,f) \mid Y > 0]$, a positive multiple of the expected
term under $Y$ given $Y > 0$, which again has the same minimisers. $\square$

## H55. The target of $Y = \mu(1 + cZ)$ is $\mu$ times a function of the shape and the coefficient of variation

**Statement.** Let $Y = \mu(1 + cZ)$ with $\mu > 0$ and $c > 0$, where $Z$ has mean 0, standard deviation 1 and a
density $h$; so $\mu$ is the mean of $Y$ and $c$ its coefficient of variation. For $t > 0$ let
$$G(t) = \int_{-1/c}^{\infty} h(z)\,\operatorname{sign}(1 + cz - t)\,\frac{1 + cz}{(1 + cz + t)^2}\,dz .$$
(a) Over $f > 0$, the expected sMAPE of $f = \mu t$ is a function of $t$, $h$ and $c$ alone, not of $\mu$. It attains
its lowest value over $f > 0$, and that value is below the expected sMAPE of the forecast 0. So the positive forecasts
with the lowest expected sMAPE are $\mu t^*$, where the set of $t^*$ depends on $h$ and $c$ only.
(b) Every such $t^*$ satisfies $G(t^*) = 0$.
(c) $G$ may have other roots, at the other local minima and the local maxima of expected sMAPE.

**Proof.** (a) $s$ is homogeneous of degree 0: for $\lambda > 0$, $s(\lambda y, \lambda f) = s(y, f)$. With
$\lambda = 1/\mu$, $s(Y, \mu t) = s(1 + cZ, t)$, whose distribution is fixed by $h$, $c$ and $t$. Write
$S(t) = \mathrm E[s(1 + cZ, t)]$. $Z$ has a density, so $P(Y = 0) = 0$; and $P(Y > 0) = P(Z > -1/c) > 0$, since otherwise
$Z \le -1/c$ almost surely and its mean would be negative. For $t > 0$: $s(y, t) \to 1$ as $t \to 0^+$ for each $y \ne 0$, and
$s(y, t) \to 1$ as $t \to \infty$ for each $y$; $0 \le s \le 1$, so by dominated convergence $S(t) \to 1$ at both ends.
$S$ is continuous on $(0, \infty)$ (each $s(y, \cdot)$ is continuous, bounded by 1). For $t > 0$ and $y > 0$,
$s(y, t) < 1$, so $S(t) < 1$ for every $t > 0$, because $P(Y > 0) > 0$. A continuous function on $(0, \infty)$ that
tends to 1 at both ends and takes a value below 1 attains its infimum at a point of $(0, \infty)$. The forecast 0 has
$s(y, 0) = 1$ for every $y \ne 0$, so its expected sMAPE is 200, above the minimum.

(b) By H56, $S(t) = P(Y \le 0) + \mathrm E[s(1 + cZ, t)\,\mathbf 1\{1 + cZ > 0\}]$. For $y > 0$ and $t > 0$,
$s(y, t) = \frac{|y - t|}{y + t}$ is differentiable in $t$ except at $t = y$, with
$$\frac{\partial s}{\partial t} = \frac{2y}{(y + t)^2}\ (y < t), \qquad \frac{\partial s}{\partial t} = -\frac{2y}{(y + t)^2}\ (y > t),$$
since for $y > t$, $s = \frac{y - t}{y + t}$ has derivative $\frac{-(y + t) - (y - t)}{(y + t)^2}$, and for $y < t$ the sign
is reversed. In both cases $|\partial s / \partial t| = 2w(y, t) \le \frac{1}{2t}$ (as $(y + t)^2 \ge 4yt$),
bounded uniformly for $t$ in a compact subset of $(0, \infty)$. $s(y, \cdot)$ is Lipschitz, the set
$\{z : 1 + cz = t\}$ is a single point and has probability 0 under the density $h$, so differentiation under the
expectation is justified (dominated convergence applied to the difference quotients) and
$$S'(t) = 2\,\mathrm E\!\left[\frac{Y_1}{(Y_1 + t)^2}\left(\mathbf 1\{0 < Y_1 < t\} - \mathbf 1\{Y_1 > t\}\right)\right] = -2\,G(t),$$
with $Y_1 = 1 + cZ$; writing the expectation as an integral over $z > -1/c$ (where $Y_1 > 0$) with density $h$ gives
$-2G(t)$. At an interior minimiser $t^* > 0$ of the differentiable $S$, $S'(t^*) = 0$, so $G(t^*) = 0$.

(c) The other roots. $S$ is differentiable at every $t > 0$ with $S' = -2G$, so every local minimum and every local
maximum of $S$ over $t > 0$ is a root of $G$; so is every other stationary point, such as a flat inflection. That
roots other than the target occur: take $Y$ of this form whose $\ln Y$ lies in two groups mirrored about $\ln m$, each
with probability $\frac12$ and a density (C6 (e) of entrylib:2026.000013); a median $m$ between the groups is then a
strict local maximum of expected sMAPE, hence a root of $G$ that is not a target. $\square$

**Remarks.** (i) (b) is C4's weighted-median condition, rescaled to $\mu = 1$ and extended to actuals of either sign
by H56: actuals at or below zero do not enter $G$. (ii) The roots of $G$ are the stationary points of $S$ over $t > 0$:
(b) says which of them can be the target, (a) that the lowest-scoring one is. With two separated groups of actuals,
C6 (a) makes expected sMAPE strictly concave in $\ln f$ between them, so no target lies there; a local maximum lies
between them where the weights balance there, as when $p = \frac12$ (C6 (e)). (iii) Whether the
lowest expected sMAPE over all forecasts is attained at a positive one (rather than a negative one) is C11's question;
for $h$ symmetric and decreasing away from 0, C11 says it is. (iv) Nothing here requires $h$ to be symmetric; for the
symmetric shapes of the plan, $\mu$ is also the median, so $t^*$ is the target divided by the median.
