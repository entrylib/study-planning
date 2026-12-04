"""Summary figures: for each measure, the forecast it ranks first in test sets of n outcomes, on every distribution.

One figure per measure for the positive continuous distributions, and one per measure (RMSE, MAE, sMAPE) for the
counts, each with one column per test-set size (n = 6, 18, 100, 1000). They are drawn from what run RN1 recorded, and
from nothing else: `selection_shares.csv.gz` (how often each candidate was ranked first over the 1000 test sets) and
`results.json` (each measure's preferred candidate, the mean and the median of each distribution). The distribution of
the outcomes behind the counts comes from `settings.py`, which drew them.

The forecast a measure ranks first is always one of the candidates fixed before any test set was drawn (the quantiles at
levels 0.01 to 0.99, the mean, and the minimisers of the expected MAPE and sMAPE), never one estimated from a test set.

- Continuous distributions: a horizontal violin of the quantile levels of the chosen candidates over the 1000 test sets,
  beside a column of the outcomes themselves: each distribution's density and boxplot on its group's value scale, drawn
  from a sample of the distribution (settings.py, a fixed seed), not from the run.
- Counts: a histogram of the values chosen (blue) over the distribution of the outcomes (grey), each relative to its
  own largest bar; the candidates of a count distribution are whole numbers, and the mean.
- An orange "+" marks the measure's preferred candidate (lowest expected score), a ring the mean, a dashed line the
  median. For continuous distributions the mean is placed at its quantile level, that of RMSE's preferred candidate.

Usage: python3 plot_summary.py RUN_DIR OUT_DIR [--set third] (RUN_DIR holds the run's results.json and
selection_shares.csv.gz). With --set third, the figures are those of the third plan's settings (settings.third():
normal, Laplace and uniform outcomes about 100 with a widening coefficient of variation, outcomes of either sign), one
group per family on its own value scale, and no count figures."""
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
        elif r["variable"] == "outcomes at or below zero":
            one[("nonpositive", c["setting"])] = r["value"]
    ch = {}
    for r in csv.DictReader(gzip.open(os.path.join(run, "selection_shares.csv.gz"), "rt")):
        ch.setdefault((r["setting"], r["measure"], int(r["test-set size"])), []).append(
            (float(r["value"]), float(r["quantile level"]), float(r["share"]), int(r["test sets"])))
    drawn = {}                                         # outcomes drawn per setting: test sets times n, over every n
    for (nm, m, n), rows in ch.items():
        if m == "RMSE":
            drawn[nm] = drawn.get(nm, 0) + rows[0][3] * n
    for nm, k in drawn.items():                        # P(Y <= 0), the quantile level of the forecast 0
        if ("nonpositive", nm) in one:
            one[("p0", nm)] = one[("nonpositive", nm)] / k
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


#: The outcomes column's value scale, per group: the outliers' group on a broken axis, its bulk then its spikes.
RANGES = {"Symmetric": (60, 140, [60, 80, 100, 120, 140]), "Skewed": (0, 350, [0, 100, 200, 300])}
SEGS = [(60, 140, 0.0, 0.72), (250, 350, 0.8, 1.0)]          # value range -> place on the axis
SEED, DRAWS = 1, 1_000_000                                     # the sample the outcomes column is drawn from
SAMPLERS = settings.continuous                                 # (name, sampler) of the settings drawn
WHAT = "positive continuous distribution"
THIRD = [
    ("Normal (CV 0.1 to 1)", ["normal CV=0.1", "normal CV=0.25", "normal CV=0.5", "normal CV=0.75", "normal CV=1"]),
    ("Laplace (CV 0.1 to 1)", ["Laplace CV=0.1", "Laplace CV=0.25", "Laplace CV=0.5", "Laplace CV=0.75",
                               "Laplace CV=1"]),
    ("Uniform (CV 0.05 to 1)", ["uniform CV=0.05 a=0.0866", "uniform CV=0.15 a=0.2598", "uniform CV=0.3 a=0.5196",
                                "uniform CV=0.45 a=0.7794", "uniform CV=0.577 a=1", "uniform CV=1 a=1.732"]),
]
RANGES_THIRD = {g: (-200, 400, [-200, 0, 100, 200, 400]) for g, _ in THIRD}


def broken(v):
    """A value's place on the outliers' broken axis (NaN where the axis is broken)."""
    v = np.asarray(v, float)
    out = np.full(v.shape, np.nan)
    for a, b, x0, x1 in SEGS:
        k = (v >= a) & (v <= b)
        out[k] = x0 + (v[k] - a) / (b - a) * (x1 - x0)
    return out


def density(y, lo, hi):
    """The density of y over (lo, hi): a fine histogram, lightly smoothed (a mixture keeps its separate parts)."""
    h, e = np.histogram(y, bins=500, range=(lo, hi), density=True)
    k = np.exp(-0.5 * (np.arange(-6, 7) / 2.0) ** 2)
    return (e[:-1] + e[1:]) / 2, np.convolve(h, k / k.sum(), mode="same")


def outcomes(sax, names, gname):
    """The outcomes column of one group: each distribution's density with a boxplot (quartiles and median, whiskers at
    the 5th and 95th percentiles), on the group's value scale; in the outliers' group, the outcomes beyond the
    whiskers as ticks, on a broken axis. Drawn from DRAWS outcomes of each distribution (settings.py), seed SEED."""
    rng = np.random.default_rng(SEED)
    samples = {name: f(rng, DRAWS) for name, f in SAMPLERS()}
    br = gname == "With outliers"
    fx = broken if br else (lambda v: np.asarray(v, float))
    sax.set_facecolor(SURFACE)
    for yy, nm in enumerate(names, start=1):
        y = samples[nm]
        q = np.quantile(y, [0.05, 0.25, 0.5, 0.75, 0.95])
        gx, gd = density(y, *(SEGS[0][:2] if br else RANGES[gname][:2]))
        hw = 0.42 * gd / gd.max()
        sax.fill_between(fx(gx), yy - hw, yy + hw, color=BACK, lw=0)
        if br:
            far = y[:4000][(y[:4000] < q[0]) | (y[:4000] > q[4])]       # the outcomes beyond the whiskers, as ticks
            far = far[((far >= 60) & (far <= 140)) | ((far >= 250) & (far <= 350))]
            sax.scatter(fx(far), np.full(far.shape, yy), marker="|", s=40, color=INK, lw=0.6, alpha=0.5, zorder=2)
        q, b = fx(q), 0.13
        sax.add_patch(Rectangle((q[1], yy - b), q[3] - q[1], 2 * b, facecolor=SURFACE, edgecolor=INK, lw=0.8, zorder=3))
        sax.plot([q[2], q[2]], [yy - b, yy + b], color=INK, lw=1.4, zorder=4)
        for a_, z in ((q[0], q[1]), (q[3], q[4])):
            sax.plot([a_, z], [yy, yy], color=INK, lw=0.8, zorder=2)
        for c in (q[0], q[4]):
            sax.plot([c, c], [yy - b / 2, yy + b / 2], color=INK, lw=0.8, zorder=2)
    if br:
        sax.set_xlim(-0.02, 1.02)
        tv = [60, 80, 100, 120, 140, 300]
        sax.set_xticks(fx(tv), [str(t) for t in tv])
        for yb in (0.4, len(names) + 0.6):                     # the break
            sax.text(0.76, yb, "//", fontsize=9, color=MUTED, ha="center", va="center", clip_on=False)
    else:
        sax.set_xlim(*RANGES[gname][:2])
        sax.set_xticks(RANGES[gname][2])
    sax.grid(axis="x", color=GRID, lw=0.6)
    sax.tick_params(colors=MUTED, labelsize=7, top=True, labeltop=True)
    sax.tick_params(axis="y", length=0, pad=14)
    for s in sax.spines.values():
        s.set_visible(False)
    sax.set_yticks(range(1, len(names) + 1), names, fontsize=8, color=INK)
    sax.set_ylim(len(names) + 0.6, 0.4)


def continuous(one, ch, m, out):
    zero = False
    nrows = [len(n) for _, n in CONTINUOUS]
    fig, axes = plt.subplots(len(CONTINUOUS), 1 + len(SIZES), figsize=(14, 0.36 * sum(nrows) + 3.6), facecolor=SURFACE,
                             gridspec_kw={"height_ratios": nrows, "hspace": 0.38, "wspace": 0.22, "left": 0.155,
                                          "right": 0.985, "top": 0.82, "bottom": 0.07})
    for gi, (gname, names) in enumerate(CONTINUOUS):
        outcomes(axes[gi, 0], names, gname)
        if gi == 0:
            axes[gi, 0].set_title("the outcomes y", fontsize=9, color=INK, pad=18)
        for k, n in enumerate(SIZES):
            ax = axes[gi, k + 1]
            style(ax, n, gi == 0)
            ax.axvline(0.5, color=MEDIAN, ls="--", lw=1.1, zorder=0)
            for yy, nm in enumerate(names, start=1):
                x = np.repeat([q for _, q, _, _ in ch[(nm, m, n)]],
                              [int(round(s * t)) for _, _, s, t in ch[(nm, m, n)]])
                if np.ptp(x) > 1e-9:
                    v = ax.violinplot([x], positions=[yy], orientation="horizontal", widths=0.85, showextrema=False)
                    for bd in v["bodies"]:
                        bd.set_facecolor(FILL)
                        bd.set_edgecolor(EDGE)
                        bd.set_alpha(0.45)
                        bd.set_linewidth(0.6)
                else:
                    ax.plot([x[0]], [yy], marker="|", color=FILL, ms=10, mew=3)
                ax.scatter([one[("quantile", nm, "RMSE")]], [yy], s=150, facecolor="none", edgecolor=INK, lw=1.1,
                           zorder=5)
                if ("quantile", nm, m) in one:
                    ax.scatter([one[("quantile", nm, m)]], [yy], s=120, marker="+", color=TARGET, lw=2.4, zorder=4)
                elif ("p0", nm) in one:                        # every candidate's score is infinite: the target is
                    zero = True                                # the forecast 0, at its quantile level P(Y <= 0)
                    ax.scatter([one[("p0", nm)]], [yy], s=120, marker="+", color=TARGET, lw=2.4, zorder=4,
                               clip_on=False)
            ax.set_xlim(0, 1)
            ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
            ax.set_yticks([])
            ax.set_ylim(len(names) + 0.6, 0.4)
    for gi, (gname, _) in enumerate(CONTINUOUS):
        p = axes[gi, 0].get_position()
        fig.text(0.01, p.y1 + 0.03, gname, fontsize=8.5, fontweight="bold", color=INK, ha="left", va="bottom")
    fig.text(0.09, 0.025, "value of y (each group on its own scale)", fontsize=8, color=INK, ha="left")
    fig.text(0.62, 0.025, f"quantile level of the forecast {m} ranks first in a test set (the share of outcomes at or "
             "below it)", fontsize=8, color=INK, ha="center")
    h = [Patch(facecolor=BACK, edgecolor=INK, lw=0.6), Patch(facecolor=FILL, edgecolor=EDGE, alpha=0.45),
         plt.Line2D([], [], color=TARGET, marker="+", ls="", ms=10, mew=2.4),
         plt.Line2D([], [], color=INK, marker="o", mfc="none", ls="", ms=9),
         plt.Line2D([], [], color=MEDIAN, ls="--", lw=1.1)]
    fig.legend(h, ["the distribution of the outcomes y (box: quartiles and median; whiskers: 5th and 95th percentiles; "
                   "ticks: outcomes beyond them)", f"the forecasts {m} ranks first over the 1000 test sets",
                   f"{m}'s preferred forecast (lowest expected {m})" + (
                       "; the forecast 0 where every other forecast's is infinite" if zero else ""),
                   "the mean", "the median"],
               loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=3, fontsize=7.5, frameon=False)
    fig.suptitle(f"{m}: the forecast it ranks first over 1000 test sets of n outcomes, on each {WHAT}",
                 fontsize=10, color=INK, x=0.01, ha="left")
    frame(fig, [list(axes[gi]) for gi in range(len(CONTINUOUS))],
          [axes[gi, 0].get_yticklabels() for gi in range(len(CONTINUOUS))])
    for gi in range(len(CONTINUOUS)):                          # between the outcomes and the forecasts: a stronger line
        a, b = axes[gi, 0].get_position(), axes[gi, 1].get_position()
        x = (a.x1 + b.x0) / 2
        fig.add_artist(plt.Line2D([x, x], [a.y0, a.y1], color=INK, lw=2.2, transform=fig.transFigure))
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


def main(run, out, which="first"):
    global CONTINUOUS, RANGES, SAMPLERS, WHAT
    os.makedirs(out, exist_ok=True)
    one, ch = load(run)
    if which == "third":
        CONTINUOUS, RANGES, WHAT = THIRD, RANGES_THIRD, "symmetric distribution of a widening spread"
        SAMPLERS = lambda: [(name, f) for name, f, _ in settings.third()]
        for m in ("RMSE", "MAE", "MAPE", "sMAPE"):
            continuous(one, ch, m, os.path.join(out, f"summary_third_{m}.png"))
        return
    for m in ("RMSE", "MAE", "MAPE", "sMAPE"):
        continuous(one, ch, m, os.path.join(out, f"summary_{m}.png"))
    for m in ("RMSE", "MAE", "sMAPE"):                           # MAPE is not defined on outcomes of zero
        counts(one, ch, m, os.path.join(out, f"summary_counts_{m}.png"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "third" if sys.argv[3:5] == ["--set", "third"] else "first")
