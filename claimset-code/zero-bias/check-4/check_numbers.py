"""Recompute the numbers proofs.md reports from regularisation.py (Results 1.2 to 1.5), with exact
formulas and analytic slopes, and locate the source of the K values regularisation.py prints."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from common import *

mu, c = 100.0, 0.5
m, s = lognormal(mu, c)
Einv = (1 + c * c) / mu
dF = lambda f: 2 * ln_F(f, m, s) - 1                 # L'_MAE
dG = lambda f: Einv * (2 * ln_G(f, m, s) - 1)       # L'_MAPE
print("== Results 1.2 / 1.3: weights making f* = 90 stationary (lognormal mu=100, c=0.5, delta=0.1)")
for name, L, dL in [("MAE", lambda f: ln_mae(f, m, s), dF), ("MAPE", lambda f: ln_mape(f, m, s), dG)]:
    fs = 90.0
    l1 = mu * abs(dL(fs)); l2 = mu * mu * abs(dL(fs)) / (2 * abs(fs - mu))
    g = np.linspace(1e-3, 2000, 2_000_001)
    Lg = L(g); R = np.abs(g - mu) / mu
    a1 = g[np.argmin(Lg + l1 * R)]; a2 = g[np.argmin(Lg + l2 * R * R)]
    print(f"  {name}: L1 weight {l1:.4f} (doc {'1.049' if name=='MAE' else '0.466'}), argmin {a1:.3f};"
          f" squared weight {l2:.4f} (doc {'5.25' if name=='MAE' else '2.33'}), argmin {a2:.3f}")
print("  MAE at delta=0: mu|2F(mu)-1| =", round(mu * abs(dF(mu)), 4), "(doc 18.7)")
print("  MAPE at delta=0: mu|L'(mu)| =", round(mu * abs(dG(mu)), 4))

print("\n== Result 1.4 table: exact smallest dead-zone weight, true sup|L'| on J, and lambda_bar")
def exact_smallest(L, lo, hi, Lstar, grid):
    out = grid[(grid < lo) | (grid > hi)]
    d = np.where(out < lo, lo - out, out - hi) / mu_cur
    return np.max((Lstar - L(out)) / d)

rows = []
for name, L, dL, Kdoc in [("MAE", lambda f: ln_mae(f, m, s), dF, lambda g0, d, eta: 1.0),
                          ("MAPE", lambda f: ln_mape(f, m, s), dG, lambda g0, d, eta: Einv)]:
    for delta in (0.1, 0.0):
        mu_cur = mu
        lo, hi = mu * (1 - delta), mu * (1 + delta)
        A = np.linspace(lo, hi, 20001); fstar = A[np.argmin(L(A))]; Lstar = L(fstar)
        eta = mu * (1 - delta) / 2; g0 = lo - eta
        J = np.linspace(g0, hi + eta, 200001)
        Ktrue = np.max(np.abs(dL(J)))
        grid = np.concatenate([np.linspace(1e-6, lo, 400001), np.linspace(hi, 3000, 400001)])
        lam_min = exact_smallest(L, lo, hi, Lstar, grid)
        lb_true = mu * max(Ktrue, Lstar / eta); lb_doc = mu * max(Kdoc(g0, delta, eta), Lstar / eta)
        print(f"  {name} delta={delta}: f*={fstar:.3f} L(f*)={Lstar:.4f}  exact smallest weight {lam_min:.4f};"
              f"  sup|L'| on J = {Ktrue:.5f} -> lambda_bar {lb_true:.3f};  with the document's K -> {lb_doc:.3f}")

MIX = [(0.55, 0.9, 1.1), (0.45, 9.0, 11.0)]
mu_cur = mu_m = sum(w * (a + b) / 2 for w, a, b in MIX)
Ls = lambda f: smape_mix(np.atleast_1d(f), MIX)
for delta in (0.1, 0.0):
    lo, hi = mu_m * (1 - delta), mu_m * (1 + delta)
    A = np.linspace(lo, hi, 4001); LA = Ls(A); fstar = A[np.argmin(LA)]; Lstar = LA.min()
    eta = mu_m * (1 - delta) / 2; g0 = lo - eta
    J = np.linspace(g0, hi + eta, 20001); LJ = Ls(J)
    Ktrue = np.max(np.abs(np.diff(LJ) / np.diff(J)))
    grid = np.concatenate([np.linspace(1e-4, lo, 40001), np.linspace(hi, 200, 40001)])
    lam_min = exact_smallest(Ls, lo, hi, Lstar, grid)
    print(f"  sMAPE mix delta={delta}: f*={fstar:.4f} L(f*)={Lstar:.4f} exact smallest weight {lam_min:.4f};"
          f" sup|L'| on J ~ {Ktrue:.5f} -> lambda_bar {mu_m*max(Ktrue, Lstar/eta):.3f};"
          f" with the document's K = 2/g0 -> {mu_m*max(2/g0, Lstar/eta):.3f}")

print("\n== Result 1.5: squared-penalty candidate on the sMAPE mixture, checked globally on [1e-4, 1000]")
delta = 0.1; fstar = mu_m * 1.1
h = 1e-6; slope = (Ls(fstar + h) - Ls(fstar - h))[0] / (2 * h)
l1 = mu_m * abs(slope); l2 = mu_m ** 2 * abs(slope) / (2 * abs(fstar - mu_m))
g = np.concatenate([np.linspace(1e-4, 20, 200001), np.linspace(20, 1000, 20001)])
Lg = Ls(g); R = np.abs(g - mu_m) / mu_m
print(f"  L'(f*) = {slope:.5f}; L1 candidate {l1:.4f}, argmin {g[np.argmin(Lg + l1*R)]:.4f};"
      f" squared candidate {l2:.4f}, argmin {g[np.argmin(Lg + l2*R*R)]:.4f} (f* = {fstar:.4f})")
print(f"  L'(mu) = {((Ls(mu_m+h)-Ls(mu_m-h))/(2*h))[0]:.5f} (doc -0.0097)")

print("\n== Source of regularisation.py's K: largest difference quotient on its own grid")
grid = np.linspace(1, 300, 29901)
for name, L in [("MAE", lambda f: ln_mae(f, m, s)), ("MAPE", lambda f: ln_mape(f, m, s))]:
    delta = 0.1; lo, hi = mu * (1 - delta), mu * (1 + delta)
    fs = np.unique(np.concatenate([grid, [lo, mu, hi]]))
    Lf = L(fs); eta = 0.5 * mu * (1 - delta)
    Jm = (fs >= lo - eta) & (fs <= hi + eta)
    q = np.abs(np.diff(Lf[Jm]) / np.diff(fs[Jm])); i = np.argmax(q)
    print(f"  {name}: max quotient {q[i]:.5f} between f = {fs[Jm][i]!r} and {fs[Jm][i+1]!r} (gap {np.diff(fs[Jm])[i]:.2e});"
          f" without near-duplicate points: {np.max(q[np.diff(fs[Jm]) > 1e-6]):.5f}")
