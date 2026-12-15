"""Result 1.10, first paragraph: Results 1.1 to 1.5 on a test set taken as an empirical distribution.
Test sets of n actuals from the sMAPE mixture of Result 1.5 and from lognormal(100, 0.5): constrained target
over I, L1 candidate weight (Result 1.5), dead-zone with lambda_bar (Result 1.4), L1 equivalence for MAE (Result 1.2)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *
rng = np.random.default_rng(5)

def run(name, ys, term, Kf, delta=0.1):
    ps = np.full(len(ys), 1 / len(ys)); yb = ys.mean()
    L = lambda f: disc(f, ys, ps, term)
    lo, hi = yb * (1 - delta), yb * (1 + delta)
    A = np.linspace(lo, hi, 4001); LA = L(A); fs = A[np.argmin(LA)]; Ls = LA.min()
    out = np.concatenate([[0.0], np.linspace(1e-4, lo, 6001)[:-1], np.linspace(hi, 20 * ys.max(), 6001)[1:]])
    Lo = L(out); d = np.where(out < lo, lo - out, out - hi) / yb
    eta = yb * (1 - delta) / 2; lam_bar = yb * max(Kf(ys, ps, yb, delta, eta), Ls / eta)
    margin = np.min(Lo + lam_bar * (1 + 1e-9) * d) - Ls
    h = 1e-5 * yb; slope = (L(fs + h) - L(fs - h))[0] / (2 * h); lam1 = yb * abs(slope)
    grid = np.concatenate([out, A]); V = L(grid) + lam1 * np.abs(grid - yb) / yb
    g1 = grid[np.argmin(V)]
    gap = (L(np.array([fs]))[0] + lam1 * abs(fs - yb) / yb) - V.min()
    print(f"  {name}: ybar={yb:.4f} f*={fs:.4f} (rel. bias {(fs-yb)/yb:+.3f}); L1 candidate {lam1:.4f} -> global argmin {g1:.4f} "
          f"(penalised(f*) - min = {gap:.1e}: {'f* is a global minimiser' if gap < 1e-9 else 'f* NOT a minimiser'}); dead-zone lambda_bar {lam_bar:.3f}, margin {margin:.2e} ({'>0' if margin > 0 else 'FAIL'})")

for n in (200, 2000):
    comp = rng.random(n) < 0.55
    ys = np.where(comp, rng.uniform(0.9, 1.1, n), rng.uniform(9, 11, n))
    run(f"sMAPE, mixture test set n={n}", ys, t_smape, lambda ys, ps, mu, d, eta: 2 / (mu * (1 - d) - eta))
    m, s = lognormal(100, 0.5); yl = np.exp(m + s * rng.standard_normal(n))
    run(f"MAE, lognormal test set n={n}", yl, t_mae, lambda *a: 1.0)
    run(f"MAPE, lognormal test set n={n}", yl, t_mape, lambda ys, ps, *a: float(np.sum(ps / np.abs(ys))))

print("\nTest-set MAE and MAPE are piecewise linear: at the one weight kappa that makes f* a minimiser, the L1")
print("penalised test-set measure is constant on the linear piece containing f*, which extends outside I.")
for n in (200, 2000):
    m, s = lognormal(100, 0.5); yl = np.exp(m + s * np.random.default_rng(100 + n).standard_normal(n))
    for name, term in (("MAE", t_mae), ("MAPE", t_mape)):
        ps = np.full(n, 1 / n); yb = yl.mean(); delta = 0.1; lo, hi = yb * (1 - delta), yb * (1 + delta)
        L = lambda f: disc(f, yl, ps, term)
        A = np.linspace(lo, hi, 20001); fs = A[np.argmin(L(A))]
        if lo < fs < hi:
            print(f"  {name} n={n}: constraint inactive (f* = {fs:.3f} interior), skipped"); continue
        h = 1e-7 * yb; lam = yb * abs((L(fs + h) - L(fs - h))[0] / (2 * h))
        g = np.linspace(0.5 * yb, 1.5 * yb, 400001); V = L(g) + lam * np.abs(g - yb) / yb
        mins = g[V <= V.min() + 1e-10 * max(1, V.min())]
        print(f"  {name} n={n}: I = [{lo:.4f}, {hi:.4f}], f* = {fs:.4f}, kappa = {lam:.4f}; L1 penalised minimisers "
              f"[{mins.min():.4f}, {mins.max():.4f}], of which outside I: {np.sum((mins < lo) | (mins > hi))} grid points")
