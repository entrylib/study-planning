"""Part A of Q3 (study zero-bias): where each measure's constrained target lies on draws of n actuals.

For each setting, n and draw (TM34), and each tolerance delta, the candidates are the grid {k h : k = 0, 1, ...},
h = setting mean / 1000, kept where they lie in the admissible interval I = [ybar(1 - delta), ybar(1 + delta)]; the
candidate with the lowest value of the measure on the actuals is selected, the lowest candidate on a tie. Its
position is "lower" (the smallest candidate in I, so within h of the lower end), "upper" (the largest) or "inside".

The measures are computed exactly: RMSE, MAE and MAPE from sorted actuals and prefix sums (each is a sum of
terms that are linear or quadratic between actuals), sMAPE and msMAPE term by term. MAPE is computed only on draws
with no zero actual, msMAPE only on draws with no negative actual; msMAPE takes the sMAPE selection where no actual
lies below nu, since the two measures are then the same function of the forecast. With --msmape-on-negatives (not
part of the plans PL2 and PL3) msMAPE is computed on every draw: its formula |f - y| / (f + max(y, nu)) is applied
to a negative actual as it stands, where max(y, nu) is nu.

Writes the estimates of PL3 (one row per setting, tolerance, n and measure), the decision quantities of PL2 (at
n = 10000, over the settings and tolerances each hypothesis covers, from the positions in predictions.json) and the
diagnostics of PL2 to $CLAIMSET_RESULTS, and table.csv and per_draw.npz to $CLAIMSET_RUN_DIR.

Usage: python3 -I part_a.py --predictions predictions.json [--settings simulation|exploration] [--reps 1000]
       [--ns 6,12,100,1000,10000] [--workers 4] [--msmape-on-negatives]
"""
import argparse
import csv
import gzip
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DELTAS, MEASURES, NS, compress, draws, get_settings, nu_of, term  # noqa: E402

DMAX = max(DELTAS)
TIE_REL = 1e-12  # values within this relative distance of the minimum count as tied
POS = ("lower", "inside", "upper")


# ------------------------------------------------------------------ measure values on one draw
def linear_parts(v, w):
    """Prefix sums for the piecewise linear measures on sorted distinct actuals v with weights w."""
    absv = np.abs(v)
    inv = np.where(absv > 0, 1.0 / np.where(absv > 0, absv, 1.0), 0.0)  # MAPE is not computed with a zero actual
    c = lambda a: np.concatenate([[0.0], np.cumsum(a)])  # noqa: E731
    return dict(w=c(w), wy=c(w * v), wi=c(w * inv), wyi=c(w * v * inv))


def piecewise(measure, v, P, fs):
    """MAE or MAPE at each forecast in fs: sum over actuals below f of a(f - y) plus over the rest of a(y - f)."""
    k = np.searchsorted(v, fs, side="left")  # actuals below f
    if measure == "MAE":
        A, B = P["w"], P["wy"]
    else:
        A, B = P["wi"], P["wyi"]
    below = fs * A[k] - B[k]
    above = (B[-1] - B[k]) - fs * (A[-1] - A[k])
    return below + above


def values(measure, v, w, P, ybar, var, fs):
    if measure == "RMSE":
        return var + (fs - ybar) ** 2  # mean squared error; its square root has the same minimiser
    if measure in ("MAE", "MAPE"):
        return piecewise(measure, v, P, fs)
    out = np.empty(len(fs))
    step = max(1, 4_000_000 // len(v))
    for i in range(0, len(fs), step):
        out[i:i + step] = term(measure, v[None, :], fs[i:i + step, None]) @ w
    return out


def select(vals):
    """Index of the lowest candidate whose value is within TIE_REL of the minimum, and whether that was a tie."""
    m = vals.min()
    tied = np.flatnonzero(vals <= m + TIE_REL * abs(m) + 1e-300)
    return int(tied[0]), len(tied) > 1


# ------------------------------------------------------------------ one setting and n
def one_block(args):
    which, index, n, reps, on_negatives = args
    setting = get_settings(which)[index]
    mu = setting.mean
    h = mu / 1000.0
    nm, nd = len(MEASURES), len(DELTAS)
    # per draw: selected forecast (nan where not computed or no candidate), position code, tie flag
    fsel = np.full((reps, nd, nm), np.nan)
    pos = np.full((reps, nd, nm), -1, dtype=np.int8)
    tie = np.zeros((reps, nd, nm), dtype=bool)
    ybars = np.full(reps, np.nan)
    rmse_ratio = np.full((reps, nd, nm), np.nan)
    skipped = 0
    empty = 0  # (draw, tolerance) pairs whose interval held no grid point
    rmse_far = 0
    for nn, block in draws(setting, index, NS, reps):
        if nn != n:
            continue  # the earlier blocks are drawn to keep the generator's state, then dropped
        for r in range(reps):
            y = np.sort(block[r])
            ybar = float(y.mean())
            if not ybar > 0:
                skipped += 1
                continue
            ybars[r] = ybar
            v, w = compress(y, setting.discrete)
            P = linear_parts(v, w)
            var = float(((v - ybar) ** 2) @ w)
            kmin = math.ceil(ybar * (1 - DMAX) / h - 1e-9)
            kmax = math.floor(ybar * (1 + DMAX) / h + 1e-9)
            fs = np.arange(kmin, kmax + 1) * h
            ins = [(fs >= ybar * (1 - d)) & (fs <= ybar * (1 + d)) for d in DELTAS]
            has_zero = bool(np.any(v == 0))
            has_neg = bool(v[0] < 0)
            vals = {}
            for j, measure in enumerate(MEASURES):
                if measure == "MAPE" and has_zero:
                    continue
                if measure.startswith("msMAPE"):
                    if has_neg and not on_negatives:
                        continue
                    if v[0] >= nu_of(measure):  # no actual below nu: msMAPE is sMAPE
                        vals[measure] = vals["sMAPE"]
                        continue
                vals[measure] = values(measure, v, w, P, ybar, var, fs)
            for i, d in enumerate(DELTAS):
                idx = np.flatnonzero(ins[i])
                if len(idx) == 0:
                    empty += 1
                    continue
                for j, measure in enumerate(MEASURES):
                    if measure not in vals:
                        continue
                    k, t = select(vals[measure][idx])
                    f = fs[idx[k]]
                    fsel[r, i, j] = f
                    tie[r, i, j] = t
                    pos[r, i, j] = 0 if k == 0 else (2 if k == len(idx) - 1 else 1)
                    rmse_ratio[r, i, j] = math.sqrt(var + (f - ybar) ** 2) / math.sqrt(var) if var > 0 else np.nan
                    if measure == "RMSE" and abs(f - ybar) > h:
                        rmse_far += 1
        break
    return dict(index=index, n=n, setting=setting.name, mu=mu, fsel=fsel, pos=pos, tie=tie, ybars=ybars,
                rmse_ratio=rmse_ratio, skipped=skipped, empty=empty, rmse_far=rmse_far)


# ------------------------------------------------------------------ what each hypothesis covers
def group(measure):
    return "msMAPE" if measure.startswith("msMAPE") else measure


def covered(setting, measure):
    """Whether the hypothesis for this measure (H42 to H45) names this setting, as their statements read."""
    kind, fam = setting.kind, setting.family
    g = group(measure)
    if g == "RMSE":
        return False
    if g in ("MAE", "sMAPE"):  # H42, H44: right-skewed, symmetric and intermittent actuals
        return kind in ("right-skewed", "symmetric", "intermittent")
    if g == "MAPE":  # H43: finite E[1/|y|]; right-skewed actuals and uniform actuals with c < 1/sqrt(3)
        return setting.einv_finite and not setting.zero_atom and (kind == "right-skewed" or fam == "uniform")
    # H45: right-skewed actuals with nu at most a third of the mean; intermittent actuals
    return (kind == "right-skewed" and nu_of(measure) <= setting.mean / 3) or kind == "intermittent"


def precise(approx, atom_sd, position, n, share_min=0.99):
    """The exclusion for precision: n actuals can be expected to show the limit when the normal approximation of
    predict.py gives a share of at least 0.99 at the position of the setting value. (atom_sd is reported, not used.)"""
    if approx is None or str(n) not in approx:
        return False
    return approx[str(n)][position] >= share_min


# ------------------------------------------------------------------ main
def mc(x):
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return None, None, 0
    se = float(x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 1 else None
    return float(x.mean()), se, len(x)


def entry(variable, value, se, cond):
    e = {"variable": variable, "value": value, "conditions": cond}
    if se is not None and value is not None:
        e["interval"] = {"level": 0.95, "lower": value - 1.96 * se, "upper": value + 1.96 * se}
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--settings", default="simulation", choices=["simulation", "exploration"])
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--ns", default=",".join(str(n) for n in NS))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--msmape-on-negatives", action="store_true")
    a = ap.parse_args()
    ns = [int(x) for x in a.ns.split(",")]
    settings = get_settings(a.settings)
    opener = gzip.open if a.predictions.endswith(".gz") else open
    with opener(a.predictions, "rt") as fh:  # the run compresses a predictions.json over 1 MB to .gz
        pred = json.load(fh)
    assert pred["settings"] == a.settings, "predictions.json was written for other settings"
    where = {(r["setting"], r["delta"], r["measure"]): r["position"] for r in pred["rows"]}
    approx = {(r["setting"], r["delta"], r["measure"]): r.get("approximate_shares") for r in pred["rows"]}
    atoms = {(r["setting"], r["delta"], r["measure"]): r.get("atom_distance_sd") for r in pred["rows"]}

    tasks = [(a.settings, i, n, a.reps, a.msmape_on_negatives) for i in range(len(settings)) for n in ns]
    tasks.sort(key=lambda t: -(t[2] * (1 if settings[t[1]].discrete else 50)))
    with Pool(a.workers) as pool:
        blocks = list(pool.imap_unordered(one_block, tasks))
    blocks.sort(key=lambda b: (b["index"], b["n"]))

    results, rows = [], []
    run_dir = os.environ.get("CLAIMSET_RUN_DIR", ".")
    shares = {}  # (setting, delta, n, measure) -> shares
    tot = dict(skipped=0, empty=0, rmse_far=0, ties=0)
    j_s = MEASURES.index("sMAPE")
    for b in blocks:
        s = settings[b["index"]]
        tot["skipped"] += b["skipped"]
        tot["empty"] += b["empty"]
        tot["rmse_far"] += b["rmse_far"]
        tot["ties"] += int(b["tie"].sum())
        results.append(entry("draws skipped for a mean that is not positive", b["skipped"], None,
                             {"setting": s.name, "n": b["n"]}))
        for i, d in enumerate(DELTAS):
            for j, measure in enumerate(MEASURES):
                cond = {"setting": s.name, "delta": d, "n": b["n"], "measure": measure}
                p = b["pos"][:, i, j]
                done = p >= 0
                m = int(done.sum())
                row = dict(cond, draws=m, prediction=where.get((s.name, d, measure)))
                ap = approx.get((s.name, d, measure))
                if ap and str(b["n"]) in ap:
                    row.update({f"approximate share {k}": v for k, v in ap[str(b["n"])].items()})
                if m == 0:
                    rows.append(row)
                    continue
                for code, name in enumerate(POS):
                    sh = float(np.mean(p[done] == code))
                    se = math.sqrt(sh * (1 - sh) / m)
                    shares[(s.name, d, b["n"], measure, name)] = sh
                    results.append(entry(f"share {'at the ' + name + ' end' if name != 'inside' else 'inside'}",
                                         sh, se, cond))
                    row[name] = sh
                f = b["fsel"][:, i, j]
                rb_draw = (f - b["ybars"]) / b["ybars"]
                rb_set = (f - s.mean) / s.mean
                for var, x in (("mean relative bias against the mean of the draw", rb_draw),
                               ("mean relative bias against the setting mean", rb_set),
                               ("RMSE ratio to the mean of the draw", b["rmse_ratio"][:, i, j])):
                    val, se, _ = mc(x)
                    results.append(entry(var, val, se, cond))
                    row[var] = val
                if measure.startswith("msMAPE"):
                    both = done & (b["pos"][:, i, j_s] >= 0)
                    if both.any():
                        same = float(np.mean(f[both] == b["fsel"][both, i, j_s]))
                        se = math.sqrt(same * (1 - same) / int(both.sum()))
                        results.append(entry("share of draws where msMAPE selects what sMAPE selects", same, se, cond))
                        row["msMAPE selects what sMAPE selects"] = same
                row["ties broken"] = int(b["tie"][:, i, j].sum())
                rows.append(row)

    # decision quantities of PL2, at the largest n run (n = 10000 in the confirmatory run)
    n_dec = max(ns)
    compared = []
    excluded = {g: 0 for g in ("MAE", "MAPE", "sMAPE", "msMAPE")}
    for g in ("MAE", "MAPE", "sMAPE", "msMAPE"):
        mins, opps = [], []
        for s in settings:
            for d in DELTAS:
                for measure in MEASURES:
                    if group(measure) != g or not covered(s, measure):
                        continue
                    pp = where.get((s.name, d, measure))
                    if pp not in POS:  # near tie, none, undefined, not computed
                        continue
                    if not precise(approx.get((s.name, d, measure)), atoms.get((s.name, d, measure)), pp, n_dec):
                        excluded[g] += 1
                        continue
                    key = (s.name, d, n_dec, measure)
                    if key + ("lower",) not in shares:
                        continue
                    mins.append(shares[key + (pp,)])
                    if pp == "inside":
                        opps.append(max(shares[key + ("lower",)], shares[key + ("upper",)]))
                    else:
                        opps.append(shares[key + ("upper" if pp == "lower" else "lower",)])
                    compared.append(dict(group=g, setting=s.name, delta=d, measure=measure, prediction=pp,
                                         share_predicted=mins[-1], share_opposite=opps[-1]))
        if mins:
            results.append(entry("minimum share at the predicted position", min(mins), None, {"measure": g}))
            results.append(entry("maximum share at the opposite end", max(opps), None, {"measure": g}))
        results.append(entry("settings and tolerances compared", len(mins), None, {"measure": g}))
        results.append(entry("settings and tolerances excluded for precision", excluded[g], None, {"measure": g}))

    results.append(entry("draws where the RMSE candidate is more than h from the mean of the draw", tot["rmse_far"],
                         None, {}))
    results.append(entry("draws whose admissible interval held no grid point", tot["empty"], None, {}))
    results.append(entry("draws skipped for a mean that is not positive", tot["skipped"], None, {}))
    results.append(entry("ties broken", tot["ties"], None, {}))

    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(run_dir, "table.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys)
        wr.writeheader()
        wr.writerows(rows)
    with open(os.path.join(run_dir, "compared.csv"), "w", newline="") as fh:
        if compared:
            wr = csv.DictWriter(fh, fieldnames=list(compared[0]))
            wr.writeheader()
            wr.writerows(compared)
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(results, fh)
    for r in results:
        if not r["conditions"] or list(r["conditions"]) == ["measure"]:
            print(r["variable"], r["conditions"], r["value"])
    worst = sorted(compared, key=lambda c: c["share_predicted"])[:15]
    for c in worst:
        print("  ", c)


if __name__ == "__main__":
    main()
