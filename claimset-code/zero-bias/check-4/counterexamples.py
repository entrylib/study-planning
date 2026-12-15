"""Counterexamples and checks for Results 1.1, 1.2/1.3, 2.2, 2.3 and H36."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *

print("== (a) Results 1.2/1.3 'select the same forecasts': MAE, y in {0:.5, 1:.4, 2:.1}, mu = 0.6, delta = 0.3")
ys, ps = np.array([0., 1, 2]), np.array([.5, .4, .1]); mu = 0.6; delta = 0.3
L = lambda f: disc(f, ys, ps, t_mae)
g = np.round(np.linspace(0, 3, 300001), 8); Lg = L(g); R = np.abs(g - mu) / mu
A = (g >= mu * (1 - delta) - 1e-12) & (g <= mu * (1 + delta) + 1e-12)
ct = g[A][np.abs(Lg[A] - Lg[A].min()) < 1e-12]
print(f"  constrained targets: [{ct.min():.4f}, {ct.max():.4f}] (all of A_delta; MAE is flat on [0, 1])")
for lam in (0.0, 1e-6, 0.01, 0.1, 1.0):
    for name, P in (("L1", R), ("squared", R * R)):
        V = Lg + lam * P; mins = g[np.abs(V - V.min()) < 1e-12]
        print(f"  lambda={lam:<6g} {name:8s} penalised minimisers: [{mins.min():.4f}, {mins.max():.4f}]")
print("  -> no weight gives the set of constrained targets: lambda = 0 adds [0,0.42) and (0.78,1], lambda > 0 keeps only mu.")
print("     (H38's one-directional statement still holds: each constrained target minimises at lambda = kappa = 0.)")

print("\n== (b) Result 1.1 (4) / H36 'reaches m_M at delta = |m_M - mu|/mu': sMAPE, y = 10 B, B ~ Bernoulli(0.3)")
ys, ps = np.array([0., 10]), np.array([.7, .3]); mu = 3.0
L = lambda f: disc(f, ys, ps, t_smape)
g = np.linspace(1e-6, 100, 1_000_001); Lg = L(g)
print(f"  L(0) = {L(0.0)[0]:.3f}, L(0+) = {Lg[0]:.6f}; argmin over (0, 100]: {g[np.argmin(Lg)]:.4f}; "
      f"L nonincreasing on (0,10]: {np.all(np.diff(Lg[g <= 10]) <= 1e-15)}, nondecreasing on [10,100]: {np.all(np.diff(Lg[g >= 10]) >= -1e-15)}")
for delta in (0.1, 0.5, 0.9, 0.99):
    A = np.linspace(mu * (1 - delta), mu * (1 + delta), 100001)
    print(f"  delta={delta}: constrained target {A[np.argmin(L(A))]:.4f} = mu(1+delta) = {mu*(1+delta):.4f}; m_M = 10 not reached")
print(f"  |m_M - mu|/mu = {7/3:.3f} > 1: the target is never reached for delta in [0, 1).")

print("\n== (c) H36 'the constrained target is mu + sgn(m-mu) min{delta mu, |m-mu|}': uniqueness fails when the target is a set")
ys, ps = np.array([0., 1, 2]), np.array([.5, .4, .1]); mu = 0.6; delta = 0.3
print(f"  MAE of (a): with m_M = 1 (a target; L unimodal in the sense of Result 1.1 (4)) the formula gives "
      f"{mu + np.sign(1-mu)*min(delta*mu, abs(1-mu)):.2f}, but every point of [0.42, 0.78] is a constrained target.")

print("\n== (d) Result 2.2: level of the L1-penalised MAE minimiser, lognormal mu = 100, c = 0.5")
mu, c = 100.0, 0.5; m, s = lognormal(mu, c)
g = np.linspace(1, 300, 299001); Lg = ln_mae(g, m, s); R = np.abs(g - mu) / mu
print(f"  F(mu) = {ln_F(mu, m, s):.4f}")
for lam in (0, 5, 10, 18, 20, 50, 99):
    f = g[np.argmin(Lg + lam * R)]; qp = (1 + lam / mu) / 2
    print(f"  lambda={lam:3d}: q+ = {qp:.3f}, minimiser {f:8.3f}, F(minimiser) = {ln_F(f, m, s):.4f}, min(q+, F(mu)) = {min(qp, ln_F(mu, m, s)):.4f}")
lam = 20; qp, qm = (1 + lam / mu) / 2, (1 - lam / mu) / 2
yy = np.exp(m + s * np.random.default_rng(3).standard_normal(400000)); yy *= mu / yy.mean()
pin = lambda q, u: u * (q - (u < 0))
for f in (80.0, 120.0):
    lhs = np.mean(np.abs(yy - f)) + lam * abs(f - yy.mean()) / yy.mean()
    print(f"  f={f}: E|u|+lam R = {lhs:.4f}; 2E rho_q+ = {2*np.mean(pin(qp, yy-f)):.4f}; 2E rho_q- = {2*np.mean(pin(qm, yy-f)):.4f}"
          "  (one level on each side of mu: a piecewise pinball loss)")

print("\n== (e) Result 2.3: first-order condition of L1-penalised MAPE and the percentage-bias identity")
mu, c = 100.0, 0.5; m, s = lognormal(mu, c); Einv = (1 + c * c) / mu
lam = mu * Einv * abs(2 * ln_G(90, m, s) - 1)
print(f"  at f* = 90 the L1 weight is {lam:.4f}; G(90) = {ln_G(90, m, s):.5f}, (1 + lam/(mu E[1/y]))/2 = {(1 + lam/(mu*Einv))/2:.5f}")
rng = np.random.default_rng(11); ys = rng.gamma(3.0, 1.0, 200) + 0.2; ps = np.full(200, 1 / 200)
e = np.sum(ps / ys); h = 1 / e
for lamp in (0.3, 1.0):
    for f in (0.5 * h, 0.9 * h, h, 1.3 * h, 3 * h):
        u = ys - f
        lhs = np.sum(ps * np.abs(u) / ys) + lamp * abs(f * e - 1)
        q = (1 - lamp) / 2 if f * e >= 1 else (1 + lamp) / 2
        rhs = 2 * np.sum(ps * pin(q, u) / ys)
        assert abs(lhs - rhs) < 1e-12, (lamp, f, lhs, rhs)
print("  percentage-bias identity L_MAPE + lam R_% = 2 E[rho_q(u)/y], q = (1 -/+ lam)/2 by side of the harmonic mean: holds (lam = 0.3, 1)")
for k in (1/0.25, 1/0.5, 1/0.81):
    cc = 1/np.sqrt(k); print(f"  gamma c={cc:.2f}: harmonic mean / mu = {(k-1)/k:.4f}, 1 - c^2 = {1-cc*cc:.4f}")
