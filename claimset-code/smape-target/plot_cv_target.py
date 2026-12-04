"""The figure of PL25: exact and simulated sMAPE targets by coefficient of variation, drawn from a run's
cv_target_simulate.csv (lines: the exact targets; points: the means of the test-set minimisers with 99% intervals).
Usage: python3 plot_cv_target.py <cv_target_simulate.csv> <output directory>"""
import csv, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
src, out = sys.argv[1], sys.argv[2]
lines, sims = {}, {}
for r in csv.DictReader(open(src)):
    if r["source"] == "equation":
        lines.setdefault(r["shape"], []).append((float(r["CV"]), float(r["target/mean"])))
    else:
        sims.setdefault(r["shape"], []).append((float(r["CV"]), float(r["target/mean"]), float(r["99% lower"]), float(r["99% upper"])))
ink, muted, grid = "#0b0b0b", "#6b6a66", "#e6e5e1"
colours = {"normal": "#3987e5", "Laplace": "#d6604d", "uniform": "#1b7837"}
fig, ax = plt.subplots(figsize=(8.0, 5.0), dpi=200)
ax.axhline(1.0, color=muted, lw=1, ls="--", zorder=1)
ax.text(0.02, 1.035, "median = mean", color=muted, va="bottom", fontsize=8)
for name, pts in lines.items():
    cv, t = zip(*pts)
    ax.plot(cv, t, color=colours[name], lw=2, zorder=2)
    s = sims[name]
    x = np.array([p[0] for p in s]); m = np.array([p[1] for p in s])
    err = np.array([[p[1] - p[2] for p in s], [p[3] - p[1] for p in s]])
    ax.errorbar(x, m, yerr=err, fmt="o", ms=4, color=colours[name], mfc="white", mew=1.5, capsize=2, zorder=3)
ax.set_xlim(0, 2.08)
ax.set_xlabel("coefficient of variation of the actuals (sd / mean)")
ax.set_ylabel("sMAPE target / median")
ax.set_title("Exact and simulated sMAPE targets by coefficient of variation", fontsize=10, color=ink)
ax.grid(True, color=grid, lw=0.6)
shapes = [Line2D([], [], color=c, lw=2, label=n) for n, c in colours.items()]
kinds = [Line2D([], [], color=muted, lw=2, label="exact"),
         Line2D([], [], color=muted, marker="o", ms=4, mfc="white", mew=1.5, ls="none",
                label="simulated")]
leg1 = ax.legend(handles=shapes, title="distribution of the actuals", fontsize=7.5, title_fontsize=7.5,
                 frameon=False, loc="upper left", alignment="left")
ax.add_artist(leg1)
ax.legend(handles=kinds, fontsize=7.5, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.79))
fig.text(0.01, 0.01, "Actuals 100 (1 + CV Z), Z with mean 0 and sd 1.", fontsize=7, color=muted)
fig.tight_layout(rect=(0, 0.03, 1, 1))
os.makedirs(out, exist_ok=True)
fig.savefig(os.path.join(out, "cv_target.png"))
