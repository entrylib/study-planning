"""Numerical checks of the Tikhonov forms of the bias constraint (proofs.md, Results 1.2 to 1.5).

For each example, the constrained target f* minimises the expected measure over
[mu(1-delta), mu(1+delta)]. For a penalty P and weights lambda on a grid, the script reports
the weights for which f* is the global minimiser of L(f) + lambda * P(f) over f > 0:
  L1     P = |f - mu|/mu                 (the Lagrangian penalty, Result 1.2)
  ridge  P = ((f - mu)/mu)^2             (Result 1.3)
  dead   P = max(0, |f - mu|/mu - delta) (the dead-zone penalty, Result 1.4)
and, for the dead-zone penalty, the smallest weight that gives f* over the grid (computed exactly, not
scanned) and the bound lambda_bar of Result 1.4.
Examples: MAE and MAPE on lognormal actuals (convex), sMAPE on the mixture of Result 1.5
(not convex), and delta = 0 for sMAPE (the dead-zone penalty is then the L1 penalty).
"""
import numpy as np
from scipy.integrate import quad
from scipy.stats import norm


def lognormal(mu, c):
    s2 = np.log(1 + c * c)
    return np.log(mu) - s2 / 2, np.sqrt(s2)


def mae_lognormal(f, m, s):
    mu = np.exp(m + s * s / 2)
    d = (np.log(f) - m) / s
    below = f * norm.cdf(d) - mu * norm.cdf(d - s)  # E[(f - y)+]
    return 2 * below - (f - mu)


def mape_lognormal(f, m, s):
    inv = np.exp(-m + s * s / 2)  # E[1/y]
    d = (np.log(f) - m) / s
    below = f * inv * norm.cdf(d + s) - norm.cdf(d)  # E[(f - y)+ / y]
    return 2 * below - (f * inv - 1)


MIX = [(0.55, 0.9, 1.1), (0.45, 9.0, 11.0)]


def smape_mix(f):
    tot = 0.0
    for w, a, b in MIX:
        pts = [f] if a < f < b else None
        tot += w * quad(lambda y: abs(y - f) / (y + f), a, b, points=pts)[0] / (b - a)
    return tot


def scan(name, fun, grid, mu, delta, lams):
    """f* and, for each penalty, the weights that make f* the global minimiser over the grid."""
    lo, hi = mu * (1 - delta), mu * (1 + delta)
    # Points very close to the ends of the interval, outside it, so that the smallest dead-zone weight is the
    # supremum over all forecasts, not over the grid only (for a convex measure it is mu |L'(f*)|).
    near = mu * 10.0 ** -np.arange(3, 8)
    fs = np.unique(np.round(np.concatenate([grid, [lo, mu, hi], lo - near, hi + near]), 12))
    lo, hi = fs[np.argmin(np.abs(fs - lo))], fs[np.argmin(np.abs(fs - hi))]  # the ends as they stand in the grid
    Ls = np.array([fun(f) for f in fs])
    inA = (fs >= lo) & (fs <= hi)
    i = int(np.argmin(np.where(inA, Ls, np.inf)))
    fstar, Lstar = fs[i], Ls[i]
    tol = 1e-9 + np.max(np.diff(grid))  # one step of the grid
    dist = np.abs(fs - mu) / mu
    print(f"{name}: mu = {mu:.4f}, delta = {delta}, f* = {fstar:.4f}, relative bias {(fstar - mu) / mu:+.4f}, "
          f"L(f*) = {Lstar:.4f}, unconstrained minimiser {fs[np.argmin(Ls)]:.4f}")

    def gives_fstar(P, lam):
        return abs(fs[np.argmin(Ls + lam * P)] - fstar) <= tol

    if delta > 0 and abs(fstar - mu) > 1e-12:
        # f* is not a kink of L1 or ridge, so exactly one weight makes it stationary.
        h = 1e-4 * mu
        slope = (fun(fstar + h) - fun(fstar - h)) / (2 * h)
        for pen, P, lam in [("L1", dist, mu * abs(slope)),
                            ("ridge", dist ** 2, mu * mu * abs(slope) / (2 * abs(fstar - mu)))]:
            g = fs[np.argmin(Ls + lam * P)]
            print(f"  {pen:5s}: the one weight with f* stationary is {lam:.4f}; "
                  f"global minimiser there {g:.4f} -> {'f*' if abs(g - fstar) <= tol else 'NOT f*'}")
    # Dead-zone penalty: f* is a global minimiser over the grid exactly when
    # lambda * (R(f) - delta) >= L(f*) - L(f) at every grid point f outside the interval.
    out = (fs < lo) | (fs > hi)
    thr = max(0.0, float(np.max((Lstar - Ls[out]) / (dist[out] - delta))))
    above = all(gives_fstar(np.maximum(dist - delta, 0), lam) for lam in lams if lam > thr * (1 + 1e-9))
    print(f"  dead : smallest weight giving f*: {thr:.4f}; every weight in the scan above it "
          f"(up to {lams[-1]}) gives f*: {above}")
    return fs, Ls, fstar, Lstar


def lipschitz_bound(fs, Ls, mu, delta, eta, Lstar, K_doc):
    """lambda_bar = mu * max(K, L(f*)/eta) of Result 1.4, with K the largest slope of the computed measure on
    J = [mu(1-delta)-eta, mu(1+delta)+eta], and with K the Lipschitz constant the document states."""
    J = (fs >= mu * (1 - delta) - eta) & (fs <= mu * (1 + delta) + eta)
    K = np.max(np.abs(np.diff(Ls[J]) / np.diff(fs[J])))
    return mu * max(K, Lstar / eta), K, mu * max(K_doc, Lstar / eta)


if __name__ == "__main__":
    eta_note = "eta = mu(1-delta)/2"
    # Convex measures: MAE and MAPE on lognormal actuals with mean 100 and CV 0.5.
    mu, c = 100.0, 0.5
    m, s = lognormal(mu, c)
    grid = np.linspace(1, 300, 29901)
    lams = np.round(np.linspace(0, 100, 10001), 6)
    for name, fun in [("MAE, lognormal c = 0.5", lambda f: mae_lognormal(f, m, s)),
                      ("MAPE, lognormal c = 0.5", lambda f: mape_lognormal(f, m, s))]:
        for delta in (0.1, 0.0):
            fs, Ls, fstar, Lstar = scan(name, fun, grid, mu, delta, lams)
            eta = 0.5 * mu * (1 - delta)
            K_doc = 1.0 if name.startswith("MAE") else (1 + c * c) / mu  # MAE: 1; MAPE: E[1/y]
            lam_bar, K, lam_doc = lipschitz_bound(fs, Ls, mu, delta, eta, Lstar, K_doc)
            print(f"  dead-zone bound of Result 1.4 with {eta_note}: largest slope on J {K:.5f}, "
                  f"lambda_bar {lam_bar:.3f}; with the stated constant {K_doc:.5f}, lambda_bar {lam_doc:.3f}")

    # Not convex: sMAPE on y ~ 0.55 U[0.9, 1.1] + 0.45 U[9, 11] (Result 1.5).
    mu = sum(w * (a + b) / 2 for w, a, b in MIX)
    grid = np.linspace(0.01, 20, 8000)
    lams = np.round(np.linspace(0, 5, 5001), 6)
    cache = {}
    fun = lambda f: cache.setdefault(float(f), smape_mix(float(f)))
    for delta in (0.1, 0.0):
        fs, Ls, fstar, Lstar = scan("sMAPE, mixture", fun, grid, mu, delta, lams)
        eta = 0.5 * mu * (1 - delta)
        K_doc = 2 / (mu * (1 - delta) - eta)  # sMAPE: 2/g0
        lam_bar, K, lam_doc = lipschitz_bound(fs, Ls, mu, delta, eta, Lstar, K_doc)
        print(f"  dead-zone bound of Result 1.4 with {eta_note}: largest slope on J {K:.5f}, "
              f"lambda_bar {lam_bar:.3f}; with the stated constant {K_doc:.5f}, lambda_bar {lam_doc:.3f}")
