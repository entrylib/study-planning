"""Setting values for Q3 (study zero-bias): the constrained target T_{M,delta}(F) of each setting's distribution.

For each setting, tolerance delta and measure, minimises the expected measure L_M over the admissible interval
A = [mu(1 - delta), mu(1 + delta)], computed from the distribution: by exact sums (discrete settings) or by
quadrature (continuous ones). No formula of proofs.md is used: L_M is evaluated on a grid of 201 points of
[mu(1 - 0.1), mu(1 + 0.1)], the best grid point in A is refined with a bounded scalar minimiser, and the result is
compared with the ends of A. The position of the setting value is "lower", "inside" or "upper"; "near tie" when it
lies inside within h = mu/1000 of an end. MAPE is "none" where E[1/|y|] is infinite and "undefined" where
P(y = 0) > 0; msMAPE is "not computed" where actuals can be negative.

It also gives, for each n, the distance from the ends of A to the nearest atom of a discrete setting, in standard
deviations of the ends of the interval of a draw (atom_distance), and a normal approximation to the share of draws whose selected forecast lies at each end of
the admissible interval of the draw (approx_shares): a guide to how fast the shares of part A should approach their
limits, not a test.

Usage: python3 -I predict.py [--settings simulation|exploration] [--out predictions.json]
Writes predictions.json (in $CLAIMSET_RUN_DIR when set) and results to $CLAIMSET_RESULTS.
"""
import argparse
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from scipy import stats
from scipy.optimize import minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DELTAS, MEASURES, NS, get_settings, nu_of, term, weight  # noqa: E402

GRID_T = np.linspace(-0.1, 0.1, 201)


def expected(setting, measure):
    if setting.discrete:
        v, p = setting.values, setting.probs
        return lambda f: float(term(measure, v, f) @ p)
    return lambda f: setting.expect(lambda y: float(term(measure, y, f)), f)


def psi(measure, y, f):
    """Derivative in f of the term of a measure (one-sided where the term has a kink, from the side of f's sign)."""
    sg = np.sign(f - y)
    if measure == "RMSE":
        return 2.0 * (f - y)
    if measure == "MAE":
        return sg
    if measure == "MAPE":
        return sg / np.abs(y)
    m = np.abs(y) if measure == "sMAPE" else np.maximum(y, nu_of(measure))
    return (sg * (m + f) - np.abs(f - y)) / (m + f) ** 2


def expect_g(setting, g, f):
    if setting.discrete:
        return float(g(setting.values) @ setting.probs)
    return setting.expect(lambda y: float(g(y)), f)


def approx_shares(setting, measure, delta, ns):
    """Normal approximation to the shares of draws at each end of I, from the distribution.

    The selected forecast is at the lower end of I when the derivative of the measure on the actuals at
    ybar(1 - delta) is not negative, and at the upper end when it is not positive at ybar(1 + delta). Each derivative is
    an average over the actuals; to first order its value is L'(e) + mean of [psi(y, e) - L'(e) + L''(e) k (y - mu)],
    with e the end of A and k = 1 - delta or 1 + delta, so its sign is that of a normal variable.
    """
    if setting.discrete:
        return approx_shares_discrete(setting, measure, delta, ns)
    mu = setting.mean
    eps = 1e-9 * mu
    out = {}
    for side, k in (("lower", 1 - delta), ("upper", 1 + delta)):
        e = mu * k
        x = e + eps if side == "lower" else e - eps  # the derivative from inside A
        d1 = expect_g(setting, lambda y: psi(measure, y, x), x)
        dd = 1e-5 * mu
        d2 = (expect_g(setting, lambda y: psi(measure, y, x + dd), x + dd)
              - expect_g(setting, lambda y: psi(measure, y, x - dd), x - dd)) / (2 * dd)
        var = expect_g(setting, lambda y: (psi(measure, y, x) - d1 + d2 * k * (y - mu)) ** 2, x)
        sd = math.sqrt(max(var, 0.0))
        out[side] = (d1, sd)
    shares = {}
    for n in ns:
        lo = _phi(out["lower"][0], out["lower"][1], n)
        up = _phi(-out["upper"][0], out["upper"][1], n)
        shares[n] = {"lower": lo, "upper": up, "inside": max(0.0, 1.0 - lo - up)}
    return shares


def _deriv_discrete(setting, measure, g, side):
    """One-sided derivative of the expected measure at each g (Lemma A), and the per-atom terms at g[0]."""
    v, p = setting.values, setting.probs
    G = np.atleast_1d(g)[:, None]
    V = v[None, :]
    sg = ((V <= G).astype(float) - (V > G)) if side > 0 else ((V < G).astype(float) - (V >= G))
    if measure == "RMSE":
        terms = 2.0 * (G - V)
    else:
        terms = np.broadcast_to(weight(measure, V, G), sg.shape) * sg
    return terms @ p, terms[0]


def approx_shares_discrete(setting, measure, delta, ns):
    """As approx_shares, for a discrete setting, where the ends of the interval of a draw can cross an atom and the
    derivative jumps there. Given the mean x of a draw, the derivative of the measure on its actuals at x(1 - delta) is
    taken as normal, with mean L'(x(1 - delta)) + beta (x - mu) and variance (Var psi - cov(psi, y)^2 / Var y)/n, from the
    regression of psi(y, e) on y at the end e of A; x is normal with mean mu and variance Var y / n, and the share is
    averaged over x on a grid of 2001 points within 6 standard deviations."""
    v, p = setting.values, setting.probs
    mu = setting.mean
    var_y = float(((v - mu) ** 2) @ p)
    out = {}
    for n in ns:
        sdx = math.sqrt(var_y / n)
        z = np.linspace(-6, 6, 2001)
        wz = stats.norm.pdf(z)
        wz /= wz.sum()
        x = mu + z * sdx
        res = {}
        for side, k, sgn in (("lower", 1 - delta, +1), ("upper", 1 + delta, -1)):
            e = mu * k
            # right derivative at the lower end, left derivative at the upper end (from inside the interval)
            dvals, psi = _deriv_discrete(setting, measure, np.concatenate([[e], x * k]), side=sgn)
            d_e, d_x = dvals[0], dvals[1:]
            m_psi = float(psi @ p)
            cov = float(((psi - m_psi) * (v - mu)) @ p)
            beta = cov / var_y
            var_c = max(float(((psi - m_psi) ** 2) @ p) - cov * cov / var_y, 0.0)
            mean = d_x + beta * (x - mu)
            sd = math.sqrt(var_c / n)
            if sd == 0:
                pr = np.where(sgn * mean > 0, 1.0, np.where(mean == 0, 0.5, 0.0))
            else:
                pr = stats.norm.cdf(sgn * mean / sd)
            res[side] = float(pr @ wz)
        res["inside"] = max(0.0, 1.0 - res["lower"] - res["upper"])
        out[n] = res
    return out


def atom_distance(setting, delta, ns):
    """For a discrete setting: the distance from the ends of the admissible interval to the nearest atom, in standard
    deviations of the ends of the interval of a draw, ybar(1 -+ delta), for each n. The normal approximation above does
    not see an atom that the ends of a draw can cross; None for a continuous setting."""
    if not setting.discrete:
        return None
    mu = setting.mean
    sd = math.sqrt(float(((setting.values - mu) ** 2) @ setting.probs))
    out = {}
    for n in ns:
        dist = []
        for k in (1 - delta, 1 + delta):
            dist.append(float(np.min(np.abs(setting.values - mu * k))) / (k * sd / math.sqrt(n)))
        out[str(n)] = min(dist)
    return out


def _phi(m, sd, n):
    if sd == 0:
        return 1.0 if m > 0 else (0.5 if m == 0 else 0.0)
    return float(stats.norm.cdf(math.sqrt(n) * m / sd))


def status(setting, measure):
    if measure == "MAPE":
        if setting.zero_atom:
            return "undefined"
        if not setting.einv_finite:
            return "none"
    if measure.startswith("msMAPE") and not setting.nonneg:
        return "not computed"
    return None


def one_setting(args):
    which, index = args
    setting = get_settings(which)[index]
    mu = setting.mean
    h = mu / 1000.0
    rows = []
    for measure in MEASURES:
        st = status(setting, measure)
        if st:
            for delta in DELTAS:
                rows.append(dict(setting=setting.name, index=index, family=setting.family, kind=setting.kind,
                                 measure=measure, nu=nu_of(measure), delta=delta, position=st, value=None,
                                 relative_bias=None))
            continue
        L = expected(setting, measure)
        grid = mu * (1 + GRID_T)
        vals = np.array([L(g) for g in grid])
        for delta in DELTAS:
            lo, hi = mu * (1 - delta), mu * (1 + delta)
            m = np.abs(GRID_T) <= delta + 1e-12
            gi = np.flatnonzero(m)
            k = gi[np.argmin(vals[gi])]
            a = grid[max(k - 1, gi[0])]
            b = grid[min(k + 1, gi[-1])]
            r = minimize_scalar(L, bounds=(a, b), method="bounded", options={"xatol": 1e-10 * mu})
            cands = [(L(lo), lo, "lower"), (L(hi), hi, "upper"), (float(r.fun), float(r.x), "inside")]
            best = min(cands, key=lambda c: (c[0], {"lower": 0, "upper": 1, "inside": 2}[c[2]]))
            val, T, pos = best
            near = pos == "inside" and min(T - lo, hi - T) < h
            approx = approx_shares(setting, measure, delta, NS)
            atoms = atom_distance(setting, delta, NS)
            rows.append(dict(setting=setting.name, index=index, family=setting.family, kind=setting.kind,
                             measure=measure, nu=nu_of(measure), delta=delta,
                             position="near tie" if near else pos, end_or_inside=pos, value=T,
                             relative_bias=(T - mu) / mu,
                             approximate_shares={str(n): v for n, v in approx.items()},
                             atom_distance_sd=atoms))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--settings", default="simulation", choices=["simulation", "exploration"])
    ap.add_argument("--out", default="predictions.json")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    n = len(get_settings(a.settings))
    with Pool(a.workers) as pool:
        rows = [r for part in pool.map(one_setting, [(a.settings, i) for i in range(n)]) for r in part]
    run_dir = os.environ.get("CLAIMSET_RUN_DIR", ".")
    with open(os.path.join(run_dir, a.out), "w") as f:
        json.dump({"settings": a.settings, "rows": rows}, f)
    results = []
    for r in rows:
        if r["relative_bias"] is not None:
            results.append({"variable": "relative bias of the setting value", "value": r["relative_bias"],
                            "conditions": {"setting": r["setting"], "delta": r["delta"], "measure": r["measure"]}})
    for r in rows:
        if r.get("approximate_shares") and r["position"] in ("lower", "inside", "upper"):
            results.append({"variable": "approximate share at the position of the setting value",
                            "value": r["approximate_shares"][str(max(NS))][r["position"]],
                            "conditions": {"setting": r["setting"], "delta": r["delta"], "measure": r["measure"],
                                           "n": max(NS)}})
    for pos in ("lower", "inside", "upper", "near tie", "none", "undefined", "not computed"):
        for measure in MEASURES:
            results.append({"variable": "settings and tolerances with the setting value at this position",
                            "value": sum(1 for r in rows if r["measure"] == measure and r["position"] == pos),
                            "conditions": {"measure": measure, "position": pos}})
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as f:
            json.dump(results, f)
    # a readable summary on stdout
    for measure in MEASURES:
        print(measure)
        for r in rows:
            if r["measure"] == measure and r["delta"] in (0.01, 0.1):
                rb = "" if r["relative_bias"] is None else f"{r['relative_bias']:+.4f}"
                ap = r.get("approximate_shares")
                a = "" if not ap or r["position"] not in ("lower", "inside", "upper") else \
                    f"  approx. share at n=1000 {ap['1000'][r['position']]:.3f}, n=10000 {ap['10000'][r['position']]:.3f}"
                print(f"  {r['setting']:<32} delta {r['delta']:<5} {r['position']:<12} {rb}{a}")


if __name__ == "__main__":
    main()
