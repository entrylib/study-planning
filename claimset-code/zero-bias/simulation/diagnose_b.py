"""Exploratory (study zero-bias, after PL4): the failing comparisons of a part B run, examined one by one.

For each failing level comparison (sMAPE quantiles, msMAPE): the draw is generated again (the same seeds as part_b.py),
the objective of the problem (measure on the actuals plus the penalty) is minimised exactly near the forecast part B
selected, and the level comparison is repeated there. Exactly: in the window f +- 2e-3 ybar, the objective is evaluated
at every actual and every kink of the penalty, and between each pair of consecutive kinks, where it is smooth, at the
roots of its derivative (Lemma A plus the penalty's derivative, found by bisection to adjacent floating-point numbers,
since a minimiser of values alone places a flat minimum only to about 1e-8 ybar); the window's lowest point is then compared with the
minimum of the objective on 20001 points over [0, fmax], so that it is a global minimiser up to that grid.

For each failing "Result 2.7 sum" comparison: the difference between the two sides, against the size of the terms
summed (the derivative of sMAPE at ybar, and the term of the zero actuals).

Usage: python3 -I diagnose_b.py --run claimset/zero-bias/lab/runs/RN22
Writes diagnosis.csv to $CLAIMSET_RUN_DIR and the results to $CLAIMSET_RESULTS.
"""
import argparse
import csv
import json
import os
import sys

import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import NS, draws, get_settings, nu_of  # noqa: E402
from part_b import REPS_A, TAU, Draw, Tally, check_levels  # noqa: E402


def penalty(problem, lam, delta, yb):
    """(penalty, its derivative inside a smooth piece, its kinks); the constrained problem as an infinite penalty."""
    if problem == "L1":
        return (lambda f: lam * np.abs(np.asarray(f, float) - yb) / yb,
                lambda f: lam * np.sign(f - yb) / yb, [yb])
    if problem == "squared":
        return (lambda f: lam * ((np.asarray(f, float) - yb) / yb) ** 2,
                lambda f: 2.0 * lam * (f - yb) / yb ** 2, [])
    lo, hi = yb * (1 - delta), yb * (1 + delta)
    if problem == "dead-zone":
        return (lambda f: lam * np.maximum(np.maximum(lo - np.asarray(f, float), np.asarray(f, float) - hi), 0.0) / yb,
                lambda f: lam * (float(f > hi) - float(f < lo)) / yb, [lo, hi])
    return (lambda f: np.where((np.asarray(f, float) < lo) | (np.asarray(f, float) > hi), np.inf, 0.0),
            lambda f: 0.0, [lo, hi])


def exact_near(d, measure, pen, dpen, kinks, f0, width):
    """The lowest point of the objective in f0 +- width ybar: its kinks (actuals, kinks of the penalty, the ends of the
    window) and, between consecutive kinks where it is smooth, the roots of its derivative (Lemma A plus the penalty's),
    found by bisection to machine precision; also the bounded minimiser of the values, in case of several roots."""
    yb = d.ybar
    a, b = max(0.0, f0 - width * yb), f0 + width * yb
    pts = np.unique(np.concatenate([[a, b], d.v[(d.v >= a) & (d.v <= b)], [k for k in kinks if a <= k <= b]]))
    obj = lambda f: float(d.L(measure, [f])[0] + pen(np.array([f]))[0])  # noqa: E731
    der = lambda f: float(d.deriv(measure, [f], +1)[0]) + float(dpen(f))  # noqa: E731
    cands = list(pts)
    for lo, hi in zip(pts[:-1], pts[1:]):
        if hi - lo <= 4e-16 * max(hi, 1.0):
            continue
        xs = np.linspace(lo, hi, 9)[1:-1]
        xs = np.concatenate([[np.nextafter(lo, hi)], xs, [np.nextafter(hi, lo)]])
        ds = [der(x) for x in xs]
        for (x1, d1), (x2, d2) in zip(zip(xs[:-1], ds[:-1]), zip(xs[1:], ds[1:])):
            if d1 < 0 <= d2:  # a root of the derivative, from below: bisection to adjacent floats
                for _ in range(200):
                    mid = 0.5 * (x1 + x2)
                    if mid <= x1 or mid >= x2:
                        break
                    if der(mid) < 0:
                        x1 = mid
                    else:
                        x2 = mid
                cands += [x1, x2]
        r = minimize_scalar(obj, bounds=(lo, hi), method="bounded", options={"xatol": 1e-13 * yb})
        cands.append(float(r.x))
    vals = [obj(x) for x in cands]
    i = int(np.argmin(vals))
    return (vals[i], float(cands[i])), obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--settings", default="simulation")
    a = ap.parse_args()
    settings = get_settings(a.settings)
    index = {s.name: i for i, s in enumerate(settings)}
    fails = [json.loads(line) for line in open(os.path.join(a.run, "failures.jsonl"))]
    cache = {}
    rows = []
    for fl in fails:
        key = (fl["setting"], fl["n"])
        if key not in cache:
            i = index[fl["setting"]]
            for nn, block in draws(settings[i], i, NS, REPS_A):
                if nn == fl["n"]:
                    cache[key] = block[:100].copy()
                    break
        y = cache[key][fl["draw"]]
        s = settings[index[fl["setting"]]]
        d = Draw(y, s.discrete)
        m = fl["measure"]
        row = dict(check=fl["check"], setting=fl["setting"], n=fl["n"], draw=fl["draw"], measure=m,
                   problem=fl.get("problem", fl.get("what")), lam=fl.get("lam"), delta=fl.get("delta"))
        if fl.get("what") == "Result 2.7 sum":
            nu = nu_of(m)
            ds = float(d.deriv("sMAPE", [d.ybar], +1)[0])
            zeros = float(d.w[d.v == 0].sum()) * nu / (d.ybar + nu) ** 2
            row.update(kind="rounding against zero", difference=abs(fl["dn"] - fl["sum"]),
                       size_of_terms=max(abs(ds), zeros), relative=abs(fl["dn"] - fl["sum"]) / max(abs(ds), zeros))
            rows.append(row)
            continue
        if "levels" not in fl or fl.get("problem") is None:
            row.update(kind="other")
            rows.append(row)
            continue
        pen, dpen, kinks = penalty(fl["problem"], fl["lam"], fl["delta"], d.ybar)
        (v_ex, f_ex), obj = exact_near(d, m, pen, dpen, kinks, fl["f"], 2e-3)
        v_b = obj(fl["f"])
        grid = np.linspace(0.0, d.fmax, 20001)
        if fl["problem"] == "constrained":
            grid = grid[(grid >= d.ybar * (1 - fl["delta"])) & (grid <= d.ybar * (1 + fl["delta"]))]
        v_grid = float(np.min(d.L(m, grid) + pen(grid)))
        T = Tally()
        check_levels(T, d, m, f_ex, fl["problem"], fl["lam"], fl["delta"], {})
        chk = [c for c in T.made if T.made[c]]
        passes = bool(chk) and all(T.fail[c] == 0 for c in chk)
        row.update(kind="level", f_part_b=fl["f"], f_exact=f_ex, distance=abs(f_ex - fl["f"]) / d.ybar,
                   value_part_b=v_b, value_exact=v_ex, improvement=(v_b - v_ex) / abs(v_ex),
                   exact_below_grid=bool(v_ex <= v_grid * (1 + 1e-12)), level_passes_at_exact=passes)
        rows.append(row)
    run_dir = os.environ.get("CLAIMSET_RUN_DIR", ".")
    fields = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(os.path.join(run_dir, "diagnosis.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    lev = [r for r in rows if r["kind"] == "level"]
    rnd = [r for r in rows if r["kind"] == "rounding against zero"]
    res = []
    for chk in ("sMAPE quantiles", "msMAPE"):
        L = [r for r in lev if r["check"] == chk]
        Z = [r for r in rnd if r["check"] == chk]
        c = {"check": chk}
        res += [
            {"variable": "failing level comparisons examined", "value": len(L), "conditions": c},
            {"variable": "of which the level holds at the exact minimiser", "value":
                sum(r["level_passes_at_exact"] for r in L), "conditions": c},
            {"variable": "of which the exact minimiser is lower than part B's forecast", "value":
                sum(r["improvement"] > 0 for r in L), "conditions": c},
            {"variable": "of which the exact minimiser is no higher than the minimum on the coarse grid", "value":
                sum(r["exact_below_grid"] for r in L), "conditions": c},
            {"variable": "largest distance from part B's forecast to the exact minimiser, relative to the mean",
             "value": max([r["distance"] for r in L], default=0.0), "conditions": c},
            {"variable": "failing comparisons of the Result 2.7 sum examined", "value": len(Z), "conditions": c},
            {"variable": "largest difference in the Result 2.7 sum, relative to the size of its terms",
             "value": max([r["relative"] for r in Z], default=0.0), "conditions": c},
        ]
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        json.dump(res, open(path, "w"))
    for r in res:
        print(f"{r['conditions']['check']:<16} {r['variable']}: {r['value']}")
    for r in lev:
        print(f"  {r['check']:<16}{r['setting']:<30}n={r['n']:<6}{r['measure']:<18}{r['problem']:<10}"
              f"dist={r['distance']:.2e} impr={r['improvement']:.2e} below_grid={r['exact_below_grid']} "
              f"passes={r['level_passes_at_exact']}")


if __name__ == "__main__":
    main()
