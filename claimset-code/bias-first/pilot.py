"""Pilot, first run outside the record on 2026-12-07 before the study existed; recorded here unchanged in substance.

Lognormal actuals (log-scale 0, sigma 0.25, 0.5, 1), test sets of n = 12, 48, 1000 actuals, 2000 test sets each.
Candidate forecasts: constant forecasts c * mu, c on a grid 0.6, 0.605, ..., 1.4, with mu the mean of the actuals.
Selected candidate by sMAPE alone; by sMAPE among candidates whose mean error passes a t-test (|t| < 1.96);
and by sMAPE among candidates whose bias is within 5% of the test set's mean.
"""
import json, os
import numpy as np

rng = np.random.default_rng(1)


def smape(y, f):
    return np.mean(2 * np.abs(y - f) / (np.abs(y) + np.abs(f)), axis=-1)


grid = np.linspace(0.6, 1.4, 161)
results = []
for sig in [0.25, 0.5, 1.0]:
    mu = np.exp(sig**2 / 2)
    for n in [12, 48, 1000]:
        sel = {"sMAPE alone": [], "t-test filter": [], "5% bias filter": []}
        for r in range(2000):
            y = rng.lognormal(0, sig, n)
            f = grid[:, None] * mu
            e = y[None, :] - f
            me = e.mean(1)
            se = e.std(1, ddof=1) / np.sqrt(n)
            s = smape(y[None, :], f)
            ok_t = np.abs(me / se) < 1.96
            ok_b = np.abs(me) / y.mean() < 0.05
            sel["t-test filter"].append(grid[ok_t][np.argmin(s[ok_t])] if ok_t.any() else np.nan)
            sel["5% bias filter"].append(grid[ok_b][np.argmin(s[ok_b])] if ok_b.any() else np.nan)
            sel["sMAPE alone"].append(grid[np.argmin(s)])
        for rule, v in sel.items():
            results.append({"variable": "mean selected forecast over the mean", "value": float(np.nanmean(v)),
                            "conditions": {"sigma": sig, "n": n, "rule": rule}})
        results.append({"variable": "median over the mean", "value": float(1 / mu),
                        "conditions": {"sigma": sig, "n": n}})
        print(sig, n, {k: round(float(np.nanmean(v)), 3) for k, v in sel.items()})

path = os.environ.get("CLAIMSET_RESULTS")
if path:
    with open(path, "w") as fh:
        json.dump(results, fh)
