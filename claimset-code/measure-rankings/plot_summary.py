"""Summary figures: for each measure, the forecast it ranks first in test sets of n outcomes, on every distribution.

One figure per measure for the positive continuous distributions, and one per measure (RMSE, MAE, sMAPE) for the
counts, each with one column per test-set size (n = 6, 18, 100, 1000). They are drawn from what run RN1 recorded, and
from nothing else: `selection_shares.csv.gz` (how often each candidate was ranked first over the 1000 test sets) and
`results.json` (each measure's preferred candidate, the mean and the median of each distribution). The distribution of
the outcomes behind the counts comes from `settings.py`, which drew them.

The forecast a measure ranks first is always one of the candidates fixed before any test set was drawn (the quantiles at
levels 0.01 to 0.99, the mean, and the minimisers of the expected MAPE and sMAPE), never one estimated from a test set.

- Continuous distributions: a horizontal violin of the quantile levels of the chosen candidates over the 1000 test sets.
- Counts: a histogram of the values chosen (blue) over the distribution of the outcomes (grey), each relative to its
  own largest bar; the candidates of a count distribution are whole numbers, and the mean.
- An orange "+" marks the measure's preferred candidate (lowest expected score), a ring the mean, a dashed line the
  median. For continuous distributions the mean is placed at its quantile level, that of RMSE's preferred candidate.

Usage: python3 plot_summary.py RUN_DIR OUT_DIR (RUN_DIR holds the run's results.json and selection_shares.csv.gz)."""
import csv
import gzip
import json
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

import settings  # noqa: E402

FILL, EDGE = "#3987e5", "#1c5cab"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#6b6a66", "#e6e5e1", "#fcfcfb"
TARGET, MEDIAN, BACK = "#f07800", "#2e2d2b", "#d9d8d4"
SIZES = [6, 18, 100, 1000]
CONTINUOUS = [
    ("Symmetric", ["normal sd=1", "normal sd=5", "normal sd=10", "normal sd=15",
                   "Laplace sd=1", "Laplace sd=2.5", "Laplace sd=5", "Laplace sd=7.5"]),
    ("Skewed", ["lognormal s=0.1", "lognormal s=0.25", "lognormal s=0.5", "lognormal s=1.0",
                "log-Laplace b=0.25", "log-Laplace b=0.5", "gamma shape=20", "gamma shape=5", "gamma shape=2"]),
    ("With outliers", ["normal with symmetric outliers", "normal with upward spikes"]),
]
COUNTS = [
    ("Counts", ["Poisson lambda=1.5", "Poisson lambda=3.5", "Poisson lambda=10.0"], 16),
    ("Intermittent counts (more than half zeros)",
     ["intermittent Poisson lambda=0.3", "intermittent Poisson lambda=0.5", "intermittent Poisson lambda=0.65",
      "intermittent negative binomial mean=0.3", "intermittent negative binomial mean=0.5",
      "intermittent negative binomial mean=0.6"], 3),
]


def load(run):
    res = json.load(open(os.path.join(run, "results.json")))
    one = {}
    for r in res:
        c = r["conditions"]
        if r["variable"] in ("mean of the outcome distribution", "median of the outcome distribution"):
            one[(r["variable"].split()[0], c["setting"])] = r["value"]
        elif r["variable"] in ("quantile level of the preferred candidate", "value of the preferred candidate"):
            one[(r["variable"].split()[0], c["setting"], c["measure"])] = r["value"]
    ch = {}
    for r in csv.DictReader(gzip.open(os.path.join(run, "selection_shares.csv.gz"), "rt")):
        ch.setdefault((r["setting"], r["measure"], int(r["test-set size"])), []).append(
            (float(r["value"]), float(r["quantile level"]), float(r["share"]), int(r["test sets"])))
    return one, ch


def frame(fig, axes_rows, label_axes):
    """Separators: between the labels and the first column, between columns, and after the last."""
    fig.canvas.draw()
    inv = fig.transFigure.inverted()
    for row, lab in zip(axes_rows, label_axes):
        p0, p1 = row[0].get_position(), row[-1].get_position()
        right = max(inv.transform(t.get_window_extent())[1][0] for t in lab)
        xs = ([(right + p0.x0) / 2] + [(a.get_position().x1 + b.get_position().x0) / 2 for a, b in zip(row[:-1], row[1:])]
              + [p1.x1 + 0.008])
        for x in xs:
            fig.add_artist(plt.Line2D([x, x], [p0.y0, p0.y1], color=MUTED, lw=1.0, transform=fig.transFigure))


def style(ax, n, top):
    ax.set_facecolor(SURFACE)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.tick_params(colors=MUTED, labelsize=7, top=True, labeltop=True)
    ax.tick_params(axis="y", length=0, pad=14)
    for s in ax.spines.values():
        s.set_visible(False)
    if top:
        ax.set_title(f"n = {n:,}", fontsize=9, color=INK, pad=18)


def continuous(one, ch, m, out):
    rows, y, heads = [], 0, []
    for g, names in CONTINUOUS:
        heads.append((y, g))
        y += 1
        for nm in names:
            rows.append((y, nm))
            y += 1
        y += 0.4
    fig, axes = plt.subplots(1, len(SIZES), figsize=(12, 0.34 * y + 1.9), sharey=True, facecolor=SURFACE)
    for ax, n in zip(axes, SIZES):
        style(ax, n, True)
        ax.axvline(0.5, color=MEDIAN, ls="--", lw=1.1, zorder=0)
        for yy, nm in rows:
            x = np.repeat([q for _, q, _, _ in ch[(nm, m, n)]],
                          [int(round(s * t)) for _, _, s, t in ch[(nm, m, n)]])
            if np.ptp(x) > 1e-9:
                v = ax.violinplot([x], positions=[yy], orientation="horizontal", widths=0.85, showextrema=False)
                for b in v["bodies"]:
                    b.set_facecolor(FILL)
                    b.set_edgecolor(EDGE)
                    b.set_alpha(0.45)
                    b.set_linewidth(0.6)
            else:
                ax.plot([x[0]], [yy], marker="|", color=FILL, ms=10, mew=3)
            ax.scatter([one[("quantile", nm, "RMSE")]], [yy], s=150, facecolor="none", edgecolor=INK, lw=1.1, zorder=5)
            ax.scatter([one[("quantile", nm, m)]], [yy], s=120, marker="+", color=TARGET, lw=2.4, zorder=4)
        ax.set_xlim(0, 1)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    axes[0].set_yticks([yy for yy, _ in rows], [nm for _, nm in rows], fontsize=8, color=INK)
    for yy, g in heads:
        axes[0].text(-0.045, yy, g, fontsize=8.5, fontweight="bold", color=INK, va="center", ha="right",
                     transform=axes[0].get_yaxis_transform())
    axes[0].set_ylim(y - 0.2, -0.8)
    fig.supxlabel(f"quantile level of the forecast {m} ranks first in a test set (the share of outcomes at or below it)",
                  fontsize=8, color=INK)
    h = [Patch(facecolor=FILL, edgecolor=EDGE, alpha=0.45),
         plt.Line2D([], [], color=TARGET, marker="+", ls="", ms=10, mew=2.4),
         plt.Line2D([], [], color=INK, marker="o", mfc="none", ls="", ms=9),
         plt.Line2D([], [], color=MEDIAN, ls="--", lw=1.1)]
    fig.legend(h, [f"the forecasts {m} ranks first over the 1000 test sets",
                   f"{m}'s preferred forecast (lowest expected {m})", "the mean", "the median"],
               loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=3, fontsize=7.5, frameon=False)
    fig.suptitle(f"{m}: the forecast it ranks first over 1000 test sets of n outcomes, on each positive continuous "
                 "distribution", fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 0.988, 0.92), w_pad=3)
    frame(fig, [axes], [axes[0].get_yticklabels() + axes[0].texts])
    fig.savefig(out, dpi=150)
    plt.close(fig)


def counts(one, ch, m, out):
    pmf = {name: f for name, _, f in settings.counts()}
    nrows = [len(g[1]) for g in COUNTS]
    fig, axes = plt.subplots(2, len(SIZES), figsize=(12, 0.5 * sum(nrows) + 3.4), facecolor=SURFACE,
                             gridspec_kw={"height_ratios": nrows, "hspace": 0.62, "wspace": 0.22, "left": 0.2,
                                          "right": 0.975, "top": 0.765, "bottom": 0.08})
    for gi, (gname, names, xmax) in enumerate(COUNTS):
        for k, n in enumerate(SIZES):
            ax = axes[gi, k]
            style(ax, n, gi == 0)
            for yy, nm in enumerate(names, start=1):
                base = yy + 0.36                                 # the row's baseline (the y axis runs downwards)
                ks = np.arange(0, xmax + 1)
                pk = pmf[nm](ks.astype(float))
                bw = 0.42 if gi == 0 else 0.2
                for kv, pv in zip(ks, pk):
                    hh = 0.78 * pv / pk.max()
                    ax.add_patch(Rectangle((kv - bw, base - hh), 2 * bw, hh, facecolor=BACK, edgecolor="none", zorder=0))
                pts = ch[(nm, m, n)]
                top = max(s for _, _, s, _ in pts)
                w = 0.3 if gi == 0 else 0.07
                for v, _, s, _ in pts:
                    h = 0.78 * s / top
                    ax.add_patch(Rectangle((v - w, base - h), 2 * w, h, facecolor=FILL, edgecolor=EDGE, alpha=0.55,
                                           lw=0.6, zorder=1))
                ax.plot([-xmax, xmax * 2], [base, base], color=MUTED, lw=0.6, zorder=1)
                med = one[("median", nm)]
                ax.plot([med, med], [base - 0.82, base], color=MEDIAN, ls="--", lw=1.1, zorder=2, alpha=0.8)
                ax.scatter([one[("value", nm, m)]], [base - 0.39], s=90, marker="+", color=TARGET, lw=2.2, zorder=4)
                ax.scatter([one[("mean", nm)]], [base - 0.39], s=150, facecolor="none", edgecolor=INK, lw=1.1, zorder=5)
            ax.set_xlim(-xmax * 0.05, xmax)
            ax.set_ylim(len(names) + 0.62, 0.45)
            ax.set_xticks(range(0, xmax + 1, 2 if gi == 0 else 1))
            ax.set_xticks(range(0, xmax + 1), minor=True)
            ax.grid(axis="x", which="minor", color=GRID, lw=0.4)
            ax.tick_params(axis="x", which="minor", length=0)
            if k == 0:
                ax.set_yticks([i + 0.05 for i in range(1, len(names) + 1)], names, fontsize=8, color=INK)
            else:
                ax.set_yticks([])
    for gi, (gname, _, _) in enumerate(COUNTS):
        p = axes[gi, 0].get_position()
        fig.text(0.01, p.y1 + 0.045, gname, fontsize=8.5, fontweight="bold", color=INK, ha="left", va="bottom")
    fig.supxlabel(f"value of the forecast {m} ranks first in a test set", fontsize=8, color=INK, y=0.015)
    h = [Rectangle((0, 0), 1, 1, facecolor=BACK, edgecolor="none"),
         Rectangle((0, 0), 1, 1, facecolor=FILL, edgecolor=EDGE, alpha=0.45),
         plt.Line2D([], [], color=TARGET, marker="+", ls="", ms=10, mew=2.4),
         plt.Line2D([], [], color=INK, marker="o", mfc="none", ls="", ms=9),
         plt.Line2D([], [], color=MEDIAN, ls="--", lw=1.1)]
    fig.legend(h, ["the distribution of the outcomes y (bar height, relative to the most likely value)",
                   f"how often {m} ranks each value first over the 1000 test sets (bar height, relative to the most "
                   "frequent)", f"{m}'s preferred forecast (lowest expected {m})", "the mean", "the median"],
               loc="upper left", bbox_to_anchor=(0.01, 0.95), ncol=2, fontsize=7.5, frameon=False)
    fig.suptitle(f"{m}: the forecast it ranks first over 1000 test sets of n outcomes, on counts", fontsize=10,
                 color=INK, x=0.01, ha="left")
    frame(fig, [axes[0], axes[1]], [axes[0, 0].get_yticklabels(), axes[1, 0].get_yticklabels()])
    fig.savefig(out, dpi=150)
    plt.close(fig)


def main(run, out):
    os.makedirs(out, exist_ok=True)
    one, ch = load(run)
    for m in ("RMSE", "MAE", "MAPE", "sMAPE"):
        continuous(one, ch, m, os.path.join(out, f"summary_{m}.png"))
    for m in ("RMSE", "MAE", "sMAPE"):                           # MAPE is not defined on outcomes of zero
        counts(one, ch, m, os.path.join(out, f"summary_counts_{m}.png"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
