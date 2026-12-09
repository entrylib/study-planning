"""Numerical checks of H2, H3 and H4 of plan PL8 (proofs-mape.md, sections 4 to 6).

python3 check_mape_analytic.py OUT_DIR

Writes check_mape_analytic.json (every value) and check_mape_analytic.txt (the tables) to OUT_DIR.

1. H2: the expectation of D = (|y - f1| - |y - f2|)/|y| over |y| > eps, by quadrature, against the growth
   2 p(0) (f1 - f2) ln(1/eps); and the share of 10,000 simulated test sets of n outcomes on which f2 has the lower MAPE.
2. H3: the weighted median of a test set against a direct minimisation of its MAPE, on 10,000 random test sets of
   mixed sign.
3. H4: the weighted median m_c of the outcomes above the cut-off delta*mu, by quadrature, for normal, Laplace, logistic
   and uniform Z, against 1 - K c^2 with K = E|Z|/(2h(0)).
4. The MAPE minimisers published in entrylib:2026.000009 (E1 table T2, E2 table T2) against m_c and 1 - K c^2.
"""
import json
import math
import os
import sys

import numpy as np
from scipy import integrate, optimize, stats

MU = 100.0
SEED = 20261209

# Standardised shapes: mean 0, variance 1. h is the density, rng draws Z.
S_LOGIS = math.sqrt(3) / math.pi
B_LAPLACE = 1 / math.sqrt(2)
R3 = math.sqrt(3)
SHAPES = {
    "normal": dict(h=lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi),
                   K=1.0, tail=40.0, corners=[0.0],
                   draw=lambda g, size: g.standard_normal(size)),
    "Laplace": dict(h=lambda z: math.exp(-abs(z) / B_LAPLACE) / (2 * B_LAPLACE),
                    K=0.5, tail=60.0, corners=[0.0],
                    draw=lambda g, size: g.laplace(0.0, B_LAPLACE, size)),
    "logistic": dict(h=lambda z: 1 / (4 * S_LOGIS * math.cosh(z / (2 * S_LOGIS)) ** 2),
                     K=12 * math.log(2) / math.pi ** 2, tail=60.0, corners=[0.0],
                     draw=lambda g, size: g.logistic(0.0, S_LOGIS, size)),
    "uniform": dict(h=lambda z: 1 / (2 * R3) if abs(z) < R3 else 0.0,
                    K=1.5, tail=R3, corners=[-R3, 0.0, R3],
                    draw=lambda g, size: g.uniform(-R3, R3, size)),
}


def check_constants():
    """K = E|Z|/(2h(0)) from the shapes' own E|Z| and h(0)."""
    out = {}
    for name, s in SHAPES.items():
        eabs = 2 * integrate.quad(lambda z: z * s["h"](z), 0, s["tail"], limit=400)[0]
        out[name] = dict(E_abs_Z=eabs, h0=s["h"](0.0), K=eabs / (2 * s["h"](0.0)), K_stated=s["K"])
    return out


# ---------------------------------------------------------------- 1. H2
def truncated_ED(h, c, f1, f2, eps):
    """E[D(Y); |Y| > eps] for Y = MU (1 + c Z), Z with density h. Near 0 the integral is taken in u = ln|y|."""
    p = lambda y: h((y / MU - 1) / c) / (MU * c)
    d = f1 - f2
    tot = 0.0
    # y < f2, y != 0: D = d/|y|. Negative side: |y| from eps to far below; positive side: eps to f2.
    lo_neg = MU * (1 - 60 * c)
    if lo_neg < -eps:
        tot += integrate.quad(lambda u: d * p(-math.exp(u)), math.log(eps), math.log(-lo_neg), limit=400)[0]
    if eps < f2:
        tot += integrate.quad(lambda u: d * p(math.exp(u)), math.log(eps), math.log(f2), limit=400)[0]
    tot += integrate.quad(lambda y: ((f1 - y) - (y - f2)) / y * p(y), f2, f1, limit=400)[0]
    tot += integrate.quad(lambda y: -d / y * p(y), f1, MU * (1 + 60 * c), points=[MU], limit=400)[0]
    return tot


def check_h2_quadrature():
    rows = []
    for name in ("normal", "Laplace", "logistic"):
        h = SHAPES[name]["h"]
        for c in (0.5, 1.0):
            p0 = h(-1 / c) / (MU * c)
            for f1, f2 in ((100.0, 90.0), (100.0, 50.0)):
                vals = [(k, truncated_ED(h, c, f1, f2, 10.0 ** -k)) for k in range(1, 11)]
                slope_ref = 2 * p0 * (f1 - f2) * math.log(10)
                for (k, v), (_, v_prev) in zip(vals[1:], vals[:-1]):
                    rows.append(dict(shape=name, c=c, f1=f1, f2=f2, eps=10.0 ** -k, E_D_truncated=v,
                                     growth_per_decade=v - v_prev, growth_ref=slope_ref,
                                     ratio=(v - v_prev) / slope_ref))
                rows.append(dict(shape=name, c=c, f1=f1, f2=f2, eps=0.1, E_D_truncated=vals[0][1],
                                 growth_per_decade=None, growth_ref=slope_ref, ratio=None))
    return rows


def check_h2_simulation(n_sets=10_000, ns=(10, 100, 1_000, 10_000, 100_000), chunk=1_000):
    """Share of test sets on which f2 has the lower MAPE (sum of D over the test set > 0)."""
    rows = []
    g = np.random.default_rng(SEED)
    for name in ("normal", "Laplace", "logistic"):
        draw = SHAPES[name]["draw"]
        for c in (0.5, 1.0):
            for f1, f2 in ((100.0, 90.0), (100.0, 50.0)):
                s = np.zeros(n_sets)
                done = 0
                for n in ns:
                    while done < n:
                        m = min(chunk, n - done)
                        y = MU * (1 + c * draw(g, (n_sets, m)))
                        s += ((np.abs(y - f1) - np.abs(y - f2)) / np.abs(y)).sum(axis=1)
                        done += m
                    rows.append(dict(shape=name, c=c, f1=f1, f2=f2, n=n, n_sets=n_sets,
                                     share_f2_lower=float((s > 0).mean())))
    return rows


# ---------------------------------------------------------------- 2. H3
def weighted_medians(y):
    """The interval [lo, hi] of weighted medians of y with weights 1/|y| (section 5)."""
    w = 1 / np.abs(y)
    o = np.argsort(y)
    ys, ws = y[o], w[o]
    W = ws.sum()
    below = np.concatenate([[0.0], np.cumsum(ws)[:-1]])   # weight strictly below ys[i] (ties: none, continuous)
    above = W - np.cumsum(ws)                              # weight strictly above ys[i]
    ok = (below <= W / 2 * (1 + 1e-12)) & (above <= W / 2 * (1 + 1e-12))
    return ys[ok].min(), ys[ok].max()


def check_h3(n_sets=10_000):
    g = np.random.default_rng(SEED + 1)
    bad = 0
    worst = 0.0
    for _ in range(n_sets):
        n = int(g.integers(1, 51))
        y = g.normal(g.uniform(-2, 2), g.uniform(0.2, 3), n)
        y = y[y != 0]
        mape = lambda f: 100 * np.mean(np.abs(y - f) / np.abs(y))
        best = min(mape(v) for v in y)                     # a minimum of a piecewise linear function is at a corner
        lo, hi = weighted_medians(y)
        grid = np.concatenate([y, (np.sort(y)[1:] + np.sort(y)[:-1]) / 2, [y.min() - 1, y.max() + 1]])
        vals = np.array([mape(f) for f in grid])
        argmin = grid[np.abs(vals - best) <= 1e-9 * max(1.0, best)]
        gap = max(abs(mape(lo) - best), abs(mape(hi) - best))
        worst = max(worst, gap)
        if gap > 1e-9 * max(1.0, best) or vals.min() < best - 1e-9 * max(1.0, best) \
                or argmin.min() < lo - 1e-12 or argmin.max() > hi + 1e-12:
            bad += 1
    return dict(n_sets=n_sets, disagreements=bad, largest_gap=worst)


# ---------------------------------------------------------------- 3. H4
def weighted_median(name, c, delta):
    """m_c / mu: the median of Y = 1 + cZ on Y > delta weighted by 1/y. In u = ln y the weight is the density of Y."""
    s = SHAPES[name]
    h = s["h"]
    f = lambda u: h((math.exp(u) - 1) / c) / c
    lo = math.log(delta)
    hi = math.log(1 + s["tail"] * c)
    z_lo = (delta - 1) / c
    br = sorted({lo, hi} | {math.log(1 + c * z) for z in s["corners"] + [k for k in range(-60, 61)]
                            if 1 + c * z > delta and math.log(1 + c * z) < hi and z > z_lo})
    br = [b for b in br if lo <= b <= hi]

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


def check_h4():
    rows, summary = [], []
    for name, s in SHAPES.items():
        K = s["K"]
        for delta in DELTAS:
            sub = []
            for c in C_GRID:
                m = weighted_median(name, c, delta)
                pred = 1 - K * c * c
                exact = math.sqrt(1 - 3 * c * c) if name == "uniform" and 1 - R3 * c > delta else None
                r = dict(shape=name, delta=delta, c=c, m_over_mu=m, scaled_shift=(1 - m) / c ** 2, K=K,
                         predicted=pred, remainder=m - pred, shift_error=(pred - m) / (1 - m),
                         exact=exact, exact_minus_quadrature=None if exact is None else exact - m)
                rows.append(r)
                sub.append(r)
            small = [r for r in sub if r["c"] <= 0.1 and abs(r["remainder"]) > 0]
            x = np.log([r["c"] for r in small])
            yv = np.log([abs(r["remainder"]) for r in small])
            order = float(np.polyfit(x, yv, 1)[0])
            useful = None
            for r in sub:
                if abs(r["shift_error"]) <= 0.10:
                    useful = r["c"]
                else:
                    break
            summary.append(dict(shape=name, delta=delta, remainder_order_fit_c_le_0_1=order,
                                largest_c_shift_within_10pct=useful))
    return rows, summary


# ---------------------------------------------------------------- 4. published values
PUBLISHED = [  # (source, shape, standard deviation, published MAPE minimiser, published quantile level or None)
    ("E1.T2.r3", "normal", 1, 99.99064515883683, 0.4960098),
    ("E1.T2.r7", "normal", 5, 99.7487017648834, 0.4799731),
    ("E1.T2.r11", "normal", 10, 98.97600233055594, 0.4594678),
    ("E1.T2.r15", "normal", 15, 97.65113149124709, 0.4379303),
    ("E1.T2.r19", "Laplace", 1, 99.99492946310068, 0.4964618),
    ("E1.T2.r23", "Laplace", 2.5, 99.96765289444379, 0.4911487),
    ("E1.T2.r27", "Laplace", 5, 99.8715502037845, 0.4821895),
    ("E1.T2.r31", "Laplace", 7.5, 99.70768686154463, 0.473056),
    ("E2.T2.r39", "uniform", 5, 99.62, None),
    ("E2.T2.r43", "uniform", 15, 96.57, None),
    ("E2.T2.r47", "uniform", 30, 85.46, None),
    ("E2.T2.r51", "uniform", 45, 62.63, None),
]
CDF = {"normal": stats.norm(0, 1).cdf, "Laplace": stats.laplace(0, B_LAPLACE).cdf,
       "uniform": stats.uniform(-R3, 2 * R3).cdf}


def check_published():
    rows = []
    for src, name, sd, value, level in PUBLISHED:
        c = sd / MU
        m = MU * weighted_median(name, c, 0.5 if name != "uniform" else 1e-3)
        pred = MU * (1 - SHAPES[name]["K"] * c * c)
        rows.append(dict(source=src, shape=name, sd=sd, c=c, published=value, published_level=level,
                         quadrature=m, quadrature_level=float(CDF[name]((m - MU) / sd)),
                         predicted=pred, predicted_level=float(CDF[name]((pred - MU) / sd)),
                         published_minus_quadrature=value - m, published_minus_predicted=value - pred))
    return rows


# ---------------------------------------------------------------- report
def fmt_rows(rows, keys):
    def f(v):
        if v is None:
            return "-"
        if isinstance(v, float):
            return f"{v:.6g}" if abs(v) >= 1e-4 or v == 0 else f"{v:.3e}"
        return str(v)
    w = [max(len(k), *(len(f(r[k])) for r in rows)) for k in keys]
    lines = ["  ".join(k.ljust(n) for k, n in zip(keys, w))]
    lines += ["  ".join(f(r[k]).ljust(n) for k, n in zip(keys, w)) for r in rows]
    return "\n".join(lines)


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    res = dict(seed=SEED, constants=check_constants())
    res["h2_quadrature"] = check_h2_quadrature()
    res["h3"] = check_h3()
    res["h4"], res["h4_summary"] = check_h4()
    res["published"] = check_published()
    res["h2_simulation"] = check_h2_simulation()
    with open(os.path.join(out_dir, "check_mape_analytic.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    txt = [
        "Constants K = E|Z|/(2h(0))",
        fmt_rows([dict(shape=k, **v) for k, v in res["constants"].items()], ["shape", "E_abs_Z", "h0", "K", "K_stated"]),
        "\n1a. H2: E[D; |Y| > eps] and its growth per decade of eps against 2 p(0) (f1 - f2) ln 10",
        fmt_rows(res["h2_quadrature"], ["shape", "c", "f1", "f2", "eps", "E_D_truncated", "growth_per_decade",
                                        "growth_ref", "ratio"]),
        "\n1b. H2: share of 10,000 test sets of n outcomes on which f2 has the lower MAPE",
        fmt_rows(res["h2_simulation"], ["shape", "c", "f1", "f2", "n", "share_f2_lower"]),
        "\n2. H3: weighted median against direct minimisation",
        json.dumps(res["h3"]),
        "\n3a. H4: m_c/mu against 1 - K c^2",
        fmt_rows(res["h4"], ["shape", "delta", "c", "m_over_mu", "scaled_shift", "K", "predicted", "remainder",
                             "shift_error", "exact_minus_quadrature"]),
        "\n3b. H4: order of the remainder (fitted on c <= 0.1) and the largest c with the predicted shift within 10%",
        fmt_rows(res["h4_summary"], ["shape", "delta", "remainder_order_fit_c_le_0_1",
                                     "largest_c_shift_within_10pct"]),
        "\n4. Published MAPE minimisers of entrylib:2026.000009 against m_c (quadrature) and 1 - K c^2 (H4)",
        fmt_rows(res["published"], ["source", "shape", "sd", "published", "quadrature", "predicted",
                                    "published_level", "quadrature_level", "predicted_level"]),
    ]
    with open(os.path.join(out_dir, "check_mape_analytic.txt"), "w") as fh:
        fh.write("\n".join(txt) + "\n")
    print("\n".join(txt))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CLAIMSET_RUN_DIR", "."))
