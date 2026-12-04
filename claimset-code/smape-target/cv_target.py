"""The sMAPE target of actuals Y = mu (1 + CV Z) as a function of the shape of Z and the coefficient of variation.

Z has mean 0, standard deviation 1 and density h, so mu is the mean of Y and CV its coefficient of variation. Three
shapes: standard normal, Laplace (scale 1/sqrt(2)) and uniform on (-sqrt(3), sqrt(3)); all three are symmetric, so mu
is also the median.

The claims checked (hypotheses of the record on the branch claimset/smape-target):
  H55  a positive sMAPE target is mu t, where t is a root of
          G(t) = integral over z > -1/CV of h(z) sign(1 + CV z - t) (1 + CV z) / (1 + CV z + t)^2 dz = 0,
      so target / mean depends on h and CV only;
  H56  for every positive forecast f, E s(Y, f) = P(Y <= 0) + E[s(Y, f); Y > 0], with s(y, f) = |y - f| / (|y| + |f|).

Two parts, each run under its own plan:

  exact     (the confirmatory plan) on a grid of CVs for each shape, from the density itself (Gauss-Legendre quadrature,
            never a sample): every root of G; the forecast minimising the expected sMAPE of Y = 100 (1 + CV Z),
            computed from the general term |y - f| / (|y| + |f|) over actuals of both signs and found by a grid and a
            golden-section search, without G; the relative difference between the two (H55); the largest deviation of
            E s(Y, f) - E[s(Y, f); Y > 0] from P(Y <= 0) over a grid of positive forecasts (H56); and, as diagnostics,
            the lowest expected sMAPE of a negative forecast and of the forecast 0, beside the positive target's, and
            the expected sMAPE at the root minus that at the direct minimiser (negative where the search stopped short).
  simulate  (the estimation plan) target / mean on a fine grid of CVs from the roots of G (the figure's lines), and
            on a coarser grid the minimiser of the sMAPE of each of R simulated test sets of n actuals, with the mean of
            target / mean over test sets and its 99% interval (the figure's points).

Outputs (in the run's directory when run under the lab, else in --out): results.json, cv_target_<part>.csv and, for
simulate, figures/cv_target.png.

    python3 cv_target.py exact
    python3 cv_target.py simulate --seed 4 --reps 200 --n 100000
"""
import argparse
import csv
import json
import math
import multiprocessing
import os

import numpy as np

import minimiser

Z99 = 2.5758293035489004
SQ3 = math.sqrt(3.0)
B_LAPLACE = 1.0 / math.sqrt(2.0)
MU = 100.0                                     # the level of the direct minimisation and of the simulations
CV_EXACT = (0.01, 0.025, 0.05, 0.1, 0.15, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0)
CV_SIM = (0.05, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0)
CV_LINE = tuple(float(c) for c in np.geomspace(0.01, 2.0, 81))
GL_X, GL_W = np.polynomial.legendre.leggauss(16)
PANELS = 1500
N_SCAN = 1200                                  # points of the scan for sign changes of G, log-spaced in t


class Shape:
    """A standardised shape: density h on [lo, hi] (beyond it the mass is below about 1e-17), kinks where h is not
    smooth, and a sampler of Z."""

    def __init__(self, name, pdf, lo, hi, kinks, sample):
        self.name, self.pdf, self.lo, self.hi, self.kinks, self._sample = name, pdf, lo, hi, tuple(kinks), sample

    def sample(self, g, size):
        return self._sample(g, size)


SHAPES = (
    Shape("normal", lambda z: np.exp(-0.5 * z * z) / math.sqrt(2 * math.pi), -9.0, 9.0, (),
          lambda g, s: g.standard_normal(s)),
    Shape("Laplace", lambda z: np.exp(-np.abs(z) / B_LAPLACE) / (2 * B_LAPLACE), -28.0, 28.0, (0.0,),
          lambda g, s: g.laplace(0.0, B_LAPLACE, s)),
    Shape("uniform", lambda z: np.where(np.abs(z) <= SQ3, 1.0 / (2 * SQ3), 0.0), -SQ3, SQ3, (),
          lambda g, s: g.uniform(-SQ3, SQ3, s)),
)


def _gauss(fn, a, b, panels=PANELS):
    """Composite 16-point Gauss-Legendre integral of fn over [a, b]."""
    if b <= a:
        return 0.0
    edges = np.linspace(a, b, panels + 1)
    mid, half = (edges[1:] + edges[:-1]) / 2, (edges[1:] - edges[:-1]) / 2
    x = (mid[:, None] + half[:, None] * GL_X[None, :]).ravel()
    return float(fn(x) @ (half[:, None] * GL_W[None, :]).ravel())


def _pieces(shape, a, b, cuts):
    """[a, b] split at the shape's kinks and at the given cuts that fall inside it."""
    pts = sorted({a, b, *(c for c in (*shape.kinks, *cuts) if a < c < b)})
    return list(zip(pts[:-1], pts[1:]))


def G(shape, cv, t):
    """The left side of the equation of H55 (in units with mu = 1): positive when the actuals above the forecast t pull
    harder than those below it."""
    lo, hi = max(shape.lo, -1.0 / cv), shape.hi
    zt = (t - 1.0) / cv

    def fn(z):
        y = 1.0 + cv * z
        return shape.pdf(z) * np.sign(y - t) * y / (y + t) ** 2
    return sum(_gauss(fn, a, b) for a, b in _pieces(shape, lo, hi, (zt,)))


def p_nonpositive(shape, cv):
    """P(Y <= 0) = P(Z <= -1/CV); 0 when -1/CV lies below the support (an empty interval is never reversed)."""
    hi = min(shape.hi, -1.0 / cv)
    if hi <= shape.lo:
        return 0.0
    return sum(_gauss(shape.pdf, a, b) for a, b in _pieces(shape, shape.lo, hi, ()))


def expected_smape(shape, cv, f, mu=MU, part="all"):
    """E s(Y, f) for Y = mu (1 + CV Z), from the general term |y - f| / (|y| + |f|) (actuals of both signs), or, with
    part="positive", E[s(Y, f); Y > 0]. f may be of either sign or 0 (s = 0 where y = f = 0)."""
    zf, z0 = (f / mu - 1.0) / cv, -1.0 / cv
    lo = max(shape.lo, z0) if part == "positive" else shape.lo

    def fn(z):
        y = mu * (1.0 + cv * z)
        den = np.abs(y) + abs(f)
        return shape.pdf(z) * np.where(den > 0, np.abs(y - f) / np.where(den > 0, den, 1.0), 0.0)
    return sum(_gauss(fn, a, b) for a, b in _pieces(shape, lo, shape.hi, (zf, z0)))


def roots(shape, cv):
    """Every root of G over t > 0, by a log-spaced scan for sign changes and bisection: [(t, kind)], kind "minimum"
    where G turns from positive to negative (expected sMAPE turns from falling to rising), "maximum" otherwise."""
    t_hi = 1.0 + cv * shape.hi
    ts = np.geomspace(1e-4, t_hi, N_SCAN)
    gs = np.array([G(shape, cv, t) for t in ts])
    out = []
    for i in np.flatnonzero(np.sign(gs[:-1]) * np.sign(gs[1:]) < 0):
        a, b, ga = ts[i], ts[i + 1], gs[i]
        for _ in range(80):
            m = 0.5 * (a + b)
            gm = G(shape, cv, m)
            if np.sign(gm) == np.sign(ga):
                a, ga = m, gm
            else:
                b = m
        out.append((0.5 * (a + b), "minimum" if gs[i] > 0 else "maximum"))
    return out


def _golden(fn, a, b, tol):
    phi = (math.sqrt(5) - 1) / 2
    c, d = b - phi * (b - a), a + phi * (b - a)
    fc, fd = fn(c), fn(d)
    while b - a > tol:
        if fc <= fd:
            b, d, fd = d, c, fc
            c = b - phi * (b - a)
            fc = fn(c)
        else:
            a, c, fc = c, d, fd
            d = a + phi * (b - a)
            fd = fn(d)
    return (a + b) / 2


def direct_minimum(shape, cv, sign=1.0, mu=MU):
    """The forecast of the given sign with the lowest expected sMAPE, found without G: the best point of a log-spaced
    grid over |f| in (1e-4 mu, mu (1 + CV hi)), then golden-section search in ln |f| between its neighbours.
    Returns (f, expected sMAPE in percent)."""
    grid = np.geomspace(1e-4, 1.0 + cv * max(abs(shape.lo), shape.hi), 2000)
    score = lambda c: expected_smape(shape, cv, sign * mu * math.exp(c), mu)
    s = np.array([score(math.log(x)) for x in grid])
    k = int(np.argmin(s))
    a, b = math.log(grid[max(k - 1, 0)]), math.log(grid[min(k + 1, grid.size - 1)])
    c = _golden(score, a, b, 1e-13)
    return sign * mu * math.exp(c), 200.0 * score(c)


def exact(out):
    results, rows = [], []
    worst = {"H55": 0.0, "H56": 0.0}
    for shape in SHAPES:
        for cv in CV_EXACT:
            cond = {"shape": shape.name, "CV": cv}
            rs = roots(shape, cv)
            f_dir, s_dir = direct_minimum(shape, cv)
            t_dir = f_dir / MU
            mins = [t for t, kind in rs if kind == "minimum"]
            # the root of G with the lowest expected sMAPE (each local minimum of expected sMAPE is a root)
            t_root = min(mins, key=lambda t: expected_smape(shape, cv, MU * t)) if mins else math.nan
            rel = abs(t_root - t_dir) / t_dir if mins else math.inf
            worst["H55"] = max(worst["H55"], rel)
            p0 = p_nonpositive(shape, cv)
            fgrid = MU * np.geomspace(0.01, 1.0 + cv * shape.hi, 25)
            dev = max(abs(expected_smape(shape, cv, f) - expected_smape(shape, cv, f, part="positive") - p0)
                      for f in fgrid)
            worst["H56"] = max(worst["H56"], dev)
            s_root = 200.0 * expected_smape(shape, cv, MU * t_root) if mins else math.nan
            f_neg, s_neg = direct_minimum(shape, cv, sign=-1.0)
            s_zero = 200.0 * expected_smape(shape, cv, 0.0)
            results += [
                {"variable": "target / mean from the equation", "value": t_root, "conditions": cond},
                {"variable": "target / mean by direct minimisation", "value": t_dir, "conditions": cond},
                {"variable": "relative difference between the root and the direct minimiser", "value": rel,
                 "conditions": cond},
                {"variable": "number of roots of the equation", "value": len(rs), "conditions": cond},
                {"variable": "number of local minima among the roots", "value": len(mins), "conditions": cond},
                {"variable": "share of actuals at or below zero", "value": p0, "conditions": cond},
                {"variable": "largest deviation from the identity of H56", "value": dev, "conditions": cond},
                {"variable": "expected sMAPE at the target", "value": s_dir, "conditions": cond},
                {"variable": "expected sMAPE at the root minus at the direct minimiser", "value": s_root - s_dir,
                 "conditions": cond},
                {"variable": "lowest expected sMAPE of a negative forecast", "value": s_neg, "conditions": cond},
                {"variable": "expected sMAPE of the forecast 0", "value": s_zero, "conditions": cond},
            ]
            rows.append([shape.name, cv, t_root, t_dir, rel, len(rs), len(mins), p0, dev, s_dir, s_neg, s_zero,
                         " ".join(f"{t:.9g}:{k}" for t, k in rs)])
            print(f"{shape.name} CV={cv:g}: root {t_root:.9g}, direct {t_dir:.9g}, rel {rel:.2e}, roots {len(rs)}",
                  flush=True)
    results += [{"variable": "largest relative difference between the root and the direct minimiser",
                 "value": worst["H55"], "conditions": {}},
                {"variable": "largest deviation from the identity of H56", "value": worst["H56"],
                 "conditions": {"over": "all settings"}}]
    with open(os.path.join(out, "cv_target_exact.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["shape", "CV", "target/mean (root)", "target/mean (direct)", "relative difference", "roots",
                    "local minima", "P(Y<=0)", "H56 deviation", "expected sMAPE at target",
                    "best negative forecast's expected sMAPE", "expected sMAPE of 0", "roots (t:kind)"])
        w.writerows(rows)
    return results


def simulate(out, seed, reps, n, workers=1):
    results, rows = [], []
    lines = {}
    for shape in SHAPES:
        lines[shape.name] = []
        for cv in CV_LINE:
            rs = [t for t, kind in roots(shape, cv) if kind == "minimum"]
            t = min(rs, key=lambda t: expected_smape(shape, cv, MU * t)) if rs else math.nan
            lines[shape.name].append((cv, t))
            results.append({"variable": "target / mean from the equation", "value": t,
                            "conditions": {"shape": shape.name, "CV": cv, "grid": "figure"}})
            rows.append([shape.name, cv, "equation", t, "", "", "", ""])
    sims = {shape.name: [] for shape in SHAPES}
    jobs = [(si, ci, seed, reps, n) for si in range(len(SHAPES)) for ci in range(len(CV_SIM))]
    if workers > 1:
        with multiprocessing.get_context("fork").Pool(workers) as pool:
            done = pool.map(_one_setting, jobs, chunksize=1)
    else:
        done = [_one_setting(j) for j in jobs]
    for (si, ci, *_), (est, positive_chosen) in zip(jobs, done):
        shape, cv = SHAPES[si], CV_SIM[ci]
        t = est / MU
        mean, se = float(t.mean()), float(t.std(ddof=1)) / math.sqrt(reps)
        lo, hi = mean - Z99 * se, mean + Z99 * se
        cond = {"shape": shape.name, "CV": cv, "test-set size": n, "test sets": reps}
        results += [
            {"variable": "mean target / mean of the test-set minimisers", "value": mean,
             "interval": {"level": 0.99, "lower": lo, "upper": hi}, "conditions": cond},
            {"variable": "standard deviation of target / mean over test sets", "value": float(t.std(ddof=1)),
             "conditions": cond},
            {"variable": "share of test sets whose minimiser is positive", "value": positive_chosen / reps,
             "conditions": cond},
        ]
        sims[shape.name].append((cv, mean, lo, hi))
        rows.append([shape.name, cv, "simulation", mean, lo, hi, float(t.std(ddof=1)), positive_chosen / reps])
        print(f"{shape.name} CV={cv:g}: mean {mean:.6g} [{lo:.6g}, {hi:.6g}]", flush=True)
    with open(os.path.join(out, "cv_target_simulate.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["shape", "CV", "source", "target/mean", "99% lower", "99% upper", "sd over test sets",
                    "share positive"])
        w.writerows(rows)
    _figure(out, lines, sims, n, reps)
    return results


def _one_setting(job):
    """The test-set minimisers of one (shape, CV) setting. Its generator is seeded by (seed, shape, CV) alone, so the
    result does not depend on which process computes it or in what order: --workers changes the time, not the numbers."""
    si, ci, seed, reps, n = job
    shape, cv = SHAPES[si], CV_SIM[ci]
    g = np.random.default_rng([seed, si, ci])
    y = MU * (1.0 + cv * shape.sample(g, (reps, n)))
    est = np.empty(reps)
    positive_chosen = 0
    for r in range(reps):
        est[r], pos = _test_set_minimiser(y[r])
        positive_chosen += pos
    print(f"  done {shape.name} CV={cv:g}", flush=True)
    return est, positive_chosen


def _test_set_minimiser(y):
    """The forecast minimising the sMAPE of one test set of actuals of either sign, and whether it is positive.
    Over positive forecasts every actual at or below zero scores s = 1 (C7 of 2026.000013), so the positive candidate
    is the minimiser over the positive actuals (minimiser.py); likewise for negative forecasts; the forecast 0 scores
    s = 1 on every non-zero actual. The three are then compared on the whole test set."""
    cands = [0.0]
    pos, neg = y[y > 0], -y[y < 0]
    if pos.size:
        cands.append(float(np.exp(minimiser.log_minimisers(np.log(pos)[None, :])[0])))
    if neg.size:
        cands.append(-float(np.exp(minimiser.log_minimisers(np.log(neg)[None, :])[0])))
    scores = [float(np.mean(np.where(np.abs(y) + abs(f) > 0, np.abs(y - f) / np.maximum(np.abs(y) + abs(f), 1e-300),
                                     0.0))) for f in cands]
    f = cands[int(np.argmin(scores))]
    return f, f > 0


def _figure(out, lines, sims, n, reps):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid = "#0b0b0b", "#6b6a66", "#e6e5e1"
    colours = {"normal": "#3987e5", "Laplace": "#d6604d", "uniform": "#1b7837"}
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    fig, ax = plt.subplots(figsize=(8.0, 5.0), dpi=200)
    for name, pts in lines.items():
        cv, t = zip(*pts)
        ax.plot(cv, t, color=colours[name], lw=2, label=f"{name}: root of the equation")
        s = sims[name]
        x = np.array([p[0] for p in s])
        m = np.array([p[1] for p in s])
        err = np.array([[p[1] - p[2] for p in s], [p[3] - p[1] for p in s]])
        ax.errorbar(x, m, yerr=err, fmt="o", ms=4, color=colours[name], mfc="white", mew=1.5, capsize=2,
                    label=f"{name}: test-set minimisers, mean and 99% interval")
    ax.axhline(1.0, color=muted, lw=1, ls="--")
    ax.text(0.0105, 1.0, " median = mean", color=muted, va="bottom", fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("coefficient of variation of the actuals (sd / mean)")
    ax.set_ylabel("sMAPE target / median")
    ax.set_title("The sMAPE target of symmetric actuals leaves the median as the CV grows", fontsize=10, color=ink)
    ax.grid(True, color=grid, lw=0.6)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    fig.text(0.01, 0.01, f"Actuals 100 (1 + CV Z), Z with mean 0 and sd 1. Points: {reps} test sets of {n:,} actuals "
             "each.", fontsize=7, color=muted)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(out, "figures", "cv_target.png"))
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=("exact", "simulate"))
    ap.add_argument("--seed", type=int, default=4)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--n", type=int, default=100_000)
    ap.add_argument("--out", default=".")
    ap.add_argument("--workers", type=int, default=1, help="processes for the simulation; the numbers do not depend on it")
    a = ap.parse_args()
    out = os.environ.get("CLAIMSET_RUN_DIR", a.out)
    results = exact(out) if a.part == "exact" else simulate(out, a.seed, a.reps, a.n, a.workers)
    path = os.environ.get("CLAIMSET_RESULTS") or os.path.join(out, "results.json")
    with open(path, "w") as fh:
        json.dump(results, fh)


if __name__ == "__main__":
    main()
