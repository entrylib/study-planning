"""Figures of the numerical checks of H16 and H17 (check_mape.py --part extend), one per proved statement, drawn from
the check's recorded results.

    python3 plot_extend.py EXTEND_RUN OUT_DIR

reads the run's results.json and writes OUT_DIR/figures and OUT_DIR/nonneg_curves.csv:

figures/uniform_target.png   uniform outcomes: MAPE's target divided by the mean against c, the exact sqrt(1 - 3c^2)
                             with the run's minimisers by quadrature, the small-c approximation 1 - 1.5 c^2, and the
                             simulated uniform outcomes restricted to y > 50
figures/nonneg_target.png    two outcomes of both signs: expected MAPE against the forecast (exact, piecewise linear,
                             written to the CSV), with the minimisers over all forecasts and over f >= 0
"""
import csv
import math
import os
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plot_checks import get, load  # noqa: E402
from plot_mape import GRID, INK, MUTED, ORANGE, style  # noqa: E402

BLUE = "#1c5cab"
R3 = math.sqrt(3)


def main(run, out):
    os.makedirs(os.path.join(out, "figures"), exist_ok=True)
    R = load(run)
    var = "minimiser of expected MAPE, direct search"

    # 1. uniform outcomes: the target is sqrt(ab) = mean * sqrt(1 - 3c^2)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    cs = np.linspace(0, 1 / R3, 400)
    ax.axhline(1, color=INK, ls="--", lw=1.1, label="the mean (= the median)")
    ax.plot(cs, np.sqrt(np.clip(1 - 3 * cs ** 2, 0, None)), color=INK, lw=2, label="exact target: √(1 − 3c²)")
    ax.plot(cs, 1 - 1.5 * cs ** 2, color=MUTED, ls=":", lw=1.4, label="small-c approximation: 1 − 1.5c²")
    pts = sorted((float(dict(k)["c"]), v / 100) for k, v in R[var].items() if dict(k)["cutoff"] == "no cut-off")
    ax.plot(*zip(*pts), "o", color=ORANGE, ms=6, label="minimiser of expected MAPE, by quadrature")
    pts = sorted((float(dict(k)["c"]), v / 100) for k, v in R[var].items()
                 if dict(k)["cutoff"] == "restricted to Y > 50")
    ax.plot(*zip(*pts), "s", mfc="none", mec=BLUE, mew=1.6, ms=10,
            label="simulated uniform outcomes, restricted to y > 50")
    c5 = [v for c, v in pts if abs(c - 0.5) < 1e-9][0]
    ax.annotate(f"the cut-off binds: uniform on (50, 186.6),\ntarget √(50 × 186.6) = {100 * c5:.1f}",
                (0.5, c5), (0.315, 0.885), fontsize=8.5, color=BLUE, arrowprops=dict(arrowstyle="->", color=BLUE))
    ax.plot([1 / R3], [0], "D", color=INK, ms=6)
    ax.annotate("c = 1/√3: the outcomes reach 0,\nE[1/Y] is infinite and the target is 0", (1 / R3, 0),
                (0.36, 0.12), fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="->", color=INK))
    ax.set_xlim(0, 0.6); ax.set_ylim(-0.03, 1.08)
    ax.set_xlabel("coefficient of variation c"); ax.set_ylabel("MAPE's target / mean")
    ax.legend(fontsize=8.5, frameon=False, loc="lower left"); style(ax)
    fig.suptitle("Uniform outcomes on (a, b): MAPE's target is the geometric mean √(ab) of the endpoints, below the "
                 "mean at every c", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "figures", "uniform_target.png"), dpi=150); plt.close(fig)

    # 2. forecasts restricted to f >= 0
    cases = [("-1 or 10, 1/2 each", [-1.0, 10.0], [0.5, 0.5], (-3, 12)),
             ("-1 or 1, 1/2 each", [-1.0, 1.0], [0.5, 0.5], (-3, 3))]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    rows = []
    for ax, (name, ys, ps, (lo, hi)) in zip(axes, cases):
        ys, ps = np.array(ys), np.array(ps)
        fs = np.linspace(lo, hi, 1201)
        M = np.array([100 * float((ps * np.abs(ys - f) / np.abs(ys)).sum()) for f in fs])
        rows += [(name, f"{f:.6g}", f"{m:.7g}") for f, m in zip(fs, M)]
        ax.axvspan(lo, 0, color=GRID, alpha=0.6, lw=0)
        ax.plot(fs, M, color=INK, lw=2)
        mlo, mhi = get(R, "lowest weighted median", distribution=name), get(R, "highest weighted median", distribution=name)
        glo = get(R, "lowest minimiser over f >= 0, grid", distribution=name)
        ghi = get(R, "highest minimiser over f >= 0, grid", distribution=name)
        best = get(R, "expected MAPE at the minimiser over f >= 0", distribution=name)
        Mall = 100 * float((ps * np.abs(ys - mlo) / np.abs(ys)).sum())
        ax.plot([mlo, mhi], [Mall, Mall], color=BLUE, lw=6, alpha=0.5, solid_capstyle="round",
                label=f"minimisers over all forecasts (weighted medians): [{mlo:g}, {mhi:g}]" if mlo != mhi
                else f"minimiser over all forecasts (weighted median): {mlo:g}")
        if mlo == mhi:
            ax.plot([mlo], [Mall], "o", color=BLUE, ms=8)
        if glo == ghi:
            ax.plot([glo], [best], "o", color=ORANGE, ms=9, label=f"minimiser over f ≥ 0: {glo:g}")
        else:
            ax.plot([glo, ghi], [best, best], color=ORANGE, lw=3, label=f"minimisers over f ≥ 0: [{glo:g}, {ghi:g}]")
        ax.text(lo + 0.03 * (hi - lo), M.min() - 0.08 * (M.max() - M.min()), "f < 0: not allowed",
                fontsize=8.5, color=MUTED, va="center")
        ax.set_ylim(M.min() - 0.15 * (M.max() - M.min()), M.max() * 1.25)
        ax.set_title(f"y = {name}", loc="left", fontsize=10, color=INK)
        ax.set_xlabel("forecast f"); ax.set_ylabel("expected MAPE (%)")
        ax.legend(fontsize=8, frameon=False, loc="upper center"); style(ax)
    fig.suptitle("Outcomes of both signs, forecasts f ≥ 0: MAPE's target is the part of the weighted medians at or "
                 "above 0, or the forecast 0 when they all lie below it", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(os.path.join(out, "figures", "nonneg_target.png"), dpi=150); plt.close(fig)
    with open(os.path.join(out, "nonneg_curves.csv"), "w", newline="") as fh:
        wr = csv.writer(fh); wr.writerow(["distribution", "forecast", "expected MAPE"]); wr.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:3])
