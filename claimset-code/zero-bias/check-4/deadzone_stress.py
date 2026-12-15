"""Adversarial tests of Result 1.4 (dead-zone penalty exact for every measure) on distributions with
far-away local minima, atoms, zeros, negative actuals and MAPE near 0. For each case: the document's
Lipschitz constant K (checked against every difference quotient on J), lambda_bar = mu*max(K, L(f*)/eta),
and the margin min_{f outside A} [L(f) + lambda*(R(f)-delta)_+] - L(f*) at lambda = lambda_bar*(1+1e-9),
on a fine grid of [0, big] that includes 0 and every atom. Result 1.4 predicts margin > 0.
Also the exact smallest weight, and that just below it the margin is negative (the test can fail)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import *

rng = np.random.default_rng(1)

def case(name, ys, ps, term, Kfun, delta, big=None):
    ys = np.asarray(ys, float); ps = np.asarray(ps, float); ps = ps / ps.sum()
    mu = float((ys * ps).sum())
    L = lambda f: disc(f, ys, ps, term)
    lo, hi = mu * (1 - delta), mu * (1 + delta)
    A = np.unique(np.concatenate([np.linspace(lo, hi, 20001), ys[(ys >= lo) & (ys <= hi)]]))
    LA = L(A); Lstar = LA.min(); fstar = A[LA <= Lstar + 1e-12]
    eta = mu * (1 - delta) / 2; g0 = lo - eta
    K = Kfun(ys, ps, mu, delta, eta, g0)
    J = np.unique(np.concatenate([np.linspace(g0, hi + eta, 20001), ys[(ys >= g0) & (ys <= hi + eta)]]))
    LJ = L(J); q = np.max(np.abs(np.diff(LJ) / np.diff(J)))
    lam_bar = mu * max(K, Lstar / eta)
    big = big or 50 * max(ys.max(), mu)
    out = np.unique(np.concatenate([[0.0], np.linspace(0, lo, 40001)[:-1], np.linspace(hi, big, 80001)[1:],
                                    ys[(ys >= 0) & ((ys < lo) | (ys > hi))]]))
    out = out[(out < lo) | (out > hi)]
    Lo = L(out); d = np.where(out < lo, lo - out, out - hi) / mu
    margin = np.min(Lo + lam_bar * (1 + 1e-9) * d) - Lstar
    lam_exact = np.max((Lstar - Lo) / d)
    margin_below = np.min(Lo + 0.999 * lam_exact * d) - Lstar if lam_exact > 0 else float('nan')
    ok = (q <= K * (1 + 1e-9)) and margin > 0
    print(f"{name:55s} mu={mu:8.4f} d={delta:4.2f} f*={fstar[0]:9.4f}{'..'+format(fstar[-1],'.4f') if len(fstar)>1 else '':12s}"
          f" K={K:9.4g} maxquot={q:9.4g} lam_bar={lam_bar:9.4g} margin={margin:9.3g}"
          f" exact_smallest={lam_exact:9.4g} margin_at_0.999*exact={margin_below:9.3g} -> {'OK' if ok else 'FAIL'}")
    return ok

K_rmse = lambda ys, ps, mu, d, eta, g0: 2 * (d * mu + eta)
K_mae = lambda *a: 1.0
K_mape = lambda ys, ps, *a: float((ps / np.abs(ys)).sum())
K_smape = lambda ys, ps, mu, d, eta, g0: 2 / g0
K_ms = lambda nu: (lambda ys, ps, mu, d, eta, g0: 2 / (nu + g0))

allok = True
for delta in (0.0, 0.05, 0.3, 0.9):
    # far-away deep local minimum of sMAPE: most mass at tiny values, a little far away
    ys = np.concatenate([rng.uniform(0.01, 0.012, 300), rng.uniform(1000, 1001, 30)])
    allok &= case("sMAPE: 91% near 0.01, 9% near 1000 (deep far minimum)", ys, np.ones_like(ys), t_smape, K_smape, delta)
    # atoms with zeros (sMAPE jumps at 0)
    allok &= case("sMAPE: atoms {0:0.6, 1:0.1, 50:0.3}", [0, 1, 50], [0.6, 0.1, 0.3], t_smape, K_smape, delta)
    allok &= case("sMAPE: negative actuals {-5:.3, 1:.4, 20:.3}", [-5, 1, 20], [.3, .4, .3], t_smape, K_smape, delta)
    for nu in (0.1, 1.0):
        allok &= case(f"msMAPE nu={nu}: Bernoulli(0.3)*(1+Poisson3) atoms", np.r_[0, 1 + np.arange(30)],
                      np.r_[0.7, 0.3 * np.exp(-3) * 3.0 ** np.arange(30) / np.cumprod(np.r_[1.0, np.arange(1.0, 30)])],
                      t_msmape(nu), K_ms(nu), delta)
        allok &= case(f"msMAPE nu={nu}: {{0:.9, 100:.1}} (check-1 example)", [0, 100], [.9, .1], t_msmape(nu), K_ms(nu), delta)
    # MAPE near 0: actuals as small as 1e-3, E[1/y] large but finite
    ys = np.r_[1e-3, 2e-3, rng.uniform(5, 15, 200)]
    allok &= case("MAPE: two actuals at 1e-3, 2e-3 among U[5,15]", ys, np.ones_like(ys), t_mape, K_mape, delta)
    allok &= case("MAPE: negative actuals {-3:.4, 0.5:.2, 10:.4}", [-3, .5, 10], [.4, .2, .4], t_mape, K_mape, delta)
    allok &= case("MAE: Poisson(4) atoms", np.arange(40), np.exp(-4) * 4.0 ** np.arange(40) / np.cumprod(np.r_[1.0, np.arange(1.0, 40)]), t_mae, K_mae, delta)
    allok &= case("MAE: gap in support {0:.5, 1:.4, 2:.1} (flat MAE)", [0, 1, 2], [.5, .4, .1], t_mae, K_mae, delta)
    allok &= case("RMSE: {0:.5, 10:.5}", [0, 10], [.5, .5], t_rmse, K_rmse, delta)
print("\nALL CASES CONSISTENT WITH RESULT 1.4:", bool(allok))
