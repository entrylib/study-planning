"""Result 1.4: per-term Lipschitz inequalities for sMAPE and msMAPE, on random (y, f, g) with f, g >= g0,
including negative y (sMAPE), y = 0, y < nu (msMAPE) and f, g near g0. Also the RMSE identity."""
import numpy as np
rng = np.random.default_rng(7)
N = 2_000_000
worst = {}
for g0 in (1e-3, 0.1, 1.0, 50.0):
    y = np.concatenate([rng.standard_cauchy(N // 2) * g0, rng.uniform(-3, 3, N // 4) * g0, np.zeros(N // 4)])
    f = g0 + rng.exponential(g0, N) * rng.choice([1e-6, 1e-2, 1, 10], N)
    g = g0 + rng.exponential(g0, N) * rng.choice([1e-6, 1e-2, 1, 10], N)
    s = lambda y, f: np.abs(y - f) / (np.abs(y) + f)
    lhs = np.abs(s(y, f) - s(y, g))
    mid = np.abs(np.abs(y - f) - np.abs(y - g)) / (np.abs(y) + f) + np.abs(y - g) * np.abs(f - g) / ((np.abs(y) + f) * (np.abs(y) + g))
    r1 = np.max(lhs - mid); r2 = np.max(mid - 2 * np.abs(f - g) / (np.abs(y) + f)); r3 = np.max(lhs - 2 * np.abs(f - g) / g0)
    worst[('sMAPE', g0)] = (r1, r2, r3)
    for nu in (0.01, 1.0, 10.0):
        yp = np.abs(y)
        sn = lambda y, f: np.abs(f - y) / (f + np.maximum(y, nu))
        lhs = np.abs(sn(yp, f) - sn(yp, g)); r = np.max(lhs - 2 * np.abs(f - g) / (nu + g0))
        worst[('msMAPE nu=%g' % nu, g0)] = (r,)
    mu, delta = 3.0 * g0, 0.2
    eta = mu * (1 - delta) / 2
    a, b = mu * (1 - delta) - eta, mu * (1 + delta) + eta
    F = rng.uniform(a, b, N); G = rng.uniform(a, b, N)
    r = np.max(np.abs(F + G - 2 * mu) - 2 * (delta * mu + eta))
    worst[('RMSE |f+g-2mu| - K', g0)] = (r,)
for k, v in worst.items():
    print(k, ' '.join(f'{x:.3e}' for x in v), '-> holds' if max(v) <= 1e-12 else '-> VIOLATED')
