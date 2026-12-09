"""Numerical checks of the proofs of the study mape-target (proofs-mape.md).

python3 check_mape.py --part weighted|zero|ranking [OUT_DIR]

--part weighted (plan PL1): H1, the minimiser of expected MAPE against the weighted median; H4, the weighted median of a
    test set against a direct minimisation of its MAPE.
--part zero (plan PL2): H2, expected MAPE over |y| > eps of the forecasts 0, 50, 100 and 150 as eps falls.
--part ranking (plan PL3): H3, the expectation of D over |y| > eps and the share of test sets on which the smaller
    forecast has the lower MAPE; H5, the weighted median m_c of the outcomes above a cut-off against 1 - K c^2.

Results go to the JSON file named by $CLAIMSET_RESULTS (a list of {variable, value, conditions}); tables to
OUT_DIR/check_<part>.txt (OUT_DIR defaults to $CLAIMSET_RUN_DIR, else the current directory).
"""
import argparse
import json
import math
import os
import warnings

import numpy as np
from scipy import integrate, optimize, special, stats

MU = 100.0
SEED = 20261209
QUAD = dict(epsabs=1e-13, epsrel=1e-12, limit=500)
RESULTS = []


def result(variable, value, **conditions):
    RESULTS.append(dict(variable=variable, value=None if value is None else float(value), conditions=conditions))


# Standardised shapes: mean 0, variance 1. h is the density, draw samples Z.
S_LOGIS = math.sqrt(3) / math.pi
B_LAPLACE = 1 / math.sqrt(2)
R3 = math.sqrt(3)
SHAPES = {
    "normal": dict(h=lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi), K=1.0, tail=40.0, corners=[0.0],
                   draw=lambda g, size: g.standard_normal(size)),
    "Laplace": dict(h=lambda z: math.exp(-abs(z) / B_LAPLACE) / (2 * B_LAPLACE), K=0.5, tail=60.0, corners=[0.0],
                    draw=lambda g, size: g.laplace(0.0, B_LAPLACE, size)),
    "logistic": dict(h=lambda z: 1 / (4 * S_LOGIS * math.cosh(z / (2 * S_LOGIS)) ** 2),
                     K=12 * math.log(2) / math.pi ** 2, tail=60.0, corners=[0.0],
                     draw=lambda g, size: g.logistic(0.0, S_LOGIS, size)),
    "uniform": dict(h=lambda z: 1 / (2 * R3) if abs(z) < R3 else 0.0, K=1.5, tail=R3, corners=[-R3, 0.0, R3],
                    draw=lambda g, size: g.uniform(-R3, R3, size)),
}


# ======================================================================= part weighted (PL1: H1, H4)
def mixed_pdf(y):
    """0.3 uniform on [-3, -1] and 0.7 uniform on [1, 4]: outcomes of both signs with E[1/|Y|] finite."""
    if -3 <= y <= -1:
        return 0.3 / 2
    if 1 <= y <= 4:
        return 0.7 / 3
    return 0.0


LN_SIGMA = 1.0
GAMMA_K, GAMMA_SCALE = 3.0, MU / 3.0
H1_CASES = {
    # name: (density, support pieces as breakpoints, exact weighted median or None, bracket of the direct search)
    "both signs (0.3 U[-3,-1], 0.7 U[1,4])": (mixed_pdf, [-3, -1, 1, 4], None, (-3.0, 4.0)),
    "lognormal, median 100, sigma 1": (lambda y: stats.lognorm.pdf(y, LN_SIGMA, scale=MU) if y > 0 else 0.0,
                                       [1e-300] + [MU * math.exp(k * LN_SIGMA) for k in range(-12, 13)],
                                       MU * math.exp(-LN_SIGMA ** 2), (1.0, 1000.0)),
    "gamma, shape 3, mean 100": (lambda y: stats.gamma.pdf(y, GAMMA_K, scale=GAMMA_SCALE) if y > 0 else 0.0,
                                 [1e-300] + [GAMMA_SCALE * k for k in (0.5, 1, 2, 3, 5, 8, 12, 20, 40, 80)],
                                 stats.gamma.median(GAMMA_K - 1, scale=GAMMA_SCALE), (1.0, 500.0)),
}


def _quad_pieces(fun, br):
    return sum(integrate.quad(fun, a, b, **QUAD)[0] for a, b in zip(br[:-1], br[1:]) if b > a)


def expected_mape(pdf, br, f):
    pts = sorted(set(br) | ({f} if br[0] < f < br[-1] else set()))
    # split at 0 so that 1/|y| is never integrated across it
    if pts[0] < 0 < pts[-1]:
        pts = sorted(set(pts) | {0.0})
    return 100 * _quad_pieces(lambda y: abs(y - f) / abs(y) * pdf(y) if y != 0 else 0.0, pts)


def weighted_median_pdf(pdf, br):
    pts = sorted(set(br) | ({0.0} if br[0] < 0 < br[-1] else set()))
    W = _quad_pieces(lambda y: pdf(y) / abs(y) if y != 0 else 0.0, pts)

    def below(m):
        return _quad_pieces(lambda y: pdf(y) / abs(y) if y != 0 else 0.0, [p for p in pts if p < m] + [m])
    lo, hi = pts[0], pts[-1]
    return optimize.brentq(lambda m: below(m) - W / 2, lo + 1e-12, hi, xtol=1e-12, rtol=1e-14), W


def part_weighted(out):
    lines = ["H1: minimiser of expected MAPE (direct search) against the weighted median"]
    for name, (pdf, br, exact, (a, b)) in H1_CASES.items():
        wm, W = weighted_median_pdf(pdf, br)
        # direct search: bounded Brent search on the convex expected MAPE
        res = optimize.minimize_scalar(lambda f: expected_mape(pdf, br, f), bounds=(a, b), method="bounded",
                                       options=dict(xatol=1e-10, maxiter=500))
        fmin = res.x
        result("minimiser of expected MAPE, direct search", fmin, distribution=name)
        result("weighted median", wm, distribution=name)
        result("minimiser minus weighted median", fmin - wm, distribution=name)
        result("expected MAPE at the weighted median", expected_mape(pdf, br, wm), distribution=name)
        result("expected MAPE at the minimiser", res.fun, distribution=name)
        result("E[1/|Y|]", W, distribution=name)
        if exact is not None:
            result("exact weighted median", exact, distribution=name)
            result("weighted median minus exact", wm - exact, distribution=name)
        lines.append(f"  {name}: E[1/|Y|] = {W:.6g}; minimiser {fmin:.10g}; weighted median {wm:.10g}; "
                     f"exact {exact if exact is None else f'{exact:.10g}'}; "
                     f"M(minimiser) = {res.fun:.12g}, M(weighted median) = {expected_mape(pdf, br, wm):.12g}")

    # H4: random test sets of mixed sign
    g = np.random.default_rng(SEED + 1)
    n_sets, bad, worst = 10_000, 0, 0.0
    for _ in range(n_sets):
        n = int(g.integers(1, 51))
        y = g.normal(g.uniform(-2, 2), g.uniform(0.2, 3), n)
        y = y[y != 0]
        w = 1 / np.abs(y)
        mape = lambda f: 100 * np.mean(np.abs(y - f) * w)
        ys = np.sort(y)
        W = w.sum()
        below = np.array([w[y < v].sum() for v in ys])
        above = np.array([w[y > v].sum() for v in ys])
        ok = (below <= W / 2 * (1 + 1e-12)) & (above <= W / 2 * (1 + 1e-12))
        lo_m, hi_m = ys[ok].min(), ys[ok].max()
        best = min(mape(v) for v in y)              # a piecewise linear function is minimised at a corner
        grid = np.concatenate([ys, (ys[1:] + ys[:-1]) / 2, [ys[0] - 1, ys[-1] + 1, 0.0]])
        vals = np.array([mape(f) for f in grid])
        tol = 1e-9 * max(1.0, best)
        argmin = grid[np.abs(vals - best) <= tol]
        gap = max(abs(mape(lo_m) - best), abs(mape(hi_m) - best))
        worst = max(worst, gap)
        if gap > tol or vals.min() < best - tol or argmin.min() < lo_m - 1e-12 or argmin.max() > hi_m + 1e-12:
            bad += 1
    result("test sets on which the weighted medians and the minimisers of MAPE disagree", bad, **{"test sets": n_sets})
    result("largest MAPE gap between a weighted median and the minimum", worst, **{"test sets": n_sets})
    lines.append(f"H4: {n_sets} random test sets of 1 to 50 outcomes of mixed sign: {bad} disagreements; "
                 f"largest gap {worst:.3g}")
    return lines


# ======================================================================= part zero (PL2: H2)
LOGC = 1 / (math.e * special.exp1(1.0))  # p(v) = LOGC / (1 + ln(1/v)) on (0, 1) integrates to 1


def zero_cases():
    cases = {}
    for name in ("normal", "Laplace", "logistic"):
        h = SHAPES[name]["h"]
        for c in (0.25, 0.5, 1.0):
            pdf = (lambda h, c: lambda y: h((y / MU - 1) / c) / (MU * c))(h, c)
            p0 = h(-1 / c) / (MU * c)
            cases[f"{name}, c = {c}"] = dict(pdf=pdf, lo=MU * (1 - 60 * c), hi=MU * (1 + 60 * c), pneg=p0, ppos=p0)
    cases["uniform on [0, 200]"] = dict(pdf=lambda y: 1 / 200 if 0 < y < 200 else 0.0, lo=0.0, hi=200.0,
                                       pneg=0.0, ppos=1 / 200)
    a = MU * (1 + R3)
    cases["uniform on [-73.2, 273.2]"] = dict(pdf=lambda y: 1 / (2 * R3 * MU) if MU * (1 - R3) < y < a else 0.0,
                                             lo=MU * (1 - R3), hi=a, pneg=1 / (2 * R3 * MU), ppos=1 / (2 * R3 * MU))
    cases["density C/(1 + ln(100/y)) on (0, 100)"] = dict(
        pdf=lambda y: LOGC / MU / (1 + math.log(MU / y)) if 0 < y < MU else 0.0, lo=0.0, hi=MU, loglog=True)
    return cases


def truncated_mape(case, f, eps):
    """100 E[|Y - f|/|Y|; |Y| > eps]: in u = ln|y| for eps < |y| < 1, in y beyond."""
    pdf, lo, hi = case["pdf"], case["lo"], case["hi"]
    term = lambda y: abs(y - f) / abs(y) * pdf(y)
    near = 1.0
    tot = 0.0
    for s, reach in ((1, hi), (-1, -lo)):
        top = min(near, reach)
        if top > eps:
            tot += integrate.quad(lambda u: term(s * math.exp(u)) * math.exp(u), math.log(eps), math.log(top), **QUAD)[0]
    marks = {MU * (1 + k / 4) for k in range(-240, 241)} | {f, lo, hi, near, -near}
    pos = sorted(p for p in marks if near <= p <= hi)
    neg = sorted(p for p in marks if lo <= p <= -near)
    for pts in (pos, neg):
        for a, b in zip(pts[:-1], pts[1:]):
            tot += integrate.quad(term, a, b, **QUAD)[0]
    return 100 * tot


def part_zero(out):
    lines = ["H2: expected MAPE over |y| > eps; growth per decade of eps against the predicted growth"]
    eps_grid = [10.0 ** -k for k in range(1, 11)]
    for name, case in zero_cases().items():
        for f in (0.0, 50.0, 100.0, 150.0):
            vals = [truncated_mape(case, f, e) for e in eps_grid]
            for e, v in zip(eps_grid, vals):
                result("expected MAPE over |y| > eps", v, distribution=name, forecast=f, eps=e)
            if f == 0:
                lines.append(f"  {name}, f = 0: {vals[0]:.10g} ... {vals[-1]:.10g}")
                continue
            if case.get("loglog"):
                pred = [100 * f * LOGC / MU * math.log(1 + math.log(MU / e)) for e in eps_grid]
            else:
                pred = [100 * f * (case["pneg"] + case["ppos"]) * math.log(1 / e) for e in eps_grid]
            ratios = []
            for k in range(1, len(eps_grid)):
                dv, dp = vals[k] - vals[k - 1], pred[k] - pred[k - 1]
                ratios.append(dv / dp if dp else float("nan"))
                result("growth of expected MAPE over |y| > eps, against the predicted growth", dv / dp if dp else None,
                       distribution=name, forecast=f, eps=eps_grid[k])
            lines.append(f"  {name}, f = {f:g}: {vals[0]:.6g} -> {vals[-1]:.6g}; growth ratio by decade "
                         + " ".join(f"{r:.4f}" for r in ratios))
    return lines


# ======================================================================= part ranking (PL3: H3, H5)
def truncated_ED(h, c, f1, f2, eps):
    p = lambda y: h((y / MU - 1) / c) / (MU * c)
    d = f1 - f2
    tot = 0.0
    lo_neg = MU * (1 - 60 * c)
    if lo_neg < -eps:
        tot += integrate.quad(lambda u: d * p(-math.exp(u)), math.log(eps), math.log(-lo_neg), limit=400)[0]
    if eps < f2:
        tot += integrate.quad(lambda u: d * p(math.exp(u)), math.log(eps), math.log(f2), limit=400)[0]
    tot += integrate.quad(lambda y: ((f1 - y) - (y - f2)) / y * p(y), f2, f1, limit=400)[0]
    tot += integrate.quad(lambda y: -d / y * p(y), f1, MU * (1 + 60 * c), points=[MU], limit=400)[0]
    return tot


def weighted_median_shape(name, c, delta):
    """m_c / mu for Y = 1 + cZ restricted to Y > delta, weight 1/y; integrated in u = ln y."""
    s = SHAPES[name]
    h = s["h"]
    f = lambda u: h((math.exp(u) - 1) / c) / c
    lo, hi = math.log(delta), math.log(1 + s["tail"] * c)
    z_lo = (delta - 1) / c
    br = sorted({lo, hi} | {math.log(1 + c * z) for z in s["corners"] + list(range(-60, 61))
                            if 1 + c * z > delta and math.log(1 + c * z) < hi and z > z_lo})

    def G(u):
        tot = 0.0
        for a, b in zip(br[:-1], br[1:]):
            if a >= u:
                break
            tot += integrate.quad(f, a, min(b, u), epsabs=1e-15, epsrel=1e-13, limit=400)[0]
        return tot
    total = G(hi)
    u = optimize.brentq(lambda u: G(u) - total / 2, lo + 1e-15, hi, xtol=1e-16, rtol=1e-15, maxiter=400)
    return math.exp(u)


C_GRID = (0.01, 0.02, 0.03, 0.05, 0.07, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5)
DELTAS = (0.5, 1e-3, 1e-12)


def part_ranking(out):
    lines = ["H3: E[D; |Y| > eps], growth per decade against 2 p(0) (f1 - f2) ln 10"]
    for name in ("normal", "Laplace", "logistic"):
        h = SHAPES[name]["h"]
        for c in (0.5, 1.0):
            p0 = h(-1 / c) / (MU * c)
            for f1, f2 in ((100.0, 90.0), (100.0, 50.0)):
                vals = [truncated_ED(h, c, f1, f2, 10.0 ** -k) for k in range(1, 11)]
                ref = 2 * p0 * (f1 - f2) * math.log(10)
                ratios = [(b - a) / ref for a, b in zip(vals[:-1], vals[1:])]
                for k, v in enumerate(vals, 1):
                    result("E[D; |Y| > eps]", v, distribution=f"{name}, c = {c}", f1=f1, f2=f2, eps=10.0 ** -k)
                for k, r in enumerate(ratios, 2):
                    result("growth of E[D; |Y| > eps] per decade, against 2 p(0) (f1 - f2) ln 10", r,
                           distribution=f"{name}, c = {c}", f1=f1, f2=f2, eps=10.0 ** -k)
                lines.append(f"  {name} c={c} ({f1:g}, {f2:g}): " + " ".join(f"{r:.5f}" for r in ratios))

    lines.append("H3: share of 10,000 test sets of n outcomes on which f2 has the lower MAPE")
    g = np.random.default_rng(SEED)
    n_sets, ns, chunk = 10_000, (10, 100, 1_000, 10_000, 100_000), 1_000
    for name in ("normal", "Laplace", "logistic"):
        draw = SHAPES[name]["draw"]
        for c in (0.5, 1.0):
            for f1, f2 in ((100.0, 90.0), (100.0, 50.0)):
                s = np.zeros(n_sets)
                done = 0
                row = []
                for n in ns:
                    while done < n:
                        m = min(chunk, n - done)
                        y = MU * (1 + c * draw(g, (n_sets, m)))
                        s += ((np.abs(y - f1) - np.abs(y - f2)) / np.abs(y)).sum(axis=1)
                        done += m
                    share = float((s > 0).mean())
                    row.append(share)
                    result("share of test sets on which f2 has the lower MAPE", share,
                           distribution=f"{name}, c = {c}", f1=f1, f2=f2, n=n)
                lines.append(f"  {name} c={c} ({f1:g}, {f2:g}): " + " ".join(f"n={n}: {v:.4f}" for n, v in zip(ns, row)))

    lines.append("H5: m_c/mu against 1 - K c^2")
    for name, sh in SHAPES.items():
        K = sh["K"]
        for delta in DELTAS:
            rows = []
            for c in C_GRID:
                m = weighted_median_shape(name, c, delta)
                pred = 1 - K * c * c
                rows.append((c, m, pred))
                cond = dict(shape=name, cutoff=delta, c=c)
                result("m_c / mu", m, **cond)
                result("(1 - m_c / mu) / c^2", (1 - m) / c ** 2, **cond)
                result("m_c / mu minus (1 - K c^2)", m - pred, **cond)
                result("relative error of the predicted shift", (pred - m) / (1 - m), **cond)
                if name == "uniform" and 1 - R3 * c > delta:
                    result("m_c / mu minus the exact sqrt(1 - 3 c^2)", m - math.sqrt(1 - 3 * c * c), **cond)
            small = [(c, abs(m - p)) for c, m, p in rows if c <= 0.1 and m != p]
            order = float(np.polyfit(np.log([c for c, _ in small]), np.log([e for _, e in small]), 1)[0])
            useful = None
            for c, m, p in rows:
                if abs((p - m) / (1 - m)) <= 0.10:
                    useful = c
                else:
                    break
            result("order of the remainder, fitted on c <= 0.1", order, shape=name, cutoff=delta)
            result("largest c with the predicted shift within 10%", useful, shape=name, cutoff=delta)
            lines.append(f"  {name} cutoff={delta:g}: K={K:.6g}; order {order:.3f}; useful to c={useful}; "
                         + " ".join(f"c={c}: {(1 - m) / c**2:.5f}" for c, m, p in rows))
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", required=True, choices=["weighted", "zero", "ranking"])
    ap.add_argument("out", nargs="?", default=os.environ.get("CLAIMSET_RUN_DIR", "."))
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", integrate.IntegrationWarning)
        lines = {"weighted": part_weighted, "zero": part_zero, "ranking": part_ranking}[args.part](args.out)
    n_warn = sum(1 for w in caught if issubclass(w.category, integrate.IntegrationWarning))
    result("quadrature warnings", n_warn, part=args.part)
    lines.append(f"quadrature warnings: {n_warn}")
    with open(os.path.join(args.out, f"check_{args.part}.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump([r for r in RESULTS if r["value"] is not None], fh)


if __name__ == "__main__":
    main()
