# H18: an explicit distribution where the sMAPE (and msMAPE, nu <= 0.9) constrained target minimises the
# L1 penalised measure for no lambda >= 0.
# y ~ 0.55 * U[0.9, 1.1] + 0.45 * U[9, 11]; all actuals >= 0.9, so msMAPE with nu <= 0.9 equals sMAPE (Lemma D (1)).
import numpy as np
from scipy import integrate
comps = [(0.55, 0.9, 1.1), (0.45, 9.0, 11.0)]
mu = sum(wt*(a+b)/2 for wt, a, b in comps)
def s(y, f): return abs(y-f)/(abs(y)+abs(f))
def L(f):
    tot = 0.0
    for wt, a, b in comps:
        pts = [f] if a < f < b else None
        tot += wt*integrate.quad(lambda y: s(y, f), a, b, points=pts, limit=200)[0]/(b-a)
    return tot
def dL(f):  # Lemma A (4), exact quadrature
    tot = 0.0
    for wt, a, b in comps:
        g = lambda y: 2*y/(y+f)**2
        lo = integrate.quad(g, a, min(max(f,a),b))[0]
        hi = integrate.quad(g, min(max(f,a),b), b)[0]
        tot += wt*(lo-hi)/(b-a)
    return tot
print(f"mu = {mu}, L'(mu) = {dL(mu):+.5f}")
grid = np.linspace(0.05, 30, 6000)
vals = np.array([L(f) for f in grid])
for i in range(1, len(grid)-1):
    if vals[i] < vals[i-1] and vals[i] <= vals[i+1]:
        print(f"local min of L near f = {grid[i]:.3f}, L = {vals[i]:.4f}")
delta = 0.1
A = np.linspace(mu*(1-delta), mu*(1+delta), 2001)
LA = np.array([L(f) for f in A]); fstar = A[np.argmin(LA)]
print(f"delta = {delta}: constrained target f* = {fstar:.4f} (mu(1+delta) = {mu*(1+delta):.4f}), L(f*) = {L(fstar):.5f}, L'(f*) = {dL(fstar):+.5f}")
# f* is interior to (mu, inf) and L is differentiable there; the L1 penalty is linear (slope lambda/mu) on (mu, inf),
# so f* can minimise L + lambda|f-mu|/mu only if L'(f*) + lambda/mu = 0, i.e. lambda = -mu L'(f*).
lam = -mu*dL(fstar)
P = lambda f, lam: L(f) + lam*abs(f-mu)/mu
pv = np.array([P(f, lam) for f in grid])
print(f"only candidate lambda = {lam:.5f}: P(f*) = {P(fstar, lam):.5f}; global min of P on grid at f = {grid[np.argmin(pv)]:.3f}, P = {pv.min():.5f}")
# brute-force check over a lambda grid too
best = []
for lam2 in np.linspace(0, 2, 401):
    pv2 = vals + lam2*np.abs(grid-mu)/mu
    best.append(P(fstar, lam2) - pv2.min())
print("min over lambda in [0,2] of P(f*) - min P :", min(best), "(> 0 means f* never a global minimiser)")
