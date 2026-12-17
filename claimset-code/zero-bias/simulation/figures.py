"""The nine figures of part B of Q3 (study zero-bias), drawn by part_b.py --figures, or alone by this script.

Each figure is computed on draws of part A (the same seeds), with the engine of part_b.py: nothing here is a formula of
proofs.md except the levels the derivations give, drawn for comparison. The figures use the look and the vocabulary of
figstyle.py: a headline says what the figure shows, the line under it what the marks are.

Usage: python3 -I figures.py [--settings simulation]     (writes to $CLAIMSET_RUN_DIR/figures)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import numpy as np  # noqa: E402

import figstyle as F  # noqa: E402
from common import NS, NUS, draws, get_settings, nu_of  # noqa: E402
import part_b as B  # noqa: E402

F.use()
plt = F.plt
SLOT, TEXT, TEXT2, GRID = F.SLOT, F.TEXT, F.TEXT2, F.GRID
MCOL = {m: F.colour(m) for m in ("RMSE", "MAE", "MAPE", "sMAPE", "msMAPE (nu = 1)")}
NUCOL = {0.1: SLOT[5], 0.5: SLOT[6], 1.0: SLOT[4]}  # msMAPE keeps its colour at nu = 1, as in the other figures
SMAPE_COL = F.colour("sMAPE")
N_FIG = 100


def plain(name):
    """A setting's name as a reader says it."""
    return name.replace(" c=", ", CV ").replace("E[Z]=", "mean size ")


def pick(which):
    """The five figure settings: lognormal c=1, normal c=0.25, uniform c=0.25, bimodal (b), intermittent p=0.3, E[Z]=5
    (on the exploration settings, used only to test this code: their nearest counterparts)."""
    st = get_settings(which)
    names = {s.name: i for i, s in enumerate(st)}
    want = (["lognormal c=1", "normal c=0.25", "uniform c=0.25", "bimodal (b)", "intermittent p=0.3, E[Z]=5"]
            if which == "simulation" else
            ["Weibull shape 1.5", "logistic c=0.3", "logistic c=1", "normal mixture 60/140",
             "Bernoulli(0.3) x (1+Poisson(3))"])
    return [(names[w], st[names[w]]) for w in want]


def first_draws(setting, index, n=N_FIG, k=1):
    for nn, block in draws(setting, index, NS, B.REPS_A):
        if nn == n:
            return [block[r] for r in range(k)]


def measures_for(d):
    out = ["RMSE", "MAE"]
    if not np.any(d.v == 0):
        out.append("MAPE")
    out.append("sMAPE")
    if d.v[0] >= 0:
        out.append("msMAPE (nu = 1)")
    return out


def grid(n, cols=3, height=3.3):
    """n panels in rows of three, sharing the vertical axis; the cells left over are blank."""
    rows = -(-n // cols)
    fig, axes = plt.subplots(rows, cols, figsize=(F.WIDE, 0.9 + height * rows), sharey=True, squeeze=False)
    axes = list(axes.ravel())
    for ax in axes[n:]:
        ax.set_visible(False)
    return fig, axes[:n]


def save(fig, run_dir, name):
    os.makedirs(os.path.join(run_dir, "figures"), exist_ok=True)
    fig.savefig(os.path.join(run_dir, "figures", name), dpi=200, bbox_inches="tight")
    plt.close(fig)


def label_end(ax, x, y, text, color):
    ax.annotate(text, (x[-1], y[-1]), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8, color=TEXT)
    ax.plot([x[-1]], [y[-1]], "o", ms=3, color=color)


# ------------------------------------------------------------------ figures 1 and 2
def fig12(which, run_dir):
    sets = pick(which)
    dgrid = np.linspace(0, 0.2, 81)
    fig1, ax1 = grid(len(sets))
    fig2, ax2 = grid(len(sets))
    for k in range(len(sets)):
        ax1[k].set_ylim(-0.225, 0.225)
        F.cone(ax1[k], dgrid[-1], label_ends=False)
    for k, (idx, s) in enumerate(sets):
        y = first_draws(s, idx)[0]
        d = B.Draw(y, s.discrete)
        yb = d.ybar
        for m in measures_for(d):
            E = B.Engine(d, m, s.discrete)
            zero = lambda f: np.zeros_like(np.asarray(f, float))  # noqa: E731
            fs = np.array([E.solve(zero, yb * (1 - de), yb * (1 + de))[0] if de > 0 else yb for de in dgrid])
            rb = fs / yb - 1
            price = (d.L("RMSE", fs) - d.var) / yb ** 2
            lab = m.replace("msMAPE (nu = 1)", "msMAPE (ν = 1)")
            ax1[k].plot(dgrid, rb, color=MCOL[m], label=lab)
            ax2[k].plot(dgrid, price, color=MCOL[m], label=lab)
        ax2[k].plot(dgrid, dgrid ** 2, color=TEXT2, lw=1.5, ls=(0, (4, 3)), label="δ², the most it can cost")
        for ax in (ax1[k], ax2[k]):
            ax.set_title(plain(s.name))
            ax.set_xlabel(F.TOL)
    for k in (0, 3):
        ax1[k].set_ylabel(F.RB)
        ax2[k].set_ylabel("rise in mean squared error, scaled")
    names = ["RMSE", "MAE", "MAPE", "sMAPE", "msMAPE (ν = 1)"]
    key = [F.Line2D([], [], color=MCOL[m.replace("(ν", "(nu")], lw=2, label=m) for m in names]
    sub = f"One draw of {N_FIG} actuals from each of five settings; relative bias is against the mean ȳ of the draw. "
    F.headline(fig1, "On a draw, each constrained target stays among the admissible forecasts, at the end the "
                     "derivations name",
               sub + "A line on the edge of the grey band is at an end; where it leaves the edge, the tolerance has "
               "reached that measure's minimiser on the draw. Lines of several measures can lie on one another.",
               key + [F.band_key()], 6)
    F.headline(fig2, "On a draw, the constrained target costs at most δ² in mean squared error",
               sub + "The mean squared error of the constrained target above that of ȳ, divided by ȳ². Lines of "
               "several measures can lie on one another.",
               key + [F.Line2D([], [], color=TEXT2, lw=1.5, ls=(0, (4, 3)), label="δ², the most it can cost")], 6)
    save(fig1, run_dir, "draw_constrained_target.png")
    save(fig2, run_dir, "draw_price.png")


# ------------------------------------------------------------------ figure 3
def penalties(yb, lo, hi):
    return {
        "L1": lambda lam: (lambda f: lam * np.abs(np.asarray(f) - yb) / yb),
        "squared": lambda lam: (lambda f: lam * ((np.asarray(f) - yb) / yb) ** 2),
        "dead-zone": lambda lam: (lambda f: lam * np.maximum(np.maximum(lo - np.asarray(f), np.asarray(f) - hi), 0) / yb),
    }


def jumps(E, d, lams):
    yb = d.ybar
    fs = [E.solve(lambda f, lam=lam: lam * np.abs(np.asarray(f) - yb) / yb)[0] for lam in lams]
    return max(abs(a - b) for a, b in zip(fs[:-1], fs[1:])) / yb


def fig3(which, run_dir, delta=0.05):
    sets = pick(which)
    # the draw: the first of the five settings, at n = 100, whose sMAPE L1 path jumps the most
    best = None
    for idx, s in sets:
        for r, y in enumerate(first_draws(s, idx, k=5)):
            if not y.mean() > 0:
                continue
            d = B.Draw(y, s.discrete)
            E = B.Engine(d, "sMAPE", s.discrete)
            lb0 = B.lam_bar(d, "sMAPE", 0.0, float(d.L("sMAPE", [d.ybar])[0]))
            j = jumps(E, d, lb0 * np.geomspace(1e-3, 1.5, 40))
            if best is None or j > best[0]:
                best = (j, idx, s, r, y)
    _, idx, s, r, y = best
    d = B.Draw(y, s.discrete)
    yb = d.ybar
    lo, hi = yb * (1 - delta), yb * (1 + delta)
    ms = [m for m in ("RMSE", "MAE", "MAPE", "sMAPE") if not (m == "MAPE" and np.any(d.v == 0))]
    if d.v[0] >= 0:
        ms += [f"msMAPE (nu = {nu:g})" for nu in NUS]
    fig, axes = grid(len(ms))
    pcol = {"L1": SLOT[5], "squared": SLOT[6], "dead-zone": SLOT[7]}
    for ax, m in zip(axes, ms):
        E = B.Engine(d, m, s.discrete)
        zero = lambda f: np.zeros_like(np.asarray(f, float))  # noqa: E731
        fstar, vstar = E.solve(zero, lo, hi)
        lb = B.lam_bar(d, m, delta, vstar)
        lams = lb * np.geomspace(1e-4, 10, 60)
        for name, mk in penalties(yb, lo, hi).items():
            R = [d.R(E.solve(mk(lam))[0]) for lam in lams]
            ax.plot(lams / lb, R, color=pcol[name], label=name + " penalty", drawstyle="default")
        ax.axvline(1.0, color=TEXT2, lw=1.3, ls=":")
        F.reference(ax, y=delta)
        ax.set_xscale("log")
        ax.set_title(m.replace("msMAPE (nu = ", "msMAPE (ν = ") if m.startswith("msMAPE") else m)
        ax.set_xlabel("penalty weight λ, scaled")
    for ax in axes[::3]:
        ax.set_ylabel(F.ARB + "\nof the penalised minimiser")
    F.headline(fig, "On a draw, the absolute relative bias of each penalised minimiser falls as the weight grows; the "
                    "dead-zone penalty stops at the constrained target",
               f"One draw of {N_FIG} actuals ({plain(s.name)}), δ = {delta}. Dashed: the tolerance δ, where the "
               "constrained target lies. Weights are divided by $\\bar\\lambda$, the weight above which the dead-zone "
               "penalty gives the constrained target (dotted, at 1).", F.handles(axes[0]), 3)
    save(fig, run_dir, "draw_penalised_paths.png")


# ------------------------------------------------------------------ figures 4 and 5
def step_quantile_fig(which, run_dir, measure, fname):
    idx, s = pick(which)[0]
    y = first_draws(s, idx)[0]
    d = B.Draw(y, s.discrete)
    yb = d.ybar
    E = B.Engine(d, measure, s.discrete)
    xs = np.linspace(d.v[0] * 0.9, min(d.v[-1], 2.5 * yb), 2000)
    Q = np.array([d.Q(measure, yb, x) for x in xs])
    ab = d.abar(measure, yb)
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.6))
    among = "the actuals weighted by 1/|y|" if measure == "MAPE" else "the actuals"
    ax.plot(xs, Q, color=TEXT2, lw=1.4, drawstyle="steps-post", label="distribution function of " + among)
    zero = lambda f: np.zeros_like(np.asarray(f, float))  # noqa: E731
    pts = []
    for de in (0.02, 0.05, 0.1):
        f, _ = E.solve(zero, yb * (1 - de), yb * (1 + de))
        pts.append(("rule", f"δ = {de}", f, 0.5 if yb * (1 - de) < f < yb * (1 + de) else d.Q(measure, f, f), SLOT[0]))
    lb0 = B.lam_bar(d, measure, 0.0, float(d.L(measure, [yb])[0]))
    for frac in (0.01, 0.05, 0.2):
        lam = frac * lb0
        f, _ = E.solve(lambda g, lam=lam: lam * np.abs(np.asarray(g) - yb) / yb)
        q = 0.5 * (1 + lam / (yb * ab)) if f < yb else 0.5 * (1 - lam / (yb * ab))
        pts.append(("L1", f"λ = {lam:.3g}", f, q, SLOT[1]))
    for frac in (0.05, 0.5, 5):
        lam = frac * lb0
        f, _ = E.solve(lambda g, lam=lam: lam * ((np.asarray(g) - yb) / yb) ** 2)
        q = 0.5 * (1 - 2 * lam * (f - yb) / (yb ** 2 * ab))
        pts.append(("squared", f"λ = {lam:.3g}", f, q, SLOT[2]))
    seen = set()
    shape = {"rule": "o", "L1": "s", "squared": "D"}
    names = {"rule": "bias tolerance δ = 0.02, 0.05, 0.1", "L1": "L1 penalty, three weights",
             "squared": "squared penalty, three weights"}
    for kind, lab, f, q, col in pts:
        if abs(f - yb) < 1e-9 * yb:
            continue  # the derived level is for a forecast off the mean of the draw
        ax.plot([f], [q], shape[kind], ms=8, color=col, mec=F.SURFACE, mew=1.5,
                label=names[kind] if kind not in seen else None)
        seen.add(kind)
    F.reference(ax, x=yb)
    ax.annotate("mean of the draw", (yb, 0.02), xytext=(4, 0), textcoords="offset points", fontsize=8.5, color=TEXT2)
    ax.set_xlabel("forecast")
    ax.set_ylabel("quantile level")
    F.headline(fig, f"{measure} on a draw: each selected forecast is a quantile of {among}, at the level the "
                    "derivations give",
               f"One draw of {N_FIG} actuals ({plain(s.name)}). Each marker is a forecast selected under a tolerance or "
               "a penalty, placed at its derived level: a marker on the curve is the quantile at that level. A "
               "selected forecast equal to the mean of the draw is left out.", F.handles(ax), 2)
    save(fig, run_dir, fname)


# ------------------------------------------------------------------ figures 6 and 9
def fixed_point_panel(ax, d, measure, kind, lam, delta, col):
    yb = d.ybar
    E = B.Engine(d, measure, False)
    xs = np.linspace(yb * (0.02 if d.v[0] == 0 else 0.5), yb * (3.0 if d.v[0] == 0 else 1.5), 800)
    xs = xs[xs > 0]
    Qf = np.array([d.Q(measure, x, x) for x in xs])
    ab = np.array([d.abar(measure, x) for x in xs])
    lo, hi = yb * (1 - delta), yb * (1 + delta)
    if kind == "none":
        q = np.full_like(xs, 0.5)
        f, _ = E.solve(lambda g: np.zeros_like(np.asarray(g, float)))
        lab = "No tolerance: level 1/2"
    elif kind == "L1":
        q = np.where(xs < yb, 0.5 * (1 + lam / (yb * ab)), 0.5 * (1 - lam / (yb * ab)))
        f, _ = E.solve(lambda g: lam * np.abs(np.asarray(g) - yb) / yb)
        lab = f"L1 penalty, λ = {lam:.3g}"
    elif kind == "squared":
        q = 0.5 * (1 - 2 * lam * (xs - yb) / (yb ** 2 * ab))
        f, _ = E.solve(lambda g: lam * ((np.asarray(g) - yb) / yb) ** 2)
        lab = f"Squared penalty, λ = {lam:.3g}"
    else:
        q = np.where((xs >= lo) & (xs <= hi), 0.5, np.nan)
        f, _ = E.solve(lambda g: np.zeros_like(np.asarray(g, float)), lo, hi)
        lab = f"Tolerance δ = {delta}: level 1/2 inside the band,\nat least 1/2 at its lower end, at most at its upper"
        ax.axvspan(lo, hi, color=F.BAND, alpha=0.16, lw=0)
    ax.plot(xs, Qf, color=col, lw=2.0, label="level of a forecast among the actuals weighted at that forecast")
    ax.plot(xs, np.clip(q, -0.05, 1.05), color=TEXT2, lw=1.5, ls=(0, (4, 3)), label="derived level")
    sg = np.sign(Qf - q)
    cross = np.flatnonzero((sg[:-1] != sg[1:]) & np.isfinite(sg[:-1]) & np.isfinite(sg[1:]))
    ax.plot(xs[cross], Qf[cross], "o", ms=5.5, mfc=F.SURFACE, mec=TEXT2, mew=1.3, label="meets the condition")
    ax.plot([f], [d.Q(measure, f, f)], "o", ms=8.5, color=col, mec=F.SURFACE, mew=1.5, label="selected")
    ax.axvline(yb, color=TEXT2, lw=1.0, ls=":")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(lab)
    ax.set_xlabel("forecast")
    return f


def fig6(which, run_dir):
    idx, s = pick(which)[3]
    y = first_draws(s, idx)[0]
    d = B.Draw(y, s.discrete)
    lb0 = B.lam_bar(d, "sMAPE", 0.0, float(d.L("sMAPE", [d.ybar])[0]))
    fig, axes = grid(4, cols=2, height=3.4)
    fixed_point_panel(axes[0], d, "sMAPE", "none", 0, 0, SMAPE_COL)
    fixed_point_panel(axes[1], d, "sMAPE", "rule", 0, 0.05, SMAPE_COL)
    fixed_point_panel(axes[2], d, "sMAPE", "L1", 0.05 * lb0, 0, SMAPE_COL)
    fixed_point_panel(axes[3], d, "sMAPE", "squared", 0.5 * lb0, 0, SMAPE_COL)
    for ax in axes[::2]:
        ax.set_ylabel("quantile level")
    F.headline(fig, "sMAPE on a draw: the selected forecast meets the weighted-quantile condition",
               f"One draw of {N_FIG} actuals ({plain(s.name)}). The condition holds where the curve crosses the dashed "
               "level; the filled dot is the forecast selected. More than one forecast can meet the condition, so it "
               "is necessary, not sufficient. Dotted: the mean of the draw.", F.handles(axes[0]), 4)
    save(fig, run_dir, "draw_smape_condition.png")


def fig9(which, run_dir):
    idx, s = pick(which)[4]
    y = first_draws(s, idx)[0]
    if not y.mean() > 0:
        return
    d = B.Draw(y, s.discrete)
    fig, axes = plt.subplots(1, 3, figsize=(F.WIDE, 4.4), sharey=True)
    for ax, nu in zip(axes, NUS):
        m = f"msMAPE (nu = {nu:g})"
        f = fixed_point_panel(ax, d, m, "rule", 0, 0.05, NUCOL[nu])
        aw = d.a(m, f)[0] * d.w
        share = aw[d.v == 0].sum() / aw.sum()
        ax.set_title(f"ν = {nu:g}: zeros carry {share:.0%} of the weight\nat the selected forecast")
    axes[0].set_ylabel("quantile level")
    key = [F.Line2D([], [], color=TEXT2, lw=2, label="level of a forecast among the actuals weighted at that forecast"),
           F.Line2D([], [], color=TEXT2, lw=1.5, ls=(0, (4, 3)), label="derived level"),
           F.Line2D([], [], color=TEXT2, marker="o", ls="none", ms=8.5, mec=F.SURFACE, mew=1.5, label="selected")]
    F.headline(fig, "msMAPE on a draw: the selected forecast meets the weighted-quantile condition with msMAPE's own "
                    "weights",
               f"One draw of {N_FIG} actuals ({plain(s.name)}), δ = 0.05, for three values of ν. Grey band: the "
               "admissible forecasts. A forecast selected inside the band has level 1/2 (dashed); one at the band's "
               "lower end has a level of at least 1/2, one at its upper end at most 1/2.",
               key, 3)
    save(fig, run_dir, "draw_msmape_condition.png")


# ------------------------------------------------------------------ figures 7 and 8
def fig7(which, run_dir, delta=0.05, ndraws=100):
    st = get_settings(which)
    inter = [(i, s) for i, s in enumerate(st) if s.kind == "intermittent"]
    groups = {}
    for i, s in inter:
        key = s.name.split("E[Z]=")[1] if "E[Z]=" in s.name else "1 + Poisson(3)"
        groups.setdefault(key, []).append((i, s))
    fig, axes = plt.subplots(1, len(groups), figsize=(F.WIDE, 4.6), sharey=True, squeeze=False)
    for ax, (key, members) in zip(axes[0], groups.items()):
        members.sort(key=lambda t: t[1].p)
        ps = [s.p for _, s in members]
        curves = {m: [] for m in ["sMAPE"] + [f"msMAPE (nu = {nu:g})" for nu in NUS]}
        for i, s in members:
            acc = {m: [] for m in curves}
            for y in first_draws(s, i, k=ndraws):
                if not y.mean() > 0:
                    continue
                d = B.Draw(y, True)
                yb = d.ybar
                for m in curves:
                    E = B.Engine(d, m, True)
                    f, _ = E.solve(lambda g: np.zeros_like(np.asarray(g, float)), yb * (1 - delta), yb * (1 + delta))
                    acc[m].append(f / yb - 1)
            for m in curves:
                curves[m].append(np.mean(acc[m]))
        ax.axhspan(-delta, delta, color=F.BAND, alpha=0.14, lw=0, zorder=0.5)
        ax.plot(ps, curves["sMAPE"], color=SMAPE_COL, label="sMAPE")
        for nu in NUS:
            ax.plot(ps, curves[f"msMAPE (nu = {nu:g})"], color=NUCOL[nu], label=f"msMAPE (ν = {nu:g})")
            # where the sign of the sum of Result 2.7 changes, from the distributions
            sums = []
            for i, s in members:
                mu = s.mean
                pos = s.values > 0
                wz = s.values[pos] / (s.values[pos] + mu) ** 2
                sg = np.sign(mu - s.values[pos])
                ds = 2 * float((wz * sg) @ s.probs[pos])
                sums.append(ds + (1 - s.p) * nu / (mu + nu) ** 2)
            for a_, b_, pa, pb in zip(sums[:-1], sums[1:], ps[:-1], ps[1:]):
                if np.sign(a_) != np.sign(b_):
                    pc = pa + (pb - pa) * a_ / (a_ - b_)
                    ax.axvline(pc, color=NUCOL[nu], lw=1.3, ls=":")
        ax.set_title(f"Mean size of a nonzero actual: {key}")
        ax.set_xlabel("probability of a nonzero actual, p")
    axes[0][0].set_yticks([-delta, 0, delta])
    axes[0][0].set_yticklabels(["lower end\n(relative bias −δ)", "the mean", "upper end\n(relative bias +δ)"])
    axes[0][0].set_ylabel("mean relative bias of the constrained target")
    F.headline(fig, "On intermittent actuals msMAPE parts from sMAPE: where zeros are frequent it selects the lower "
                    "end, sMAPE the upper end",
               f"Mean over {ndraws} draws of {N_FIG} actuals, δ = {delta}. Dotted, in each msMAPE's colour: where the sum "
               "that decides its end changes sign for the setting's distribution.",
               F.handles(axes[0][0]) + [F.band_key()], 5)
    save(fig, run_dir, "draw_msmape_intermittent.png")


def fig8(which, run_dir, ndraws=20, delta=0.1):
    st = get_settings(which)
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.8))
    top = 0.0
    for nu in NUS:
        xs, ys = [], []
        m = f"msMAPE (nu = {nu:g})"
        for i, s in enumerate(st):
            if not s.nonneg:
                continue
            for y in first_draws(s, i, k=ndraws):
                if not y.mean() > 0 or y.min() < 0:
                    continue
                d = B.Draw(y, s.discrete)
                fs = np.linspace(d.ybar * (1 - delta), d.ybar * (1 + delta), 201)
                gap = float(np.max(np.abs(d.L(m, fs) - d.L("sMAPE", fs))))
                xs.append(float(d.w[d.v < nu].sum()))
                ys.append(gap)
        ax.plot(xs, ys, "o", ms=5, color=NUCOL[nu], alpha=0.85, mec=F.SURFACE, mew=0.6, label=f"ν = {nu:g}")
        top = max(top, max(xs + [0]))
    ax.plot([0, top], [0, top], color=TEXT2, lw=1.5, ls=(0, (4, 3)), label="the bound: the share itself")
    ax.set_xlabel("share of actuals below ν")
    ax.set_ylabel("largest difference between msMAPE and sMAPE\namong the admissible forecasts")
    F.headline(fig, "msMAPE differs from sMAPE by less than the share of actuals below ν",
               f"Each dot is one draw of {N_FIG} actuals, δ = {delta}: {ndraws} draws from each setting that has no "
               "negative actual. Every dot lies below the dashed line.", F.handles(ax), 4)
    save(fig, run_dir, "draw_msmape_gap.png")


def draw_all(which, run_dir):
    fig12(which, run_dir)
    fig3(which, run_dir)
    step_quantile_fig(which, run_dir, "MAPE", "draw_mape_quantile.png")
    step_quantile_fig(which, run_dir, "MAE", "draw_mae_quantile.png")
    fig6(which, run_dir)
    fig7(which, run_dir)
    fig8(which, run_dir)
    fig9(which, run_dir)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--settings", default="simulation", choices=["simulation", "exploration"])
    draw_all(ap.parse_args().settings, os.environ.get("CLAIMSET_RUN_DIR", "."))
