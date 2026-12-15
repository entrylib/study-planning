"""Numerical checks of the weighted-quantile results (proofs.md, Results 2.4 and 2.6).

MAPE (Result 2.4), lognormal actuals with mean 100 and CV 0.5: G, the distribution of the actuals weighted by 1/y, is
lognormal with log-mean m - s^2. The script compares the forecast each problem selects (by a grid search over the
expected measure) with the quantile of G that the result predicts: under the bias tolerance, and with the L1, squared
and dead-zone penalties.

sMAPE (Result 2.6), y ~ 0.55 U[0.9, 1.1] + 0.45 U[9, 11]: the weights w(y, f) = y/(y + f)^2 depend on the forecast. The
script computes, at the forecast each problem selects, the level Q_f(f) of the forecast among the actuals weighted by
w(., f), and compares it with the level the result predicts; it also shows that a point can meet the condition without
being selected.
"""
import os
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves the script's folder out
from regularisation import lognormal, mape_lognormal, smape_mix, MIX


def mape_part():
    mu, c = 100.0, 0.5
    m, s = lognormal(mu, c)
    Einv = np.exp(-m + s * s / 2)                      # E[1/y]
    G = lambda f: norm.cdf((np.log(f) - m + s * s) / s)
    Ginv = lambda q: np.exp(m - s * s + s * norm.ppf(q))
    grid = np.linspace(1, 300, 299001)
    L = mape_lognormal(grid, m, s)
    R = np.abs(grid - mu) / mu
    print("MAPE, lognormal, mu = 100, c = 0.5; E[1/y] =", round(Einv, 5), "; median of G =", round(Ginv(0.5), 3),
          "; G(mu) =", round(G(mu), 4))

    print(" under the bias tolerance: constrained target, its level G(f*) among the actuals weighted by 1/y, and the")
    print(" multiplier kappa = mu E[1/y] |2 G(f*) - 1|, so that G(f*) = 1/2(1 + kappa/(mu E[1/y])) at the lower end")
    for d in (0.05, 0.1, 0.2, 0.3, 0.4):
        A = (grid >= mu * (1 - d) - 1e-9) & (grid <= mu * (1 + d) + 1e-9)
        f = grid[A][np.argmin(L[A])]
        kappa = mu * Einv * abs(2 * G(f) - 1)
        print(f"  delta {d}: f* = {f:.2f}, G(f*) = {G(f):.4f}, kappa = {kappa:.4f}")

    print(" L1 penalty: selected forecast against the G-quantile at level min(q+, G(mu)), q+ = 1/2(1 + lambda/(mu E[1/y]))")
    for lam in (0.0, 0.2, 0.4659, 0.6, 0.65, 1.0):
        f = grid[np.argmin(L + lam * R)]
        q = 0.5 * (1 + lam / (mu * Einv))
        pred = min(Ginv(min(q, 0.999999)), mu)
        print(f"  lambda {lam}: selected {f:.2f}, predicted {pred:.2f} (level {min(q, G(mu)):.4f})")

    print(" squared penalty: selected forecast against the solution of G(f) = 1/2(1 + 2 lambda (mu - f)/(mu^2 E[1/y]))")
    for lam in (0.5, 2.3294, 10.0, 100.0):
        f = grid[np.argmin(L + lam * R * R)]
        pred = brentq(lambda x: G(x) - 0.5 * (1 + 2 * lam * (mu - x) / (mu * mu * Einv)), 1, mu)
        print(f"  lambda {lam}: selected {f:.2f}, predicted {pred:.2f}, level {G(pred):.4f}")

    print(" dead-zone penalty, delta = 0.4 (the median of G lies inside the band): selected forecast")
    for lam in (0.0, 1.0, 10.0):
        f = grid[np.argmin(L + lam * np.maximum(R - 0.4, 0))]
        print(f"  lambda {lam}: selected {f:.2f} (median of G {Ginv(0.5):.2f})")


def smape_part():
    mu = sum(w * (a + b) / 2 for w, a, b in MIX)

    def wsum(f, upto=np.inf):
        """E[w(y, f) 1{y <= upto}] for the mixture."""
        tot = 0.0
        for p, a, b in MIX:
            hi = min(b, upto)
            if hi > a:
                tot += p * quad(lambda y: y / (y + f) ** 2, a, hi)[0] / (b - a)
        return tot

    abar = lambda f: 2 * wsum(f)                      # expected sMAPE weight a(f) = 2 E[w(y, f)]
    Q = lambda f: wsum(f, f) / wsum(f)                # level of f among the actuals weighted by w(., f)
    grid = np.linspace(0.01, 20, 8000)
    grid = np.unique(np.concatenate([grid, [mu, mu * 0.9, mu * 1.1]]))
    L = np.array([smape_mix(f) for f in grid])
    R = np.abs(grid - mu) / mu
    step = grid[1] - grid[0]

    def refine(P, lam):
        """The selected forecast, refined below the grid spacing (the level changes fast where actuals are dense)."""
        g = grid[np.argmin(L + lam * P(grid))]
        if abs(g - mu) < 1e-9:
            return g
        lo, hi = g - 2 * step, g + 2 * step
        if lo < mu < hi:
            return g
        return minimize_scalar(lambda x: smape_mix(x) + lam * P(np.array([x]))[0], bounds=(lo, hi),
                               method="bounded", options={"xatol": 1e-10}).x

    print(f"sMAPE, mixture, mu = {mu}")
    f0 = refine(lambda x: 0 * x, 0.0)
    print(f" no tolerance: target {f0:.3f}, its level Q_f(f) = {Q(f0):.4f} (the weighted median: 1/2)")

    print(" under the bias tolerance: constrained target, its level, and the multiplier kappa = mu a(f)|1 - 2Q|")
    for d in (0.05, 0.1, 0.3):
        A = (grid >= mu * (1 - d) - 1e-9) & (grid <= mu * (1 + d) + 1e-9)
        f = grid[A][np.argmin(L[A])]
        print(f"  delta {d}: f* = {f:.3f}, Q_f*(f*) = {Q(f):.4f}, kappa = {mu * abar(f) * abs(1 - 2 * Q(f)):.4f}")

    print(" L1 penalty: selected forecast, its level, and the predicted level 1/2(1 -/+ lambda/(mu a(f)))")
    for lam in (0.03, 0.0586, 0.1, 0.16, 0.18):
        f = refine(lambda x: np.abs(x - mu) / mu, lam)
        if abs(f - mu) < 1e-9:
            print(f"  lambda {lam}: selected the mean {f:.3f} (a kink of the penalty: no level condition)")
            continue
        sign = -1 if f > mu else 1
        print(f"  lambda {lam}: selected {f:.3f}, level {Q(f):.4f}, predicted {0.5 * (1 + sign * lam / (mu * abar(f))):.4f}")

    print(" squared penalty: selected forecast, its level, and the predicted level 1/2(1 - 2 lambda (f - mu)/(mu^2 a(f)))")
    for lam in (0.1, 0.2932, 0.5, 1.5):
        f = refine(lambda x: ((x - mu) / mu) ** 2, lam)
        print(f"  lambda {lam}: selected {f:.3f}, level {Q(f):.4f}, "
              f"predicted {0.5 * (1 - 2 * lam * (f - mu) / (mu * mu * abar(f))):.4f}")

    print(" a point that meets the condition without being selected: at lambda = 0.0586 (L1),")
    fstar = mu * 1.1
    print(f"  f = {fstar:.3f} has level {Q(fstar):.4f}, predicted {0.5 * (1 - 0.0586 / (mu * abar(fstar))):.4f}, "
          f"penalised value {smape_mix(fstar) + 0.0586 * 0.1:.4f}; the selected forecast "
          f"{grid[np.argmin(L + 0.0586 * R)]:.3f} has penalised value {np.min(L + 0.0586 * R):.4f}")


if __name__ == "__main__":
    mape_part()
    print()
    smape_part()
