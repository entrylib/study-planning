"""One figure for each claim of Q1 (study zero-bias), each drawing only what its claim states.

q1_figures.py drew eight figures, several of them shared by up to seven claims. This script draws a figure of its own for
each of Q1's claims, on the distributions themselves, with the engine of explore.py and the helpers of q1_figures.py:
every expected measure is computed by quadrature, or by exact sums for discrete actuals; nothing is sampled except for
the two claims about samples. Each figure draws what was computed (markers) beside what the claim says (lines). Titles
name no hypothesis or result: a figure is read beside its claim.

  clamp_parity            the constrained target is the target clamped to the admissible interval
  regularisation_path     the constrained target moves from the mean to the target as the tolerance grows
  slope_sign              small tolerances: the end is set by the sign of the slope at the mean
  mae_skewed, mape_skewed, smape_skewed, msmape_skewed     right-skewed actuals, one measure each
  mae_symmetric, smape_symmetric, mape_uniform               symmetric and uniform actuals
  mae_intermittent, smape_intermittent, msmape_intermittent  intermittent actuals
  gain_price              what the end gains in the measure and pays in squared error
  paths_mae_mape, paths_weighted_quantiles, paths_percentage_bias   forecast paths
  penalties_mae_mape, smape_l1_jump, dead_zone                      penalised measures
  mape_penalised_quantile, smape_penalised_quantile                 weighted-quantile conditions
  grid_selection, mape_infinite_lower_end                           samples of actuals

Writes the figures to $CLAIMSET_RUN_DIR/figures, and the largest gaps between computed and claimed values to
$CLAIMSET_RESULTS (when set).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves the script's folder out

import numpy as np  # noqa: E402
from scipy import optimize  # noqa: E402

import explore as X  # noqa: E402
import q1_figures as Q  # noqa: E402

plt = Q.plt
SLOT, TEXT2, MU = Q.SLOT, Q.TEXT2, Q.MU
put, save = Q.put, Q.save
NU3 = f"msMAPE nu={MU / 3}"
MLAB = {"RMSE": "RMSE", "MAE": "MAE", "MAPE": "MAPE", "sMAPE": "sMAPE", NU3: "msMAPE, ν = μ/3"}
MCOL = {"RMSE": SLOT[0], "MAE": SLOT[1], "MAPE": SLOT[2], "sMAPE": SLOT[3], NU3: SLOT[4]}
DMARK = ["o", "s", "^", "D", "v", "P"]

CACHE = {}


def cons(D, M, delta):
    key = (D.name, M, round(float(delta), 10))
    if key not in CACHE:
        CACHE[key] = Q.cons_target(D, M, float(delta))
    return CACHE[key]


TARGETS = {}


def target(D, M):
    if (D.name, M) not in TARGETS:
        TARGETS[(D.name, M)] = Q.target(D, M)
    return TARGETS[(D.name, M)]


def rel(D, f):
    return f / D.mu - 1


def skewed():
    return [Q.lognormal(0.75), Q.gamma(0.75), Q.invgauss(0.75)]


def symmetric(c=0.3):
    return [Q.normal(c), Q.laplace(c), Q.uniform(c)]


def finish(fig, name, title):
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    save(fig, name)


# ------------------------------------------------------------------ the constrained target in general
def clamp_parity():
    fig, ax = plt.subplots(figsize=(5.4, 5.0))
    lim = 0.62
    ax.plot([-lim, lim], [-lim, lim], color=TEXT2, lw=0.9)
    cases = [(D, list(MLAB), np.linspace(0, 0.6, 13)) for D in skewed()] + \
            [(D, ["RMSE", "MAE", "MAPE", "sMAPE"], np.linspace(0, 0.3, 13)) for D in symmetric()]
    seen = set()
    for k, (D, Ms, deltas) in enumerate(cases):
        for M in Ms:
            if M == "MAPE" and not D.mape_finite:
                continue
            m = target(D, M)
            pred = np.array([Q.clamp_rel(m, D.mu, de) for de in deltas])
            comp = np.array([rel(D, cons(D, M, de)) for de in deltas])
            lab = MLAB[M] if M not in seen else None
            seen.add(M)
            ax.plot(pred, comp, DMARK[k], color=MCOL[M], ms=4, mfc="none", mew=0.9, label=lab)
            put("largest distance of the computed relative bias of the constrained target from the clamp",
                np.max(np.abs(comp - pred)), figure="clamp_parity", setting=D.name, measure=M)
    for k, (D, _, _) in enumerate(cases):
        ax.plot([], [], DMARK[k], color=TEXT2, mfc="none", label=D.name)
    ax.set_xlabel("relative bias of the measure's target clamped to the interval")
    ax.set_ylabel("relative bias of the computed constrained target")
    ax.legend(fontsize=7, ncol=2, loc="upper left")
    finish(fig, "clamp_parity", "The constrained target is the measure's target clamped to the admissible interval\n"
                                "five measures, six distributions with mean μ = 100, tolerances up to 0.6 (skewed) and "
                                "0.3 (symmetric)")


def regularisation_path():
    D = Q.gamma(0.75)  # the targets of MAE, sMAPE and msMAPE lie apart here (on lognormal actuals they nearly coincide)
    deltas = np.round(np.linspace(0, 0.9, 19), 3)
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    ax.plot(deltas, deltas, "--", color=TEXT2, lw=0.9, label="largest distance the tolerance allows, δ")
    for M in MLAB:
        m = target(D, M)
        dist_m = abs(m - D.mu) / D.mu
        comp = np.array([abs(rel(D, cons(D, M, de))) for de in deltas])
        pred = np.minimum(deltas, dist_m)
        ax.plot(deltas, pred, color=MCOL[M], lw=1.1)
        ax.plot(deltas, comp, "o", color=MCOL[M], ms=3.6, mfc="none", mew=0.9, label=MLAB[M])
        if 0 < dist_m < deltas[-1]:
            ax.axvline(dist_m, color=MCOL[M], lw=0.7, ls=":")
        put("distance of the measure's target from the mean, over the mean", dist_m, figure="regularisation_path",
            setting=D.name, measure=M)
        put("largest distance of the computed constrained target from the claimed path, over the mean",
            np.max(np.abs(comp - pred)), figure="regularisation_path", setting=D.name, measure=M)
    ax.set_xlabel("tolerance δ")
    ax.set_ylabel("distance of the constrained target from the mean, |f* − μ|/μ")
    ax.legend(fontsize=7.5)
    finish(fig, "regularisation_path", "The constrained target moves from the mean towards the measure's target as δ "
                                       "grows,\nand reaches it at δ = |m − μ|/μ (dotted); gamma actuals, c = 0.75")


def slope_sign():
    """Each case at a tolerance small enough for it: half the distance of the measure's target from the mean (a fixed
    tolerance of 0.005 is not small enough for sMAPE on symmetric actuals with little spread, whose target lies closer
    to the mean)."""
    cases = [(D, ["MAE", "MAPE", "sMAPE", NU3], SLOT[0]) for D in skewed()] + \
            [(D, ["MAE", "MAPE", "sMAPE"], SLOT[2]) for D in symmetric()] + \
            [(Q.intermittent(p), ["MAE", "sMAPE", "msMAPE nu=1.0"], SLOT[3]) for p in (0.3, 0.7)]
    marks = {"MAE": "o", "MAPE": "s", "sMAPE": "^", NU3: "D", "msMAPE nu=1.0": "D"}
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    xs, gaps = [], []
    for D, Ms, col in cases:
        for M in Ms:
            if M == "MAPE" and not D.mape_finite:
                continue
            s = D.mu * X.dL(D, M, D.mu)
            if abs(s) < 1e-9:
                continue  # the claim needs a slope that is not zero
            delta = abs(target(D, M) - D.mu) / D.mu / 2
            y = rel(D, cons(D, M, delta)) / delta
            ax.plot(s, y, marks[M], color=col, ms=5, mfc="none", mew=1.0)
            xs.append(s)
            gaps.append(abs(y + np.sign(s)))
            put("relative bias of the constrained target over the tolerance", y, figure="slope_sign", setting=D.name,
                measure=M, delta=delta)
            put("slope of the expected measure at the mean, times the mean", s, figure="slope_sign", setting=D.name,
                measure=M)
        y = rel(D, cons(D, "RMSE", 0.05)) / 0.05
        ax.plot(0, y, "x", color=MCOL["RMSE"], ms=6)
        put("relative bias of the constrained target over the tolerance", y, figure="slope_sign", setting=D.name,
            measure="RMSE", delta=0.05)
    put("largest distance of the relative bias over the tolerance from minus the sign of the slope", max(gaps),
        figure="slope_sign")
    w = max(abs(v) for v in xs) * 1.3
    ax.plot([-w, 0], [1, 1], color=TEXT2, lw=1.0)
    ax.plot([0, w], [-1, -1], color=TEXT2, lw=1.0)
    ax.set_xscale("symlog", linthresh=1e-3)
    ax.set_xlabel("slope of the expected measure at the mean, μ L′_M(μ)")
    ax.set_ylabel("relative bias of f*, over δ")
    for lab, col in (("right-skewed", SLOT[0]), ("symmetric", SLOT[2]), ("intermittent", SLOT[3])):
        ax.plot([], [], "o", color=col, mfc="none", label=lab + " actuals")
    for M, mk in (("MAE", "o"), ("MAPE", "s"), ("sMAPE", "^"), ("msMAPE", "D")):
        ax.plot([], [], mk, color=TEXT2, mfc="none", label=M)
    ax.plot([], [], "x", color=MCOL["RMSE"], label="RMSE (slope 0): the mean")
    ax.legend(fontsize=7, ncol=2)
    ax.set_ylim(-1.4, 1.4)
    finish(fig, "slope_sign", "Small tolerances: the constrained target lies at −δ when the slope at the mean is "
                              "positive,\nat +δ when it is negative (lines); δ is half the distance of each target from "
                              "the mean")


# ------------------------------------------------------------------ one measure on right-skewed actuals
def weighted_median(D):
    return optimize.brentq(lambda x: Q.G_level(D, x) - 0.5, 1e-6 * D.mu, D.mu * 0.999999)


def one_measure_skewed(M, name, title, bound_of, bound_label, Ds=None, deltas=np.linspace(0, 0.6, 25)):
    Ds = Ds or [(D, M) for D in skewed()]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.plot(deltas, -deltas, "--", color=TEXT2, lw=0.9, label="−δ")
    for k, (D, Mk) in enumerate(Ds):
        col = SLOT[k + 1]
        b = bound_of(D, Mk)
        comp = np.array([rel(D, cons(D, Mk, de)) for de in deltas])
        lab = D.name if Mk == M else f"{D.name}, {MLAB.get(Mk, Mk.replace('msMAPE nu=', 'msMAPE, ν = '))}"
        ax.plot(deltas, comp, DMARK[k], color=col, ms=3.6, mfc="none", mew=0.9, label=lab)
        ax.axvline(b, color=col, lw=0.8, ls=":")
        inside = deltas <= b
        put(f"largest distance of the relative bias from minus the tolerance, for tolerances up to the {bound_label}",
            np.max(np.abs(comp[inside] + deltas[inside])), figure=name, setting=D.name, measure=Mk)
        put(f"the {bound_label}", b, figure=name, setting=D.name, measure=Mk)
    ax.set_xlabel("tolerance δ")
    ax.set_ylabel("relative bias of the constrained target")
    ax.legend(fontsize=7.5, loc="lower left")
    finish(fig, name, title)


def mae_skewed():
    one_measure_skewed("MAE", "mae_skewed",
                       "MAE on right-skewed actuals (c = 0.75): the constrained target is at −δ\nfor every δ up to "
                       "1 − median/μ (dotted)",
                       lambda D, M: 1 - float(D.dist.ppf(0.5)) / D.mu, "bound one minus the median over the mean")


def mape_skewed():
    one_measure_skewed("MAPE", "mape_skewed",
                       "MAPE on right-skewed actuals (c = 0.75): the constrained target is at −δ\nfor every δ up to "
                       "1 − m/μ, m the median weighted by 1/y (dotted)",
                       lambda D, M: 1 - weighted_median(D) / D.mu,
                       "bound one minus the weighted median over the mean")


def smape_skewed():
    one_measure_skewed("sMAPE", "smape_skewed",
                       "sMAPE on right-skewed actuals (c = 0.75): the constrained target is at −δ for small δ\n"
                       "(dotted: the distance of sMAPE's target from the mean)",
                       lambda D, M: abs(target(D, M) - D.mu) / D.mu, "distance of the target from the mean")


def msmape_skewed():
    Ds = [(D, M) for M in (NU3, f"msMAPE nu={MU / 10}") for D in skewed()]
    one_measure_skewed(NU3, "msmape_skewed",
                       "msMAPE on right-skewed actuals (c = 0.75), ν = μ/3 and μ/10: the constrained target is at −δ "
                       "for small δ\n(dotted: the distance of msMAPE's target from the mean)",
                       lambda D, M: abs(target(D, M) - D.mu) / D.mu, "distance of the target from the mean", Ds=Ds)


# ------------------------------------------------------------------ symmetric and uniform actuals
def mae_symmetric():
    deltas = np.linspace(0, 0.5, 11)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.plot(deltas, deltas, "--", color=TEXT2, lw=0.9)
    ax.plot(deltas, -deltas, "--", color=TEXT2, lw=0.9, label="±δ, the ends of the interval")
    k = 0
    for j, maker in enumerate((Q.normal, Q.laplace, Q.uniform)):
        for i, c in enumerate((0.1, 0.3, 0.5)):
            D = maker(c)
            comp = np.array([rel(D, cons(D, "MAE", de)) for de in deltas])
            ax.plot(deltas + 0.004 * (i - 1), comp, DMARK[i], color=SLOT[j + 1], ms=3.6, mfc="none", mew=0.9,
                    label=D.name)
            put("largest absolute relative bias of the constrained MAE target", np.max(np.abs(comp)),
                figure="mae_symmetric", setting=D.name)
            k += 1
    ax.set_xlabel("tolerance δ (markers moved slightly apart)")
    ax.set_ylabel("relative bias of the constrained MAE target")
    ax.legend(fontsize=7, ncol=2, loc="lower left")
    finish(fig, "mae_symmetric", "MAE on symmetric actuals: the constrained target is the mean\nfor every δ and every "
                                 "coefficient of variation")


def smape_symmetric():
    """For each coefficient of variation, tolerances up to twice the distance d of sMAPE's target from the mean: the
    claim's small enough tolerances are those below d, where the constrained target is at +delta."""
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.9))
    r = np.linspace(0.1, 2.0, 12)
    ax = axes[0]
    ax.plot(r, np.where(r <= 1, 1.0, 1 / r), color=TEXT2, lw=1.0, label="+δ up to d, then the target")
    k = 0
    for j, maker in enumerate((Q.normal, Q.laplace, Q.uniform)):
        ds = []
        for i, c in enumerate((0.1, 0.3, 0.6, 1.0)):
            D = maker(c)
            d = (target(D, "sMAPE") - D.mu) / D.mu
            ds.append(d)
            put("relative bias of sMAPE's target", d, figure="smape_symmetric", setting=D.name)
            ys = np.array([rel(D, cons(D, "sMAPE", x * abs(d))) / (x * abs(d)) for x in r])
            ax.plot(r, ys, DMARK[i], color=SLOT[j + 1], ms=3.6, mfc="none", mew=0.9,
                    label=D.name if j == 0 or i == 0 else None)
            inside = r <= 1
            put("largest distance of the relative bias over the tolerance from one, for tolerances up to the target's "
                "distance", np.max(np.abs(ys[inside] - 1)), figure="smape_symmetric", setting=D.name)
        axes[1].plot((0.1, 0.3, 0.6, 1.0), ds, "o-", color=SLOT[j + 1], ms=4, lw=0.9, mfc="none",
                     label=maker(0.5).name.split(" c=")[0])
    ax.set_xlabel("tolerance δ over the distance d of sMAPE's target from the mean")
    ax.set_ylabel("relative bias of f*, over δ")
    ax.set_ylim(0, 1.15)
    ax.legend(fontsize=6.5, ncol=2, loc="lower left")
    axes[1].set_xlabel("coefficient of variation c")
    axes[1].set_ylabel("relative bias of sMAPE's target, d")
    axes[1].set_yscale("log")
    axes[1].set_title("d is positive at every c: the target lies above the mean", fontsize=9)
    axes[1].legend(fontsize=7.5)
    finish(fig, "smape_symmetric", "sMAPE on normal, Laplace and uniform actuals: the constrained target is at +δ for "
                                   "every δ below d,\nat every coefficient of variation (negative actuals from "
                                   "c ≈ 0.4 on normal and Laplace)")


def mape_uniform():
    deltas = np.linspace(0, 0.5, 21)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.plot(deltas, -deltas, "--", color=TEXT2, lw=0.9, label="−δ")
    for j, c in enumerate((0.2, 0.3, 0.4, 0.5)):
        D = Q.uniform(c)
        b = 1 - math.sqrt(1 - 3 * c * c)
        comp = np.array([rel(D, cons(D, "MAPE", de)) for de in deltas])
        ax.plot(deltas, comp, DMARK[j], color=SLOT[j + 1], ms=3.6, mfc="none", mew=0.9, label=f"c = {c}")
        ax.axvline(b, color=SLOT[j + 1], lw=0.8, ls=":")
        inside = deltas <= b
        put("largest distance of the relative bias from minus the tolerance, for tolerances up to the bound",
            np.max(np.abs(comp[inside] + deltas[inside])), figure="mape_uniform", setting=D.name)
    ax.set_xlabel("tolerance δ")
    ax.set_ylabel("relative bias of the constrained MAPE target")
    ax.legend(fontsize=7.5, loc="lower left")
    finish(fig, "mape_uniform", "MAPE on uniform actuals: the constrained target is at −δ\nfor every δ up to "
                                "1 − √(1 − 3c²) (dotted)")


# ------------------------------------------------------------------ intermittent actuals
INTER = {}


def intermittent(delta=0.02):
    if INTER:
        return INTER
    ps = np.round(np.arange(0.03, 0.82, 0.02), 2)
    Ms = ["MAE", "sMAPE", "msMAPE nu=1.0", "msMAPE nu=5.0"]
    comp = {M: [] for M in Ms}
    pred = {M: [] for M in Ms}
    for p in ps:
        D = Q.intermittent(p)
        ds = X.dL(D, "sMAPE", D.mu)
        for M in Ms:
            comp[M].append(rel(D, cons(D, M, delta)) / delta)
            if M == "MAE":
                pred[M].append(-1.0 if p < 0.5 else 1.0)
            elif M == "sMAPE":
                pred[M].append(1.0)
            else:
                nu = X.nu_of(M)
                pred[M].append(-float(np.sign(ds + (1 - p) * nu / (D.mu + nu) ** 2)))
    INTER.update(ps=ps, comp=comp, pred=pred, delta=delta)
    return INTER


def draw_intermittent(Ms, name, title, labels):
    I = intermittent()
    fig, axes = plt.subplots(1, len(Ms), figsize=(4.6 * len(Ms), 3.6), squeeze=False)
    for ax, M, lab in zip(axes[0], Ms, labels):
        col = MCOL.get(M, SLOT[5])
        ax.step(I["ps"], I["pred"][M], where="mid", color=col, lw=1.2, label="claimed")
        ax.plot(I["ps"], I["comp"][M], "o", color=col, ms=3.6, mfc="none", mew=0.9, label="computed")
        ax.set_ylim(-1.3, 1.3)
        ax.set_title(lab, fontsize=9)
        ax.set_xlabel("share of non-zero actuals p")
        ax.set_ylabel("relative bias of f*, over δ")
        n_off = int(np.sum(np.abs(np.array(I["comp"][M]) - np.array(I["pred"][M])) > 1e-6))
        put("values of p where the computed end differs from the claimed end", n_off, figure=name, measure=M,
            delta=I["delta"])
    axes[0][0].legend(fontsize=7.5, loc="center left")
    finish(fig, name, title)


def mae_intermittent():
    draw_intermittent(["MAE"], "mae_intermittent",
                      "MAE on intermittent actuals y = B·Z, Z = 10 + Poisson(2), δ = 0.02:\nthe lower end when p < 1/2, "
                      "the upper end when p > 1/2", ["MAE"])


def smape_intermittent():
    draw_intermittent(["sMAPE"], "smape_intermittent",
                      "sMAPE on intermittent actuals y = B·Z, Z = 10 + Poisson(2), δ = 0.02:\nthe upper end whatever p",
                      ["sMAPE"])


def msmape_intermittent():
    draw_intermittent(["msMAPE nu=1.0", "msMAPE nu=5.0"], "msmape_intermittent",
                      "msMAPE on intermittent actuals y = B·Z, Z = 10 + Poisson(2), δ = 0.02: the end is set by the "
                      "sign of\nL′_sMAPE(μ) + (1 − p)ν/(μ + ν)² (claimed, line)", ["msMAPE, ν = 1", "msMAPE, ν = 5"])


# ------------------------------------------------------------------ gain and price
def gain_price():
    deltas = np.linspace(0.0025, 0.1, 20)
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6))
    axes[0].plot(deltas, deltas, color=TEXT2, lw=1.0, label="δ (first order)")
    axes[1].plot(deltas, deltas ** 2, color=TEXT2, lw=1.0, label="δ² (exact)")
    j = 0
    for D in (Q.lognormal(0.75), Q.gamma(0.75)):
        for M in ("MAE", "MAPE", "sMAPE"):
            d0 = X.dL(D, M, D.mu)
            L0 = X.L(D, M, D.mu)
            gain, price = [], []
            for de in deltas:
                f = cons(D, M, de)
                gain.append((L0 - X.L(D, M, f)) / (D.mu * abs(d0)))
                price.append((X.L(D, "RMSE", f) - X.L(D, "RMSE", D.mu)) / D.mu ** 2)
            gain, price = np.array(gain), np.array(price)
            mk = "o" if D.name.startswith("log") else "s"
            axes[0].plot(deltas, gain, mk, color=SLOT[j], ms=3.2, mfc="none", mew=0.9, label=f"{M}, {D.name}")
            axes[1].plot(deltas, price, mk, color=SLOT[j], ms=3.2, mfc="none", mew=0.9)
            put("largest distance of the scaled gain from the tolerance, over the squared tolerance",
                np.max(np.abs(gain - deltas) / deltas ** 2), figure="gain_price", setting=D.name, measure=M)
            put("largest distance of the scaled price from the squared tolerance, over the squared tolerance",
                np.max(np.abs(price - deltas ** 2) / deltas ** 2), figure="gain_price", setting=D.name, measure=M)
            j += 1
    axes[0].set_title("expected measure: gain over the mean, / μ|L′(μ)|", fontsize=9)
    axes[1].set_title("expected squared error: price over the mean, / μ²", fontsize=9)
    for ax in axes:
        ax.set_xlabel("tolerance δ")
    axes[0].legend(fontsize=7)
    finish(fig, "gain_price", "At the end of the interval the measure gains in proportion to δ and squared error pays "
                              "δ²\n(mean μ = 100, c = 0.75)")


# ------------------------------------------------------------------ forecast paths
PATH = [Q.lognormal(0.5), Q.gamma(0.75, 200.0), Q.invgauss(0.5, 50.0)]
PNAMES = ["lognormal c=0.5, μ=100", "gamma c=0.75, μ=200", "inverse Gaussian c=0.5, μ=50"]
PDELTAS = np.round(np.linspace(0, 0.2, 11), 3)
LEV = {}


def path_levels():
    if LEV:
        return LEV
    lev = {k: [] for k in ("MAE", "MAPE", "MAPE pred", "pct")}
    e = np.array([D.expect(lambda y: 1 / y) for D in PATH])
    for de in PDELTAS:
        f, _, _ = X.solve_path(PATH, "MAE", de)
        lev["MAE"].append([D.cdf(x) for D, x in zip(PATH, f)])
        f, _, _ = X.solve_path(PATH, "MAPE", de)
        kap = -np.array([X.dL(D, "MAPE", x) for D, x in zip(PATH, f)])
        lev["MAPE"].append([Q.G_level(D, x) for D, x in zip(PATH, f)])
        lev["MAPE pred"].append(list(0.5 * (1 - kap.mean() / e)))
        f, _, _ = Q.solve_pct_path(PATH, de)
        lev["pct"].append([Q.G_level(D, x) for D, x in zip(PATH, f)])
    LEV.update({k: np.array(v) for k, v in lev.items()})
    return LEV


def draw_levels(ax, k, kp, title):
    lev = path_levels()
    for t in range(3):
        ax.plot(PDELTAS, lev[k][:, t], "o", color=SLOT[t], ms=3.6, mfc="none", mew=0.9, label=PNAMES[t])
        ax.plot(PDELTAS, lev[kp][:, t] if kp else lev[k][:, t], color=SLOT[t], lw=1.0 if kp else 0.8,
                alpha=1.0 if kp else 0.6)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel("tolerance δ")


def paths_mae_mape():
    lev = path_levels()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    draw_levels(axes[0], "MAE", None, "MAE: F_t(f_t), one common level (the three coincide)")
    draw_levels(axes[1], "MAPE", "MAPE pred", "MAPE: G_t(f_t), at ½(1 − κ/E[1/y_t]) (lines), differing")
    axes[0].set_ylabel("level of each period's forecast")
    axes[0].legend(fontsize=7.5)
    for k in ("MAE", "MAPE"):
        put("largest spread of the levels over periods", np.max(lev[k].max(axis=1) - lev[k].min(axis=1)),
            figure="paths_mae_mape", measure=k)
    put("largest distance of the MAPE levels from the claimed levels", np.max(np.abs(lev["MAPE"] - lev["MAPE pred"])),
        figure="paths_mae_mape")
    finish(fig, "paths_mae_mape", "A forecast path of three periods, average bias constrained: MAE gives quantiles at "
                                  "one level,\nMAPE weighted quantiles at levels that differ between periods")


def paths_percentage_bias():
    lev = path_levels()
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    draw_levels(ax, "pct", None, "MAPE, average percentage bias constrained: G_t(f_t)")
    ax.set_ylabel("level of each period's forecast")
    ax.legend(fontsize=7.5)
    put("largest spread of the levels over periods", np.max(lev["pct"].max(axis=1) - lev["pct"].min(axis=1)),
        figure="paths_percentage_bias", measure="MAPE")
    finish(fig, "paths_percentage_bias", "A constraint on percentage bias makes the MAPE path\nweighted quantiles at one "
                                         "common level (the three periods coincide)")


def paths_weighted_quantiles():
    panels = [("sMAPE", "sMAPE"), ("msMAPE nu=40.0", "msMAPE, ν = 40")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    for ax, (M, lab) in zip(axes, panels):
        Qs, pred = [], []
        for de in PDELTAS:
            f, _, _ = X.solve_path(PATH, M, de)
            kappa = float(np.mean([-X.dL(D, M, x) for D, x in zip(PATH, f)]))
            A = np.array([D.expect(lambda y, x=x: X.weight(M, y, x), X.cuts(M, x)) for D, x in zip(PATH, f)])
            Qt = np.array([D.expect(lambda y, x=x: X.weight(M, y, x) * (y <= x), X.cuts(M, x))
                           for D, x in zip(PATH, f)]) / A
            Qs.append(Qt)
            pred.append(0.5 * (1 - kappa / A))
        Qs, pred = np.array(Qs), np.array(pred)
        for t in range(3):
            ax.plot(PDELTAS, pred[:, t], color=SLOT[t], lw=1.0)
            ax.plot(PDELTAS, Qs[:, t], "o", color=SLOT[t], ms=3.6, mfc="none", mew=0.9, label=PNAMES[t])
        put("largest distance of the weighted level from the claimed level", np.max(np.abs(Qs - pred)),
            figure="paths_weighted_quantiles", measure=M)
        ax.set_title(lab, fontsize=9)
        ax.set_xlabel("tolerance δ")
    axes[0].set_ylabel("level Q_t(f_t) of each period's forecast")
    axes[0].legend(fontsize=7.5)
    finish(fig, "paths_weighted_quantiles", "A forecast path of three periods, average bias constrained: each period's "
                                            "forecast is a weighted quantile\nat ½(1 − κ/E[a_M]) with one κ (markers "
                                            "computed, lines claimed)")


# ------------------------------------------------------------------ penalised measures
TABLES = {}


def pen_min(Lf, mu, lam, pen, key):
    """Minimiser over (0.05 mu, 2.5 mu) of Lf + pen(f, lam): the measure tabulated once, then refined."""
    if key not in TABLES:
        xs = np.linspace(0.05 * mu, 2.5 * mu, 1201)
        TABLES[key] = (xs, np.array([Lf(x) for x in xs]))
    xs, Ls = TABLES[key]
    v = Ls + pen(xs, lam)
    i = int(np.argmin(v))
    f = xs[i]
    r = optimize.minimize_scalar(lambda x: Lf(x) + pen(x, lam), bounds=(xs[max(i - 1, 0)], xs[min(i + 1, len(xs) - 1)]),
                                 method="bounded", options={"xatol": 1e-10 * mu})
    return r.x if r.fun < v[i] else f


def L1(mu):
    return lambda x, lam: lam * np.abs(x - mu) / mu


def SQ(mu):
    return lambda x, lam: lam * ((x - mu) / mu) ** 2


def DEAD(mu, delta):
    return lambda x, lam: lam * np.maximum(0.0, np.abs(x - mu) / mu - delta)


def penalties_mae_mape():
    D = Q.lognormal(0.75)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    r = np.linspace(0.02, 1.2, 40)
    lam_sq = np.geomspace(0.01, 1000, 40)
    for j, M in ((1, "MAE"), (2, "MAPE")):
        Lf = lambda x, M=M: X.L(D, M, x)
        thr = D.mu * abs(X.dL(D, M, D.mu))
        Rm = abs(target(D, M) - D.mu) / D.mu
        R1 = np.array([abs(pen_min(Lf, D.mu, lam, L1(D.mu), M) - D.mu) / D.mu for lam in r * thr])
        R2 = np.array([abs(pen_min(Lf, D.mu, lam, SQ(D.mu), M) - D.mu) / D.mu for lam in lam_sq * thr])
        axes[0].plot(r, R1 / Rm, "o-", color=SLOT[j], ms=3, lw=1.0, mfc="none", label=M)
        axes[1].plot(lam_sq, R2 / Rm, "o-", color=SLOT[j], ms=3, lw=1.0, mfc="none", label=M)
        put("L1 penalty: distance of the minimiser from the mean at weight 1.01 times the threshold",
            abs(pen_min(Lf, D.mu, 1.01 * thr, L1(D.mu), M) - D.mu) / D.mu, figure="penalties_mae_mape", measure=M)
        put("L1 penalty: largest step in the distance between neighbouring weights, over the target's distance",
            np.max(np.abs(np.diff(R1))) / Rm, figure="penalties_mae_mape", measure=M)
        put("squared penalty: smallest distance of the minimiser from the mean, over the target's distance",
            np.min(R2) / Rm, figure="penalties_mae_mape", measure=M)
    axes[0].axvline(1.0, color=TEXT2, ls=":", lw=0.9)
    axes[0].set_title("L1 penalty: the path passes every distance and reaches the mean\nat λ = μ|L′(μ)| (dotted)",
                      fontsize=9)
    axes[0].set_xlabel("weight λ / μ|L′(μ)|")
    axes[1].set_xscale("log")
    axes[1].set_title("squared penalty: the path passes every distance\nbut never reaches the mean", fontsize=9)
    axes[1].set_xlabel("weight λ / μ|L′(μ)|")
    axes[0].set_ylabel("|f_λ − μ| / |target − μ|")
    axes[0].legend(fontsize=7.5)
    finish(fig, "penalties_mae_mape", "MAE and MAPE on lognormal actuals (c = 0.75): every constrained target "
                                      "minimises a penalised measure")


MIXDATA = {}


def mixture():
    if MIXDATA:
        return MIXDATA
    mu = Q.MIX_MU
    lams = np.geomspace(1e-3, 3, 70)
    R1 = np.array([abs(pen_min(Q.smape_mix, mu, lam, L1(mu), "mix") - mu) / mu for lam in lams])
    jump = int(np.argmax(np.abs(np.diff(R1))))
    lo_R, hi_R = sorted((R1[jump], R1[jump + 1]))
    delta = 0.5 * (lo_R + hi_R)
    fstar = X.minimise_on_fn(Q.smape_mix, mu * (1 - delta), mu * (1 + delta), mu, n=200)[0]
    eta = mu * (1 - delta) / 2
    lam_bar = mu * max(2.0 / (mu * (1 - delta) - eta), Q.smape_mix(fstar) / eta)
    MIXDATA.update(mu=mu, lams=lams, R1=R1, lo=lo_R, hi=hi_R, delta=delta, Rstar=abs(fstar - mu) / mu, lam_bar=lam_bar)
    return MIXDATA


def smape_l1_jump():
    m = mixture()
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    ax.axhspan(m["lo"], m["hi"], color=SLOT[3], alpha=0.1, lw=0, label="distances the L1 path never takes")
    ax.plot(m["lams"], m["R1"], "o-", color=SLOT[3], ms=3, lw=1.0, mfc="none", label="L1 penalised minimiser")
    ax.axhline(m["Rstar"], color=TEXT2, ls="--", lw=0.9, label=f"constrained target at δ = {m['delta']:.3f}")
    ax.set_xscale("log")
    ax.set_xlabel("weight λ")
    ax.set_ylabel("|f_λ − μ|/μ")
    ax.legend(fontsize=7.5)
    put("L1 path: lower edge of the band of distances skipped", m["lo"], figure="smape_l1_jump")
    put("L1 path: upper edge of the band of distances skipped", m["hi"], figure="smape_l1_jump")
    put("distance of the constrained target from the mean at the tolerance in the band", m["Rstar"],
        figure="smape_l1_jump", delta=float(m["delta"]))
    finish(fig, "smape_l1_jump", "sMAPE on a two-component uniform mixture: the L1 path jumps from the target to the "
                                 "mean,\nso no L1 weight gives the constrained target inside the band")


def dead_zone(delta=0.1):
    D = Q.lognormal(0.75)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8))
    lam = np.geomspace(0.01, 100, 45)
    ax = axes[0]
    for M in ("MAE", "MAPE", "sMAPE", NU3):
        Lf = lambda x, M=M: X.L(D, M, x)
        thr = D.mu * abs(X.dL(D, M, D.mu))
        R = np.array([abs(pen_min(Lf, D.mu, l * thr, DEAD(D.mu, delta), M) - D.mu) / D.mu for l in lam])
        Rs = abs(cons(D, M, delta) - D.mu) / D.mu
        ax.plot(lam, R, "o-", color=MCOL[M], ms=2.8, lw=0.9, mfc="none", label=MLAB[M])
        ax.axhline(Rs, color=MCOL[M], ls="--", lw=0.7)
        put("distance from the constrained target of the dead-zone minimiser at the largest weight, over the mean",
            abs(R[-1] - Rs), figure="dead_zone", setting=D.name, measure=M, delta=delta)
    ax.set_xscale("log")
    ax.set_xlabel("weight λ / μ|L′(μ)|")
    ax.set_ylabel("|f_λ − μ|/μ")
    ax.set_title(f"lognormal c = 0.75, δ = {delta}: the paths settle on the constrained\ntarget (dashed); RMSE's is "
                 "the mean for every λ", fontsize=9)
    ax.legend(fontsize=7.5)
    m = mixture()
    lams = m["lams"] * m["lam_bar"] / m["lams"][-1] * 10
    Rd = np.array([abs(pen_min(Q.smape_mix, m["mu"], l, DEAD(m["mu"], m["delta"]), "mix") - m["mu"]) / m["mu"]
                   for l in lams])
    ax = axes[1]
    ax.plot(lams, Rd, "s-", color=SLOT[7], ms=2.6, lw=0.8, mfc="none", label="dead-zone penalised minimiser")
    ax.axhline(m["Rstar"], color=TEXT2, ls="--", lw=0.8, label="constrained target")
    ax.axvline(m["lam_bar"], color=TEXT2, ls=":", lw=0.9)
    ax.text(m["lam_bar"], 0.05, r" $\bar\lambda$", fontsize=9, color=TEXT2)
    ax.set_xscale("log")
    ax.set_xlabel("weight λ")
    ax.set_title(f"sMAPE on the mixture, δ = {m['delta']:.3f}, inside the band\nthe L1 path skips", fontsize=9)
    ax.legend(fontsize=7.5)
    above = Rd[lams > m["lam_bar"]]
    put("sMAPE on the mixture: largest distance of the dead-zone minimiser above the bound weight from the constrained "
        "target, over the mean", np.max(np.abs(above - m["Rstar"])), figure="dead_zone", delta=float(m["delta"]))
    finish(fig, "dead_zone", "A large enough dead-zone penalty gives the constrained target for every measure")


# ------------------------------------------------------------------ weighted-quantile conditions
def mape_penalised_quantile():
    D = Q.lognormal(0.75)
    e = D.expect(lambda y: 1 / y)
    Lf = lambda x: X.L(D, "MAPE", x)
    G_mu = Q.G_level(D, D.mu)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    r = np.linspace(0.0, 1.2 * (2 * G_mu - 1), 30)
    comp, closed = [], []
    for x in r:
        comp.append(pen_min(Lf, D.mu, x * D.mu * e, L1(D.mu), "MAPE") / D.mu)
        lev = 0.5 * (1 + x)
        q = optimize.brentq(lambda f: Q.G_level(D, f) - lev, 1e-6 * D.mu, 5 * D.mu) if lev < G_mu else D.mu
        closed.append(min(q, D.mu) / D.mu)
    comp, closed = np.array(comp), np.array(closed)
    axes[0].plot(r, closed, color=SLOT[2], lw=1.1, label="min{G⁻¹(½(1 + λ/(μe))), μ} / μ")
    axes[0].plot(r, comp, "o", color=SLOT[2], ms=3.6, mfc="none", mew=0.9, label="computed minimiser / μ")
    axes[0].set_xlabel("λ / (μe)")
    axes[0].set_ylabel("f_λ / μ")
    axes[0].set_title("L1 penalty: the minimiser is the weighted quantile, up to μ", fontsize=9)
    axes[0].legend(fontsize=7.5)
    put("L1 penalty: largest distance of the minimiser from the closed form, over the mean",
        np.max(np.abs(comp - closed)), figure="mape_penalised_quantile", setting=D.name)
    lam = np.geomspace(0.01, 100, 30) * D.mu * e
    Gs, pred = [], []
    for l in lam:
        f = pen_min(Lf, D.mu, l, SQ(D.mu), "MAPE")
        Gs.append(Q.G_level(D, f))
        pred.append(0.5 * (1 - 2 * l * (f - D.mu) / (D.mu ** 2 * e)))
    axes[1].plot(lam / (D.mu * e), pred, color=SLOT[2], lw=1.1, label="½(1 − 2λ(f − μ)/(μ²e))")
    axes[1].plot(lam / (D.mu * e), Gs, "o", color=SLOT[2], ms=3.6, mfc="none", mew=0.9, label="G(f_λ), computed")
    axes[1].set_xscale("log")
    axes[1].set_xlabel("λ / (μe)")
    axes[1].set_ylabel("level of the minimiser")
    axes[1].set_title("squared penalty: the minimiser is the weighted quantile at the claimed level", fontsize=9)
    axes[1].legend(fontsize=7.5)
    put("squared penalty: largest distance of the weighted level from the claimed level",
        np.max(np.abs(np.array(Gs) - np.array(pred))), figure="mape_penalised_quantile", setting=D.name)
    finish(fig, "mape_penalised_quantile", "MAPE on lognormal actuals (c = 0.75): penalised minimisers are quantiles of "
                                           "the actuals weighted by 1/y\n(G their distribution function, e = E[1/y])")


def smape_penalised_quantile():
    D = Q.lognormal(0.75)
    M = "sMAPE"
    Lf = lambda x: X.L(D, M, x)
    thr = D.mu * abs(X.dL(D, M, D.mu))

    def level(f):
        A = D.expect(lambda y: X.weight(M, y, f), X.cuts(M, f))
        return D.expect(lambda y: X.weight(M, y, f) * (y <= f), X.cuts(M, f)) / A, A

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    for ax, lams, pen, kind in ((axes[0], np.linspace(0.02, 0.98, 25) * thr, L1(D.mu), "L1"),
                                (axes[1], np.geomspace(0.01, 100, 25) * thr, SQ(D.mu), "squared")):
        Qs, pred, xs = [], [], []
        for l in lams:
            f = pen_min(Lf, D.mu, l, pen, M)
            if abs(f - D.mu) < 1e-6 * D.mu:
                continue  # the condition is for f != mu
            q, A = level(f)
            s = 1.0 if f > D.mu else -1.0
            pred.append(0.5 * (1 - s * l / (D.mu * A)) if kind == "L1" else
                        0.5 * (1 - 2 * l * (f - D.mu) / (D.mu ** 2 * A)))
            Qs.append(q)
            xs.append(l / thr)
        ax.plot(xs, pred, color=SLOT[3], lw=1.1, label="claimed level at the minimiser")
        ax.plot(xs, Qs, "o", color=SLOT[3], ms=3.6, mfc="none", mew=0.9, label="Q_f(f) computed")
        ax.set_xlabel("weight λ / μ|L′(μ)|")
        ax.set_title(f"{kind} penalty", fontsize=9)
        if kind == "squared":
            ax.set_xscale("log")
        put("largest distance of the level at the forecast from the claimed level", np.max(np.abs(np.array(Qs) -
            np.array(pred))), figure="smape_penalised_quantile", setting=D.name, penalty=kind)
    axes[0].set_ylabel("level of the minimiser among the actuals\nweighted at the forecast itself")
    axes[0].legend(fontsize=7.5)
    finish(fig, "smape_penalised_quantile", "sMAPE on lognormal actuals (c = 0.75): every penalised minimiser meets the "
                                            "weighted-quantile condition,\nwith weights y/(y + f)² taken at the forecast "
                                            "itself")


# ------------------------------------------------------------------ samples of actuals
RNG = np.random.default_rng(20261216)  # q1_figures.py's seed, drawn in the same order: the same samples


def grid_selection():
    D = Q.lognormal(0.75)
    ys = D.dist.rvs(size=100, random_state=RNG)
    yb = ys.mean()
    h = 0.007 * yb
    grid = np.arange(h, 3 * yb, h)
    deltas = np.linspace(0.01, 0.6, 40)
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for j, M in enumerate(("RMSE", "MAE", "MAPE")):
        vals = Q.sample_measure(ys, M, grid)
        xs = np.linspace(0.02 * yb, 3 * yb, 6001)
        vx = Q.sample_measure(ys, M, xs)
        i = int(np.argmin(vx))
        m = optimize.minimize_scalar(lambda x: Q.sample_measure(ys, M, np.array([x]))[0],
                                     bounds=(xs[max(i - 1, 0)], xs[min(i + 1, len(xs) - 1)]), method="bounded",
                                     options={"xatol": 1e-9 * yb}).x
        sel, clamp = [], []
        for de in deltas:
            inI = (grid >= yb * (1 - de)) & (grid <= yb * (1 + de))
            g = grid[inI]
            sel.append(g[int(np.argmin(vals[inI]))])
            clamp.append(min(max(m, yb * (1 - de)), yb * (1 + de)))
        sel, clamp = np.array(sel), np.array(clamp)
        ax.plot(deltas, clamp / yb - 1, color=SLOT[j], lw=1.2, label=f"{M}: minimiser moved into the interval")
        ax.plot(deltas, sel / yb - 1, "o", color=SLOT[j], ms=3, mfc="none", mew=0.9, label=f"{M}: selected on the grid")
        put("largest distance of the selected forecast from the clamped minimiser, over the grid spacing",
            np.max(np.abs(sel - clamp)) / h, figure="grid_selection", measure=M)
    ax.set_xlabel("tolerance δ")
    ax.set_ylabel("relative bias against the sample mean, f/ȳ − 1")
    ax.legend(fontsize=7)
    finish(fig, "grid_selection", f"On 100 lognormal actuals (c = 0.75), a grid of spacing {h / yb:.3f}·ȳ selects the "
                                  "constrained minimiser\nto within the grid spacing")


def mape_infinite_lower_end(delta=0.25, hrel=1e-3, reps=400):
    ns = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000]
    cases = [(Q.normal(0.5), "normal c=0.5 (E[1/|y|] = ∞)"), (Q.laplace(0.5), "Laplace c=0.5 (∞)"),
             (Q.gamma(1.5), "gamma c=1.5 (∞)"), (Q.uniform(0.3), "uniform c=0.3 (finite)")]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for j, (D, lab) in enumerate(cases):
        shares = []
        for n in ns:
            hit = 0
            for _ in range(reps):
                y = np.sort(D.dist.rvs(size=n, random_state=RNG))
                w = 1 / np.abs(y)
                W = np.concatenate([[0.0], np.cumsum(w)])
                S = np.concatenate([[0.0], np.cumsum(w * y)])
                yb = y.mean()
                h = hrel * MU
                g0 = math.ceil(yb * (1 - delta) / h) * h
                g = np.arange(g0, yb * (1 + delta) + 1e-12, h)
                hit += int(np.argmin(Q.mape_on_grid(y, W, S, g)) == 0)
            shares.append(hit / reps)
            put("share of samples where MAPE selects the smallest grid point in the interval", hit / reps,
                figure="mape_infinite_lower_end", setting=D.name, n=n, delta=delta, reps=reps)
        ax.plot(ns, shares, "o-", color=SLOT[j + 3], ms=3.4, lw=1.0, mfc="none", label=lab)
    ax.set_xscale("log")
    ax.set_ylim(-0.03, 1.03)
    ax.set_xlabel("number of actuals n")
    ax.set_ylabel("share of samples at the lowest grid point")
    ax.legend(fontsize=7.5)
    finish(fig, "mape_infinite_lower_end", f"Where E[1/|y|] is infinite, MAPE selects the lowest admissible grid point "
                                           f"on more samples as n grows\n(δ = {delta}, grid spacing 0.001·μ, {reps} "
                                           "samples per n; uniform actuals, with E[1/|y|] finite, for contrast)")


FIGS = [clamp_parity, regularisation_path, slope_sign, mae_skewed, mape_skewed, smape_skewed, msmape_skewed,
        mae_symmetric, smape_symmetric, mape_uniform, mae_intermittent, smape_intermittent, msmape_intermittent,
        gain_price, paths_mae_mape, paths_percentage_bias, paths_weighted_quantiles, penalties_mae_mape,
        smape_l1_jump, dead_zone, mape_penalised_quantile, smape_penalised_quantile, grid_selection,
        mape_infinite_lower_end]


def main():
    which = set(sys.argv[1:])
    for fn in FIGS:
        if which and fn.__name__ not in which:
            continue
        print(f"--- {fn.__name__}", flush=True)
        fn()
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(Q.results, fh)


if __name__ == "__main__":
    sys.exit(main())
