"""Exploratory numerical checks of the derivations R1 to R8 and Lemmas A to D (plan PL1 of study zero-bias).

Only the exploration settings (term TM19) are used, never the distributions of the later simulation. Every value is
computed from the distribution itself, by adaptive quadrature (scipy.integrate.quad) split at the forecast, at 0 and at
nu, or by exact sums for counts; nothing is sampled. R9 (a test set) is not checked here: no test set is drawn in this
exploration. msMAPE is analysed with nu = 0.1, 0.5 and 1 on the settings with zero actuals; on the positive settings only
its difference from sMAPE is checked (Lemma D).

Writes results to $CLAIMSET_RESULTS (when set) and a readable table to $CLAIMSET_RUN_DIR/checks.txt.
"""
import json
import math
import os
import sys

import numpy as np
from scipy import integrate, optimize, stats

DELTAS = [0.0, 0.01, 0.025, 0.05, 0.1]
MEASURES = ["RMSE", "MAE", "MAPE", "sMAPE"]
NUS = [0.1, 0.5, 1.0]
MSMAPE = [f"msMAPE nu={nu}" for nu in NUS]


def nu_of(M):
    return float(M.split("=")[1])


# ---------------------------------------------------------------- distributions
class Continuous:
    def __init__(self, name, dist, mape_finite):
        self.name, self.dist, self.mape_finite = name, dist, mape_finite
        self.lo, self.hi = dist.support()
        self.mu = float(dist.mean())
        self.discrete = False
        self.nonneg = self.lo >= 0
        self.zeros = False
        self.symmetric = False

    def expect(self, g, points=()):
        """E[g(y)], split at the given points inside the support."""
        cuts = sorted({p for p in points if self.lo < p < self.hi})
        edges = [self.lo] + cuts + [self.hi]
        total = 0.0
        for a, b in zip(edges[:-1], edges[1:]):
            v, _ = integrate.quad(lambda y: g(y) * self.dist.pdf(y), a, b, limit=400, epsabs=1e-13, epsrel=1e-11)
            total += v
        return total

    def cdf(self, f):
        return float(self.dist.cdf(f))

    def atoms_near(self, f):
        return False


class Mixture(Continuous):
    def __init__(self, name, comps, weights, mape_finite):
        self.name, self.comps, self.weights, self.mape_finite = name, comps, weights, mape_finite
        self.lo, self.hi = -np.inf, np.inf
        self.mu = float(sum(w * c.mean() for c, w in zip(comps, weights)))
        self.discrete = False
        self.nonneg, self.zeros, self.symmetric = False, False, True

        class _D:
            pass

        d = _D()
        d.pdf = lambda y: sum(w * c.pdf(y) for c, w in zip(comps, weights))
        d.cdf = lambda y: sum(w * c.cdf(y) for c, w in zip(comps, weights))
        self.dist = d

    def expect(self, g, points=()):
        total = 0.0
        for c, w in zip(self.comps, self.weights):
            m, s = c.mean(), c.std()
            edges = sorted({-np.inf, np.inf, *[p for p in points], m - 12 * s, m + 12 * s})
            for a, b in zip(edges[:-1], edges[1:]):
                v, _ = integrate.quad(lambda y: g(y) * c.pdf(y), a, b, limit=400, epsabs=1e-13, epsrel=1e-11)
                total += w * v
        return total


class Discrete:
    def __init__(self, name, values, probs):
        self.name = name
        self.values = np.asarray(values, float)
        self.probs = np.asarray(probs, float)
        self.probs = self.probs / self.probs.sum()
        self.mu = float((self.values * self.probs).sum())
        self.mape_finite = bool((self.values > 0).all())
        self.discrete = True
        self.nonneg = bool((self.values >= 0).all())
        self.zeros = bool(((self.values == 0) & (self.probs > 0)).any())
        self.symmetric = False
        self.p = None

    def expect(self, g, points=()):
        return float(sum(p * g(v) for v, p in zip(self.values, self.probs)))

    def cdf(self, f):
        return float(self.probs[self.values <= f].sum())

    def atoms_near(self, f, tol=1e-9):
        return bool(np.any(np.abs(self.values - f) < tol))


def settings():
    out = []
    out.append(Continuous("Weibull shape 1.5", stats.weibull_min(1.5, scale=100), True))
    out.append(Continuous("log-logistic shape 3", stats.fisk(3, scale=100), True))
    s = math.sqrt(3) / math.pi  # standard logistic scaled to variance 1
    for c in (0.3, 1.0):
        D = Continuous(f"logistic c={c}", stats.logistic(loc=100, scale=100 * c * s), False)
        D.symmetric = True
        out.append(D)
    out.append(Mixture("normal mixture 60/140", [stats.norm(60, 10), stats.norm(140, 10)], [0.5, 0.5], False))
    k = np.arange(0, 80)
    for p in (0.3, 0.7):
        vals = np.concatenate([[0.0], 1 + k])
        probs = np.concatenate([[1 - p], p * stats.poisson(3).pmf(k)])
        D = Discrete(f"Bernoulli({p}) x (1+Poisson(3))", vals, probs)
        D.p, D.zvals, D.zprobs, D.zmin = p, 1.0 + k, stats.poisson(3).pmf(k), 1.0
        out.append(D)
    out.append(Discrete("Poisson(4)", k, stats.poisson(4).pmf(k)))
    return out


# ---------------------------------------------------------------- measures
def term(M, y, f):
    if M == "RMSE":
        return (y - f) ** 2
    if M == "MAE":
        return abs(y - f)
    if M == "MAPE":
        return abs(y - f) / abs(y)
    if M.startswith("msMAPE"):
        return abs(f - y) / (f + max(y, nu_of(M)))
    d = abs(y) + abs(f)
    return 0.0 if d == 0 else abs(y - f) / d


def dterm(M, y, f):
    """Derivative in f of the term (Lemma A), for f > 0 and y != f."""
    if M == "RMSE":
        return 2 * (f - y)
    sgn = 1.0 if y < f else (-1.0 if y > f else 0.0)
    if M == "MAE":
        return sgn
    if M == "MAPE":
        return sgn / abs(y)
    if M.startswith("msMAPE"):
        nu = nu_of(M)
        if y < nu:
            return (nu + y) / (f + nu) ** 2 * sgn
        return 2 * y / (y + f) ** 2 * sgn
    if y <= 0:
        return 0.0
    return 2 * y / (y + f) ** 2 * sgn


def cuts(M, f):
    return (f, 0.0, nu_of(M)) if M.startswith("msMAPE") else (f, 0.0)


def L(D, M, f):
    return D.expect(lambda y: term(M, y, f), points=cuts(M, f))


def dL(D, M, f):
    return D.expect(lambda y: dterm(M, y, f), points=cuts(M, f))


def applies(D, M):
    if M.startswith("msMAPE"):
        return D.zeros  # analysed only where it differs from sMAPE (Lemma D)
    return M != "MAPE" or D.mape_finite


# ---------------------------------------------------------------- minimisers
def minimise_on(D, M, a, b, n=161):
    """Global minimiser of L on [a, b]: a grid of n points, then a bounded refinement around the best one."""
    xs = np.linspace(a, b, n)
    vals = np.array([L(D, M, x) for x in xs])
    i = int(np.argmin(vals))
    lo, hi = xs[max(i - 1, 0)], xs[min(i + 1, n - 1)]
    if hi > lo:
        r = optimize.minimize_scalar(lambda x: L(D, M, x), bounds=(lo, hi), method="bounded",
                                     options={"xatol": 1e-10 * D.mu})
        if r.fun < vals[i]:
            return float(r.x), float(r.fun), xs, vals
    return float(xs[i]), float(vals[i]), xs, vals


def local_minima(vals):
    v = np.asarray(vals)
    return int(np.sum((v[1:-1] < v[:-2]) & (v[1:-1] <= v[2:])) + (v[0] < v[1]) + (v[-1] < v[-2]))


# ---------------------------------------------------------------- checks
results = []
lines = []


def put(variable, value, **cond):
    results.append({"variable": variable, "value": float(value), "conditions": cond})


def say(s):
    lines.append(s)
    print(s, flush=True)


def check_one_distribution(D):
    say(f"\n=== {D.name}: mean {D.mu:.6g}")
    out = {}
    for M in MEASURES + MSMAPE:
        if not applies(D, M):
            if not M.startswith("msMAPE"):
                say(f"  {M}: expected value infinite or undefined; skipped")
            continue
        # unconstrained target, on (0.02 mu, 3 mu) (forecasts are positive)
        m, Lm, xs, vals = minimise_on(D, M, 0.02 * D.mu, 3 * D.mu, n=300)
        nmin = local_minima(vals)
        put("target over the mean", m / D.mu, setting=D.name, measure=M)
        put("local minima of the expected measure on (0.02, 3) times the mean", nmin, setting=D.name, measure=M)
        smooth = not D.atoms_near(D.mu)
        d_mu = dL(D, M, D.mu) if smooth else float("nan")
        if smooth:
            h = 1e-5 * D.mu
            fd = (L(D, M, D.mu + h) - L(D, M, D.mu - h)) / (2 * h)
            put("derivative at the mean, Lemma A", d_mu, setting=D.name, measure=M)
            put("derivative at the mean, Lemma A minus finite difference, relative to L(mean)/mean",
                abs(d_mu - fd) / (L(D, M, D.mu) / D.mu), setting=D.name, measure=M)
        say(f"  {M}: target/mean {m / D.mu:.6f}; local minima {nmin}; L'(mean) {d_mu:.6g}")
        # R1 and R2: constrained target for each tolerance
        worst_h1 = 0.0
        for delta in DELTAS:
            a, b = D.mu * (1 - delta), D.mu * (1 + delta)
            if delta == 0:
                fstar, Lstar = D.mu, L(D, M, D.mu)
            else:
                fstar, Lstar, _, _ = minimise_on(D, M, a, b)
            pred = min(max(m, a), b)
            gap = (L(D, M, pred) - Lstar) / max(abs(Lstar), 1e-300)
            worst_h1 = max(worst_h1, abs(gap)) if nmin == 1 else worst_h1
            put("relative bias of the constrained target", (fstar - D.mu) / D.mu, setting=D.name, measure=M, delta=delta)
            put("expected measure at the R1 forecast minus at the constrained target, relative", gap,
                setting=D.name, measure=M, delta=delta)
            say(f"     delta {delta:<6} constrained target rel. bias {(fstar - D.mu) / D.mu:+.6f}; R1 predicts "
                f"{(pred - D.mu) / D.mu:+.6f}; L gap {gap:.2e}")
        # delta_0 of R2: the largest delta for which L' keeps the sign of L'(mean) on the admissible interval
        if smooth and d_mu != 0:
            grid = np.linspace(0, 0.5, 501)[1:]
            d0 = 0.5
            for dd in grid:
                if np.sign(dL(D, M, D.mu * (1 - dd))) != np.sign(d_mu) or np.sign(dL(D, M, D.mu * (1 + dd))) != np.sign(d_mu):
                    d0 = dd - 0.001
                    break
            put("delta_0 of R2 (largest tolerance on a grid of 0.001 for which the sign of L' is constant)", d0,
                setting=D.name, measure=M)
            say(f"     delta_0 of R2: {d0:.3f}")
            # R6: first-order gain, second-order squared-error cost
            if not D.discrete:
                for delta in (0.001, 0.0025, 0.005, 0.01):
                    if delta >= d0:
                        continue
                    f = D.mu * (1 - delta * np.sign(d_mu))
                    rem = (L(D, M, f) - L(D, M, D.mu) + delta * D.mu * abs(d_mu)) / delta**2
                    put("R6 remainder over delta squared", rem, setting=D.name, measure=M, delta=delta)
                    se = L(D, "RMSE", f) - L(D, "RMSE", D.mu)
                    put("R6 squared-error cost minus (delta mu)^2, relative", (se - (delta * D.mu) ** 2) / (delta * D.mu) ** 2,
                        setting=D.name, measure=M, delta=delta)
                say("     R6: remainder / delta^2 = " + ", ".join(
                    f"{r['value']:.4g}" for r in results if r["variable"] == "R6 remainder over delta squared"
                    and r["conditions"]["setting"] == D.name and r["conditions"]["measure"] == M))
        out[M] = dict(m=m, d_mu=d_mu, nmin=nmin)
    return out


def check_paths(Ds):
    """R7: forecast paths. Constrained targets by SLSQP from several starts, then the KKT quantities."""
    say("\n=== R7: forecast paths")
    for name, idx, measures in [
        ("Weibull + log-logistic", [0, 1], ["RMSE", "MAE", "MAPE", "sMAPE"]),
        ("Weibull + log-logistic + logistic c=0.3 + logistic c=1", [0, 1, 2, 3], ["RMSE", "MAE", "sMAPE"]),
        ("Weibull + logistic c=1 + normal mixture", [0, 3, 4], ["RMSE", "MAE", "sMAPE"]),
    ]:
        P = [Ds[i] for i in idx]
        mus = np.array([D.mu for D in P])
        for M in measures:
            for delta in (0.0, 0.05):
                # optimise over x_t = f_t / mu_t (the same problem, better scaled); objective divided by a constant
                scale = sum(L(D, M, D.mu) for D in P)
                obj = lambda x: sum(L(D, M, D.mu * xi) for D, xi in zip(P, x)) / scale
                jac = lambda x: np.array([dL(D, M, D.mu * xi) * D.mu for D, xi in zip(P, x)]) / scale
                rel = lambda x: ((x - 1) * mus).sum() / mus.sum()  # average relative bias of the path
                cons = [{"type": "ineq", "fun": lambda x: delta - rel(x)},
                        {"type": "ineq", "fun": lambda x: delta + rel(x)}]
                if delta == 0:
                    cons = [{"type": "eq", "fun": rel}]
                best = None
                for start in (1.0, 0.8, 1.2):
                    r = optimize.minimize(obj, np.full(len(P), start), jac=jac, constraints=cons, method="SLSQP",
                                          bounds=[(0.02, 3.0)] * len(P), options={"ftol": 1e-15, "maxiter": 1000})
                    if best is None or r.fun < best.fun:
                        best = r
                put("path: optimiser success (1 yes, 0 no)", float(best.success), path=name, measure=M, delta=delta)
                best.x = best.x * mus
                f = best.x
                d = np.array([dL(D, M, x) for D, x in zip(P, f)])
                spread = (d.max() - d.min()) / max(np.abs(d).max(), 1e-12)
                cond = dict(path=name, measure=M, delta=delta)
                put("path: largest relative bias of a period", np.max(np.abs(f - mus) / mus), **cond)
                put("path: average relative bias", (f - mus).sum() / mus.sum(), **cond)
                put("path: spread of L' over periods, relative (R7 predicts 0)", spread, **cond)
                extra = ""
                if M == "MAE":
                    q = np.array([D.cdf(x) for D, x in zip(P, f)])
                    put("path: spread of F_t(f_t) over periods (R7 (b) predicts 0)", q.max() - q.min(), **cond)
                    extra = f"; F_t(f_t) = {np.round(q, 5)}"
                    if delta == 0:
                        qm = np.array([D.cdf(m) for D, m in zip(P, mus)])
                        put("path: spread of F_t(mu_t) over periods", qm.max() - qm.min(), **cond)
                        extra += f"; F_t(mu_t) = {np.round(qm, 5)}"
                if M == "MAPE":
                    lev = np.array([D.expect(lambda y, x=x: (y < x) / y, (x,)) / D.expect(lambda y: 1 / y) for D, x in zip(P, f)])
                    put("path: spread of G_t(f_t) over periods", lev.max() - lev.min(), **cond)
                    extra = f"; G_t(f_t) = {np.round(lev, 5)}"
                say(f"  {name} | {M} | delta {delta}: rel. biases {np.round((f - mus) / mus, 5)}; "
                    f"avg {((f - mus).sum() / mus.sum()):+.2e}; L' {np.round(d, 7)} (spread {spread:.1e}){extra}")


def check_penalised(D):
    """R8 on one distribution: L1 threshold, squared penalty, constrained <-> penalised, pinball identity."""
    say(f"\n=== R8 on {D.name}")
    for M in ("MAE", "MAPE", "sMAPE"):
        if not applies(D, M):
            continue
        d_mu = dL(D, M, D.mu)
        lam_c = D.mu * abs(d_mu)
        put("L1 threshold mu |L'(mu)|", lam_c, setting=D.name, measure=M)
        for fac in (0.9, 0.99, 1.01, 1.1):
            lam = fac * lam_c
            g = lambda f: L(D, M, f) + lam * abs(f - D.mu) / D.mu
            xs = np.linspace(0.5 * D.mu, 1.5 * D.mu, 401)
            i = int(np.argmin([g(x) for x in xs]))
            r = optimize.minimize_scalar(g, bounds=(xs[max(i - 1, 0)], xs[min(i + 1, 400)]), method="bounded",
                                         options={"xatol": 1e-10 * D.mu})
            put("L1 penalised minimiser, relative bias", (r.x - D.mu) / D.mu, setting=D.name, measure=M,
                **{"lambda over threshold": fac})
            say(f"  {M}: lambda = {fac} x threshold -> L1 minimiser rel. bias {(r.x - D.mu) / D.mu:+.2e}")
        for lam in (1.0, 10.0, 100.0):
            lam_abs = lam * lam_c
            g = lambda f: L(D, M, f) + lam_abs * ((f - D.mu) / D.mu) ** 2
            r = optimize.minimize_scalar(g, bounds=(0.5 * D.mu, 1.5 * D.mu), method="bounded", options={"xatol": 1e-12 * D.mu})
            put("squared-penalty minimiser, relative bias", (r.x - D.mu) / D.mu, setting=D.name, measure=M,
                **{"lambda over threshold": lam})
            say(f"  {M}: squared penalty, lambda = {lam} x threshold -> rel. bias {(r.x - D.mu) / D.mu:+.3e}")
        if M in ("MAE", "MAPE"):
            for delta in (0.01, 0.05):
                a = D.mu * (1 - delta)
                fstar, Lstar, _, _ = minimise_on(D, M, a, D.mu * (1 + delta))
                lam_star = D.mu * abs(dL(D, M, fstar))
                g = lambda f: L(D, M, f) + lam_star * abs(f - D.mu) / D.mu
                xs = np.linspace(0.5 * D.mu, 1.5 * D.mu, 401)
                i = int(np.argmin([g(x) for x in xs]))
                r = optimize.minimize_scalar(g, bounds=(xs[max(i - 1, 0)], xs[min(i + 1, 400)]), method="bounded",
                                             options={"xatol": 1e-10 * D.mu})
                gap = (g(fstar) - r.fun) / abs(r.fun)
                put("penalised measure at the constrained target minus its minimum, relative", gap, setting=D.name,
                    measure=M, delta=delta)
                say(f"  {M}: delta {delta}: lambda* = {lam_star:.6g}; penalised(f*) - min = {gap:.2e}")
    rng = np.random.default_rng(10)
    y, f, kap = rng.normal(100, 50, 100000), rng.normal(100, 50, 100000), rng.uniform(-1, 1, 100000)
    q = (1 - kap) / 2
    u = y - f
    lhs = np.abs(u) + kap * (f - y)
    rhs = 2 * u * (q - (u < 0))
    put("pinball identity, largest absolute difference on random pairs", np.max(np.abs(lhs - rhs)))
    say(f"  pinball identity: largest |difference| over 100000 random pairs {np.max(np.abs(lhs - rhs)):.2e}")


def check_directions(D):
    """R4 and R5: signs and closed forms of L'(mean) on symmetric and intermittent settings."""
    if D.symmetric:
        d = dL(D, "sMAPE", D.mu)
        put("R4: sign of sMAPE L'(mean) (predicted -1)", np.sign(d), setting=D.name)
        dm = dL(D, "MAE", D.mu)
        put("R4: MAE L'(mean) (predicted 0)", dm, setting=D.name)
        say(f"  R4 on {D.name}: sMAPE L'(mean) {d:+.4g} (predicted negative); MAE L'(mean) {dm:+.2e} (predicted 0)")
    if getattr(D, "p", None) is not None:
        p, mu = D.p, D.mu
        FZ = float(D.zprobs[D.zvals <= mu].sum())
        mae_formula = 2 * ((1 - p) + p * FZ) - 1
        mae_num = dL(D, "MAE", mu)
        put("R5: MAE L'(mean), formula minus exact sum", mae_formula - mae_num, setting=D.name)
        sm_formula = 2 * p * float(sum(q * z / (z + mu) ** 2 * (float(z < mu) - float(z > mu)) for z, q in zip(D.zvals, D.zprobs)))
        sm_num = dL(D, "sMAPE", mu)
        put("R5: sMAPE L'(mean), formula minus exact sum", sm_formula - sm_num, setting=D.name)
        say(f"  R5 on {D.name}: mean {mu:.4g}; MAE L'(mean) {mae_num:+.6g} (formula {mae_formula:+.6g}); "
            f"sMAPE L'(mean) {sm_num:+.6g} (formula {sm_formula:+.6g})")
        for nu in NUS:
            M = f"msMAPE nu={nu}"
            f_formula = sm_formula + (1 - p) * nu / (mu + nu) ** 2
            f_num = dL(D, M, mu)
            put("R5: msMAPE L'(mean), formula minus exact sum", f_formula - f_num, setting=D.name, nu=nu)
            say(f"     msMAPE nu={nu}: L'(mean) {f_num:+.6g} (formula {f_formula:+.6g})")


def check_lemma_d(D):
    """Lemma D (2) and (3) on settings with actuals >= 0."""
    if not D.nonneg:
        return
    grid = np.linspace(0.3, 2.0, 18) * D.mu
    for nu in NUS:
        M = f"msMAPE nu={nu}"
        pb = D.cdf(nu - 1e-12) if not D.discrete else float(D.probs[D.values < nu].sum())
        worst = max(abs(L(D, M, f) - L(D, "sMAPE", f)) for f in grid)
        put("Lemma D (2): largest |L_nu - L_sMAPE| on a grid of forecasts", worst, setting=D.name, nu=nu)
        put("Lemma D (2): P(y < nu)", pb, setting=D.name, nu=nu)
        line = f"  Lemma D on {D.name}, nu={nu}: max |L_nu - L_sMAPE| {worst:.3e} <= P(y<nu) {pb:.3e}"
        if nu <= D.mu / 3 and not D.atoms_near(D.mu):
            diff = dL(D, M, D.mu) - dL(D, "sMAPE", D.mu)
            put("Lemma D (3): L_nu'(mean) - L_sMAPE'(mean) (predicted >= 0)", diff, setting=D.name, nu=nu)
            line += f"; L_nu'(mean) - L_sMAPE'(mean) {diff:+.3e}"
        say(line)


def weight(M, y, f):
    """a_M(y, f) of R8 (b)."""
    if M == "MAE":
        return 1.0
    if M == "MAPE":
        return 1.0 / abs(y)
    if M.startswith("msMAPE"):
        nu = nu_of(M)
        return (nu + y) / (f + nu) ** 2 if y < nu else 2 * y / (y + f) ** 2
    return 2 * y / (y + f) ** 2 if y > 0 else 0.0


def check_r8_extension(Ds):
    """R8 (b), (c) and (d)."""
    say("\n=== R8 (b): constrained targets are quantiles of the weighted actuals")
    cases = [(Ds[0], ["MAE", "MAPE", "sMAPE"]), (Ds[1], ["MAE", "MAPE", "sMAPE"]),
             (Ds[5], MSMAPE + ["sMAPE"]), (Ds[6], MSMAPE + ["sMAPE"])]
    for D, Ms in cases:
        for M in Ms:
            for delta in (0.01, 0.05):
                fstar, _, _, _ = minimise_on(D, M, D.mu * (1 - delta), D.mu * (1 + delta))
                if D.atoms_near(fstar):
                    continue
                kappa = -dL(D, M, fstar)
                A = D.expect(lambda y: weight(M, y, fstar), cuts(M, fstar))
                Q = D.expect(lambda y: weight(M, y, fstar) * (y <= fstar), cuts(M, fstar)) / A
                pred = 0.5 * (1 - kappa / A)
                put("R8 (b): Q(f*) minus 1/2 (1 - kappa / A(f*))", Q - pred, setting=D.name, measure=M, delta=delta)
                say(f"  {D.name} | {M} | delta {delta}: f*/mean {fstar / D.mu:.5f}; Q(f*) {Q:.6f}; "
                    f"predicted {pred:.6f}; difference {Q - pred:+.1e}")

    say("\n=== R8 (c): MAPE and the percentage pinball loss")
    for D in (Ds[0], Ds[1]):
        Einv = D.expect(lambda y: 1 / y)
        for delta in (0.01, 0.05):
            fstar, _, _, _ = minimise_on(D, "MAPE", D.mu * (1 - delta), D.mu * (1 + delta))
            q = D.expect(lambda y: (y <= fstar) / y, (fstar,)) / Einv
            pp = lambda f: D.expect(lambda y: (y - f) * (q - (y < f)) / y, (f,))
            r = optimize.minimize_scalar(pp, bounds=(0.3 * D.mu, 1.5 * D.mu), method="bounded",
                                         options={"xatol": 1e-10 * D.mu})
            put("R8 (c): percentage pinball minimiser minus the MAPE constrained target, relative to the mean",
                (r.x - fstar) / D.mu, setting=D.name, delta=delta, q=q)
            say(f"  {D.name} | delta {delta}: q = G(f*) {q:.5f}; percentage pinball minimiser / mean {r.x / D.mu:.6f}; "
                f"f*/mean {fstar / D.mu:.6f}")

    say("\n=== R8 (c): MAPE paths under a percentage-bias constraint (Weibull + log-logistic)")
    P = [Ds[0], Ds[1]]
    mus = np.array([D.mu for D in P])
    Einv = np.array([D.expect(lambda y: 1 / y) for D in P])
    for delta in (0.0, 0.05):
        scale = sum(L(D, "MAPE", D.mu) for D in P)
        obj = lambda x: sum(L(D, "MAPE", D.mu * xi) for D, xi in zip(P, x)) / scale
        jac = lambda x: np.array([dL(D, "MAPE", D.mu * xi) * D.mu for D, xi in zip(P, x)]) / scale
        pbias = lambda x: float(np.mean(x * mus * Einv - 1))  # average percentage bias of the path
        cons = ([{"type": "eq", "fun": pbias}] if delta == 0 else
                [{"type": "ineq", "fun": lambda x: delta - pbias(x)}, {"type": "ineq", "fun": lambda x: delta + pbias(x)}])
        best = None
        for start in (1.0, 0.8, 0.6):
            r = optimize.minimize(obj, np.full(2, start), jac=jac, constraints=cons, method="SLSQP",
                                  bounds=[(0.02, 3.0)] * 2, options={"ftol": 1e-15, "maxiter": 1000})
            if best is None or r.fun < best.fun:
                best = r
        f = best.x * mus
        lev = np.array([D.expect(lambda y, x=x: (y < x) / y, (x,)) / e for D, x, e in zip(P, f, Einv)])
        cond = dict(path="Weibull + log-logistic", measure="MAPE", delta=delta, constraint="percentage bias")
        put("R8 (c): spread of G_t(f_t) over periods under a percentage-bias constraint (predicted 0)", lev.max() - lev.min(), **cond)
        put("R8 (c): average percentage bias of the path", pbias(best.x), **cond)
        put("R8 (c): largest relative bias of a period", np.max(np.abs(f - mus) / mus), **cond)
        say(f"  delta {delta}: rel. biases {np.round((f - mus) / mus, 5)}; G_t(f_t) = {np.round(lev, 6)}; "
            f"average percentage bias {pbias(best.x):+.2e}; success {best.success}")

    say("\n=== R8 (d): is the constrained target the global minimiser of the L1 penalised measure?")
    for D, M in [(Ds[4], "sMAPE"), (Ds[0], "sMAPE"), (Ds[1], "sMAPE")] + [(Ds[5], m) for m in MSMAPE] + [(Ds[6], m) for m in MSMAPE]:
        for delta in (0.01, 0.05):
            fstar, _, _, _ = minimise_on(D, M, D.mu * (1 - delta), D.mu * (1 + delta))
            if D.atoms_near(fstar):
                continue
            lam = D.mu * abs(dL(D, M, fstar))
            g = lambda f: L(D, M, f) + lam * abs(f - D.mu) / D.mu
            fmin, gmin, _, _ = (lambda r: r)(minimise_on_fn(g, 0.02 * D.mu, 3 * D.mu, D.mu))
            gap = (g(fstar) - gmin) / abs(gmin)
            put("R8 (d): L1 penalised measure at f* minus its global minimum, relative", gap, setting=D.name, measure=M,
                delta=delta)
            put("R8 (d): global minimiser of the L1 penalised measure over the mean", fmin / D.mu, setting=D.name,
                measure=M, delta=delta)
            say(f"  {D.name} | {M} | delta {delta}: f*/mean {fstar / D.mu:.4f}; lambda* {lam:.4g}; "
                f"penalised minimiser/mean {fmin / D.mu:.4f}; gap {gap:+.2e}")


def minimise_on_fn(g, a, b, mu, n=300):
    xs = np.linspace(a, b, n)
    vals = np.array([g(x) for x in xs])
    i = int(np.argmin(vals))
    lo, hi = xs[max(i - 1, 0)], xs[min(i + 1, n - 1)]
    r = optimize.minimize_scalar(g, bounds=(lo, hi), method="bounded", options={"xatol": 1e-10 * mu})
    if r.fun < vals[i]:
        return float(r.x), float(r.fun), xs, vals
    return float(xs[i]), float(vals[i]), xs, vals


def solve_path(P, M, delta):
    """Constrained target path under a bias constraint, by SLSQP over x_t = f_t / mu_t from several starts."""
    mus = np.array([D.mu for D in P])
    scale = sum(L(D, M, D.mu) for D in P)
    obj = lambda x: sum(L(D, M, D.mu * xi) for D, xi in zip(P, x)) / scale
    jac = lambda x: np.array([dL(D, M, D.mu * xi) * D.mu for D, xi in zip(P, x)]) / scale
    rel = lambda x: ((x - 1) * mus).sum() / mus.sum()
    cons = ([{"type": "eq", "fun": rel}] if delta == 0 else
            [{"type": "ineq", "fun": lambda x: delta - rel(x)}, {"type": "ineq", "fun": lambda x: delta + rel(x)}])
    best = None
    for start in (1.0, 0.8, 1.2, 0.5):
        r = optimize.minimize(obj, np.full(len(P), start), jac=jac, constraints=cons, method="SLSQP",
                              bounds=[(0.02, 3.0)] * len(P), options={"ftol": 1e-15, "maxiter": 1000})
        if best is None or r.fun < best.fun:
            best = r
    return best.x * mus, rel(best.x), bool(best.success)


def check_revision2(Ds):
    """Checks added with revision 2 of proofs.md: R7 (c) with kappa = 0, and R8 (b) on paths."""
    P = [Ds[0], Ds[1]]
    name = "Weibull + log-logistic"
    say("\n=== R7 (c): MAPE path when the path of targets is feasible (kappa = 0)")
    targets = np.array([minimise_on(D, "MAPE", 0.02 * D.mu, 3 * D.mu, n=300)[0] for D in P])
    mus = np.array([D.mu for D in P])
    need = abs((targets - mus).sum()) / mus.sum()
    put("R7 (c): smallest tolerance at which the path of MAPE targets is feasible", need, path=name)
    for delta in (round(need + 0.02, 3), 0.8):
        f, rel, ok = solve_path(P, "MAPE", delta)
        lev = np.array([D.expect(lambda y, x=x: (y < x) / y, (x,)) / D.expect(lambda y: 1 / y) for D, x in zip(P, f)])
        d = np.array([dL(D, "MAPE", x) for D, x in zip(P, f)])
        cond = dict(path=name, measure="MAPE", delta=delta)
        put("R7 (c): largest |G_t(f_t) - 1/2| (predicted 0 when kappa = 0)", np.max(np.abs(lev - 0.5)), **cond)
        put("R7 (c): largest |f_t / target_t - 1|", np.max(np.abs(f / targets - 1)), **cond)
        put("R7 (c): largest |L'_t(f_t)| (kappa)", np.max(np.abs(d)), **cond)
        put("path: optimiser success (1 yes, 0 no)", float(ok), **cond)
        say(f"  delta {delta}: f/target {np.round(f / targets, 6)}; G_t(f_t) {np.round(lev, 6)}; L' {d}; "
            f"average relative bias {rel:+.4f} (needed {need:.4f}); success {ok}")

    say("\n=== R8 (b) on paths: Q_t(f_t) = 1/2 (1 - kappa / A_t(f_t)) with one kappa")
    for M in ("MAE", "MAPE", "sMAPE"):
        for delta in (0.0, 0.05):
            f, rel, ok = solve_path(P, M, delta)
            kap = -np.array([dL(D, M, x) for D, x in zip(P, f)])
            kappa = float(kap.mean())
            A = np.array([D.expect(lambda y, x=x: weight(M, y, x), cuts(M, x)) for D, x in zip(P, f)])
            Q = np.array([D.expect(lambda y, x=x: weight(M, y, x) * (y <= x), cuts(M, x)) for D, x in zip(P, f)]) / A
            pred = 0.5 * (1 - kappa / A)
            cond = dict(path=name, measure=M, delta=delta)
            put("R8 (b) paths: largest |Q_t(f_t) - 1/2 (1 - kappa / A_t)| with the common kappa", np.max(np.abs(Q - pred)), **cond)
            put("R8 (b) paths: spread of the levels Q_t(f_t) over periods", Q.max() - Q.min(), **cond)
            put("path: optimiser success (1 yes, 0 no)", float(ok), **cond)
            say(f"  {M} | delta {delta}: kappa {kappa:+.6g} (per period {np.round(kap, 8)}); Q_t {np.round(Q, 6)}; "
                f"predicted {np.round(pred, 6)}; success {ok}")


def main():
    Ds = settings()
    if "--paths-only" in sys.argv:
        check_paths(Ds)
        return write_out()
    if "--rev2-only" in sys.argv:
        check_revision2(Ds)
        return write_out()
    if "--r8-only" in sys.argv:
        check_r8_extension(Ds)
        return write_out()
    for D in Ds:
        check_one_distribution(D)
        check_directions(D)
        check_lemma_d(D)
    check_paths(Ds)
    check_penalised(Ds[0])
    check_penalised(Ds[1])
    check_r8_extension(Ds)
    check_revision2(Ds)
    return write_out()


def write_out():
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(results, fh)
    rd = os.environ.get("CLAIMSET_RUN_DIR")
    if rd:
        with open(os.path.join(rd, "checks.txt"), "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    sys.exit(main())
