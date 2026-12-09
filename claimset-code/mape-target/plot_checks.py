"""Figures of the numerical checks of the proofs (check_mape.py, parts weighted, zero and ranking), one per proved
statement, drawn from the checks' recorded results.

    python3 plot_checks.py WEIGHTED_RUN ZERO_RUN RANKING_RUN OUT_DIR

reads each run's results.json and writes OUT_DIR/figures and OUT_DIR/weighted_median_curves.csv:

figures/weighted_median.png   the outcome's density and the density reweighted by 1/y, with the mean, the median and
                              MAPE's target (the median of the reweighted density); below, expected MAPE against the
                              forecast, lowest at the target (curves by quadrature, written to the CSV)
figures/zero_target.png       outcomes that reach 0: expected MAPE over |y| > eps against eps, flat at 100 for the
                              forecast 0 and without bound for every other forecast
figures/smaller_wins.png      E[D; |Y| > eps] growing without bound as eps shrinks, and the share of test sets on
                              which the smaller of two positive forecasts has the lower MAPE, against n
figures/symmetric_shift.png   (1 - m_c / mu) / c^2 against c, approaching E|Z| / (2 h(0)) as c shrinks
"""
import collections
import csv
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_mape as K  # noqa: E402
from plot_mape import FAMILY_COLOUR, GRID, INK, MUTED, ORANGE, style  # noqa: E402,F401


def load(run):
    """{variable: {frozenset(conditions): value}} of a run's results.json."""
    out = collections.defaultdict(dict)
    for r in json.load(open(os.path.join(run, "results.json"))):
        out[r["variable"]][frozenset((k, str(v)) for k, v in r["conditions"].items())] = r["value"]
    return out


def get(R, var, **cond):
    return R[var][frozenset((k, str(v)) for k, v in cond.items())]


def shape_of(name):
    return name.split(",")[0].split()[0]


def main(wrun, zrun, rrun, out):
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    W, Z, Rk = load(wrun), load(zrun), load(rrun)

    # 1. MAPE's target is the median of the density reweighted by 1/y
    cases = ["lognormal, median 100, sigma 1", "gamma, shape 3, mean 100"]
    fig, axes = plt.subplots(2, 2, figsize=(12, 6.6), sharex="col")
    rows = []
    for j, name in enumerate(cases):
        pdf, br, _, (a, b) = K.H1_CASES[name]
        ys = np.linspace(0.5, 400 if j == 0 else 300, 600)
        p = np.array([pdf(y) for y in ys])
        w = p / ys
        w = w / np.trapezoid(w, ys) if hasattr(np, "trapezoid") else w / np.trapz(w, ys)
        target = get(W, "weighted median", distribution=name)
        mean = K.MU * np.exp(K.LN_SIGMA ** 2 / 2) if j == 0 else K.MU
        median = K.MU if j == 0 else K.stats.gamma.median(K.GAMMA_K, scale=K.GAMMA_SCALE)
        ax = axes[0, j]
        ax.fill_between(ys, p, color=GRID, label="density of the outcome")
        ax.plot(ys, w, color=ORANGE, lw=2, label="density reweighted by 1/y")
        for x, lab, ls in ((mean, "mean", ":"), (median, "median", "--"), (target, "MAPE's target", "-")):
            ax.axvline(x, color=INK, ls=ls, lw=1.2, label=f"{lab} {x:.1f}")
        ax.set_title(name, loc="left", fontsize=10, color=INK)
        ax.set_ylabel("density"); ax.legend(fontsize=7.5, frameon=False); style(ax)
        fs = np.linspace(max(a, 5.0), 300 if j == 0 else 250, 80)
        M = []
        for f in fs:
            m = K.expected_mape(pdf, br, float(f)); M.append(m); rows.append((name, float(f), m))
        ax = axes[1, j]
        ax.plot(fs, M, color=INK, lw=2)
        for x, ls in ((mean, ":"), (median, "--"), (target, "-")):
            ax.axvline(x, color=INK, ls=ls, lw=1.2)
        ax.plot([target], [get(W, "expected MAPE at the weighted median", distribution=name)], "o", color=ORANGE)
        ax.set_xlabel("forecast f"); ax.set_ylabel("expected MAPE (%)"); style(ax)
    fig.suptitle("MAPE rewards the median of the outcomes reweighted by one over their size: below the median and the "
                 "mean", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "figures", "weighted_median.png"), dpi=150); plt.close(fig)
    with open(os.path.join(out, "weighted_median_curves.csv"), "w", newline="") as fh:
        wr = csv.writer(fh); wr.writerow(["distribution", "forecast", "expected MAPE"])
        wr.writerows((n, f"{f:.6g}", f"{m:.7g}") for n, f, m in rows)

    # 2. outcomes that reach 0: expected MAPE of the forecast 0 stays 100, every other forecast's grows without bound
    var = "expected MAPE over |y| > eps"
    dists = sorted({dict(k)["distribution"] for k in Z[var]})
    fig, axes = plt.subplots(3, 4, figsize=(13, 7.5), sharex=True, sharey=True)
    fc = {"0.0": INK, "50.0": "#3987e5", "100.0": ORANGE, "150.0": "#b8459a"}
    for ax, d in zip(axes.flat, dists):
        for f, col in fc.items():
            pts = sorted((float(dict(k)["eps"]), v) for k, v in Z[var].items()
                         if dict(k)["distribution"] == d and dict(k)["forecast"] == f)
            ax.plot(*zip(*pts), "o-", color=col, ms=3, lw=1.4, label=f"forecast {float(f):g}")
        ax.set_xscale("log"); ax.invert_xaxis(); ax.set_title(d, loc="left", fontsize=8.5, color=INK); style(ax)
    for ax in axes[-1]:
        ax.set_xlabel("eps (outcomes with |y| > eps)")
    for ax in axes[:, 0]:
        ax.set_ylabel("expected MAPE (%)")
    axes[0, 0].legend(fontsize=7.5, frameon=False)
    fig.suptitle("Outcomes that reach 0: as the cut-off eps shrinks, expected MAPE stays 100 for the forecast 0 and "
                 "grows without bound for every other forecast", fontsize=10, x=0.01, ha="left")
    fig.text(0.01, 0.005, "The growth per decade of eps is proportional to the density at 0, so with c = 0.25 it is "
             "too slow to see over this range; it is still without bound.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(os.path.join(out, "figures", "zero_target.png"), dpi=150); plt.close(fig)

    # 3. of two positive forecasts the smaller wins
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
    ed, sh = "E[D; |Y| > eps]", "share of test sets on which f2 has the lower MAPE"
    dists = sorted({dict(k)["distribution"] for k in Rk[sh]})
    for d in dists:
        col = FAMILY_COLOUR[shape_of(d)]
        for f2, ls in (("90.0", "-"), ("50.0", "--")):
            pts = sorted((float(dict(k)["eps"]), v) for k, v in Rk[ed].items()
                         if dict(k)["distribution"] == d and dict(k)["f2"] == f2)
            axes[0].plot(*zip(*pts), "o" + ls, color=col, ms=3, lw=1.3, alpha=1 if "1.0" in d else 0.55,
                         label=f"{d}, f2 = {float(f2):g}")
            pts = sorted((int(dict(k)["n"]), v) for k, v in Rk[sh].items()
                         if dict(k)["distribution"] == d and dict(k)["f2"] == f2)
            axes[1].plot(*zip(*pts), "o" + ls, color=col, ms=3, lw=1.3, alpha=1 if "1.0" in d else 0.55)
    axes[0].set_xscale("log"); axes[0].invert_xaxis(); axes[0].set_xlabel("eps (outcomes with |y| > eps)")
    axes[0].set_ylabel("E[D; |Y| > eps], D = (|Y - f1| - |Y - f2|) / |Y|")
    axes[0].set_title("the expected advantage of the smaller forecast grows without bound", loc="left", fontsize=10)
    axes[1].set_xscale("log"); axes[1].set_xlabel("test-set size n"); axes[1].set_ylim(0, 1.02)
    axes[1].set_ylabel("share of test sets on which f2 has the lower MAPE")
    axes[1].set_title("so the smaller forecast wins on nearly every long test set", loc="left", fontsize=10)
    axes[0].legend(fontsize=7, frameon=False, ncol=2); style(axes[0]); style(axes[1])
    fig.suptitle("Outcomes that reach 0: of two positive forecasts f2 < f1 = 100 (f2 = 90 solid, 50 dashed), MAPE "
                 "prefers the smaller", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "figures", "smaller_wins.png"), dpi=150); plt.close(fig)

    # 4. symmetric outcomes: the target falls below the mean by E|Z| / (2 h(0)) c^2
    var = "(1 - m_c / mu) / c^2"
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    for ax, cut in zip(axes, ("0.5", "0.001", "1e-12")):
        for s, spec in K.SHAPES.items():
            pts = sorted((float(dict(k)["c"]), v) for k, v in Rk[var].items()
                         if dict(k)["shape"] == s and dict(k)["cutoff"] == cut)
            ax.plot(*zip(*pts), "o-", color=FAMILY_COLOUR[s], ms=3, lw=1.5, label=s)
            ax.axhline(spec["K"], color=FAMILY_COLOUR[s], ls=":", lw=1)
        ax.set_xscale("log"); ax.set_xlabel("c (coefficient of variation before the cut-off)")
        ax.set_title(f"outcomes above {float(cut):g} times the mean", loc="left", fontsize=10, color=INK); style(ax)
    axes[0].set_ylabel("(1 - target / mean) / c²"); axes[0].legend(fontsize=8, frameon=False); axes[0].set_ylim(0, 3.2)
    fig.suptitle("Symmetric outcomes 100 (1 + c Z): the target lies below the mean by about E|Z| / (2 h(0)) c² "
                 "(dotted: 1 normal, 1/2 Laplace, 0.843 logistic, 3/2 uniform)", fontsize=10, x=0.01, ha="left")
    fig.text(0.01, 0.005, "Values above 3, at c of 0.3 and more with the lowest cut-off, are off the scale.",
             fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(out, "figures", "symmetric_shift.png"), dpi=150); plt.close(fig)


if __name__ == "__main__":
    main(*sys.argv[1:5])
