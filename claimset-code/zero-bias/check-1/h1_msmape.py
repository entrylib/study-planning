# H1: msMAPE with a single local minimum on (0, inf) that is not unimodal
import numpy as np
p, Z, nu = 0.1, 100.0, 1.0
mu = p*Z
def L(f):
    f = np.asarray(f, float)
    zero = f/(f+nu)                      # s_nu(0,f)
    pos = np.abs(Z-f)/(f+max(Z,nu))      # s_nu(Z,f), Z>=nu
    return (1-p)*zero + p*pos
f = np.linspace(1e-6, 400, 4_000_001)
v = L(f)
dv = np.diff(v)
sgn = np.sign(dv)
ch = np.where(np.diff(sgn)!=0)[0]
print("mu =", mu, " L(0) =", float(L(0.0)))
for i in ch:
    kind = "local min" if sgn[i]<0 and sgn[i+1]>0 else "local max"
    print(f"{kind} near f = {f[i+1]:.4f}, L = {v[i+1]:.6f}")
print("L at 0+ :", v[0], " increasing at 0+:", dv[0]>0)
for d in (0.1, 0.5, 0.9):
    g = np.linspace(mu*(1-d), mu*(1+d), 200001)
    gv = L(g)
    m = 100.0  # the only local min on (0,inf)
    clip = min(max(m, mu*(1-d)), mu*(1+d))
    print(f"delta={d}: argmin over A_delta = {g[np.argmin(gv)]:.4f}; clip(m_M) = {clip:.4f}")
