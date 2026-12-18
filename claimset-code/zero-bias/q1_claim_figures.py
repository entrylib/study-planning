"""One figure for each claim of Q1 (study zero-bias), each drawing only what its claim states.

Every expected measure is computed on the distribution itself, by quadrature, or by exact sums for discrete actuals,
with the engine of explore.py and the helpers of q1_figures.py; nothing is sampled except for the two claims about
samples. The figures share one look and one vocabulary (figstyle.py): a line is what the derivations give, a hollow
marker what was computed, the grey band the admissible forecasts; a measure keeps its colour; the headline states what
the figure shows, in the words of its claim.

  targets_on_distributions   the constrained target is the target moved to the nearest admissible forecast
  regularisation_path        the constrained target moves from the mean to the target as the tolerance grows
  slope_at_mean              small tolerances: the end is the downhill end of the admissible interval
  mae_skewed, mape_skewed, smape_skewed, msmape_skewed     right-skewed actuals, one measure each
  mae_symmetric, smape_symmetric, mape_uniform               symmetric and uniform actuals
  msmape_symmetric           msMAPE on symmetric actuals, drawn on their distribution, negative actuals included
  mae_intermittent, smape_intermittent, msmape_intermittent  intermittent actuals
  mae_on_intermittent_actuals, smape_on_intermittent_actuals, msmape_on_intermittent_actuals
                             the same three claims drawn on the distribution of the actuals
  gain_price                 what the end gains in the measure and pays in squared error
  paths_mae_mape, paths_weighted_quantiles, paths_percentage_bias   forecast paths
  penalties_mae_mape, smape_l1_jump, dead_zone                      penalised measures
  mape_penalised_quantile, smape_penalised_quantile                 weighted-quantile conditions
  grid_selection, mape_infinite_lower_end                           samples of actuals

Writes the figures to $CLAIMSET_RUN_DIR/figures, and the values each figure shows, with the largest gaps between
computed and derived values, to $CLAIMSET_RESULTS (when set).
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
import figstyle as F  # noqa: E402

F.use()
plt = Q.plt
SLOT, TEXT, TEXT2, MU = F.SLOT, F.TEXT, F.TEXT2, Q.MU
put, save = Q.put, Q.save
NU3 = f"msMAPE nu={MU / 3}"
NU10 = f"msMAPE nu={MU / 10}"
MLAB = {"RMSE": "RMSE", "MAE": "MAE", "MAPE": "MAPE", "sMAPE": "sMAPE", NU3: "msMAPE (ν = mean/3)"}
MCOL = {M: F.colour(M) for M in MLAB}
DMARK = F.MARKS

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


def plain(D):
    """'lognormal c=0.75' as a reader says it: 'lognormal, CV 0.75'."""
    return D.name.replace(" c=", ", CV ")


def finish(fig, name, title, sub=None, key=None, ncol=None):
    F.headline(fig, title, sub, key, ncol)
    save(fig, name)


# ------------------------------------------------------------------ the constrained target in general
def defined(D, M):
    """Whether the expected measure is finite on the actuals. msMAPE is defined for actuals that are zero or positive;
    on actuals that can be negative its formula is applied as it stands, where the larger of the actual and nu is nu
    (the supervisor's decision of 2026-12-18)."""
    if M == "MAPE":
        return D.mape_finite
    return True


def targets_on_distributions():
    """Each measure's target and constrained target on the distribution of the actuals, at two tolerances."""
    name = "targets_on_distributions"
    Ds = [Q.lognormal(0.75), Q.gamma(0.75), Q.uniform(0.5), Q.normal(0.6)]
    shown = (0.1, 0.3)
    grid = np.round(np.linspace(0, 0.6, 13), 3)  # holds the two tolerances shown
    lanes = list(MLAB)
    fig, axes = plt.subplots(len(Ds), len(shown), figsize=(F.WIDE, 10.4), sharex=True, sharey=True)
    xs = np.linspace(-45, 265, 621)
    for c, D in enumerate(Ds):
        pdf = D.dist.pdf(xs)
        pdf = pdf / pdf.max()
        if not D.nonneg:
            put("share of the actuals below zero", D.dist.cdf(0.0), figure=name, setting=D.name)
        tg = {M: target(D, M) for M in lanes if defined(D, M)}
        for M, m in tg.items():
            pred = np.array([Q.clamp_rel(m, D.mu, de) for de in grid])
            comp = np.array([rel(D, cons(D, M, de)) for de in grid])
            put("relative bias of the measure's target", rel(D, m), figure=name, setting=D.name, measure=M)
            put("largest distance of the constrained target from the admissible forecast nearest the target, over the "
                "mean, at 13 tolerances up to 0.6", np.max(np.abs(comp - pred)), figure=name, setting=D.name, measure=M)
        for r, de in enumerate(shown):
            ax = axes[c][r]
            ax.grid(False)
            ax.axvspan(D.mu * (1 - de), D.mu * (1 + de), color=F.BAND, alpha=0.16, lw=0, zorder=0.5)
            ax.axvline(D.mu, color=TEXT2, lw=1.2, ls=(0, (4, 3)), zorder=1)
            ax.fill_between(xs, 5.3, 5.3 + 2.1 * pdf, color=F.BAND, alpha=0.22, lw=0)
            ax.plot(xs, 5.3 + 2.1 * pdf, color=TEXT2, lw=1.0)
            for k, M in enumerate(lanes):
                y = len(lanes) - 1 - k
                ax.axhline(y, color=F.GRID, lw=0.8, zorder=0.2)
                if M not in tg:
                    ax.text(0.04, y, "infinite at every forecast", ha="left", va="center", fontsize=8,
                            color=TEXT2, transform=ax.get_yaxis_transform(),
                            bbox=dict(facecolor=F.SURFACE, edgecolor="none", pad=1.5))
                    continue
                m, f = tg[M], cons(D, M, de)
                if abs(f - m) > 1.5:
                    ax.annotate("", xy=(f, y), xytext=(m, y), zorder=2,
                                arrowprops=dict(arrowstyle="-|>", color=TEXT2, lw=1.0, shrinkA=5, shrinkB=5))
                ax.plot(m, y, "x", color=MCOL[M], ms=7.5, mew=2.2, zorder=3)
                ax.plot(f, y, "o", color=MCOL[M], ms=7.5, mec=F.SURFACE, mew=1.2, zorder=4)
                put("relative bias of the constrained target", rel(D, f), figure=name, setting=D.name, measure=M,
                    delta=de)
            ax.set_title(f"{plain(D)} actuals, δ = {de}")
            if c == len(Ds) - 1:
                ax.set_xlabel("actuals and forecasts (the mean is 100)")
        axes[c][0].set_xlim(xs[0], xs[-1])
        axes[c][0].set_yticks(list(range(len(lanes) - 1, -1, -1)) + [6.3])
        axes[c][0].set_yticklabels([MLAB[M] for M in lanes] + ["density of\nthe actuals"])
        axes[c][0].set_ylim(-0.7, 7.7)
    key = [F.Line2D([], [], color=TEXT2, marker="x", ls="none", ms=7.5, mew=2.2, label="the measure's target"),
           F.Line2D([], [], color=TEXT2, marker="o", ls="none", ms=7.5, mec=F.SURFACE, mew=1.2,
                    label="its constrained target"),
           F.band_key("admissible forecasts, within δ of the mean"),
           F.Line2D([], [], color=TEXT2, lw=1.2, ls=(0, (4, 3)), label="the mean")]
    finish(fig, name, "The bias tolerance moves each measure's target to the nearest admissible forecast",
           "A target outside the grey band is moved to the band's nearer end; a target inside the band stays where it "
           "is. Left: a tolerance of 0.1. Right: 0.3, which leaves more targets where they are. On the normal actuals, "
           "4.8% of which are negative, the formula of msMAPE is applied to the negative actuals as it stands.", key, 4)


def regularisation_path():
    name = "regularisation_path"
    D = Q.gamma(0.75)  # the targets of MAE, sMAPE and msMAPE lie apart here (on lognormal actuals they nearly coincide)
    deltas = np.round(np.linspace(0, 0.9, 19), 3)
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.6))
    ax.set_ylim(-0.97, 0.22)
    F.cone(ax, deltas[-1])
    for M in MLAB:
        m = target(D, M)
        dist_m = abs(m - D.mu) / D.mu
        comp = np.array([rel(D, cons(D, M, de)) for de in deltas])
        pred = np.sign(m - D.mu) * np.minimum(deltas, dist_m)
        F.derived(ax, deltas, pred, MCOL[M])
        F.computed(ax, deltas, comp, MCOL[M], label=MLAB[M])
        put("distance of the measure's target from the mean, over the mean", dist_m, figure=name, setting=D.name,
            measure=M)
        put("largest distance of the computed constrained target from the claimed path, over the mean",
            np.max(np.abs(comp - pred)), figure=name, setting=D.name, measure=M)
    ax.set_xlabel(F.TOL)
    ax.set_ylabel(F.RB)
    finish(fig, name, "As the tolerance grows, each constrained target moves from the mean to the measure's own target",
           "Gamma actuals, coefficient of variation 0.75. Each measure follows the lower end of the admissible "
           "forecasts until it reaches its target, then stays there. Lines: derived. Markers: computed.",
           F.handles(ax) + [F.band_key()], 3)


def slope_at_mean(delta=0.03):
    """The expected measure near the mean for six cases, with the constrained target at one small tolerance; and, not
    drawn, the same check for every measure on eight distributions, each at half the distance of its target from the
    mean (a tolerance small enough for that case)."""
    name = "slope_at_mean"
    shown = [("MAE", Q.lognormal(0.75), "lognormal, CV 0.75"), ("MAPE", Q.gamma(0.75), "gamma, CV 0.75"),
             ("sMAPE", Q.lognormal(0.75), "lognormal, CV 0.75"), ("sMAPE", Q.normal(0.6), "normal, CV 0.6"),
             ("MAE", Q.intermittent(0.7), "intermittent, 70% nonzero"), ("RMSE", Q.lognormal(0.75), "lognormal, CV 0.75")]
    fig, axes = plt.subplots(2, 3, figsize=(F.WIDE, 6.4))
    xs = np.linspace(-2.5 * delta, 2.5 * delta, 51)
    for ax, (M, D, lab) in zip(axes.ravel(), shown):
        L0 = X.L(D, M, D.mu)
        ys = np.array([100 * (X.L(D, M, D.mu * (1 + x)) / L0 - 1) for x in xs])
        s = D.mu * X.dL(D, M, D.mu) if M != "RMSE" else 0.0
        f = cons(D, M, delta)
        r = rel(D, f)
        ax.axvspan(-delta, delta, color=F.BAND, alpha=0.16, lw=0, zorder=0.5)
        ax.axvline(0, color=TEXT2, lw=1.2, ls=(0, (4, 3)), zorder=1)
        F.derived(ax, xs, ys, MCOL[M])
        ax.plot(r, 100 * (X.L(D, M, f) / L0 - 1), "o", color=MCOL[M], ms=8.5, mec=F.SURFACE, mew=1.3, zorder=4)
        where = "the lower end" if r < -delta / 2 else ("the upper end" if r > delta / 2 else "the mean")
        how = "rises" if s > 1e-9 else ("falls" if s < -1e-9 else "is lowest")
        ax.set_title(f"{MLAB[M]}, {lab}\n{how} at the mean: {where}")
        ax.set_xticks([-delta, 0, delta])
        ax.set_xticklabels(["−δ", "0 (the mean)", "+δ"])
        ax.set_xlim(xs[0], xs[-1])
        put("slope of the expected measure at the mean, times the mean", s, figure=name, setting=D.name, measure=M)
        put("relative bias of the constrained target over the tolerance", r / delta, figure=name, setting=D.name,
            measure=M, delta=delta)
    for ax in axes[1]:
        ax.set_xlabel("relative bias of the forecast")
    for ax in axes[:, 0]:
        ax.set_ylabel("expected measure,\n% above its value at the mean")
    cases = [(D, ["MAE", "MAPE", "sMAPE", NU3]) for D in skewed()] + \
            [(D, ["MAE", "MAPE", "sMAPE"]) for D in symmetric()] + \
            [(Q.intermittent(p), ["MAE", "sMAPE", "msMAPE nu=1.0"]) for p in (0.3, 0.7)]
    gaps = []
    for D, Ms in cases:
        for M in Ms:
            if M == "MAPE" and not D.mape_finite:
                continue
            s = D.mu * X.dL(D, M, D.mu)
            if abs(s) < 1e-9:
                continue  # the claim needs a slope that is not zero
            de = abs(target(D, M) - D.mu) / D.mu / 2
            gaps.append(abs(rel(D, cons(D, M, de)) / de + np.sign(s)))
    put("largest distance of the relative bias over the tolerance from minus the sign of the slope, over the cases "
        "checked", max(gaps), figure=name)
    put("cases checked, each at half the distance of its target from the mean", len(gaps), figure=name)
    finish(fig, name, "For a small tolerance, the constrained target sits at the downhill end of the admissible "
                      "forecasts",
           f"Curve: the expected measure near the mean. Grey band: the admissible forecasts at δ = {delta}. Dot: the "
           "constrained target, at the lower end where the curve rises through the mean and at the upper end where "
           "it falls. RMSE is lowest at the mean.")


# ------------------------------------------------------------------ one measure on right-skewed actuals
def weighted_median(D):
    return optimize.brentq(lambda x: Q.G_level(D, x) - 0.5, 1e-6 * D.mu, D.mu * 0.999999)


def lower_end_panel(ax, name, series, bound_of, bound_label, deltas, last=True):
    """Relative bias of the constrained target against the tolerance, for series (D, measure, label): on the lower end
    of the admissible forecasts up to each series' bound (dotted)."""
    ax.set_ylim(-deltas[-1] * 1.08, deltas[-1] * 0.22)
    F.cone(ax, deltas[-1], label_ends=last)
    for k, (D, M, lab) in enumerate(series):
        col = SLOT[k + 5]
        b = bound_of(D, M)
        comp = np.array([rel(D, cons(D, M, de)) for de in deltas])
        ax.axvline(b, color=col, lw=1.3, ls=":", zorder=1.2)
        F.computed(ax, deltas, comp, col, label=lab, marker=DMARK[k])
        inside = deltas <= b
        put(f"largest distance of the relative bias from minus the tolerance, for tolerances up to the {bound_label}",
            np.max(np.abs(comp[inside] + deltas[inside])), figure=name, setting=D.name, measure=M)
        put(f"the {bound_label}", b, figure=name, setting=D.name, measure=M)
    ax.set_xlabel(F.TOL)


def one_measure_skewed(M, name, title, sub, bound_of, bound_label, dotted):
    deltas = np.linspace(0, 0.6, 25)
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.5))
    lower_end_panel(ax, name, [(D, M, plain(D)) for D in skewed()], bound_of, bound_label, deltas)
    ax.set_ylabel(F.RB)
    finish(fig, name, title, sub,
           F.handles(ax) + [F.band_key(), F.Line2D([], [], color=TEXT2, lw=1.3, ls=":", label=dotted)], 3)


def mae_skewed():
    one_measure_skewed("MAE", "mae_skewed",
                       "MAE on right-skewed actuals: the constrained target sits at the lower end of the admissible "
                       "forecasts",
                       "Lognormal, gamma and inverse Gaussian actuals with coefficient of variation 0.75. The markers "
                       "follow the lower end for every tolerance up to 1 − median/mean (dotted), where the tolerance "
                       "reaches the median.",
                       lambda D, M: 1 - float(D.dist.ppf(0.5)) / D.mu, "bound one minus the median over the mean",
                       "1 − median/mean")


def mape_skewed():
    one_measure_skewed("MAPE", "mape_skewed",
                       "MAPE on right-skewed actuals: the constrained target sits at the lower end of the admissible "
                       "forecasts",
                       "Lognormal, gamma and inverse Gaussian actuals with coefficient of variation 0.75. The markers "
                       "follow the lower end for every tolerance up to 1 − m/mean (dotted), m the median of the "
                       "actuals weighted by 1/y.",
                       lambda D, M: 1 - weighted_median(D) / D.mu,
                       "bound one minus the weighted median over the mean", "1 − m/mean")


def smape_skewed():
    one_measure_skewed("sMAPE", "smape_skewed",
                       "sMAPE on right-skewed actuals: the constrained target sits at the lower end for small "
                       "tolerances",
                       "Lognormal, gamma and inverse Gaussian actuals with coefficient of variation 0.75. The markers "
                       "follow the lower end until the tolerance reaches sMAPE's own target (dotted).",
                       lambda D, M: abs(target(D, M) - D.mu) / D.mu, "distance of the target from the mean",
                       "the tolerance that reaches sMAPE's target")


def msmape_skewed():
    name = "msmape_skewed"
    deltas = np.linspace(0, 0.6, 25)
    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.9), sharey=True)
    for ax, M, lab in zip(axes, (NU3, NU10), ("ν = mean/3", "ν = mean/10")):
        lower_end_panel(ax, name, [(D, M, plain(D)) for D in skewed()],
                        lambda D, M: abs(target(D, M) - D.mu) / D.mu, "distance of the target from the mean", deltas,
                        last=ax is axes[1])
        ax.set_title(lab)
    axes[0].set_ylabel(F.RB)
    finish(fig, name, "msMAPE on right-skewed actuals: the constrained target sits at the lower end for small "
                      "tolerances",
           "Lognormal, gamma and inverse Gaussian actuals with coefficient of variation 0.75, for two values of "
           "msMAPE's ν. The markers follow the lower end until the tolerance reaches msMAPE's own target (dotted).",
           F.handles(axes[0]) + [F.band_key(), F.Line2D([], [], color=TEXT2, lw=1.3, ls=":",
                                                        label="the tolerance that reaches msMAPE's target")], 3)


# ------------------------------------------------------------------ symmetric and uniform actuals
def mae_symmetric():
    name = "mae_symmetric"
    deltas = np.linspace(0, 0.5, 11)
    fig, axes = plt.subplots(1, 3, figsize=(F.WIDE, 4.4), sharey=True)
    for j, (ax, maker, fam) in enumerate(zip(axes, (Q.normal, Q.laplace, Q.uniform), ("normal", "Laplace", "uniform"))):
        ax.set_ylim(-0.56, 0.56)
        F.cone(ax, deltas[-1], label_ends=j == 2)
        F.derived(ax, deltas, 0 * deltas, MCOL["MAE"])
        for i, c in enumerate((0.1, 0.3, 0.5)):
            D = maker(c)
            comp = np.array([rel(D, cons(D, "MAE", de)) for de in deltas])
            F.computed(ax, deltas, comp, MCOL["MAE"], label=f"CV {c}", marker=DMARK[i], ms=8.5 - 2.5 * i)
            put("largest absolute relative bias of the constrained MAE target", np.max(np.abs(comp)), figure=name,
                setting=D.name)
        ax.set_title(fam + " actuals")
        ax.set_xlabel(F.TOL)
    axes[0].set_ylabel(F.RB)
    finish(fig, name, "MAE on symmetric actuals: the constrained target stays at the mean, whatever the tolerance",
           "Normal, Laplace and uniform actuals at three coefficients of variation (CV). The markers of the three lie "
           "on one another, at relative bias 0. Line: derived. Markers: computed.",
           F.handles(axes[0]) + [F.band_key()], 4)


def smape_symmetric():
    """One panel for each coefficient of variation, with tolerances up to about twice the largest distance of sMAPE's
    target from the mean: that distance shrinks fast with the coefficient of variation, so the axes differ."""
    name = "smape_symmetric"
    cs = (0.3, 0.6, 1.0)
    fig, axes = plt.subplots(1, 3, figsize=(F.WIDE, 4.6))
    for j, (ax, c) in enumerate(zip(axes, cs)):
        Ds = [Q.normal(c), Q.laplace(c), Q.uniform(c)]
        ds = [rel(D, target(D, "sMAPE")) for D in Ds]
        dmax = min(0.9, 1.9 * max(ds))
        deltas = np.linspace(0, dmax, 13)
        ax.set_ylim(-0.22 * dmax, 1.08 * dmax)
        F.cone(ax, dmax, label_ends=False)
        for k, (D, d, fam) in enumerate(zip(Ds, ds, ("normal", "Laplace", "uniform"))):
            col = SLOT[k + 5]
            comp = np.array([rel(D, cons(D, "sMAPE", de)) for de in deltas])
            F.derived(ax, deltas, np.minimum(deltas, d), col, lw=1.6)
            F.computed(ax, deltas, comp, col, label=fam, marker=DMARK[k])
            inside = deltas <= d
            put("relative bias of sMAPE's target", d, figure=name, setting=D.name)
            put("largest distance of the relative bias from the tolerance, for tolerances up to the target's relative "
                "bias", np.max(np.abs(comp[inside] - deltas[inside])), figure=name, setting=D.name)
        ax.set_title(f"coefficient of variation {c}")
        ax.set_xlabel(F.TOL)
        ax.text(dmax, dmax, "upper end, +δ ", ha="right", va="bottom", fontsize=8.5, color=TEXT2)
    axes[0].set_ylabel(F.RB)
    finish(fig, name, "sMAPE on symmetric actuals: the constrained target sits at the upper end for small tolerances",
           "Normal, Laplace and uniform actuals. The markers follow the upper end of the admissible forecasts until "
           "the tolerance reaches sMAPE's own target, which lies above the mean at every coefficient of variation "
           "(note the different axis ranges). Lines: derived. Markers: computed.",
           [h for h in F.handles(axes[0]) if h.get_label()[:1] != "_"] + [F.band_key()], 4)


def msmape_symmetric(delta=0.1, xlo=-180.0, xmax=380.0):
    """msMAPE on symmetric actuals, drawn on their distribution: the density with the negative actuals marked, and
    under it the expected measure as a curve over the forecasts, with its lowest point and the constrained target.
    The formula of the msMAPE term is applied to a negative actual as it stands."""
    name = "msmape_symmetric"
    Ms, lanes = [NU10, NU3], ["expected msMAPE,\nν = mean/10", "expected msMAPE,\nν = mean/3"]
    cs = (1.0, 1.5)
    nl, H = len(Ms), 1.0
    base = nl * H + 0.3
    fig, axes = plt.subplots(len(cs), 3, figsize=(F.WIDE, 7.4), sharex=True, sharey=True)
    xs = np.linspace(xlo, xmax, 1121)  # steps of 0.5, with a point at zero, where the shading of the negatives ends
    fs = np.linspace(0.0, xmax, 301)
    for row, c in zip(axes, cs):
        for ax, D, fam in zip(row, (Q.normal(c), Q.laplace(c), Q.uniform(c)), ("normal", "Laplace", "uniform")):
            ax.grid(False)
            # the admissible forecasts: narrow on this axis, so drawn darker than elsewhere and with their two ends
            ax.axvspan(D.mu * (1 - delta), D.mu * (1 + delta), color=F.BAND, alpha=0.32, lw=0, zorder=0.5)
            for end in (D.mu * (1 - delta), D.mu * (1 + delta)):
                ax.axvline(end, color=TEXT2, lw=0.7, zorder=0.6)
            ax.axvline(D.mu, color=TEXT2, lw=1.2, ls=(0, (4, 3)), zorder=1)
            pdf = D.dist.pdf(xs)
            top = 1.5 * pdf / pdf.max()
            ax.fill_between(xs, base, base + top, color=F.BAND, alpha=0.22, lw=0)
            ax.fill_between(xs[xs <= 0], base, base + top[xs <= 0], color=TEXT2, alpha=0.45, lw=0)
            ax.plot(xs, base + top, color=TEXT2, lw=1.0)
            put("share of the actuals below zero", D.dist.cdf(0.0), figure=name, setting=D.name)
            for k, M in enumerate(Ms):
                y0 = (nl - 1 - k) * H
                col = F.colour(M)
                vals = np.array([X.L(D, M, f) for f in fs])
                m = X.minimise_on(D, M, 0.0, xmax, n=301)[0]
                f = cons(D, M, delta)
                vm, vf = X.L(D, M, m), X.L(D, M, f)
                vmin, vmax = min(vals.min(), vm), vals.max()

                def height(v):
                    return y0 + H * (0.08 + 0.76 * (v - vmin) / (vmax - vmin))

                ax.axhline(y0, color=F.GRID, lw=0.8, zorder=0.2)
                ax.plot(fs, height(vals), color=col, lw=1.8, zorder=2.5)
                ax.plot(m, height(vm), "x", color=col, ms=7.5, mew=2.2, zorder=3)
                ax.plot(f, height(vf), "o", color=col, ms=7.5, mec=F.SURFACE, mew=1.2, zorder=4)
                cond = dict(figure=name, setting=D.name, measure=M)
                put("share of the actuals below minus nu", D.dist.cdf(-X.nu_of(M)), **cond)
                put("slope of the expected measure at the mean, times the mean", D.mu * X.dL(D, M, D.mu), **cond)
                put("forecast with the lowest expected measure on the range drawn", m, **cond)
                put("relative bias of the constrained target", rel(D, f), delta=delta, **cond)
                put("distance of the relative bias of the constrained target over the tolerance from the claimed end",
                    abs(rel(D, f) / delta - 1.0), delta=delta, **cond)
            ax.set_title(f"{fam}, CV {c:g}")
    for ax in axes[-1]:
        ax.set_xlabel("actuals and forecasts (the mean is 100)")
    ax0 = axes[0][0]
    ax0.set_xlim(xlo, xmax)
    ax0.set_ylim(-0.12, base + 1.5 + 0.2)
    ticks = [(nl - 1 - k + 0.46) * H for k in range(nl)] + [base + 0.7]
    for row in axes:
        row[0].set_yticks(ticks)
        row[0].set_yticklabels(lanes + ["density of\nthe actuals"])
        for ax in row:
            ax.tick_params(axis="y", length=0)
    key = [F.Line2D([], [], color=TEXT2, marker="x", ls="none", ms=7.5, mew=2.2, label="the lowest point of the curve"),
           F.Line2D([], [], color=TEXT2, marker="o", ls="none", ms=7.5, mec=F.SURFACE, mew=1.2,
                    label="the constrained target"),
           F.Patch(facecolor=F.BAND, alpha=0.32, edgecolor=TEXT2, lw=0.7,
                   label="admissible forecasts, within δ of the mean"),
           F.Line2D([], [], color=TEXT2, lw=1.2, ls=(0, (4, 3)), label="the mean"),
           F.Patch(facecolor=TEXT2, alpha=0.45, edgecolor="none", label="negative actuals")]
    finish(fig, name, "msMAPE on symmetric actuals: the curve is lowest above the mean, so the constrained target "
                      "takes the upper end",
           f"Normal, Laplace and uniform actuals with mean 100; δ = {delta}. The formula of msMAPE is applied to the "
           "negative actuals as it stands. Curve: the expected measure against the forecast, from its lowest value "
           "on the range drawn (bottom of its lane) to its highest. With a lower coefficient of variation the lowest "
           "point lies closer to the mean.", key, 5)


def mape_uniform():
    name = "mape_uniform"
    deltas = np.linspace(0, 0.5, 21)
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.5))
    ax.set_ylim(-0.54, 0.11)
    F.cone(ax, deltas[-1])
    for j, c in enumerate((0.2, 0.3, 0.4, 0.5)):
        D = Q.uniform(c)
        b = 1 - math.sqrt(1 - 3 * c * c)
        comp = np.array([rel(D, cons(D, "MAPE", de)) for de in deltas])
        ax.axvline(b, color=SLOT[j + 4], lw=1.3, ls=":", zorder=1.2)
        F.computed(ax, deltas, comp, SLOT[j + 4], label=f"CV {c}", marker=DMARK[j])
        inside = deltas <= b
        put("largest distance of the relative bias from minus the tolerance, for tolerances up to the bound",
            np.max(np.abs(comp[inside] + deltas[inside])), figure=name, setting=D.name)
    ax.set_xlabel(F.TOL)
    ax.set_ylabel(F.RB)
    finish(fig, name, "MAPE on uniform actuals: the constrained target sits at the lower end of the admissible "
                      "forecasts",
           "Uniform actuals at four coefficients of variation (CV). The markers follow the lower end for every "
           "tolerance up to 1 − √(1 − 3·CV²) (dotted).",
           F.handles(ax) + [F.band_key(), F.Line2D([], [], color=TEXT2, lw=1.3, ls=":", label="1 − √(1 − 3·CV²)")], 3)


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


INTER_SUB = ("Actuals are zero with probability 1 − p and otherwise 10 plus a Poisson count with mean 2; δ = 0.02. "
             "Line: derived. Markers: computed, for 40 values of p.")


def draw_intermittent(Ms, name, title, labels, sub=INTER_SUB):
    I = intermittent()
    fig, axes = plt.subplots(1, len(Ms), figsize=(F.WIDE, 4.2), squeeze=False, sharey=True)
    for ax, M, lab in zip(axes[0], Ms, labels):
        col = F.colour(M)
        F.ends_band(ax)
        ax.step(I["ps"], I["pred"][M], where="mid", color=col, lw=2.0, zorder=2)
        F.computed(ax, I["ps"], I["comp"][M], col, ms=5)
        if lab:
            ax.set_title(lab)
        ax.set_xlabel("probability of a nonzero actual, p")
        n_off = int(np.sum(np.abs(np.array(I["comp"][M]) - np.array(I["pred"][M])) > 1e-6))
        put("values of p where the computed end differs from the claimed end", n_off, figure=name, measure=M,
            delta=I["delta"])
    F.ends_axis(axes[0][0])
    for ax in axes[0][1:]:
        ax.set_ylabel("")
    finish(fig, name, title, sub, F.marks_key() + [F.band_key()], 3)


def mae_intermittent():
    draw_intermittent(["MAE"], "mae_intermittent",
                      "MAE on intermittent actuals: the lower end when fewer than half the actuals are nonzero, the "
                      "upper end when more than half are", [None])


def smape_intermittent():
    draw_intermittent(["sMAPE"], "smape_intermittent",
                      "sMAPE on intermittent actuals: the constrained target sits at the upper end, however often an "
                      "actual is nonzero", [None])


def msmape_intermittent():
    draw_intermittent(["msMAPE nu=1.0", "msMAPE nu=5.0"], "msmape_intermittent",
                      "msMAPE on intermittent actuals: the end changes with how often an actual is nonzero, and with ν",
                      ["msMAPE with ν = 1", "msMAPE with ν = 5"],
                      INTER_SUB.replace("Line: derived.", "Line: derived, from the sign of the sum the claim names."))


# ------------------------------------------------------------------ intermittent actuals, on their distribution
ACT_SUB = ("Actuals are zero with probability 1 − p and otherwise 10 plus a Poisson count with mean 2; δ = 0.1. "
           "Bars: the share of the actuals at each value. Curve: the expected measure against the forecast, from its "
           "lowest value on the range drawn (bottom of its lane) to its highest.")


def claimed_end(D, M):
    """The end the claim of the measure names, as a relative bias over the tolerance."""
    if M == "MAE":
        return -1.0 if D.p < 0.5 else 1.0
    if M == "sMAPE":
        return 1.0
    nu = X.nu_of(M)
    return -float(np.sign(X.dL(D, "sMAPE", D.mu) + (1 - D.p) * nu / (D.mu + nu) ** 2))


def on_intermittent_actuals(Ms, lanes, ps, name, title, sub, delta=0.1, xmax=18.5):
    """The distribution of intermittent actuals, the expected measure under it as a curve over the forecasts, and on
    the curve its lowest point and the constrained target: one panel for each probability of a nonzero actual."""
    nl = len(Ms)
    H = 1.7 if nl == 1 else 1.0  # the height of a lane: a single curve is given more room
    base = nl * H + 0.3  # where the bars of the actuals stand
    fig, axes = plt.subplots(2, 2, figsize=(F.WIDE, 5.6 + 0.9 * (nl - 1)), sharex=True, sharey=True)
    for ax, p in zip(axes.flat, ps):
        D = Q.intermittent(p)
        ax.grid(False)
        ax.axvspan(D.mu * (1 - delta), D.mu * (1 + delta), color=F.BAND, alpha=0.16, lw=0, zorder=0.5)
        ax.axvline(D.mu, color=TEXT2, lw=1.2, ls=(0, (4, 3)), zorder=1)
        shown = D.values <= xmax
        ax.bar(D.values[shown], 1.9 * D.probs[shown], width=0.62, bottom=base, color=TEXT2, alpha=0.45, lw=0,
               zorder=2)
        ax.axhline(base, color=TEXT2, lw=0.8, zorder=2)
        for k, M in enumerate(Ms):
            y0 = (nl - 1 - k) * H
            col = F.colour(M)
            lo = 0.05 if M == "sMAPE" else 0.0  # at a forecast of zero the sMAPE term of a zero actual jumps to 0
            fs = np.linspace(lo, xmax, 370)
            vals = np.array([X.L(D, M, f) for f in fs])
            m = X.minimise_on(D, M, lo, xmax, n=370)[0]
            f = cons(D, M, delta)
            vm, vf = X.L(D, M, m), X.L(D, M, f)
            vmin, vmax = min(vals.min(), vm), vals.max()

            def height(v):
                return y0 + H * (0.08 + 0.76 * (v - vmin) / (vmax - vmin))

            ax.axhline(y0, color=F.GRID, lw=0.8, zorder=0.2)
            ax.plot(fs, height(vals), color=col, lw=1.8, zorder=2.5)
            ax.plot(m, height(vm), "x", color=col, ms=7.5, mew=2.2, zorder=3)
            ax.plot(f, height(vf), "o", color=col, ms=7.5, mec=F.SURFACE, mew=1.2, zorder=4)
            put("forecast with the lowest expected measure on the range drawn", m, figure=name, setting=D.name,
                measure=M)
            put("relative bias of the constrained target", rel(D, f), figure=name, setting=D.name, measure=M,
                delta=delta)
            put("distance of the relative bias of the constrained target over the tolerance from the claimed end",
                abs(rel(D, f) / delta - claimed_end(D, M)), figure=name, setting=D.name, measure=M, delta=delta)
        ax.set_title(f"p = {p:g}: the mean of the actuals is {D.mu:.1f}")
    for ax in axes[-1]:
        ax.set_xlabel("actuals and forecasts")
    ax0 = axes[0][0]
    ax0.set_xlim(-0.9, xmax)
    ax0.set_xticks([0, 5, 10, 15])
    ax0.set_ylim(-0.12, base + 1.9 * 0.8 + 0.25)
    ticks = [(nl - 1 - k + 0.46) * H for k in range(nl)] + [base + 0.75]
    for row in axes:
        row[0].set_yticks(ticks)
        row[0].set_yticklabels(list(lanes) + ["share of\nthe actuals"])
        for ax in row:
            ax.tick_params(axis="y", length=0)
    key = [F.Line2D([], [], color=TEXT2, marker="x", ls="none", ms=7.5, mew=2.2, label="the lowest point of the curve"),
           F.Line2D([], [], color=TEXT2, marker="o", ls="none", ms=7.5, mec=F.SURFACE, mew=1.2,
                    label="the constrained target"),
           F.band_key("admissible forecasts, within δ of the mean"),
           F.Line2D([], [], color=TEXT2, lw=1.2, ls=(0, (4, 3)), label="the mean")]
    finish(fig, name, title, sub, key, 4)


def mae_on_intermittent_actuals():
    on_intermittent_actuals(
        ["MAE"], ["expected\nMAE"], (0.2, 0.4, 0.6, 0.8), "mae_on_intermittent_actuals",
        "MAE on intermittent actuals: the constrained target takes the end on the side where more than half of the "
        "actuals lie", ACT_SUB)


def smape_on_intermittent_actuals():
    on_intermittent_actuals(
        ["sMAPE"], ["expected\nsMAPE"], (0.2, 0.4, 0.6, 0.8), "smape_on_intermittent_actuals",
        "sMAPE on intermittent actuals: the curve falls towards the nonzero actuals, so the constrained target takes "
        "the upper end",
        ACT_SUB + " It is drawn for positive forecasts, at each of which a zero actual scores the same.")


def msmape_on_intermittent_actuals():
    on_intermittent_actuals(
        ["msMAPE nu=1.0", "msMAPE nu=5.0"], ["expected msMAPE,\nν = 1", "expected msMAPE,\nν = 5"],
        (0.2, 0.35, 0.6, 0.8), "msmape_on_intermittent_actuals",
        "msMAPE on intermittent actuals: the zero actuals pull towards zero, the nonzero ones upwards, and the "
        "constrained target takes the end downhill from the mean", ACT_SUB)


# ------------------------------------------------------------------ gain and price
def gain_price():
    name = "gain_price"
    deltas = np.linspace(0.005, 0.1, 12)
    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.9))
    F.derived(axes[0], deltas, deltas, TEXT2)
    F.derived(axes[1], deltas, deltas ** 2, TEXT2)
    axes[0].text(deltas[-1], deltas[-1], "δ ", ha="right", va="bottom", color=TEXT2)
    axes[1].text(deltas[-1], deltas[-1] ** 2, "δ² ", ha="right", va="bottom", color=TEXT2)
    for D, mk, ms in ((Q.lognormal(0.75), "o", 7.5), (Q.gamma(0.75), "s", 4.5)):
        for M in ("MAE", "MAPE", "sMAPE"):
            d0 = X.dL(D, M, D.mu)
            L0 = X.L(D, M, D.mu)
            gain, price = [], []
            for de in deltas:
                f = cons(D, M, de)
                gain.append((L0 - X.L(D, M, f)) / (D.mu * abs(d0)))
                price.append((X.L(D, "RMSE", f) - X.L(D, "RMSE", D.mu)) / D.mu ** 2)
            gain, price = np.array(gain), np.array(price)
            F.computed(axes[0], deltas, gain, MCOL[M], label=f"{M}, {plain(D)}", marker=mk, ms=ms)
            F.computed(axes[1], deltas, price, MCOL[M], marker=mk, ms=ms)
            put("largest distance of the scaled gain from the tolerance, over the squared tolerance",
                np.max(np.abs(gain - deltas) / deltas ** 2), figure=name, setting=D.name, measure=M)
            put("largest distance of the scaled price from the squared tolerance, over the squared tolerance",
                np.max(np.abs(price - deltas ** 2) / deltas ** 2), figure=name, setting=D.name, measure=M)
    axes[0].set_title("What the measure gains")
    axes[0].set_ylabel("gain: fall in the expected measure, scaled")
    axes[1].set_title("What squared error pays")
    axes[1].set_ylabel("price: rise in the expected squared error, scaled")
    for ax in axes:
        ax.set_xlabel(F.TOL)
    finish(fig, name, "At the end of the admissible forecasts, the measure gains in proportion to δ and squared error "
                      "pays δ²",
           "The constrained target compared with the mean, on lognormal and gamma actuals with coefficient of "
           "variation 0.75. The gain is divided by μ|L′(μ)|, the mean times the slope of the expected measure at "
           "the mean, and the price by μ². Left: the gain is δ to first order. Right: the price is δ² exactly. "
           "Lines: derived. Markers: computed.", F.handles(axes[0]), 3)


# ------------------------------------------------------------------ forecast paths
PATH = [Q.lognormal(0.5), Q.gamma(0.75, 200.0), Q.invgauss(0.5, 50.0)]
PNAMES = ["period 1: lognormal, mean 100", "period 2: gamma, mean 200", "period 3: inverse Gaussian, mean 50"]
PDELTAS = np.round(np.linspace(0, 0.2, 11), 3)
PSUB = "A path of three periods whose actuals differ in distribution and mean. "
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
        if kp:
            F.derived(ax, PDELTAS, lev[kp][:, t], SLOT[t + 5], lw=1.6)
        F.computed(ax, PDELTAS, lev[k][:, t], SLOT[t + 5], label=PNAMES[t], marker=DMARK[t], ms=8.5 - 2.5 * t)
    ax.set_title(title)
    ax.set_xlabel(F.TOL)


def paths_mae_mape():
    name = "paths_mae_mape"
    lev = path_levels()
    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.7))
    draw_levels(axes[0], "MAE", None, "MAE: one level for the three periods")
    draw_levels(axes[1], "MAPE", "MAPE pred", "MAPE: a different level in each period")
    axes[0].set_ylabel("quantile level of each period's forecast\namong that period's actuals")
    axes[1].set_ylabel("quantile level of each period's forecast\namong that period's actuals weighted by 1/y")
    for k in ("MAE", "MAPE"):
        put("largest spread of the levels over periods", np.max(lev[k].max(axis=1) - lev[k].min(axis=1)),
            figure=name, measure=k)
    put("largest distance of the MAPE levels from the claimed levels", np.max(np.abs(lev["MAPE"] - lev["MAPE pred"])),
        figure=name)
    finish(fig, name, "Forecast paths under the bias tolerance: MAE gives quantiles at one level, MAPE at levels that "
                      "differ between periods",
           PSUB + "The tolerance bounds the average bias of the path. Left: the three periods' markers lie on one "
           "another. Right: lines derived, markers computed.", F.handles(axes[0]), 3)


def paths_percentage_bias():
    name = "paths_percentage_bias"
    lev = path_levels()
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.8))
    draw_levels(ax, "pct", None, None)
    ax.set_xlabel("tolerance on the average percentage bias")
    ax.set_ylabel("quantile level of each period's forecast\namong that period's actuals weighted by 1/y")
    put("largest spread of the levels over periods", np.max(lev["pct"].max(axis=1) - lev["pct"].min(axis=1)),
        figure=name, measure="MAPE")
    finish(fig, name, "With the percentage bias constrained, MAPE gives every period a quantile at one common level",
           PSUB + "The markers of the three periods lie on one another at every tolerance.", F.handles(ax), 2)


def paths_weighted_quantiles():
    name = "paths_weighted_quantiles"
    panels = [("sMAPE", "sMAPE"), ("msMAPE nu=40.0", "msMAPE with ν = 40")]
    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.7), sharey=True)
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
            F.derived(ax, PDELTAS, pred[:, t], SLOT[t + 5], lw=1.6)
            F.computed(ax, PDELTAS, Qs[:, t], SLOT[t + 5], label=PNAMES[t], marker=DMARK[t])
        put("largest distance of the weighted level from the claimed level", np.max(np.abs(Qs - pred)),
            figure=name, measure=M)
        ax.set_title(lab)
        ax.set_xlabel(F.TOL)
    axes[0].set_ylabel("quantile level of each period's forecast\namong that period's weighted actuals")
    finish(fig, name, "Forecast paths under the bias tolerance: each period's forecast is a weighted quantile at the "
                      "level the claim gives",
           PSUB + "The levels differ between periods and meet at 1/2 once the tolerance no longer binds. Lines: the "
           "derived levels, with one κ shared by the periods. Markers: computed.",
           [h for h in F.handles(axes[0]) if h.get_label()[:1] != "_"], 3)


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


WSCALED = "penalty weight λ, scaled"


def penalties_mae_mape():
    name = "penalties_mae_mape"
    D = Q.lognormal(0.75)
    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.6), sharey=True)
    r = np.linspace(0.02, 1.2, 40)
    lam_sq = np.geomspace(0.01, 1000, 40)
    for M in ("MAE", "MAPE"):
        Lf = lambda x, M=M: X.L(D, M, x)
        thr = D.mu * abs(X.dL(D, M, D.mu))
        Rm = abs(target(D, M) - D.mu) / D.mu
        R1 = np.array([abs(pen_min(Lf, D.mu, lam, L1(D.mu), M) - D.mu) / D.mu for lam in r * thr])
        R2 = np.array([abs(pen_min(Lf, D.mu, lam, SQ(D.mu), M) - D.mu) / D.mu for lam in lam_sq * thr])
        for ax, x, R in ((axes[0], r, R1), (axes[1], lam_sq, R2)):
            ax.plot(x, R, "-", color=MCOL[M], lw=1.4, zorder=2)
            F.computed(ax, x, R, MCOL[M], label=M, ms=4.5)
        put("L1 penalty: distance of the minimiser from the mean at weight 1.01 times the threshold",
            abs(pen_min(Lf, D.mu, 1.01 * thr, L1(D.mu), M) - D.mu) / D.mu, figure=name, measure=M)
        put("L1 penalty: largest step in the distance between neighbouring weights, over the target's distance",
            np.max(np.abs(np.diff(R1))) / Rm, figure=name, measure=M)
        put("squared penalty: smallest distance of the minimiser from the mean, over the target's distance",
            np.min(R2) / Rm, figure=name, measure=M)
    F.reference(axes[0], x=1.0)
    axes[0].set_title("L1 penalty: reaches the mean at scaled weight 1")
    axes[1].set_title("Squared penalty: approaches the mean, never reaches it")
    axes[1].set_xscale("log")
    for ax in axes:
        ax.set_xlabel(WSCALED)
    axes[0].set_ylabel(F.ARB + " of the penalised minimiser")
    finish(fig, name, "MAE and MAPE: as the penalty weight grows, the penalised minimiser passes through every "
                      "constrained target",
           "Lognormal actuals, coefficient of variation 0.75. Each path starts at the measure's target and moves to "
           "the mean without a jump, so every absolute relative bias in between, which is a tolerance δ, is the "
           "minimiser at some weight. Weights are divided by μ|L′(μ)|, the mean times the slope of the expected "
           "measure at the mean.", F.handles(axes[0]), 2)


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


MIXSUB = "Actuals from a mixture of two uniform distributions, on 0.9 to 1.1 (weight 0.55) and on 9 to 11 (weight 0.45). "


def smape_l1_jump():
    name = "smape_l1_jump"
    m = mixture()
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.5))
    ax.axhspan(m["lo"], m["hi"], color=MCOL["sMAPE"], alpha=0.14, lw=0)  # not grey: grey is the admissible forecasts
    ax.plot(m["lams"], m["R1"], "-", color=MCOL["sMAPE"], lw=1.4, zorder=2)
    F.computed(ax, m["lams"], m["R1"], MCOL["sMAPE"], label="L1 penalised minimiser", ms=4.5)
    F.reference(ax, y=m["Rstar"], label=f"constrained target at δ = {m['delta']:.2f}")
    ax.set_xscale("log")
    ax.set_xlabel(F.WEIGHT)
    ax.set_ylabel(F.ARB)
    put("L1 path: lower edge of the band of distances skipped", m["lo"], figure=name)
    put("L1 path: upper edge of the band of distances skipped", m["hi"], figure=name)
    put("distance of the constrained target from the mean at the tolerance in the band", m["Rstar"],
        figure=name, delta=float(m["delta"]))
    finish(fig, name, "sMAPE: the L1 penalised minimiser jumps from the target to the mean, over the constrained "
                      "target",
           MIXSUB + "No L1 penalty weight selects a forecast with an absolute relative bias in the shaded band, where "
           "the constrained target lies.",
           F.handles(ax) + [F.band_key("never selected, at any weight", MCOL["sMAPE"])], 3)


def dead_zone(delta=0.1):
    name = "dead_zone"
    D = Q.lognormal(0.75)
    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.9))
    lam = np.geomspace(0.01, 100, 45)
    ax = axes[0]
    for M in ("MAE", "MAPE", "sMAPE", NU3):
        Lf = lambda x, M=M: X.L(D, M, x)
        thr = D.mu * abs(X.dL(D, M, D.mu))
        R = np.array([abs(pen_min(Lf, D.mu, l * thr, DEAD(D.mu, delta), M) - D.mu) / D.mu for l in lam])
        Rs = abs(cons(D, M, delta) - D.mu) / D.mu
        ax.plot(lam, R, "-", color=MCOL[M], lw=1.4, zorder=2)
        F.computed(ax, lam, R, MCOL[M], label=MLAB[M], ms=4.5)
        put("absolute relative bias of the constrained target", Rs, figure=name, setting=D.name, measure=M, delta=delta)
        put("distance from the constrained target of the dead-zone minimiser at the largest weight, over the mean",
            abs(R[-1] - Rs), figure=name, setting=D.name, measure=M, delta=delta)
    F.reference(ax, y=delta, label="the constrained target")
    ax.set_xscale("log")
    ax.set_xlabel(WSCALED)
    ax.set_ylabel(F.ARB + " of the penalised minimiser")
    ax.set_title(f"Lognormal actuals (CV 0.75), δ = {delta}")
    m = mixture()
    lams = m["lams"] * m["lam_bar"] / m["lams"][-1] * 10
    Rd = np.array([abs(pen_min(Q.smape_mix, m["mu"], l, DEAD(m["mu"], m["delta"]), "mix") - m["mu"]) / m["mu"]
                   for l in lams])
    ax = axes[1]
    ax.plot(lams, Rd, "-", color=MCOL["sMAPE"], lw=1.4, zorder=2)
    F.computed(ax, lams, Rd, MCOL["sMAPE"], ms=4.5)
    F.reference(ax, y=m["Rstar"])
    ax.axvline(m["lam_bar"], color=TEXT2, lw=1.3, ls=":", label="the weight the claim gives as large enough")
    ax.set_xscale("log")
    ax.set_xlabel(F.WEIGHT)
    ax.set_title(f"sMAPE on a mixture of two uniforms, δ = {m['delta']:.2f}")
    above = Rd[lams > m["lam_bar"]]
    put("sMAPE on the mixture: largest distance of the dead-zone minimiser above the bound weight from the constrained "
        "target, over the mean", np.max(np.abs(above - m["Rstar"])), figure=name, delta=float(m["delta"]))
    finish(fig, name, "With a large enough weight, the dead-zone penalty selects the constrained target, for every "
                      "measure",
           "The dead-zone penalty is zero for admissible forecasts and grows with the distance outside them. Each "
           "path settles on the constrained target (dashed) and stays there. Left: weights divided by μ|L′(μ)|, the "
           "mean times the slope of the expected measure at the mean. Right: actuals for which no L1 penalty selects "
           "the constrained target.", F.handles(axes[0]) + F.handles(axes[1]), 4)


# ------------------------------------------------------------------ weighted-quantile conditions
def mape_penalised_quantile():
    name = "mape_penalised_quantile"
    D = Q.lognormal(0.75)
    e = D.expect(lambda y: 1 / y)
    Lf = lambda x: X.L(D, "MAPE", x)
    G_mu = Q.G_level(D, D.mu)
    col = MCOL["MAPE"]
    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.6), sharey=True)
    r = np.linspace(0.0, 1.2 * (2 * G_mu - 1), 30)
    comp, closed, Gs = [], [], []
    for x in r:
        f = pen_min(Lf, D.mu, x * D.mu * e, L1(D.mu), "MAPE")
        comp.append(f / D.mu)
        lev = 0.5 * (1 + x)
        q = optimize.brentq(lambda f: Q.G_level(D, f) - lev, 1e-6 * D.mu, 5 * D.mu) if lev < G_mu else D.mu
        closed.append(min(q, D.mu) / D.mu)
        Gs.append(Q.G_level(D, f))
    comp, closed, Gs = np.array(comp), np.array(closed), np.array(Gs)
    pred = np.minimum(0.5 * (1 + r), G_mu)
    F.derived(axes[0], r, pred, col)
    F.computed(axes[0], r, Gs, col)
    F.reference(axes[0], y=G_mu, label="the level of the mean")
    axes[0].set_title("L1 penalty")
    put("L1 penalty: largest distance of the minimiser from the closed form, over the mean",
        np.max(np.abs(comp - closed)), figure=name, setting=D.name)
    put("L1 penalty: largest distance of the minimiser's weighted level from the claimed level",
        np.max(np.abs(Gs - pred)), figure=name, setting=D.name)
    lam = np.geomspace(0.01, 100, 30) * D.mu * e
    Gs, pred = [], []
    for l in lam:
        f = pen_min(Lf, D.mu, l, SQ(D.mu), "MAPE")
        Gs.append(Q.G_level(D, f))
        pred.append(0.5 * (1 - 2 * l * (f - D.mu) / (D.mu ** 2 * e)))
    F.derived(axes[1], lam / (D.mu * e), pred, col)
    F.computed(axes[1], lam / (D.mu * e), Gs, col)
    F.reference(axes[1], y=G_mu)
    axes[1].set_xscale("log")
    axes[1].set_title("Squared penalty")
    for ax in axes:
        ax.set_xlabel(WSCALED)
    axes[0].set_ylabel("quantile level of the penalised minimiser\namong the actuals weighted by 1/y")
    put("squared penalty: largest distance of the weighted level from the claimed level",
        np.max(np.abs(np.array(Gs) - np.array(pred))), figure=name, setting=D.name)
    finish(fig, name, "MAPE: every penalised minimiser is a quantile of the actuals weighted by 1/y, at the level the "
                      "claim gives",
           "Lognormal actuals, coefficient of variation 0.75. The level starts at 1/2, the weighted median that is "
           "MAPE's target, and rises with the weight to the level of the mean. Weights are divided by the mean "
           "times the mean of 1/y.", F.marks_key("derived: the level the claim gives") + F.handles(axes[0]), 3)


def smape_penalised_quantile():
    name = "smape_penalised_quantile"
    D = Q.lognormal(0.75)
    M = "sMAPE"
    Lf = lambda x: X.L(D, M, x)
    thr = D.mu * abs(X.dL(D, M, D.mu))
    col = MCOL[M]

    def level(f):
        A = D.expect(lambda y: X.weight(M, y, f), X.cuts(M, f))
        return D.expect(lambda y: X.weight(M, y, f) * (y <= f), X.cuts(M, f)) / A, A

    fig, axes = plt.subplots(1, 2, figsize=(F.WIDE, 4.6), sharey=True)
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
        F.derived(ax, xs, pred, col)
        F.computed(ax, xs, Qs, col)
        ax.set_xlabel(WSCALED)
        ax.set_title(f"{kind[0].upper() + kind[1:]} penalty")
        if kind == "squared":
            ax.set_xscale("log")
        put("largest distance of the level at the forecast from the claimed level", np.max(np.abs(np.array(Qs) -
            np.array(pred))), figure=name, setting=D.name, penalty=kind)
    axes[0].set_ylabel("quantile level of the penalised minimiser\namong the actuals weighted at that forecast")
    finish(fig, name, "sMAPE: every penalised minimiser meets the weighted-quantile condition, at the level the claim "
                      "gives",
           "Lognormal actuals, coefficient of variation 0.75. The weights y/(y + f)² depend on the forecast f itself, "
           "so the condition is checked at each minimiser with its own weights. Penalty weights are divided by "
           "μ|L′(μ)|, the mean times the slope of the expected measure at the mean.",
           F.marks_key("derived: the level the claim gives"), 2)


# ------------------------------------------------------------------ samples of actuals
RNG = np.random.default_rng(20261216)  # q1_figures.py's seed, drawn in the same order: the same samples


def grid_selection():
    name = "grid_selection"
    D = Q.lognormal(0.75)
    ys = D.dist.rvs(size=100, random_state=RNG)
    yb = ys.mean()
    h = 0.007 * yb
    grid = np.arange(h, 3 * yb, h)
    deltas = np.linspace(0.01, 0.6, 40)
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.6))
    ax.set_ylim(-0.66, 0.12)
    F.cone(ax, deltas[-1])
    for M in ("RMSE", "MAE", "MAPE"):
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
        F.derived(ax, deltas, clamp / yb - 1, MCOL[M])
        F.computed(ax, deltas, sel / yb - 1, MCOL[M], label=M, ms=4.5)
        put("largest distance of the selected forecast from the clamped minimiser, over the grid spacing",
            np.max(np.abs(sel - clamp)) / h, figure=name, measure=M)
    ax.set_xlabel(F.TOL)
    ax.set_ylabel("relative bias of the selected forecast")
    finish(fig, name, "On actuals, the bias-first workflow selects the constrained minimiser, to within the grid "
                      "spacing",
           f"100 lognormal actuals, coefficient of variation 0.75; candidate forecasts on a grid with spacing "
           f"{h / yb:.3f} of the mean of the actuals. Relative bias is against that mean. Lines: each measure's "
           "minimiser on these actuals, moved to the nearest admissible forecast. Markers: the forecast selected on "
           "the grid.", F.handles(ax) + [F.band_key()], 4)


def mape_infinite_lower_end(delta=0.25, hrel=1e-3, reps=400):
    name = "mape_infinite_lower_end"
    ns = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000]
    cases = [(Q.gamma(1.5), "gamma, CV 1.5", True), (Q.normal(0.5), "normal, CV 0.5", True),
             (Q.laplace(0.5), "Laplace, CV 0.5", True), (Q.uniform(0.3), "uniform, CV 0.3: E[1/|y|] finite", False)]
    fig, ax = plt.subplots(figsize=(F.WIDE, 4.5))
    for j, (D, lab, infinite) in enumerate(cases):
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
                figure=name, setting=D.name, n=n, delta=delta, reps=reps)
        col = SLOT[j + 4]
        ax.plot(ns, shares, ls="-" if infinite else (0, (4, 3)), color=col, lw=1.6, zorder=2)
        F.computed(ax, ns, shares, col, label=lab, marker=DMARK[j])
    ax.set_xscale("log")
    ax.set_ylim(-0.04, 1.04)
    ax.set_xlabel(F.N)
    ax.set_ylabel("share of samples where MAPE selects\nthe lowest admissible candidate")
    finish(fig, name, "Where E[1/|y|] is infinite, MAPE selects the lowest admissible candidate on more samples as n "
                      "grows",
           f"{reps} samples of n actuals for each n; δ = {delta}; candidate forecasts on a grid with spacing 0.001 of "
           "the mean. E[1/|y|] is infinite for the gamma, normal and Laplace actuals; uniform actuals, where it is "
           "finite, are shown for contrast (dashed).", F.handles(ax), 2)


FIGS = [targets_on_distributions, regularisation_path, slope_at_mean, mae_skewed, mape_skewed, smape_skewed,
        msmape_skewed, mae_symmetric, smape_symmetric, msmape_symmetric, mape_uniform, mae_intermittent, smape_intermittent,
        msmape_intermittent, mae_on_intermittent_actuals, smape_on_intermittent_actuals,
        msmape_on_intermittent_actuals, gain_price, paths_mae_mape, paths_percentage_bias, paths_weighted_quantiles,
        penalties_mae_mape, smape_l1_jump, dead_zone, mape_penalised_quantile, smape_penalised_quantile,
        grid_selection, mape_infinite_lower_end]


SAME_STREAM = ("grid_selection", "mape_infinite_lower_end")  # they draw from RNG one after the other


def group(fnames):
    """Draw figures one after another in one process and hand back what they recorded."""
    Q.results.clear()
    for fname in fnames:
        print(f"--- {fname}", flush=True)
        globals()[fname]()
    return list(Q.results)


def main():
    args = sys.argv[1:]
    jobs = int(args.pop(args.index("--jobs") + 1)) if "--jobs" in args else 1
    which = set(a for a in args if a != "--jobs")
    names = [fn.__name__ for fn in FIGS if not which or fn.__name__ in which]
    if jobs > 1:
        # one process for each figure, but one for the two that share a stream of random numbers, so that they draw
        # the samples they draw when run one after the other
        tasks = [[n] for n in names if n not in SAME_STREAM] + [[n for n in names if n in SAME_STREAM]]
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=jobs, mp_context=multiprocessing.get_context("fork")) as pool:
            parts = list(pool.map(group, [t for t in tasks if t]))  # in the order of tasks
    else:
        parts = [group(names)]
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump([r for part in parts for r in part], fh)


if __name__ == "__main__":
    sys.exit(main())
