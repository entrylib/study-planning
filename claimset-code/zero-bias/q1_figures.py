"""Figures of Q1's claims that Q3's nine figures do not show (study zero-bias, exploration of Q1).

Q3's figures (part_b.py --figures) are drawn on samples of 100 actuals. Q1's claims are about distributions, so these
figures are drawn on the distributions themselves: every expected measure is computed by quadrature, or by exact sums for
discrete actuals, with the engine of explore.py; nothing is sampled except in figure 7, whose claims (H19, H33) are about
a sample. Each figure draws what was computed (markers or solid lines) beside what the claim says (thin lines).

  q1_fig1_skewed        H1, H2, H3, H4, H5, H29, H36  constrained target against delta, lognormal / gamma / inverse Gaussian
  q1_fig2_symmetric     H6, H7, H8                     the same, normal / Laplace / uniform
  q1_fig3_intermittent  H9, H10, H11                   the end the target takes, against p, y = B Z
  q1_fig4_gain_price    H13                            what the measure gains and squared error pays at the end
  q1_fig5_paths         H14, H17                       forecast paths: the level of each period's forecast
  q1_fig6_l1_path       H15, H18, H37                  L1 and dead-zone penalised paths: MAE and MAPE, and sMAPE with a jump
  q1_fig7_samples       H19, H33                       grid search on a sample; MAPE when E[1/|y|] is infinite
  q1_fig8_path_quantiles H16                           forecast paths: sMAPE and msMAPE levels as weighted quantiles

Writes the figures to $CLAIMSET_RUN_DIR/figures, and the largest gaps between computed and claimed values to
$CLAIMSET_RESULTS (when set).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves the script's folder out

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import integrate, optimize, stats  # noqa: E402

import explore as X  # noqa: E402

SLOT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "lines.linewidth": 1.6, "legend.frameon": False, "figure.dpi": 100,
})
MU = 100.0
results = []


def put(variable, value, **cond):
    results.append({"variable": variable, "value": float(value), "conditions": cond})
    print(f"{variable}: {value:.4g}  {cond}", flush=True)


def out_dir():
    d = os.path.join(os.environ.get("CLAIMSET_RUN_DIR", "."), "figures")
    os.makedirs(d, exist_ok=True)
    return d


def save(fig, name):
    fig.savefig(os.path.join(out_dir(), name + ".png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ distributions with mean MU and CV c
def lognormal(c):
    s = math.sqrt(math.log(1 + c * c))
    return X.Continuous(f"lognormal c={c}", stats.lognorm(s, scale=MU * math.exp(-s * s / 2)), True)


def gamma(c, mu=MU):
    return X.Continuous(f"gamma c={c}", stats.gamma(1 / c ** 2, scale=mu * c * c), c < 1)


def invgauss(c, mu=MU):
    return X.Continuous(f"inverse Gaussian c={c}", stats.invgauss(c * c, scale=mu / (c * c)), True)


def normal(c):
    D = X.Continuous(f"normal c={c}", stats.norm(MU, c * MU), False)
    D.symmetric = True
    return D


def laplace(c):
    D = X.Continuous(f"Laplace c={c}", stats.laplace(MU, c * MU / math.sqrt(2)), False)
    D.symmetric = True
    return D


def uniform(c):
    w = math.sqrt(3) * c * MU
    D = X.Continuous(f"uniform c={c}", stats.uniform(MU - w, 2 * w), c < 1 / math.sqrt(3))
    D.symmetric = True
    return D


def intermittent(p):
    """y = B Z, B Bernoulli(p), Z = 10 + Poisson(2): z_min = 10, E[Z] = 12, mean 12 p < z_min for p < 5/6."""
    k = np.arange(0, 40)
    vals = np.concatenate([[0.0], 10.0 + k])
    probs = np.concatenate([[1 - p], p * stats.poisson(2).pmf(k)])
    D = X.Discrete(f"intermittent p={p:.2f}", vals, probs)
    D.p, D.zmin = p, 10.0
    return D


def target(D, M):
    return X.minimise_on(D, M, 0.02 * D.mu, 3 * D.mu, n=240)[0]


def cons_target(D, M, delta):
    if delta == 0:
        return D.mu
    return X.minimise_on(D, M, D.mu * (1 - delta), D.mu * (1 + delta), n=41)[0]


def clamp_rel(m, mu, delta):
    """H36: mu + sgn(m - mu) min(delta mu, |m - mu|), as a relative bias."""
    return np.sign(m - mu) * min(delta, abs(m - mu) / mu)


# ------------------------------------------------------------------ figures 1 and 2: target against delta
MARK = ["s", "o", "^", "D", "v"]


def fig_against_delta(dists, measures, rows, name, title, marks=None):
    """One column per distribution, one row per range of tolerances (rows: list of (deltas, measures shown))."""
    fig, axes = plt.subplots(len(rows), len(dists), figsize=(4.2 * len(dists), 3.4 * len(rows)), sharey="row",
                             squeeze=False)
    handles = {}
    targets = {}
    for r, (deltas, shown) in enumerate(rows):
        for ax, D in zip(axes[r], dists):
            ax.plot(deltas, deltas, "--", color=TEXT2, lw=0.9)
            ax.plot(deltas, -deltas, "--", color=TEXT2, lw=0.9)
            for j, (M, label) in enumerate(measures):
                if M not in shown or (not X.applies(D, M) and not M.startswith("msMAPE")):
                    continue
                col = SLOT[j]
                if (D.name, M) not in targets:
                    targets[(D.name, M)] = target(D, M)
                    put("relative bias of the measure's target", targets[(D.name, M)] / D.mu - 1, figure=name,
                        setting=D.name, measure=M)
                m = targets[(D.name, M)]
                pred = np.array([clamp_rel(m, D.mu, de) for de in deltas])
                comp = np.array([cons_target(D, M, de) / D.mu - 1 for de in deltas])
                ln, = ax.plot(deltas, pred, color=col, lw=1.2)
                mk, = ax.plot(deltas, comp, MARK[j], color=col, ms=3.4, mfc="none", mew=0.9)
                handles[label] = (ln, mk)
                put("largest |computed - H36| relative bias of the constrained target", np.max(np.abs(comp - pred)),
                    figure=name, setting=D.name, measure=M, row=r)
            for (dname, x, lab) in (marks or []):
                if dname == D.name and x <= deltas[-1]:
                    ax.axvline(x, color=TEXT2, lw=0.8, ls=":")
                    ax.text(x, ax.get_ylim()[1] * 0.92, " " + lab, color=TEXT2, fontsize=7.5, va="top")
            ax.set_title(D.name if r == 0 else f"{D.name}, small δ", fontsize=9)
            ax.set_xlabel("tolerance δ")
        axes[r][0].set_ylabel("relative bias of f*, f*/μ − 1")
    labels = [lab for _, lab in measures if lab in handles]
    fig.legend([handles[l] for l in labels], labels, loc="lower center", ncol=len(labels), fontsize=8,
               bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(title, fontsize=10)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, name)


def fig1():
    c = 0.75
    dists = [lognormal(c), gamma(c), invgauss(c)]
    measures = [("RMSE", "RMSE"), ("MAE", "MAE"), ("MAPE", "MAPE"), ("sMAPE", "sMAPE"),
                (f"msMAPE nu={MU / 3}", "msMAPE, ν = μ/3")]
    fig_against_delta(dists, measures, [(np.linspace(0, 0.6, 25), [M for M, _ in measures])], "q1_fig1_skewed",
                      "Q1 figure 1. Constrained target on right-skewed actuals with mean μ = 100, c = 0.75 (H1–H5, H29, "
                      "H36)\nmarkers computed, lines μ + sgn(m − μ)·min(δμ, |m − μ|), dashed ±δ")


def fig2():
    c = 0.3
    dists = [normal(c), laplace(c), uniform(c)]
    measures = [("RMSE", "RMSE"), ("MAE", "MAE"), ("MAPE", "MAPE"), ("sMAPE", "sMAPE")]
    b = 1 - math.sqrt(1 - 3 * c * c)
    rows = [(np.linspace(0, 0.3, 31), [M for M, _ in measures]), (np.linspace(0, 0.012, 25), ["RMSE", "MAE", "sMAPE"])]
    fig_against_delta(dists, measures, rows, "q1_fig2_symmetric",
                      "Q1 figure 2. Constrained target on symmetric actuals with mean μ = 100, c = 0.3 (H6–H8)\nmarkers "
                      "computed, lines as in figure 1; MAPE is infinite on normal and Laplace actuals; the lower row "
                      "shows sMAPE at +δ for small δ",
                      marks=[(dists[2].name, b, "1 − √(1 − 3c²)")])
    put("H8 bound 1 - sqrt(1 - 3 c^2)", b, figure="q1_fig2_symmetric", setting=dists[2].name)


# ------------------------------------------------------------------ figure 3: intermittent
def fig3(delta=0.02):
    ps = np.round(np.arange(0.03, 0.82, 0.02), 2)
    nus = [1.0, 5.0]
    panels = [("MAE", "MAE (H9)"), ("sMAPE", "sMAPE (H10)")] + [(f"msMAPE nu={nu}", f"msMAPE, ν = {nu:g} (H11)")
                                                                for nu in nus]
    comp = {M: [] for M, _ in panels}
    pred = {M: [] for M, _ in panels}
    for p in ps:
        D = intermittent(p)
        ds = X.dL(D, "sMAPE", D.mu)
        for M, _ in panels:
            comp[M].append(cons_target(D, M, delta) / D.mu - 1)
            if M == "MAE":
                pred[M].append(-delta if p < 0.5 else delta)
            elif M == "sMAPE":
                pred[M].append(delta)
            else:
                nu = X.nu_of(M)
                s = ds + (1 - p) * nu / (D.mu + nu) ** 2
                pred[M].append(-delta * np.sign(s))
    fig, axes = plt.subplots(1, len(panels), figsize=(3.6 * len(panels), 3.3), sharey=True)
    for j, (ax, (M, lab)) in enumerate(zip(axes, panels)):
        ax.axhline(delta, ls="--", color=TEXT2, lw=0.9)
        ax.axhline(-delta, ls="--", color=TEXT2, lw=0.9)
        ax.step(ps, pred[M], where="mid", color=SLOT[j + 1], lw=1.2, label="claimed")
        ax.plot(ps, comp[M], "o", color=SLOT[j + 1], ms=3.4, mfc="none", mew=0.9, label="computed")
        ax.set_title(lab)
        ax.set_xlabel("share of non-zero actuals p")
        if M == "MAE":
            ax.axvline(0.5, color=TEXT2, lw=0.8, ls=":")
        n_off = int(np.sum(np.abs(np.array(comp[M]) - np.array(pred[M])) > 1e-6 * delta))
        put("values of p where the computed end differs from the claimed end", n_off, figure="q1_fig3_intermittent",
            measure=M, delta=delta)
    axes[0].set_ylabel("relative bias of the constrained target")
    axes[0].legend(loc="center left", fontsize=8)
    fig.suptitle(f"Q1 figure 3. Intermittent actuals y = B·Z, Z = 10 + Poisson(2), δ = {delta}: which end of the "
                 "interval the constrained target takes", fontsize=10)
    fig.tight_layout()
    save(fig, "q1_fig3_intermittent")


# ------------------------------------------------------------------ figure 4: gain and price (H13)
def fig4():
    deltas = np.linspace(0.0025, 0.1, 20)
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.6))
    axes[0].plot(deltas, deltas, color=TEXT2, lw=1.0, label="δ (first order)")
    axes[1].plot(deltas, deltas ** 2, color=TEXT2, lw=1.0, label="δ² (exact)")
    j = 0
    for D in (lognormal(0.75), gamma(0.75)):
        for M in ("MAE", "MAPE", "sMAPE"):
            d0 = X.dL(D, M, D.mu)
            L0 = X.L(D, M, D.mu)
            gain, price = [], []
            for de in deltas:
                f = cons_target(D, M, de)
                gain.append((L0 - X.L(D, M, f)) / (D.mu * abs(d0)))
                price.append((X.L(D, "RMSE", f) - X.L(D, "RMSE", D.mu)) / D.mu ** 2)
            gain, price = np.array(gain), np.array(price)
            mk = "o" if D.name.startswith("log") else "s"
            lab = f"{M}, {D.name}"
            axes[0].plot(deltas, gain, mk, color=SLOT[j], ms=3.2, mfc="none", mew=0.9, label=lab)
            axes[1].plot(deltas, price, mk, color=SLOT[j], ms=3.2, mfc="none", mew=0.9, label=lab)
            put("largest |gain/(mu|L'(mu)|) - delta| / delta^2 (bounded if O(delta^2))",
                np.max(np.abs(gain - deltas) / deltas ** 2), figure="q1_fig4_gain_price", setting=D.name, measure=M)
            put("largest |price/mu^2 - delta^2| / delta^2", np.max(np.abs(price - deltas ** 2) / deltas ** 2),
                figure="q1_fig4_gain_price", setting=D.name, measure=M)
            j += 1
    axes[0].set_title("expected measure: gain over the mean, / μ|L′(μ)|\n(on δ to first order)")
    axes[1].set_title("expected squared error: price over the mean, / μ²\n(all six cases lie on δ²)")
    for ax in axes:
        ax.set_xlabel("tolerance δ")
    axes[0].legend(fontsize=7)
    fig.suptitle("Q1 figure 4. What the constrained target at the end of the interval gains in the measure and pays in "
                 "squared error (H13), mean μ = 100, c = 0.75", fontsize=10)
    fig.tight_layout()
    save(fig, "q1_fig4_gain_price")


# ------------------------------------------------------------------ figure 5: forecast paths (H14, H17)
def G_level(D, x):
    return D.expect(lambda y: (y < x) / y, (x,)) / D.expect(lambda y: 1 / y)


def solve_pct_path(P, delta):
    """MAPE path under |average percentage bias| <= delta, by SLSQP over x_t = f_t / mu_t."""
    mus = np.array([D.mu for D in P])
    e = np.array([D.expect(lambda y: 1 / y) for D in P])
    scale = sum(X.L(D, "MAPE", D.mu) for D in P)
    obj = lambda x: sum(X.L(D, "MAPE", D.mu * xi) for D, xi in zip(P, x)) / scale
    jac = lambda x: np.array([X.dL(D, "MAPE", D.mu * xi) * D.mu for D, xi in zip(P, x)]) / scale
    pb = lambda x: float(np.mean(x * mus * e - 1))
    cons = ([{"type": "eq", "fun": pb}] if delta == 0 else
            [{"type": "ineq", "fun": lambda x: delta - pb(x)}, {"type": "ineq", "fun": lambda x: delta + pb(x)}])
    best = None
    for start in (1.0, 0.8, 0.6):
        r = optimize.minimize(obj, np.full(len(P), start), jac=jac, constraints=cons, method="SLSQP",
                              bounds=[(0.02, 3.0)] * len(P), options={"ftol": 1e-15, "maxiter": 1000})
        if best is None or r.fun < best.fun:
            best = r
    return best.x * mus, pb(best.x), bool(best.success)


def fig5():
    P = [lognormal(0.5), gamma(0.75, 200.0), invgauss(0.5, 50.0)]
    names = ["lognormal c=0.5, μ=100", "gamma c=0.75, μ=200", "inverse Gaussian c=0.5, μ=50"]
    deltas = np.round(np.linspace(0, 0.2, 11), 3)
    lev = {k: [] for k in ("MAE", "MAPE", "MAPE pred", "pct")}
    for de in deltas:
        f, _, _ = X.solve_path(P, "MAE", de)
        lev["MAE"].append([D.cdf(x) for D, x in zip(P, f)])
        f, _, _ = X.solve_path(P, "MAPE", de)
        kap = -np.array([X.dL(D, "MAPE", x) for D, x in zip(P, f)])
        e = np.array([D.expect(lambda y: 1 / y) for D in P])
        lev["MAPE"].append([G_level(D, x) for D, x in zip(P, f)])
        lev["MAPE pred"].append(list(0.5 * (1 - kap.mean() / e)))
        put("path, bias constraint, MAPE: spread of L'_t over periods", kap.max() - kap.min(), figure="q1_fig5_paths",
            delta=float(de))
        f, _, _ = solve_pct_path(P, de)
        lev["pct"].append([G_level(D, x) for D, x in zip(P, f)])
    for k in lev:
        lev[k] = np.array(lev[k])
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.6))
    panels = [(axes[0], "MAE", None, "MAE, average bias constrained (H14):\nF_t(f_t), one common level (the three coincide)"),
              (axes[1], "MAPE", "MAPE pred", "MAPE, average bias constrained (H14):\nG_t(f_t) = ½(1 − κ/E[1/y_t]), differing"),
              (axes[2], "pct", None, "MAPE, average percentage bias constrained (H17):\nG_t(f_t), one common level (the three coincide)")]
    for ax, k, kp, title in panels:
        for t in range(3):
            ax.plot(deltas, lev[k][:, t], "o", color=SLOT[t], ms=3.6, mfc="none", mew=0.9, label=names[t])
            if kp:
                ax.plot(deltas, lev[kp][:, t], color=SLOT[t], lw=1.0)
            else:
                ax.plot(deltas, lev[k][:, t], color=SLOT[t], lw=0.8, alpha=0.6)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("tolerance δ")
        spread = np.max(lev[k].max(axis=1) - lev[k].min(axis=1))
        put(f"largest spread of the levels over periods ({k})", spread, figure="q1_fig5_paths")
        if kp:
            put("largest |level - 1/2 (1 - kappa / E[1/y_t])|", np.max(np.abs(lev[k] - lev[kp])), figure="q1_fig5_paths")
    axes[0].set_ylabel("level of each period's forecast")
    axes[0].legend(fontsize=7.5)
    fig.suptitle("Q1 figure 5. A forecast path of three periods: the level of each period's constrained target "
                 "(markers computed; line in the middle panel: the claimed level)", fontsize=10)
    fig.tight_layout()
    save(fig, "q1_fig5_paths")


# ------------------------------------------------------------------ figure 6: penalised paths (H15, H18, H37)
MIX = [(0.55, 0.9, 1.1), (0.45, 9.0, 11.0)]  # the mixture of Result 1.5 (regularisation.py)
MIX_MU = sum(w * (a + b) / 2 for w, a, b in MIX)


def smape_mix(f):
    tot = 0.0
    for w, a, b in MIX:
        pts = [f] if a < f < b else None
        tot += w * integrate.quad(lambda y: abs(y - f) / (y + f), a, b, points=pts, limit=200)[0] / (b - a)
    return tot


TABLES = {}


def pen_path(Lf, mu, lams, kind, delta=0.0, key=None):
    """R(f_lambda) along the path: the measure tabulated once on (0.05 mu, 2.5 mu), the penalised minimiser taken on
    that table and refined between its neighbours with the measure itself."""
    if key not in TABLES:
        xs = np.linspace(0.05 * mu, 2.5 * mu, 1201)
        TABLES[key] = (xs, np.array([Lf(x) for x in xs]))
    xs, Ls = TABLES[key]
    pen = (lambda x, lam: lam * np.abs(x - mu) / mu) if kind == "L1" else \
        (lambda x, lam: lam * np.maximum(0.0, np.abs(x - mu) / mu - delta))
    out = []
    for lam in lams:
        v = Ls + pen(xs, lam)
        i = int(np.argmin(v))
        f = xs[i]
        lo, hi = xs[max(i - 1, 0)], xs[min(i + 1, len(xs) - 1)]
        r = optimize.minimize_scalar(lambda x: Lf(x) + pen(x, lam), bounds=(lo, hi), method="bounded",
                                     options={"xatol": 1e-10 * mu})
        if r.fun < v[i]:
            f = r.x
        out.append(abs(f - mu) / mu)
    return np.array(out)


def fig6():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    # (a) MAE and MAPE on lognormal: the L1 path reaches every tolerance, and the mean at lambda = mu |L'(mu)|
    D = lognormal(0.75)
    ax = axes[0]
    r = np.linspace(0.02, 1.2, 40)
    for j, M in ((1, "MAE"), (2, "MAPE")):
        Lf = lambda x, M=M: X.L(D, M, x)
        thr = D.mu * abs(X.dL(D, M, D.mu))
        R = pen_path(Lf, D.mu, r * thr, "L1", key=M)
        m = target(D, M)
        ax.plot(r, R / (abs(m - D.mu) / D.mu), "o-", color=SLOT[j], ms=3, lw=1.0, mfc="none",
                label=f"{M}: target at R = {abs(m - D.mu) / D.mu:.3f}")
        put(f"{M} L1 path: R at lambda = 1.01 mu|L'(mu)|", pen_path(Lf, D.mu, [1.01 * thr], "L1", key=M)[0],
            figure="q1_fig6_l1_path")
        put(f"{M} L1 path: largest step in R between neighbouring weights, over R of the target",
            np.max(np.abs(np.diff(R))) / (abs(m - D.mu) / D.mu), figure="q1_fig6_l1_path")
    ax.axvline(1.0, color=TEXT2, ls=":", lw=0.9)
    ax.text(1.0, 0.95, " λ = μ|L′(μ)|", fontsize=7.5, color=TEXT2, va="top")
    ax.axhline(1.0, color=TEXT2, ls="--", lw=0.8)
    ax.set_title("MAE and MAPE, lognormal c=0.75 (H15): the L1 path passes every δ\nbetween the target (dashed) and the mean", fontsize=9)
    ax.set_xlabel("weight λ / μ|L′(μ)|")
    ax.set_ylabel("R(f_λ) / R(target), R(f) = |f − μ|/μ")
    ax.legend(fontsize=7.5, loc="lower left")
    # (b) sMAPE on the mixture of Result 1.5: the L1 path jumps over a band of tolerances (H18); the dead-zone penalty
    # reaches a tolerance inside that band above lambda-bar (H37)
    mu = MIX_MU
    lams = np.geomspace(1e-3, 3, 70)
    R1 = pen_path(smape_mix, mu, lams, "L1", key="mix")
    jump = int(np.argmax(np.abs(np.diff(R1))))
    lo_R, hi_R = sorted((R1[jump], R1[jump + 1]))
    delta = 0.5 * (lo_R + hi_R)
    fstar = X.minimise_on_fn(smape_mix, mu * (1 - delta), mu * (1 + delta), mu, n=200)[0]
    eta = mu * (1 - delta) / 2
    g0 = mu * (1 - delta) - eta
    lam_bar = mu * max(2.0 / g0, smape_mix(fstar) / eta)
    Rd = pen_path(smape_mix, mu, lams * lam_bar / lams[-1] * 10, "dead", delta, key="mix")
    ax = axes[1]
    ax.axhspan(lo_R, hi_R, color=SLOT[3], alpha=0.08, lw=0, label="R never on the L1 path")
    ax.plot(lams, R1, "o-", color=SLOT[3], ms=3, lw=1.0, mfc="none", label="L1 penalty")
    ax.plot(lams * lam_bar / lams[-1] * 10, Rd, "s-", color=SLOT[7], ms=2.6, lw=0.8, mfc="none",
            label=f"dead-zone penalty, δ = {delta:.3f}")
    ax.axhline(abs(fstar - mu) / mu, color=TEXT2, ls="--", lw=0.8)
    ax.axvline(lam_bar, color=TEXT2, ls=":", lw=0.9)
    ax.text(lam_bar, 0.05, r" $\bar\lambda$", fontsize=9, color=TEXT2)
    ax.set_xscale("log")
    ax.set_xlabel("weight λ")
    ax.set_title("sMAPE, mixture of Result 1.5 (H18, H37): the L1 path jumps\nfrom the target to the mean; the dead-zone path stops at δ (dashed)", fontsize=9)
    ax.legend(fontsize=7.5, loc="upper right")
    put("sMAPE L1 path: band of R skipped, lower", lo_R, figure="q1_fig6_l1_path")
    put("sMAPE L1 path: band of R skipped, upper", hi_R, figure="q1_fig6_l1_path")
    put("sMAPE: R of the constrained target at delta in the band", abs(fstar - mu) / mu, figure="q1_fig6_l1_path",
        delta=float(delta))
    above = Rd[lams * lam_bar / lams[-1] * 10 > lam_bar]
    put("sMAPE dead-zone path above lambda-bar: largest |R - R(f*)|", np.max(np.abs(above - abs(fstar - mu) / mu)),
        figure="q1_fig6_l1_path", delta=float(delta))
    fig.suptitle("Q1 figure 6. Penalised paths on the distribution: absolute relative bias of the minimiser against "
                 "the weight", fontsize=10)
    fig.tight_layout()
    save(fig, "q1_fig6_l1_path")


# ------------------------------------------------------------------ figure 7: samples (H19, H33)
def sample_measure(ys, M, f):
    e = ys[None, :] - f[:, None]
    if M == "RMSE":
        return np.sqrt(np.mean(e ** 2, axis=1))
    if M == "MAE":
        return np.mean(np.abs(e), axis=1)
    return np.mean(np.abs(e) / np.abs(ys)[None, :], axis=1)


def mape_on_grid(ys_sorted, W, S, grid):
    """n times the sample MAPE at each grid point, from prefix sums of w = 1/|y| and w y over the sorted actuals."""
    k = np.searchsorted(ys_sorted, grid, side="left")
    Wl, Sl = W[k], S[k]
    return grid * Wl - Sl + (S[-1] - Sl) - grid * (W[-1] - Wl)


def fig7(seed=20261216):
    rng = np.random.default_rng(seed)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.7))
    # (a) H19: on one sample, the grid-selected forecast against the sample minimiser moved into the interval
    D = lognormal(0.75)
    ys = D.dist.rvs(size=100, random_state=rng)
    yb = ys.mean()
    h = 0.007 * yb
    grid = np.arange(h, 3 * yb, h)
    deltas = np.linspace(0.01, 0.6, 40)
    ax = axes[0]
    for j, M in enumerate(("RMSE", "MAE", "MAPE")):
        vals = sample_measure(ys, M, grid)
        xs = np.linspace(0.02 * yb, 3 * yb, 6001)
        vx = sample_measure(ys, M, xs)
        i = int(np.argmin(vx))
        r = optimize.minimize_scalar(lambda x: sample_measure(ys, M, np.array([x]))[0],
                                     bounds=(xs[max(i - 1, 0)], xs[min(i + 1, len(xs) - 1)]), method="bounded",
                                     options={"xatol": 1e-9 * yb})
        m = r.x
        sel, clamp = [], []
        for de in deltas:
            inI = (grid >= yb * (1 - de)) & (grid <= yb * (1 + de))
            g = grid[inI]
            sel.append(g[int(np.argmin(vals[inI]))])
            clamp.append(min(max(m, yb * (1 - de)), yb * (1 + de)))
        sel, clamp = np.array(sel), np.array(clamp)
        ax.plot(deltas, clamp / yb - 1, color=SLOT[j], lw=1.2, label=f"{M}: minimiser moved into I")
        ax.plot(deltas, sel / yb - 1, "o", color=SLOT[j], ms=3, mfc="none", mew=0.9, label=f"{M}: selected on the grid")
        put("largest |selected - clamped minimiser| / grid spacing", np.max(np.abs(sel - clamp)) / h,
            figure="q1_fig7_samples", measure=M)
    ax.set_xlabel("tolerance δ")
    ax.set_ylabel("relative bias against the sample mean, f/ȳ − 1")
    ax.set_title(f"H19: 100 actuals, lognormal c=0.75, grid spacing {h / yb:.3f}·ȳ", fontsize=9)
    ax.legend(fontsize=6.8, ncol=1)
    # (b) H33: share of samples where MAPE selects the smallest grid point in I
    delta, hrel, reps = 0.25, 1e-3, 400
    ns = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000]
    cases = [(normal(0.5), "normal c=0.5 (E[1/|y|] = ∞)"), (laplace(0.5), "Laplace c=0.5 (∞)"),
             (gamma(1.5), "gamma c=1.5 (∞)"), (uniform(0.3), "uniform c=0.3 (finite)")]
    ax = axes[1]
    for j, (D, lab) in enumerate(cases):
        shares = []
        for n in ns:
            hit = 0
            for _ in range(reps):
                y = D.dist.rvs(size=n, random_state=rng)
                y = np.sort(y)
                w = 1 / np.abs(y)
                W = np.concatenate([[0.0], np.cumsum(w)])
                S = np.concatenate([[0.0], np.cumsum(w * y)])
                yb = y.mean()
                h = hrel * MU
                g0 = math.ceil(yb * (1 - delta) / h) * h
                g = np.arange(g0, yb * (1 + delta) + 1e-12, h)
                hit += int(np.argmin(mape_on_grid(y, W, S, g)) == 0)
            shares.append(hit / reps)
            put("share of samples where MAPE selects the smallest grid point in I", hit / reps,
                figure="q1_fig7_samples", setting=D.name, n=n, delta=delta, reps=reps)
        ax.plot(ns, shares, "o-", color=SLOT[j + 3], ms=3.4, lw=1.0, mfc="none", label=lab)
    ax.set_xscale("log")
    ax.set_ylim(-0.03, 1.03)
    ax.set_xlabel("number of actuals n")
    ax.set_ylabel("share of samples at the lower end")
    ax.set_title(f"H33: MAPE, δ = {delta}, grid spacing 0.001·μ, {reps} samples per n", fontsize=9)
    ax.legend(fontsize=7.5)
    fig.suptitle("Q1 figure 7. The bias-first workflow on samples of actuals", fontsize=10)
    fig.tight_layout()
    save(fig, "q1_fig7_samples")


# ------------------------------------------------------------------ figure 8: weighted quantiles on paths (H16)
def fig8():
    P = [lognormal(0.5), gamma(0.75, 200.0), invgauss(0.5, 50.0)]
    names = ["lognormal c=0.5, μ=100", "gamma c=0.75, μ=200", "inverse Gaussian c=0.5, μ=50"]
    deltas = np.round(np.linspace(0, 0.2, 11), 3)
    panels = [("sMAPE", "sMAPE"), ("msMAPE nu=40.0", "msMAPE, ν = 40")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    for ax, (M, lab) in zip(axes, panels):
        Q, pred = [], []
        for de in deltas:
            f, _, _ = X.solve_path(P, M, de)
            kappa = float(np.mean([-X.dL(D, M, x) for D, x in zip(P, f)]))
            A = np.array([D.expect(lambda y, x=x: X.weight(M, y, x), X.cuts(M, x)) for D, x in zip(P, f)])
            Qt = np.array([D.expect(lambda y, x=x: X.weight(M, y, x) * (y <= x), X.cuts(M, x)) for D, x in zip(P, f)]) / A
            Q.append(Qt)
            pred.append(0.5 * (1 - kappa / A))
        Q, pred = np.array(Q), np.array(pred)
        for t in range(3):
            ax.plot(deltas, pred[:, t], color=SLOT[t], lw=1.0)
            ax.plot(deltas, Q[:, t], "o", color=SLOT[t], ms=3.6, mfc="none", mew=0.9, label=names[t])
        put("path: largest |Q_t(f_t) - 1/2 (1 - kappa / E[a_M(y_t, f_t)])|", np.max(np.abs(Q - pred)),
            figure="q1_fig8_path_quantiles", measure=M)
        ax.set_title(f"{lab}, average bias constrained (H16)", fontsize=9)
        ax.set_xlabel("tolerance δ")
    axes[0].set_ylabel("level Q_t(f_t) of each period's forecast")
    axes[0].legend(fontsize=7.5)
    fig.suptitle("Q1 figure 8. A forecast path of three periods: each period's forecast is a weighted quantile at "
                 "½(1 − κ/E[a_M]) with one κ\n(markers computed, lines the claimed level; MAE and MAPE in figure 5)",
                 fontsize=10)
    fig.tight_layout()
    save(fig, "q1_fig8_path_quantiles")


FIGS = {"1": fig1, "2": fig2, "3": fig3, "4": fig4, "5": fig5, "6": fig6, "7": fig7, "8": fig8}


def main():
    which = sys.argv[1:] or sorted(FIGS)
    for k in which:
        print(f"--- figure {k}", flush=True)
        FIGS[k]()
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(results, fh)


if __name__ == "__main__":
    sys.exit(main())
