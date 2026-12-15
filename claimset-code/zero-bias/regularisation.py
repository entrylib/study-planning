"""Numerical checks of the Tikhonov forms of the bias constraint (proofs.md, Results 1.2 to 1.5).

For each example, the constrained target f* minimises the expected measure over
[mu(1-delta), mu(1+delta)]. For a penalty P and weights lambda on a grid, the script reports
the weights for which f* is the global minimiser of L(f) + lambda * P(f) over f > 0:
  L1     P = |f - mu|/mu                 (the Lagrangian penalty, Result 1.2)
  ridge  P = ((f - mu)/mu)^2             (Result 1.3)
  dead   P = max(0, |f - mu|/mu - delta) (the dead-zone penalty, Result 1.4)
and, for the dead-zone penalty, the bound lambda_bar of Result 1.4.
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
    fs = np.unique(np.concatenate([grid, [lo, mu, hi]]))
    Ls = np.array([fun(f) for f in fs])
    inA = (fs >= lo) & (fs <= hi)
    i = int(np.argmin(np.where(inA, Ls, np.inf)))
    fstar, Lstar = fs[i], Ls[i]
    tol = 1e-9 + 2 * np.max(np.diff(fs))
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
    ok = [lam for lam in lams if gives_fstar(np.maximum(dist - delta, 0), lam)]
    if ok:
        allabove = all(gives_fstar(np.maximum(dist - delta, 0), lam) for lam in lams if lam >= ok[0])
        print(f"  dead : smallest weight in the scan giving f*: {ok[0]:.3f}; every larger weight in the scan "
              f"up to {lams[-1]} gives f*: {allabove}")
    else:
        print("  dead : no weight in the scan gives f*")
    return fs, Ls, fstar, Lstar


def lipschitz_bound(fs, Ls, mu, delta, eta, Lstar):
    """lambda_bar = mu * max(K, L(f*)/eta), K the largest slope of L on [mu(1-delta)-eta, mu(1+delta)+eta]."""
    J = (fs >= mu * (1 - delta) - eta) & (fs <= mu * (1 + delta) + eta)
    K = np.max(np.abs(np.diff(Ls[J]) / np.diff(fs[J])))
    return mu * max(K, Lstar / eta), K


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
            lam_bar, K = lipschitz_bound(fs, Ls, mu, delta, eta=0.5 * mu * (1 - delta), Lstar=Lstar)
            print(f"  dead-zone bound of Result 1.4 with {eta_note}: K = {K:.5f}, lambda_bar = {lam_bar:.3f}")

    # Not convex: sMAPE on y ~ 0.55 U[0.9, 1.1] + 0.45 U[9, 11] (Result 1.5).
    mu = sum(w * (a + b) / 2 for w, a, b in MIX)
    grid = np.linspace(0.01, 20, 8000)
    lams = np.round(np.linspace(0, 5, 5001), 6)
    cache = {}
    fun = lambda f: cache.setdefault(float(f), smape_mix(float(f)))
    for delta in (0.1, 0.0):
        fs, Ls, fstar, Lstar = scan("sMAPE, mixture", fun, grid, mu, delta, lams)
        lam_bar, K = lipschitz_bound(fs, Ls, mu, delta, eta=0.5 * mu * (1 - delta), Lstar=Lstar)
        print(f"  dead-zone bound of Result 1.4 with {eta_note}: K = {K:.5f}, lambda_bar = {lam_bar:.3f}")
