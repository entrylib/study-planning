"""Figures of plan PL5 (and of PL4's numerical checks), drawn from a run of mape_sim.py.

    python3 plot_mape.py RUN_DIR [OUT_DIR]   # reads RUN_DIR/results.json (else $CLAIMSET_RESULTS), minimisers.npz and
                                             # curves.csv; writes OUT_DIR/figures (OUT_DIR defaults to RUN_DIR)

figures/target_<setting>.png   1. per distribution: violins of the quantile level of the test-set minimiser against n
figures/overview.png           2. every distribution: the outcomes, then violins at n = 6, 18, 100, 1,000
figures/target_by_cv.png       3. target / mean against CV: exact lines, simulated means with 99% intervals
figures/precision_by_n.png     4. the settings where the relative standard error does not follow the large-sample sqrt(V / n): the
                                  minimiser's sd / m against n, with the band in which the other settings lie
figures/precision_by_cv.png    5. the large-sample relative standard error at n = 100, 100 sqrt(V / 100) %, against CV
figures/drift_to_zero.png      6. outcomes that reach 0: the minimiser's median and the share below 50, against n
"""
import collections
import csv
import json
import math
import os
import re
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mape_sim as S  # noqa: E402

FILL, EDGE = "#3987e5", "#1c5cab"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#6b6a66", "#e6e5e1", "#fcfcfb"
ORANGE = "#e8710a"
FAMILY_COLOUR = {"lognormal": "#1c5cab", "gamma": "#d0533f", "Weibull": "#7a4fb8", "inverse Gaussian": "#1d7a3e",
                 "normal": "#3987e5", "Laplace": "#e8710a", "logistic": "#b8459a", "uniform": "#4d8f2a"}
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 9, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "figure.facecolor": SURFACE,
                     "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE})


def slug(s):
    return re.sub(r"[^A-Za-z0-9.=-]+", "_", s).strip("_")


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def violins(ax, data, pos, width=0.7):
    data = [d[np.isfinite(d)] for d in data]
    vp = ax.violinplot(data, positions=pos, widths=width, showextrema=False)
    for b in vp["bodies"]:
        b.set_facecolor(FILL); b.set_edgecolor(EDGE); b.set_alpha(0.35)
    for p, d in zip(pos, data):
        q5, q25, q50, q75, q95 = np.quantile(d, [0.05, 0.25, 0.5, 0.75, 0.95])
        ax.add_patch(plt.Rectangle((p - 0.07, q25), 0.14, q75 - q25, fc="white", ec=INK, lw=0.9, zorder=3))
        ax.plot([p, p], [q5, q25], color=INK, lw=0.9, zorder=3); ax.plot([p, p], [q75, q95], color=INK, lw=0.9, zorder=3)
        ax.plot([p - 0.07, p + 0.07], [q50, q50], color=INK, lw=1.2, zorder=4)
        ax.plot(p, d.mean(), marker="D", color=INK, ms=4, zorder=5)


def main(run, dest=None):
    own = os.path.join(run, "results.json")
    res = json.load(open(own if os.path.exists(own) else os.environ["CLAIMSET_RESULTS"]))
    npz = np.load(os.path.join(run, "minimisers.npz"))
    mins, names, ns = npz["minimisers"].astype(float), list(npz["settings"]), list(npz["n"])
    by = {d.name: d for d in S.SETTINGS}
    R = collections.defaultdict(dict)
    for r in res:
        c = r["conditions"]
        R[r["variable"]][(c.get("setting"), c.get("n"))] = r
    target = {s: R["MAPE target / 100"][(s, None)]["value"] * S.MEAN for s in names}
    out = os.path.join(dest or run, "figures"); os.makedirs(out, exist_ok=True)

    # 1. per distribution
    for i, s in enumerate(names):
        d = by[s]
        fig, ax = plt.subplots(figsize=(9, 3.6))
        q = [np.asarray(d.cdf(mins[i, j])) for j in range(len(ns))]
        violins(ax, q, list(range(len(ns))))
        lines = [("MAPE target", float(d.cdf(target[s])), "--", INK), ("median", 0.5, ":", MUTED)]
        mean_y = float(np.mean(d.draw(np.random.default_rng(1), 400000)))
        lines.append(("mean", float(d.cdf(mean_y)), ":", MUTED))
        for lab, y, ls, col in lines:
            ax.axhline(y, ls=ls, color=col, lw=1, zorder=1)
            ax.text(len(ns) - 0.4, y, " " + lab, va="center", fontsize=8, color=col)
        ax.set_xticks(range(len(ns)), [f"{n:,}" for n in ns]); ax.set_xlim(-0.6, len(ns) - 0.4)
        ax.set_ylim(0, 1); ax.set_xlabel("test-set size n (outcomes per test set)")
        ax.set_ylabel("quantile level of the MAPE minimiser")
        ax.set_title(f"{s}: the MAPE minimiser of each of {mins.shape[2]:,} test sets", fontsize=10, color=INK, loc="left")
        style(ax); fig.tight_layout(); fig.savefig(os.path.join(out, f"target_{slug(s)}.png"), dpi=150); plt.close(fig)

    # 2. overview grid
    cols = [ns.index(n) for n in (6, 18, 100, 1000)]
    groups = [("Positive", [s for s in names if by[s].group == "positive"]),
              ("Symmetric, above the cut-off 50", [s for s in names if by[s].group == "symmetric"]),
              ("Reaching 0", [s for s in names if by[s].group == "zero"])]
    nrows = sum(len(g) for _, g in groups)
    fig = plt.figure(figsize=(16, 0.36 * nrows + 2.5))
    gs = fig.add_gridspec(len(groups), 1 + len(cols), height_ratios=[len(g) for _, g in groups],
                          width_ratios=[1.3] + [1] * len(cols), hspace=0.35, wspace=0.12)
    for gi, (gname, ss) in enumerate(groups):
        pos = list(range(len(ss)))[::-1]
        ax0 = fig.add_subplot(gs[gi, 0])
        for p, s in zip(pos, ss):
            y = by[s].draw(np.random.default_rng(2), 200000)
            q5, q25, q50, q75, q95 = np.quantile(y, [0.05, 0.25, 0.5, 0.75, 0.95])
            ax0.add_patch(plt.Rectangle((q25, p - 0.25), q75 - q25, 0.5, fc="white", ec=INK, lw=0.8))
            ax0.plot([q5, q25], [p, p], color=INK, lw=0.8); ax0.plot([q75, q95], [p, p], color=INK, lw=0.8)
            ax0.plot([q50, q50], [p - 0.25, p + 0.25], color=INK, lw=1)
            ax0.plot(target[s], p, marker="P", color=ORANGE, ms=7, mec=INK, mew=0.5, zorder=5)
        ax0.set_yticks(pos, ss, fontsize=8); ax0.set_ylim(-0.7, len(ss) - 0.3)
        ax0.set_title(gname, loc="left", fontsize=9, color=INK, fontweight="bold")
        style(ax0)
        if gi == len(groups) - 1:
            ax0.set_xlabel("the outcomes y (box: quartiles; whiskers: 5th and 95th percentiles)")
        for ci, j in enumerate(cols):
            ax = fig.add_subplot(gs[gi, 1 + ci])
            data = [np.asarray(by[s].cdf(mins[names.index(s), j])) for s in ss]
            vp = ax.violinplot(data, positions=pos, orientation="horizontal", widths=0.8, showextrema=False)
            for b in vp["bodies"]:
                b.set_facecolor(FILL); b.set_edgecolor(EDGE); b.set_alpha(0.45)
            for p, s in zip(pos, ss):
                d = by[s]
                ax.plot(float(d.cdf(target[s])), p, marker="P", color=ORANGE, ms=7, mec=INK, mew=0.5, zorder=5)
                mean_y = float(np.mean(d.draw(np.random.default_rng(1), 200000)))
                ax.plot(float(d.cdf(mean_y)), p, marker="o", mfc="none", mec=INK, ms=7, zorder=6)
            ax.axvline(0.5, ls="--", color=MUTED, lw=0.8)
            ax.set_xlim(0, 1); ax.set_ylim(-0.7, len(ss) - 0.3); ax.set_yticks([])
            if gi == 0:
                ax.set_title(f"n = {ns[j]:,}", fontsize=10, color=INK)
            if gi == len(groups) - 1 and ci == 1:
                ax.set_xlabel("quantile level of the test-set MAPE minimiser (the share of outcomes at or below it)")
            style(ax)
    fig.suptitle(f"MAPE: the minimiser of each of {mins.shape[2]:,} test sets of n outcomes.  "
                 "Cross: MAPE's target; circle: the mean; dashed: the median", x=0.01, y=0.995, ha="left", fontsize=11)
    fig.subplots_adjust(top=1 - 0.75 / fig.get_figheight())
    fig.savefig(os.path.join(out, "overview.png"), dpi=130, bbox_inches="tight"); plt.close(fig)

    # 3. target / mean against CV
    curves = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(run, "curves.csv"))):
        curves[r["family"]].append((float(r["cv"]), float(r["target / 100"]), float(r["V"]) if r["V"] else np.nan))
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
    for ax, fams, title in ((axes[0], ["lognormal", "gamma", "Weibull", "inverse Gaussian"], "positive outcomes"),
                            (axes[1], list(S.SHAPES), "100 (1 + c Z) above the cut-off 50")):
        for f in fams:
            cv, t, _ = map(np.array, zip(*curves[f]))
            ax.plot(cv, t, color=FAMILY_COLOUR[f], lw=2, label=f)
            for s in names:
                d = by[s]
                if d.family == f and d.group != "zero":
                    r = R["mean of m_hat / m"][(s, 10000)]
                    k = target[s] / S.MEAN
                    lo, hi = r["interval"]["lower"] * k, r["interval"]["upper"] * k
                    ax.errorbar(d.x, r["value"] * k, yerr=[[r["value"] * k - lo], [hi - r["value"] * k]], fmt="o",
                                ms=4, color=FAMILY_COLOUR[f], mfc="white", mew=1.5, capsize=2, zorder=3)
        ax.axhline(1, ls="--", color=MUTED, lw=1)
        ax.set_xscale("log"); ax.set_xlabel("coefficient of variation (sd / mean; c for 100 (1 + c Z))")
        ax.set_title(title, loc="left", fontsize=10, color=INK); ax.legend(fontsize=8, frameon=False); style(ax)
    axes[0].set_ylabel("MAPE target / mean")
    fig.suptitle("The MAPE target falls below the mean as the CV grows (lines: exact; points: mean of the test-set "
                 "minimisers at n = 10,000, Bonferroni 99% intervals)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "target_by_cv.png"), dpi=150); plt.close(fig)

    # 4. the settings that do not follow sqrt(V / n), against the band of those that do
    ss = [s for s in names if by[s].group != "zero"]
    Vof = {s: R["H6 large-sample variance of sqrt(n) (m_hat / m - 1)"].get((s, None)) for s in ss}
    rse = {s: np.array([R["relative standard error of m_hat"][(s, n)]["value"] for n in ns]) for s in ss}
    ratio = {s: rse[s] / np.sqrt(Vof[s]["value"] / np.array(ns)) for s in ss if Vof[s]}
    off = [s for s in ss if not Vof[s]] + [s for s in ratio if abs(ratio[s][ns.index(1000)] - 1) > 0.1]
    good = [s for s in ratio if s not in off]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    ax = axes[0]
    band = np.array([ratio[s] for s in good])
    ax.fill_between(ns, band.min(0), band.max(0), color=GRID, alpha=0.9,
                    label=f"the other {len(good)} settings (range)")
    ax.axhline(1, ls="--", color=INK, lw=1)
    for s in off:
        if s in ratio:
            ax.plot(ns, ratio[s], "o-", color=FAMILY_COLOUR[by[s].family], ms=4, lw=1.5, label=s)
    ax.set_xscale("log"); ax.set_xlabel("test-set size n")
    ax.set_ylabel("simulated sd(m_hat) / sqrt(V / n)")
    ax.set_title("where the large-sample formula applies", loc="left", fontsize=10, color=INK)
    ax.legend(fontsize=8, frameon=False); style(ax)
    ax = axes[1]
    for s in off:
        if s not in ratio:
            y = rse[s]
            ax.plot(ns, y, "o-", color=FAMILY_COLOUR[by[s].family], ms=4, lw=1.5, label=s + " (E[1/Y²] infinite)")
            ref = y[ns.index(1000)] * np.sqrt(1000 / np.array(ns, float))
            ax.plot(ns, ref, ":", color=MUTED, lw=1, label="a 1/sqrt(n) decline, for comparison")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("test-set size n")
    ax.set_ylabel("relative standard error sd(m_hat) / m")
    ax.set_title("where it does not: E[1/Y²] infinite", loc="left", fontsize=10, color=INK)
    ax.legend(fontsize=8, frameon=False); style(ax)
    fig.suptitle("Where a test set's precision departs from the large-sample formula: slow convergence where E[1/Y²] is only just finite, "
                 "and a slower decline where it is infinite", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "precision_by_n.png"), dpi=150); plt.close(fig)

    # 5. V against CV
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4), sharey=True)
    for ax, fams, title in ((axes[0], ["lognormal", "gamma", "Weibull", "inverse Gaussian"], "positive outcomes"),
                            (axes[1], list(S.SHAPES), "100 (1 + c Z) above the cut-off 50")):
        for f in fams:
            cv, _, V = map(np.array, zip(*curves[f]))
            ax.plot(cv, 100 * np.sqrt(V / 100), color=FAMILY_COLOUR[f], lw=2, label=f)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("coefficient of variation")
        ax.set_title(title, loc="left", fontsize=10, color=INK); ax.legend(fontsize=8, frameon=False); style(ax)
    axes[0].set_ylabel("relative standard error of the MAPE minimiser\nof a test set of 100 outcomes (%)")
    fig.suptitle("How precisely a test set of 100 outcomes locates the MAPE target as the CV grows",
                 fontsize=10, x=0.01, ha="left")
    fig.text(0.01, 0.005, "100 sqrt(V / 100) %, V the large-sample variance. For n outcomes multiply by sqrt(100 / n). A line ends where "
             "E[1/Y²] becomes infinite.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(os.path.join(out, "precision_by_cv.png"), dpi=150); plt.close(fig)

    # 6. drift towards 0
    ss = [s for s in names if by[s].group == "zero"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    cmap = plt.get_cmap("viridis")
    for k, s in enumerate(ss):
        col = cmap(k / max(1, len(ss) - 1))
        med = [R["median of m_hat / 100"][(s, n)]["value"] for n in ns]
        lo = [R["lower quartile of m_hat / 100"][(s, n)]["value"] for n in ns]
        hi = [R["upper quartile of m_hat / 100"][(s, n)]["value"] for n in ns]
        axes[0].plot(ns, med, "o-", color=col, ms=3, lw=1.3, label=s)
        axes[0].fill_between(ns, lo, hi, color=col, alpha=0.12)
        axes[1].plot(ns, [R["share of test sets with m_hat < 50"][(s, n)]["value"] for n in ns], "o-", color=col,
                     ms=3, lw=1.3, label=s)
    axes[0].set_ylabel("median of m_hat / 100 (band: quartiles)"); axes[1].set_ylabel("share of test sets with m_hat < 50")
    for ax in axes:
        ax.set_xscale("log"); ax.set_xlabel("test-set size n"); style(ax)
    axes[1].legend(fontsize=7.5, frameon=False)
    fig.suptitle("Outcomes that reach 0: MAPE's target is 0, and test-set minimisers drift towards it as n grows",
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "drift_to_zero.png"), dpi=150); plt.close(fig)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
