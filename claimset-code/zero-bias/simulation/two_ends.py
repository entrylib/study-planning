"""Exploratory (study zero-bias, after PL2): where both ends of the admissible interval are local minima of the expected
measure, the normal approximation of predict.py, which reads only the slope at each end, cannot tell which end draws
select. For each setting, tolerance and measure of the simulation settings: the one-sided slopes at the two ends of A,
whether each end is a local minimum over A, and the gap between the expected measure at the two ends relative to its
value; then the shares of part A (RN20) at n = 1000 and 10000 beside them.

Usage: python3 -I two_ends.py --predictions claimset/zero-bias/lab/runs/RN18/predictions.json.gz
       --table claimset/zero-bias/lab/runs/RN20/table.csv.gz
"""
import argparse
import csv
import gzip
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import get_settings  # noqa: E402
from predict import _deriv_discrete, expected, psi, expect_g  # noqa: E402
import part_a  # noqa: E402


def slope(setting, measure, x, side):
    if setting.discrete:
        return float(_deriv_discrete(setting, measure, np.array([x]), side)[0][0])
    return expect_g(setting, lambda y: psi(measure, y, x + side * 1e-9 * setting.mean), x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--table", required=True)
    a = ap.parse_args()
    rows = json.load(gzip.open(a.predictions, "rt"))["rows"]
    S = {s.name: s for s in get_settings("simulation")}
    tab = {}
    for r in csv.DictReader(gzip.open(a.table, "rt")):
        tab[(r["setting"], round(float(r["delta"]), 6), r["measure"], int(r["n"]))] = r
    results, out = [], []
    for r in rows:
        s = S[r["setting"]]
        if r["position"] not in part_a.POS or not part_a.covered(s, r["measure"]) or r["measure"] == "RMSE":
            continue
        m, d, mu = r["measure"], r["delta"], s.mean
        lo, hi = mu * (1 - d), mu * (1 + d)
        right_lo = slope(s, m, lo, +1)  # the lower end is a local minimum over A when the slope from inside is > 0
        left_hi = slope(s, m, hi, -1)  # the upper end, when the slope from inside is < 0
        L = expected(s, m)
        Llo, Lhi = L(lo), L(hi)
        both = right_lo > 0 and left_hi < 0
        gap = abs(Llo - Lhi) / max(min(Llo, Lhi), 1e-300)
        cond = {"setting": s.name, "delta": d, "measure": m}
        results.append({"variable": "both ends are local minima of the expected measure over A", "value": int(both),
                        "conditions": cond})
        results.append({"variable": "relative gap between the expected measure at the two ends of A", "value": gap,
                        "conditions": cond})
        t10 = tab.get((s.name, round(d, 6), m, 10000))
        t1 = tab.get((s.name, round(d, 6), m, 1000))
        out.append(dict(cond, position=r["position"], both_ends_minima=both, relative_gap=gap,
                        approx_10000=r["approximate_shares"]["10000"][r["position"]],
                        share_1000=float(t1[r["position"]]) if t1 and t1.get(r["position"]) else None,
                        share_10000=float(t10[r["position"]]) if t10 and t10.get(r["position"]) else None))
    run_dir = os.environ.get("CLAIMSET_RUN_DIR", ".")
    with open(os.path.join(run_dir, "two_ends.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    both = [o for o in out if o["both_ends_minima"]]
    results.append({"variable": "settings and tolerances where both ends are local minima", "value": len(both),
                    "conditions": {}})
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        json.dump(results, open(path, "w"))
    print(len(out), "in scope;", len(both), "with both ends local minima of the expected measure over A")
    for o in sorted(both, key=lambda o: o["relative_gap"]):
        print(f"  {o['measure']:<18}{o['setting']:<30}d={o['delta']:<6}{o['position']:<7}gap={o['relative_gap']:.4f} "
              f"approx={o['approx_10000']:.3f} share n=1000 {o['share_1000']} n=10000 {o['share_10000']}")
    low = [o for o in out if o["share_10000"] is not None and o["share_10000"] < 0.99 and o["approx_10000"] >= 0.99]
    print("shares below 0.99 at n = 10000 where the approximation gave at least 0.99:")
    for o in low:
        print(f"  {o['measure']:<18}{o['setting']:<30}d={o['delta']:<6}{o['position']:<7}both={o['both_ends_minima']} "
              f"gap={o['relative_gap']:.4f} share={o['share_10000']}")


if __name__ == "__main__":
    main()
