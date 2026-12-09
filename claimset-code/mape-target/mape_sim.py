"""Plans PL4 and PL5 of the study mape-target: the MAPE target and the precision of the test-set MAPE minimiser, by
coefficient of variation.

Every outcome distribution has mean (or location) 100. Three groups of settings (`SETTINGS`):

  positive    lognormal, gamma, Weibull and inverse Gaussian outcomes, labelled by their coefficient of variation (CV);
  symmetric   Y = 100 (1 + c Z) restricted to Y > 50 (cut-off delta = 0.5 of hypothesis H5), Z normal, Laplace, logistic
              or uniform with mean 0 and variance 1, labelled by c;
  zero        outcomes that reach 0, where E[1/|Y|] is infinite and the MAPE target is 0 (H2): Y = 100 (1 + c Z) with no
              cut-off (normal and Laplace Z), and the uniform on (0, 200).

From each distribution (by quadrature, never from a sample):
  - the MAPE target m (the weighted median of H1), against its closed form where H7 gives one (lognormal, gamma), and
    m / 100 on a grid of CV for the figure of target against CV;
  - the large-sample relative variance of H6, V = E[1/Y^2] / (4 p(m)^2), where E[1/Y^2] is finite.
From 10,000 test sets of n outcomes for each n in N_GRID: the test-set MAPE minimiser (H4: the lowest outcome at which
the weight 1/|y| at or below it reaches half of the total), and over test sets:
  - the mean of m_hat / m and n Var(m_hat / m), with intervals at the Bonferroni-corrected 99% level over the cells
    checked at n = 10,000 (PL4's numerical checks of H6 and H7);
  - the relative standard error sd(m_hat) / m, the median and quartiles of m_hat / 100, the quantile level F(m_hat);
  - for the zero group: the median of m_hat / 100 and the share of test sets with m_hat < 50.

    python3 mape_sim.py [--reps 10000] [--seed 20261209] [--workers 4] OUT_DIR

Results go to the JSON file named by $CLAIMSET_RESULTS (a list of {variable, value, conditions[, interval]}), or to
OUT_DIR/results.json; every m_hat to OUT_DIR/minimisers.npz, the exact curves to OUT_DIR/curves.csv, a readable
summary to OUT_DIR/summary.txt.
"""
import argparse
import csv
import json
import math
import os
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import integrate, optimize, special, stats

MEAN = 100.0
S = MEAN
DELTA = 0.5
N_GRID = (6, 12, 18, 24, 48, 100, 250, 1000, 10000)
N_CHECK = 10000
CHUNK_ELEMS = 2_000_000          # outcomes per simulated block
LEVEL = 0.99
QUAD_WARNINGS = [0]

R3 = math.sqrt(3)
B_LAPLACE = 1 / math.sqrt(2)
S_LOGIS = math.sqrt(3) / math.pi
SHAPES = {   # Z with mean 0 and variance 1: frozen scipy law, and a numpy draw
    "normal": (stats.norm(), lambda g, s: g.standard_normal(s)),
    "Laplace": (stats.laplace(scale=B_LAPLACE), lambda g, s: g.laplace(0.0, B_LAPLACE, s)),
    "logistic": (stats.logistic(scale=S_LOGIS), lambda g, s: g.logistic(0.0, S_LOGIS, s)),
    "uniform": (stats.uniform(loc=-R3, scale=2 * R3), lambda g, s: g.uniform(-R3, R3, s)),
}


# ======================================================================= distributions
def weibull_shape(cv):
    f = lambda k: math.exp(special.gammaln(1 + 2 / k) - 2 * special.gammaln(1 + 1 / k)) - 1 - cv * cv
    return optimize.brentq(f, 0.2, 200.0, xtol=1e-14, rtol=1e-15)


class Dist:
    """One outcome distribution: a frozen scipy law, optionally restricted to y > lo, with a numpy sampler."""

    def __init__(self, name, group, family, x, law, draw, lo=None, closed=None, inv2_finite=True):
        self.name, self.group, self.family, self.x = name, group, family, x
        self.law, self._draw, self.lo, self.closed, self.inv2_finite = law, draw, lo, closed, inv2_finite
        self.mass = 1.0 if lo is None else law.sf(lo)
        a, b = law.support()
        self.a = a if lo is None else max(a, lo)
        self.b = b

    def pdf(self, y):
        return self.law.pdf(y) / self.mass

    def cdf(self, y):
        if self.lo is None:
            return self.law.cdf(y)
        return np.clip((self.law.cdf(y) - self.law.cdf(self.lo)) / self.mass, 0.0, 1.0)

    def draw(self, g, shape):
        y = self._draw(g, shape)
        if self.lo is not None:                       # rejection below the cut-off
            bad = y <= self.lo
            while bad.any():
                y[bad] = self._draw(g, int(bad.sum()))
                bad = y <= self.lo
        return y


def lognormal(cv):
    s2 = math.log1p(cv * cv)
    mu = math.log(MEAN) - s2 / 2
    law = stats.lognorm(s=math.sqrt(s2), scale=math.exp(mu))
    return Dist(f"lognormal CV={cv:g}", "positive", "lognormal", cv, law,
                lambda g, s: g.lognormal(mu, math.sqrt(s2), s), closed=MEAN * (1 + cv * cv) ** -1.5)


def gamma(cv):
    k = 1 / (cv * cv)
    law = stats.gamma(k, scale=MEAN / k)
    closed = MEAN * cv * cv * stats.gamma(k - 1).median() if k > 1 else None
    return Dist(f"gamma CV={cv:g}", "positive", "gamma", cv, law, lambda g, s: g.gamma(k, MEAN / k, s),
                closed=closed, inv2_finite=k > 2)


def weibull(cv):
    k = weibull_shape(cv)
    lam = MEAN / math.exp(special.gammaln(1 + 1 / k))
    law = stats.weibull_min(k, scale=lam)
    return Dist(f"Weibull CV={cv:g}", "positive", "Weibull", cv, law, lambda g, s: lam * g.weibull(k, s),
                inv2_finite=k > 2)


def inverse_gaussian(cv):
    lam = MEAN / (cv * cv)
    law = stats.invgauss(mu=cv * cv, scale=lam)
    return Dist(f"inverse Gaussian CV={cv:g}", "positive", "inverse Gaussian", cv, law,
                lambda g, s: g.wald(MEAN, lam, s))


def symmetric(shape, c, cut=True):
    zlaw, zdraw = SHAPES[shape]
    ylaw = _Scaled(zlaw, c)
    name = f"{shape} c={c:g}" if cut else f"{shape} c={c:g}, no cut-off"
    return Dist(name, "symmetric" if cut else "zero", shape, c, ylaw,
                lambda g, s: MEAN * (1 + c * zdraw(g, s)), lo=DELTA * MEAN if cut else None)


class _Scaled:
    """The law of 100 (1 + c Z) for a frozen law of Z."""

    def __init__(self, zlaw, c):
        self.z, self.c = zlaw, c

    def pdf(self, y):
        return self.z.pdf((np.asarray(y) / MEAN - 1) / self.c) / (MEAN * self.c)

    def cdf(self, y):
        return self.z.cdf((np.asarray(y) / MEAN - 1) / self.c)

    def sf(self, y):
        return self.z.sf((np.asarray(y) / MEAN - 1) / self.c)

    def support(self):
        a, b = self.z.support()
        return MEAN * (1 + self.c * a), MEAN * (1 + self.c * b)


def uniform_0_200():
    law = stats.uniform(0, 2 * MEAN)
    return Dist("uniform on (0, 200)", "zero", "uniform (0, 200)", 1 / R3, law, lambda g, s: g.uniform(0, 2 * MEAN, s))


SETTINGS = (
    [lognormal(v) for v in (0.1, 0.25, 0.5, 1, 2)]
    + [gamma(v) for v in (0.1, 0.25, 0.5, 0.8)]
    + [weibull(v) for v in (0.25, 0.5)]
    + [inverse_gaussian(v) for v in (0.25, 0.5, 1)]
    + [symmetric(s, c) for s in SHAPES for c in (0.05, 0.1, 0.25, 0.5)]
    + [symmetric(s, c, cut=False) for s in ("normal", "Laplace") for c in (0.25, 0.33, 0.5, 1)]
    + [uniform_0_200()]
)


# ======================================================================= theory (quadrature)
def _quad(f, a, b):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always", integrate.IntegrationWarning)
        v = integrate.quad(f, a, b, limit=400, epsabs=0, epsrel=1e-12)[0]
        QUAD_WARNINGS[0] += sum(issubclass(x.category, integrate.IntegrationWarning) for x in w)
    return v


def _breaks(d):
    """Break points (in y) at which quad is restarted: the bulk of the law on a log scale, its corners and cut-off."""
    if d.family in SHAPES:
        zs = [-8, -6, -4, -3, -2, -1, -0.5, 0, 0.5, 1, 2, 3, 4, 6, 8]
        pts = [S * (1 + d.x * z) for z in zs] + [S * (1 + d.x * e) for e in (-R3, R3)]
    else:
        sd = math.sqrt(math.log1p(d.x * d.x))
        pts = [S * math.exp(j * sd - sd * sd / 2) for j in range(-10, 11)]
    if d.lo is not None:
        pts.append(d.lo)
    return sorted(p for p in pts if p > 0)


def _integral(d, f, a, b):
    """Integral of f over (a, b), within the support, in u = ln y: the integrand f(e^u) e^u is smooth and decays at
    both ends wherever the integral is finite."""
    a, b = max(a, d.a), min(b, d.b)
    ua = -math.inf if a <= 0 else math.log(a)
    ub = math.log(b) if np.isfinite(b) else math.inf
    segs = [ua] + [math.log(p) for p in _breaks(d) if a < p < b] + [ub]
    def g(u):
        v = 0.0 if abs(u) > 300 else float(f(math.exp(u))) * math.exp(u)
        return v if math.isfinite(v) else 0.0      # overflow of the density's formula far in a tail, where it is 0
    return sum(_quad(g, u, v) for u, v in zip(segs[:-1], segs[1:]) if v > u)


def weight_below(d, m):
    return _integral(d, lambda y: d.pdf(y) / y, d.a, m)


def target(d):
    """The MAPE target of a positive law: the root of W(< m) = W / 2 (H1), for a law with a density."""
    W = _integral(d, lambda y: d.pdf(y) / y, d.a, d.b)
    lo, hi = max(d.a, 1e-9 * MEAN), min(d.b, 1e3 * MEAN)
    m = optimize.brentq(lambda m: weight_below(d, m) - W / 2, lo, hi, xtol=1e-13, rtol=1e-15)
    return m, W


def h6_variance(d, m):
    """V = E[1/Y^2] / (4 p(m)^2): the large-sample variance of sqrt(n) (m_hat / m - 1) (H6)."""
    if not d.inv2_finite:
        return None
    e2 = _integral(d, lambda y: d.pdf(y) / (y * y), d.a, d.b)
    return e2 / (4 * d.pdf(m) ** 2)


# ======================================================================= the test-set minimiser
def weighted_median_rows(y):
    """Row-wise test-set MAPE minimiser (H4): the lowest outcome at which the cumulative weight 1/|y| reaches W / 2."""
    order = np.argsort(y, axis=1)
    ys = np.take_along_axis(y, order, axis=1)
    w = 1.0 / np.abs(ys)
    cum = np.cumsum(w, axis=1)
    k = np.argmax(cum >= cum[:, -1:] / 2, axis=1)
    return ys[np.arange(len(ys)), k]


def simulate(d, n, reps, seed):
    g = np.random.default_rng(seed)
    out = np.empty(reps)
    rows = max(1, CHUNK_ELEMS // n)
    for i in range(0, reps, rows):
        r = min(rows, reps - i)
        out[i:i + r] = weighted_median_rows(d.draw(g, (r, n)))
    return out


def _cell(args):
    idx, j, reps, seed = args
    d, n = SETTINGS[idx], N_GRID[j]
    return idx, j, simulate(d, n, reps, seed)


# ======================================================================= main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=os.environ.get("CLAIMSET_RUN_DIR", "."))
    ap.add_argument("--reps", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=int(os.environ.get("CLAIMSET_SEED", 20261209)))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res, lines = [], []

    def result(variable, value, interval=None, **cond):
        r = dict(variable=variable, value=None if value is None else float(value), conditions=cond)
        if interval is not None:
            r["interval"] = dict(lower=float(interval[0]), upper=float(interval[1]), level=interval[2])
        res.append(r)

    # ---- theory
    theory = {}
    for d in SETTINGS:
        if d.group == "zero":
            theory[d.name] = dict(m=0.0, V=None)
            result("MAPE target / 100", 0.0, setting=d.name, source="H2")
            continue
        m, W = target(d)
        V = h6_variance(d, m)
        theory[d.name] = dict(m=m, V=V)
        result("MAPE target / 100", m / MEAN, setting=d.name, source="quadrature")
        result("quantile level of the MAPE target", float(d.cdf(m)), setting=d.name)
        if d.closed is not None:
            result("MAPE target by quadrature / closed form of H7 - 1", m / d.closed - 1, setting=d.name)
        if V is not None:
            result("H6 large-sample variance of sqrt(n) (m_hat / m - 1)", V, setting=d.name)
        lines.append(f"{d.name:34s} m/100={m / MEAN:.6f} F(m)={float(d.cdf(m)):.4f} "
                     + (f"closed-1={m / d.closed - 1:+.2e} " if d.closed else "") + (f"V={V:.5g}" if V else "V=inf"))

    # ---- simulation
    jobs = [(i, j, a.reps, a.seed + 1000 * i + j) for i in range(len(SETTINGS)) for j in range(len(N_GRID))]
    mins = np.empty((len(SETTINGS), len(N_GRID), a.reps))
    with ProcessPoolExecutor(a.workers) as ex:
        for i, j, v in ex.map(_cell, jobs, chunksize=1):
            mins[i, j] = v
    np.savez_compressed(os.path.join(a.out, "minimisers.npz"), minimisers=mins.astype(np.float32),
                        settings=np.array([d.name for d in SETTINGS]), n=np.array(N_GRID))

    checked_mean = [d for d in SETTINGS if d.group != "zero"]
    checked_var = [d for d in checked_mean if theory[d.name]["V"] is not None]
    z_mean = stats.norm.isf((1 - LEVEL) / (2 * len(checked_mean)))
    z_var = stats.norm.isf((1 - LEVEL) / (2 * len(checked_var)))
    lvl = f"{LEVEL:g}, Bonferroni over {{k}} cells"
    disagree_mean = disagree_var = 0
    for i, d in enumerate(SETTINGS):
        m = theory[d.name]["m"]
        for j, n in enumerate(N_GRID):
            x = mins[i, j]
            q1, q2, q3 = np.quantile(x / MEAN, [0.25, 0.5, 0.75])
            result("median of m_hat / 100", q2, setting=d.name, n=n)
            result("lower quartile of m_hat / 100", q1, setting=d.name, n=n)
            result("upper quartile of m_hat / 100", q3, setting=d.name, n=n)
            if d.group == "zero":
                result("share of test sets with m_hat < 50", float(np.mean(x < DELTA * MEAN)), setting=d.name, n=n)
                result("share of test sets with m_hat <= 0", float(np.mean(x <= 0)), setting=d.name, n=n)
                continue
            r = x / m
            mean, sd = r.mean(), r.std(ddof=1)
            se = sd / math.sqrt(len(r))
            var = sd * sd
            m4 = np.mean((r - mean) ** 4)
            se_var = math.sqrt(max(m4 - var * var, 0) / len(r))
            result("relative standard error of m_hat", sd, setting=d.name, n=n)
            if n == N_CHECK:
                iv = (mean - z_mean * se, mean + z_mean * se, lvl.format(k=len(checked_mean)))
                result("mean of m_hat / m", mean, interval=iv, setting=d.name, n=n)
                ok = iv[0] <= 1 <= iv[1]
                disagree_mean += not ok
                line = f"{d.name:34s} n={n}: mean m_hat/m = {mean:.6f} [{iv[0]:.6f}, {iv[1]:.6f}]{'' if ok else ' *'}"
                V = theory[d.name]["V"]
                if V is not None:
                    ivv = (n * (var - z_var * se_var), n * (var + z_var * se_var), lvl.format(k=len(checked_var)))
                    result("n Var(m_hat / m)", n * var, interval=ivv, setting=d.name, n=n)
                    okv = ivv[0] <= V <= ivv[1]
                    disagree_var += not okv
                    line += f"; n Var = {n * var:.5g} [{ivv[0]:.5g}, {ivv[1]:.5g}] vs V = {V:.5g}{'' if okv else ' *'}"
                else:
                    result("n Var(m_hat / m)", n * var, setting=d.name, n=n)
                    line += f"; n Var = {n * var:.5g} (E[1/Y^2] infinite)"
                lines.append(line)
            else:
                result("mean of m_hat / m", mean, setting=d.name, n=n)
                result("n Var(m_hat / m)", n * var, setting=d.name, n=n)
    result("cells whose mean of m_hat / m excludes 1", disagree_mean, k=len(checked_mean), n=N_CHECK)
    result("cells whose n Var(m_hat / m) interval excludes V", disagree_var, k=len(checked_var), n=N_CHECK)
    lines.append(f"disagreements: mean {disagree_mean}/{len(checked_mean)}, variance {disagree_var}/{len(checked_var)}")

    # ---- exact curves against CV (figures 3 and 5)
    grid = np.round(np.geomspace(0.05, 2.0, 40), 6)
    makers = dict(lognormal=lognormal, gamma=gamma, Weibull=weibull, **{"inverse Gaussian": inverse_gaussian})
    makers.update({s: (lambda c, s=s: symmetric(s, c)) for s in SHAPES})
    with open(os.path.join(a.out, "curves.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["family", "cv", "target / 100", "V"])
        for fam, mk in makers.items():
            for cv in grid:
                if fam in ("gamma", "Weibull") and cv >= 1:
                    continue                                   # E[1/Y] infinite at CV >= 1: no target (H2)
                d = mk(float(cv))
                m, _ = target(d)
                V = h6_variance(d, m)
                wr.writerow([fam, cv, m / MEAN, "" if V is None else V])
    result("quadrature warnings", QUAD_WARNINGS[0])
    lines.append(f"quadrature warnings: {QUAD_WARNINGS[0]}")

    path = os.environ.get("CLAIMSET_RESULTS") or os.path.join(a.out, "results.json")
    json.dump(res, open(path, "w"), indent=1)
    open(os.path.join(a.out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
