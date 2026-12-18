"""What the first figure of the study (targets_on_distributions) would show on normal actuals if the msMAPE formula
were applied to negative actuals.

msMAPE is defined for actuals that are zero or positive, and the study does not apply it where actuals can be negative.
Its term |f - y| / (f + max(y, nu)) can still be computed for a negative actual, where max(y, nu) is nu. This script
computes the target and the constrained target of that extended formula on normal actuals with mean 100 and
coefficient of variation 0.6, of which 4.8% are negative, and draws them as targets_on_distributions draws the other
measures. It supports no claim: it answers a question of the supervisor.

Writes the figure to $CLAIMSET_RUN_DIR/figures and the values it shows to $CLAIMSET_RESULTS (when set).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves the script's folder out

import numpy as np  # noqa: E402

import q1_claim_figures as C  # noqa: E402

F, Q, plt, put = C.F, C.Q, C.plt, C.put
TEXT2 = F.TEXT2
NU10 = C.NU10
LANES = ["RMSE", "MAE", "MAPE", "sMAPE", C.NU3, NU10]
LABEL = dict(C.MLAB)
LABEL[NU10] = "msMAPE (ν = mean/10)"


def main():
    name = "whatif_msmape_negative"
    D = Q.normal(0.6)
    shown = (0.1, 0.3)
    fig, axes = plt.subplots(1, len(shown), figsize=(F.WIDE, 3.9), sharex=True, sharey=True)
    xs = np.linspace(-45, 265, 621)
    pdf = D.dist.pdf(xs)
    pdf = pdf / pdf.max()
    put("share of the actuals below zero", D.dist.cdf(0.0), figure=name, setting=D.name)
    tg = {M: C.target(D, M) for M in LANES if M != "MAPE"}
    for M, m in tg.items():
        put("relative bias of the measure's target", C.rel(D, m), figure=name, setting=D.name, measure=M)
    top = len(LANES) + 0.3
    for ax, de in zip(axes, shown):
        ax.grid(False)
        ax.axvspan(D.mu * (1 - de), D.mu * (1 + de), color=F.BAND, alpha=0.16, lw=0, zorder=0.5)
        ax.axvline(D.mu, color=TEXT2, lw=1.2, ls=(0, (4, 3)), zorder=1)
        ax.fill_between(xs, top, top + 2.1 * pdf, color=F.BAND, alpha=0.22, lw=0)
        ax.fill_between(xs[xs <= 0], top, top + 2.1 * pdf[xs <= 0], color=TEXT2, alpha=0.45, lw=0)
        ax.plot(xs, top + 2.1 * pdf, color=TEXT2, lw=1.0)
        for k, M in enumerate(LANES):
            y = len(LANES) - 1 - k
            col = F.colour(M)
            ax.axhline(y, color=F.GRID, lw=0.8, zorder=0.2)
            if M not in tg:
                ax.text(0.04, y, "infinite at every forecast", ha="left", va="center", fontsize=8, color=TEXT2,
                        transform=ax.get_yaxis_transform(),
                        bbox=dict(facecolor=F.SURFACE, edgecolor="none", pad=1.5))
                continue
            m, f = tg[M], C.cons(D, M, de)
            if abs(f - m) > 1.5:
                ax.annotate("", xy=(f, y), xytext=(m, y), zorder=2,
                            arrowprops=dict(arrowstyle="-|>", color=TEXT2, lw=1.0, shrinkA=5, shrinkB=5))
            ax.plot(m, y, "x", color=col, ms=7.5, mew=2.2, zorder=3)
            ax.plot(f, y, "o", color=col, ms=7.5, mec=F.SURFACE, mew=1.2, zorder=4)
            put("relative bias of the constrained target", C.rel(D, f), figure=name, setting=D.name, measure=M,
                delta=de)
        ax.set_title(f"normal, CV 0.6 actuals, δ = {de}")
        ax.set_xlabel("actuals and forecasts (the mean is 100)")
    axes[0].set_xlim(xs[0], xs[-1])
    axes[0].set_yticks(list(range(len(LANES) - 1, -1, -1)) + [top + 1.0])
    axes[0].set_yticklabels([LABEL[M] for M in LANES] + ["density of\nthe actuals"])
    axes[0].set_ylim(-0.7, top + 2.4)
    key = [F.Line2D([], [], color=TEXT2, marker="x", ls="none", ms=7.5, mew=2.2, label="the measure's target"),
           F.Line2D([], [], color=TEXT2, marker="o", ls="none", ms=7.5, mec=F.SURFACE, mew=1.2,
                    label="its constrained target"),
           F.band_key("admissible forecasts, within δ of the mean"),
           F.Line2D([], [], color=TEXT2, lw=1.2, ls=(0, (4, 3)), label="the mean"),
           F.Patch(facecolor=TEXT2, alpha=0.45, edgecolor="none", label="negative actuals")]
    C.finish(fig, name, "What if: the msMAPE formula applied to negative actuals, on normal actuals",
             "msMAPE is defined for actuals that are zero or positive. Here its term |f − y| / (f + max(y, ν)) is "
             "also computed for the negative actuals, 4.8% of these, where max(y, ν) is ν. The study makes no claim "
             "on this.", key, 5)
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(list(Q.results), fh)


if __name__ == "__main__":
    sys.exit(main())
