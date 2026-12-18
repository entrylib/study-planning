"""Figures for the claims of the simulation of Q3 (study zero-bias), drawn from the recorded files of its runs.

Nothing is simulated here: every value drawn is read from the table of part_a.py (one row for each setting, tolerance,
number of actuals and measure), with the positions and the exclusion for precision of predict.py, as part_a.py applied
them, and, for msMAPE, the settings where both ends of the admissible interval are local minima of the expected measure
(two_ends.py). The figures use the look and the vocabulary of figstyle.py.

  share_by_n_mae, share_by_n_mape, share_by_n_smape, share_by_n_msmape
        for each setting and tolerance the hypothesis of that measure covers, the share of draws whose constrained
        target lies at the position of the setting value, against the number of actuals
  where_selected
        for every setting, measure and number of actuals at one tolerance, the mean relative bias of the selected
        forecast as a share of the tolerance: -1 at the lower end, +1 at the upper end

Usage: python3 -I sim_claim_figures.py --predictions <predictions.json.gz of predict.py>
       --table <table.csv.gz of the confirmatory run of part_a.py> --estimates <table.csv.gz of the estimation run>
       [--extended <table.csv.gz of a run of part_a.py with --msmape-on-negatives>]
       --two-ends <two_ends.csv of two_ends.py>
Writes the figures to $CLAIMSET_RUN_DIR/figures and, to $CLAIMSET_RESULTS, the number of lines of each panel with
their median and smallest share at each number of actuals; and, for where_selected, the number of settings of each
kind of actuals whose mean relative bias is nearest the lower end, the mean of the draw or the upper end, for each
measure and number of actuals.
"""
import argparse
import csv
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import numpy as np  # noqa: E402

import figstyle as F  # noqa: E402
from common import DELTAS, MEASURES, NS, get_settings  # noqa: E402
import part_a  # noqa: E402

F.use()
plt = F.plt
results = []
NLAB = {6: "6", 12: "12", 100: "100", 1000: "1,000", 10000: "10,000"}
KIND = {"right-skewed": "Right-skewed actuals", "symmetric": "Symmetric actuals", "intermittent": "Intermittent actuals",
        "uniform": "Uniform actuals"}
MNAME = {"MAE": "MAE", "MAPE": "MAPE", "sMAPE": "sMAPE", "msMAPE": "msMAPE"}


def put(variable, value, **cond):
    results.append({"variable": variable, "value": float(value), "conditions": cond})
    print(f"{variable}: {value:.4g}  {cond}", flush=True)


def save(fig, name):
    d = os.path.join(os.environ.get("CLAIMSET_RUN_DIR", "."), "figures")
    os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, name + ".png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def read_table(path):
    tab = {}
    with gzip.open(path, "rt") as fh:
        for r in csv.DictReader(fh):
            tab[(r["setting"], round(float(r["delta"]), 6), r["measure"], int(r["n"]))] = r
    return tab


def lines_of(g, settings, tab, where, approx, both_ends):
    """One line for each setting, tolerance and measure that the hypothesis of group g covers and whose setting value
    has a position: the share of draws at that position for each n; whether part_a.py compared it at the largest n or
    excluded it for precision; and whether both ends are local minima there."""
    out = []
    for s in settings:
        for d in DELTAS:
            for m in MEASURES:
                if part_a.group(m) != g or not part_a.covered(s, m):
                    continue
                pp = where.get((s.name, d, m))
                if pp not in part_a.POS:
                    continue
                rows = [tab.get((s.name, round(d, 6), m, n)) for n in NS]
                if any(r is None or r.get(pp) in (None, "") for r in rows):
                    continue
                kind = "uniform" if g == "MAPE" and s.family == "uniform" else s.kind
                out.append(dict(setting=s.name, delta=d, measure=m, position=pp, kind=kind,
                                shares=np.array([float(r[pp]) for r in rows]),
                                compared=part_a.precise(approx.get((s.name, d, m)), None, pp, max(NS)),
                                both=(s.name, round(d, 6), m) in both_ends))
    return out


def share_by_n(g, settings, tab, where, approx, both_ends):
    name = "share_by_n_" + g.lower()
    lines = lines_of(g, settings, tab, where, approx, both_ends)
    kinds = [k for k in ("right-skewed", "symmetric", "uniform", "intermittent") if any(l["kind"] == k for l in lines)]
    col = F.colour(g)
    x = np.arange(len(NS))
    fig, axes = plt.subplots(1, len(kinds), figsize=(F.WIDE, 4.9), sharey=True,
                             squeeze=False)
    n_exc = sum(not l["compared"] for l in lines)
    n_both = sum(l["both"] and l["compared"] for l in lines)
    for ax, k in zip(axes[0], kinds):
        ls = [l for l in lines if l["kind"] == k]
        comp = [l for l in ls if l["compared"]]
        for l in ls:
            if not l["compared"]:
                ax.plot(x, l["shares"], color=F.TEXT2, lw=0.8, ls=(0, (3, 2)), alpha=0.45, zorder=1.5)
        for l in comp:
            if not l["both"]:
                ax.plot(x, l["shares"], color=col, lw=0.9, alpha=0.3, zorder=2)
        for l in comp:
            if l["both"]:
                ax.plot(x, l["shares"], color=F.SLOT[6], lw=1.6, zorder=2.5)
        if comp:
            med = np.median([l["shares"] for l in comp], axis=0)
            ax.plot(x, med, color=col, lw=2.6, zorder=3)
            ax.plot(x, med, "o", color=col, ms=7, mec=F.SURFACE, mew=1.3, zorder=3.1)
            for i, n in enumerate(NS):
                put("median share of draws at the position of the setting value", med[i], figure=name, kind=k, n=n)
                put("smallest share of draws at the position of the setting value",
                    min(l["shares"][i] for l in comp), figure=name, kind=k, n=n)
        put("settings and tolerances drawn as compared", len(comp), figure=name, kind=k)
        put("settings and tolerances drawn as excluded for precision", len(ls) - len(comp), figure=name, kind=k)
        named = {"lower": "lower end", "inside": "inside", "upper": "upper end"}
        ends = [named[e] for e in ("lower", "inside", "upper") if any(l["position"] == e for l in comp)]
        ax.set_title(f"{KIND[k]}\n{len(comp)} lines; derived position:\n" + (" or ".join(ends) if len(ends) < 3 else "any of the three"))
        ax.set_xticks(x)
        ax.set_xticklabels([NLAB[n] for n in NS])
        ax.set_xlabel(F.N + " in a draw")
        ax.set_ylim(-0.03, 1.03)
    axes[0][0].set_ylabel("share of draws whose constrained target\nlies where the derivations place it")
    key = [F.Line2D([], [], color=col, lw=0.9, alpha=0.6, label="one setting and tolerance"),
           F.Line2D([], [], color=col, lw=2.6, marker="o", ms=7, mec=F.SURFACE, mew=1.3, label="their median")]
    if n_both:
        key.append(F.Line2D([], [], color=F.SLOT[6], lw=1.6,
                            label=f"both ends are local minima of the expected measure ({n_both})"))
    if n_exc:
        key.append(F.Line2D([], [], color=F.TEXT2, lw=0.9, ls=(0, (3, 2)),
                            label=f"set aside by the plan: 10,000 actuals too few ({n_exc})"))
    put("settings and tolerances with both ends local minima among those compared", n_both, figure=name)
    low = min(l["shares"][-1] for l in lines if l["compared"])
    title = (f"{MNAME[g]}: as the number of actuals grows, more draws have their constrained target where the "
             "derivations place it")
    if low < 0.9:
        title = (f"{MNAME[g]}: the share of draws at the derived position grows with the number of actuals, but "
                 f"stays as low as {low:.2f} in some intermittent settings")
    F.headline(fig, title,
               "1,000 draws for each setting, tolerance (0.01 to 0.1) and number of actuals. The derived position is "
               "that of the constrained target of the setting's distribution: the lower end, inside or the upper end "
               "of the admissible forecasts.", key, 2)
    save(fig, name)


def where_selected(settings, tab, ext=None, delta=0.05):
    """Every setting (rows) by every measure and number of actuals (columns): the mean relative bias of the selected
    forecast against the mean of the draw, as a share of the tolerance."""
    name = "where_selected"
    var = "mean relative bias against the mean of the draw"
    order = ["right-skewed", "symmetric", "bimodal", "intermittent"]
    rows = [s for k in order for s in settings if s.kind == k]
    Z = np.full((len(rows), len(MEASURES) * len(NS)), np.nan)
    extended = []  # cells taken from the run that applies the msMAPE formula to negative actuals
    for i, s in enumerate(rows):
        for j, m in enumerate(MEASURES):
            # msMAPE on a setting whose actuals can be negative: the plan computed it only on the draws with no
            # negative actual; the extended run computes it on every draw
            from_ext = ext is not None and m.startswith("msMAPE") and not s.nonneg
            for k, n in enumerate(NS):
                r = (ext if from_ext else tab).get((s.name, round(delta, 6), m, n))
                if r is not None and r.get(var) not in (None, ""):
                    Z[i, j * len(NS) + k] = float(r[var]) / delta
                    if from_ext:
                        extended.append((j * len(NS) + k, i))
    fig, ax = plt.subplots(figsize=(F.WIDE, 11.8))
    ax.grid(False)
    cmap = F.LOWER_UPPER.copy()
    cmap.set_bad(F.SURFACE)
    im = ax.pcolormesh(np.arange(Z.shape[1] + 1), np.arange(Z.shape[0] + 1), np.ma.masked_invalid(Z), cmap=cmap,
                       vmin=-1, vmax=1, edgecolors=F.SURFACE, linewidth=0.6)
    if extended:
        ax.plot([x + 0.5 for x, _ in extended], [y + 0.5 for _, y in extended], ".", color=F.TEXT, ms=2.6, zorder=3)
    ax.invert_yaxis()
    ax.set_yticks(np.arange(len(rows)) + 0.5)
    ax.set_yticklabels([s.name.replace(" c=", ", CV ").replace("E[Z]=", "mean size ") for s in rows], fontsize=7.5)
    ax.set_xticks(np.arange(Z.shape[1]) + 0.5)
    ax.set_xticklabels([NLAB[n] for _ in MEASURES for n in NS], rotation=90, fontsize=7)
    ax.set_xlabel(F.N + " in a draw")
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for j, m in enumerate(MEASURES):
        ax.text(j * len(NS) + len(NS) / 2, -0.6, m.replace("msMAPE (nu = ", "msMAPE\nν = ").rstrip(")"), ha="center",
                va="bottom", fontsize=9, fontweight="bold")
        if j:
            ax.axvline(j * len(NS), color=F.SURFACE, lw=5)
    start = 0
    for k in order:
        cnt = sum(s.kind == k for s in rows)
        if start:
            ax.axhline(start, color=F.SURFACE, lw=5)
        start += cnt
    cb = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.025, pad=0.065, aspect=45)
    cb.set_ticks([-1, -0.5, 0, 0.5, 1])
    cb.set_ticklabels(["−1\nlower end", "−0.5", "0\nthe mean of the draw", "0.5", "+1\nupper end"])
    cb.set_label(f"mean relative bias of the selected forecast, as a share of the tolerance δ = {delta}")
    cb.outline.set_visible(False)
    # the map in numbers: for each kind of actuals, measure and number of actuals, the settings whose mean relative
    # bias is nearest to the lower end (below -delta/2), to the mean of the draw, or to the upper end (above delta/2)
    for k in order:
        idx = [i for i, s in enumerate(rows) if s.kind == k]
        for j, m in enumerate(MEASURES):
            for q, n in enumerate(NS):
                z = Z[idx, j * len(NS) + q]
                z = z[np.isfinite(z)]
                cond = dict(figure=name, delta=delta, kind=k, measure=m, n=n)
                put("settings with a value", len(z), **cond)
                put("settings nearest the lower end", int((z < -0.5).sum()), **cond)
                put("settings nearest the mean of the draw", int((np.abs(z) <= 0.5).sum()), **cond)
                put("settings nearest the upper end", int((z > 0.5).sum()), **cond)
    put("cells with a value", int(np.isfinite(Z).sum()), figure=name, delta=delta)
    put("cells without a value: the measure is not defined on those actuals", int(np.isnan(Z).sum()), figure=name,
        delta=delta)
    cell = f"Each cell is the mean over 1,000 draws at the tolerance δ = {delta}. "
    blank = "Blank: the measure is not defined on those actuals (MAPE with a zero actual, msMAPE with a negative one)."
    if ext is not None:
        put("cells of msMAPE on settings whose actuals can be negative, its formula applied to negative actuals",
            len(extended), figure=name, delta=delta)
        cell = (f"Each cell is the mean over 1,000 draws at the tolerance δ = {delta}; for MAPE, over the draws with "
                "no zero actual. ")
        blank = ("Blank: MAPE where every draw has a zero actual. Dotted: msMAPE on settings whose actuals can be "
                 "negative, with its formula applied to the negative actuals as it stands, computed outside the "
                 "simulation's plan.")
    F.headline(fig, "Simulation: RMSE selects near the mean of the draw; sMAPE and msMAPE select the lower end on some "
               "actuals and the upper end on others",
               cell + "Blue: the bias-first workflow selects forecasts at the lower end of the admissible forecasts; "
               "red: at the upper end; grey: near the mean of the draw. " + blank)
    save(fig, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--table", required=True)
    ap.add_argument("--estimates", required=True)
    ap.add_argument("--two-ends", required=True)
    ap.add_argument("--extended")
    ap.add_argument("figures", nargs="*")
    a = ap.parse_args()
    settings = get_settings("simulation")
    with gzip.open(a.predictions, "rt") as fh:
        pred = json.load(fh)
    where = {(r["setting"], r["delta"], r["measure"]): r["position"] for r in pred["rows"]}
    approx = {(r["setting"], r["delta"], r["measure"]): r.get("approximate_shares") for r in pred["rows"]}
    with open(a.two_ends) as fh:
        both_ends = {(r["setting"], round(float(r["delta"]), 6), r["measure"]) for r in csv.DictReader(fh)
                     if r["both_ends_minima"] == "True"}
    tab = read_table(a.table)
    for g in ("MAE", "MAPE", "sMAPE", "msMAPE"):
        if not a.figures or "share_by_n_" + g.lower() in a.figures:
            share_by_n(g, settings, tab, where, approx, both_ends)
    if not a.figures or "where_selected" in a.figures:
        where_selected(settings, read_table(a.estimates), read_table(a.extended) if a.extended else None)
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(results, fh)


if __name__ == "__main__":
    main()
