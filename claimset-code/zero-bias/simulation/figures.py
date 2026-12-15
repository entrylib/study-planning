"""Figures 1 to 9 of Q3 (study zero-bias, simulation-plan-draft.md section 9), drawn by part_b.py --figures.

Each figure is computed on draws of part A (the same seeds), with the engine of part_b.py: nothing here is a formula of
proofs.md except the levels the results name, drawn for comparison. Static PNG images for a light background.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from common import NS, NUS, draws, get_settings, nu_of  # noqa: E402
import part_b as B  # noqa: E402

# categorical slots of the reference palette, in fixed order
SLOT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
MCOL = {"RMSE": SLOT[0], "MAE": SLOT[1], "MAPE": SLOT[2], "sMAPE": SLOT[3], "msMAPE (nu = 1)": SLOT[4]}
NUCOL = {0.1: SLOT[0], 0.5: SLOT[1], 1.0: SLOT[2]}
SMAPE_COL = SLOT[3]
N_FIG = 100

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "lines.linewidth": 2.0, "legend.frameon": False, "figure.dpi": 100,
})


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
    fig1, ax1 = plt.subplots(1, len(sets), figsize=(3.0 * len(sets), 3.0), sharey=True)
    fig2, ax2 = plt.subplots(1, len(sets), figsize=(3.0 * len(sets), 3.0), sharey=True)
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
            lab = m.replace("msMAPE (nu = 1)", "msMAPE, ν = 1")
            ax1[k].plot(dgrid, rb, color=MCOL[m], label=lab)
            ax2[k].plot(dgrid, price, color=MCOL[m], label=lab)
        for sgn in (-1, 1):
            ax1[k].plot(dgrid, sgn * dgrid, color=TEXT2, lw=1, ls="--")
        ax2[k].plot(dgrid, dgrid ** 2, color=TEXT2, lw=1, ls="--", label="bound δ²")
        for ax in (ax1[k], ax2[k]):
            ax.set_title(s.name, fontsize=9, color=TEXT)
            ax.set_xlabel("tolerance δ")
    ax1[0].set_ylabel("relative bias of the constrained target, f*/$\\bar y$ − 1")
    ax2[0].set_ylabel("price in mean squared error / $\\bar y$²")
    ax1[0].legend(fontsize=8, loc="lower left")
    ax2[0].legend(fontsize=8, loc="upper left")
    fig1.suptitle(f"Figure 1. Constrained target against the tolerance, one draw of {N_FIG} actuals per setting "
                  "(dashed: ±δ)", fontsize=10, color=TEXT, y=1.06)
    fig2.suptitle("Figure 2. Its price in mean squared error over $\\bar y$, with the bound (δ$\\bar y$)² of Result 1.7",
                  fontsize=10, color=TEXT, y=1.06)
    save(fig1, run_dir, "fig1_constrained_target.png")
    save(fig2, run_dir, "fig2_price.png")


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
    fig, axes = plt.subplots(1, len(ms), figsize=(2.6 * len(ms), 2.9), sharey=True)
    pcol = {"L1": SLOT[5], "squared": SLOT[6], "dead-zone": SLOT[7]}
    for ax, m in zip(axes, ms):
        E = B.Engine(d, m, s.discrete)
        zero = lambda f: np.zeros_like(np.asarray(f, float))  # noqa: E731
        fstar, vstar = E.solve(zero, lo, hi)
        lb = B.lam_bar(d, m, delta, vstar)
        lams = lb * np.geomspace(1e-4, 10, 60)
        for name, mk in penalties(yb, lo, hi).items():
            R = [d.R(E.solve(mk(lam))[0]) for lam in lams]
            ax.plot(lams / lb, R, color=pcol[name], label=name, drawstyle="default")
        ax.axvline(1.0, color=TEXT2, lw=1, ls=":")
        ax.axhline(delta, color=TEXT2, lw=1, ls="--")
        ax.set_xscale("log")
        ax.set_title(m.replace("msMAPE (nu = ", "msMAPE, ν = ").rstrip(")") if m.startswith("msMAPE") else m,
                     fontsize=9, color=TEXT)
        ax.set_xlabel("weight λ / $\\bar\\lambda$")
    axes[0].set_ylabel("absolute relative bias R(f_λ)")
    axes[0].legend(fontsize=8)
    fig.suptitle(f"Figure 3. Penalised paths on one draw of {N_FIG} actuals ({s.name}, draw {r + 1}), δ = {delta}: "
                 "$\\bar\\lambda$ of Result 1.4 dotted, δ dashed", fontsize=10, color=TEXT, y=1.06)
    save(fig, run_dir, "fig3_penalised_paths.png")


# ------------------------------------------------------------------ figures 4 and 5
def step_quantile_fig(which, run_dir, measure, fname, title):
    idx, s = pick(which)[0]
    y = first_draws(s, idx)[0]
    d = B.Draw(y, s.discrete)
    yb = d.ybar
    E = B.Engine(d, measure, s.discrete)
    xs = np.linspace(d.v[0] * 0.9, min(d.v[-1], 2.5 * yb), 2000)
    Q = np.array([d.Q(measure, yb, x) for x in xs])
    ab = d.abar(measure, yb)
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    ax.plot(xs, Q, color=TEXT2, lw=1.2, drawstyle="steps-post",
            label="actuals weighted by 1/|y| (G)" if measure == "MAPE" else "actuals (F)")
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
    names = {"rule": "tolerance δ = 0.02, 0.05, 0.1", "L1": "L1 penalty, three weights",
             "squared": "squared penalty, three weights"}
    for kind, lab, f, q, col in pts:
        ax.plot([f], [q], shape[kind], ms=7, color=col, mec="white", mew=1.5,
                label=names[kind] if kind not in seen else None)
        seen.add(kind)
    ax.axvline(yb, color=TEXT2, lw=1, ls="--")
    ax.annotate("$\\bar y$", (yb, 0.02), xytext=(3, 0), textcoords="offset points", fontsize=8, color=TEXT)
    ax.set_xlabel("forecast f")
    ax.set_ylabel("level")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title(f"{title} ({s.name}, one draw of {N_FIG} actuals): each selected forecast at the level the result "
                 "names", fontsize=9, color=TEXT)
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
        lab = "no tolerance: level 1/2"
    elif kind == "L1":
        q = np.where(xs < yb, 0.5 * (1 + lam / (yb * ab)), 0.5 * (1 - lam / (yb * ab)))
        f, _ = E.solve(lambda g: lam * np.abs(np.asarray(g) - yb) / yb)
        lab = f"L1 penalty, λ = {lam:.3g}"
    elif kind == "squared":
        q = 0.5 * (1 - 2 * lam * (xs - yb) / (yb ** 2 * ab))
        f, _ = E.solve(lambda g: lam * ((np.asarray(g) - yb) / yb) ** 2)
        lab = f"squared penalty, λ = {lam:.3g}"
    else:
        q = np.where((xs >= lo) & (xs <= hi), 0.5, np.nan)
        f, _ = E.solve(lambda g: np.zeros_like(np.asarray(g, float)), lo, hi)
        lab = f"tolerance δ = {delta}: level 1/2 inside I;\nat its lower end $Q_f(f) \\geq$ 1/2, upper end $\\leq$ 1/2"
        ax.axvspan(lo, hi, color=GRID, lw=0)
    ax.plot(xs, Qf, color=col, lw=1.6, label="Q_f(f): actuals weighted at f")
    ax.plot(xs, np.clip(q, -0.05, 1.05), color=TEXT2, lw=1.2, ls="--", label="level the result names")
    sg = np.sign(Qf - q)
    cross = np.flatnonzero((sg[:-1] != sg[1:]) & np.isfinite(sg[:-1]) & np.isfinite(sg[1:]))
    ax.plot(xs[cross], Qf[cross], "o", ms=4, mfc="white", mec=TEXT2, label="forecasts meeting the condition")
    ax.plot([f], [d.Q(measure, f, f)], "o", ms=7, color=col, mec="white", mew=1.5, label="selected")
    ax.axvline(yb, color=TEXT2, lw=0.8, ls=":")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(lab, fontsize=9, color=TEXT)
    ax.set_xlabel("forecast f")
    return f


def fig6(which, run_dir):
    idx, s = pick(which)[3]
    y = first_draws(s, idx)[0]
    d = B.Draw(y, s.discrete)
    lb0 = B.lam_bar(d, "sMAPE", 0.0, float(d.L("sMAPE", [d.ybar])[0]))
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.2), sharey=True)
    fixed_point_panel(axes[0], d, "sMAPE", "none", 0, 0, SMAPE_COL)
    fixed_point_panel(axes[1], d, "sMAPE", "rule", 0, 0.05, SMAPE_COL)
    fixed_point_panel(axes[2], d, "sMAPE", "L1", 0.05 * lb0, 0, SMAPE_COL)
    fixed_point_panel(axes[3], d, "sMAPE", "squared", 0.5 * lb0, 0, SMAPE_COL)
    axes[0].set_ylabel("level")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.suptitle(f"Figure 6. sMAPE as a weighted quantile ({s.name}, one draw of {N_FIG} actuals): the condition of "
                 "Result 2.6 is necessary, not sufficient", fontsize=10, color=TEXT, y=1.06)
    save(fig, run_dir, "fig6_smape_quantile.png")


def fig9(which, run_dir):
    idx, s = pick(which)[4]
    y = first_draws(s, idx)[0]
    if not y.mean() > 0:
        return
    d = B.Draw(y, s.discrete)
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    for ax, nu in zip(axes, NUS):
        m = f"msMAPE (nu = {nu:g})"
        f = fixed_point_panel(ax, d, m, "rule", 0, 0.05, NUCOL[nu])
        aw = d.a(m, f)[0] * d.w
        share = aw[d.v == 0].sum() / aw.sum()
        ax.set_title(f"ν = {nu:g}, δ = 0.05: zeros carry {share:.0%}\nof the weight at the selected forecast",
                     fontsize=9, color=TEXT)
    axes[0].set_ylabel("level")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.suptitle(f"Figure 9. msMAPE as a weighted quantile with the weight a_ν ({s.name}, one draw of {N_FIG} actuals)",
                 fontsize=10, color=TEXT, y=1.06)
    save(fig, run_dir, "fig9_msmape_quantile.png")


# ------------------------------------------------------------------ figures 7 and 8
def fig7(which, run_dir, delta=0.05, ndraws=100):
    st = get_settings(which)
    inter = [(i, s) for i, s in enumerate(st) if s.kind == "intermittent"]
    groups = {}
    for i, s in inter:
        key = s.name.split("E[Z]=")[1] if "E[Z]=" in s.name else "1 + Poisson(3)"
        groups.setdefault(key, []).append((i, s))
    fig, axes = plt.subplots(1, len(groups), figsize=(3.4 * len(groups), 3.2), sharey=True, squeeze=False)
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
        ax.plot(ps, curves["sMAPE"], color=SMAPE_COL, label="sMAPE")
        for nu in NUS:
            ax.plot(ps, curves[f"msMAPE (nu = {nu:g})"], color=NUCOL[nu], label=f"msMAPE, ν = {nu:g}")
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
                    ax.axvline(pc, color=NUCOL[nu], lw=1, ls=":")
        ax.axhline(delta, color=TEXT2, lw=1, ls="--")
        ax.axhline(-delta, color=TEXT2, lw=1, ls="--")
        ax.set_title(f"E[Z] = {key}", fontsize=9, color=TEXT)
        ax.set_xlabel("probability of a nonzero actual, p")
    axes[0][0].set_ylabel(f"mean of f*/$\\bar y$ − 1 over {ndraws} draws")
    axes[0][0].legend(fontsize=7)
    fig.suptitle(f"Figure 7. msMAPE beside sMAPE on intermittent actuals, δ = {delta}, n = {N_FIG}: dotted, where the "
                 "sign of the sum of Result 2.7 changes", fontsize=10, color=TEXT, y=1.06)
    save(fig, run_dir, "fig7_msmape_intermittent.png")


def fig8(which, run_dir, ndraws=20, delta=0.1):
    st = get_settings(which)
    fig, ax = plt.subplots(figsize=(5.2, 4.2))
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
        ax.plot(xs, ys, "o", ms=4, color=NUCOL[nu], alpha=0.8, mec="white", mew=0.5, label=f"ν = {nu:g}")
        top = max(top, max(xs + [0]))
    ax.plot([0, top], [0, top], color=TEXT2, lw=1, ls="--", label="equality (Lemma D (2) bound)")
    ax.set_xlabel("share of actuals below ν")
    ax.set_ylabel("largest gap |msMAPE − sMAPE| over I")
    ax.legend(fontsize=8)
    ax.set_title(f"Figure 8. How far msMAPE is from sMAPE: {ndraws} draws of {N_FIG} actuals per setting "
                 f"with no negative actual, δ = {delta}", fontsize=9, color=TEXT)
    save(fig, run_dir, "fig8_msmape_gap.png")


def draw_all(which, run_dir):
    fig12(which, run_dir)
    fig3(which, run_dir)
    step_quantile_fig(which, run_dir, "MAPE", "fig4_mape_quantile.png", "Figure 4. MAPE as a weighted quantile")
    step_quantile_fig(which, run_dir, "MAE", "fig5_mae_quantile.png", "Figure 5. MAE as a quantile")
    fig6(which, run_dir)
    fig7(which, run_dir)
    fig8(which, run_dir)
    fig9(which, run_dir)
