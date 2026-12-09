# H13: L_M C^1 near mu with L'(mu) != 0 (so H2 applies), but L(f*) - [L(mu) - delta*mu*|L'(mu)|] is not O(delta^2).
# MAE, y = mixture: w.p. 1/2, X1 = 1 + T with density |t|^{-1/2}/4 on [-1,1]; w.p. 1/2, X2 = 0.5 or 2 w.p. 2/3, 1/3 (mean 1).
# mu = 1, F continuous near 1 (atoms of X2 at 0.5 and 2 only), so L_MAE is C^1 on (0.5,2); F(1) = 1/4 + 1/3 = 7/12.
import numpy as np
from scipy import integrate
mu = 1.0
def F(x):  # cdf of y
    t = x - 1.0
    F1 = 0.5 + np.sign(t)*np.sqrt(min(abs(t),1.0))/2   # cdf of 1+T: P(T<=t) = 1/2 + sign(t) sqrt|t| / 2
    F2 = (2/3)*(x >= 0.5) + (1/3)*(x >= 2.0)
    return 0.5*F1 + 0.5*F2
dL = lambda f: 2*F(f) - 1            # L'_MAE(f), valid where F continuous
Lp = dL(mu)
print("L'(mu) =", Lp, "(> 0, so f* = mu(1-delta))")
for d in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5):
    fs = mu*(1-d)
    # L(fs) - L(mu) = -int_fs^mu L'(f) df, exact quadrature with the sqrt singularity at mu
    diff = -integrate.quad(dL, fs, mu, points=[mu], limit=200)[0]
    rem = diff - (-d*mu*abs(Lp))
    print(f"delta={d:.0e}: remainder {rem:.4e}, remainder/delta^2 {rem/d**2:.4e}, remainder/delta^1.5 {rem/d**1.5:.4f}")
