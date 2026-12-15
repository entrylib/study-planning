"""Exact expected measures used by the checker's scripts (no quadrature)."""
import numpy as np
from scipy.stats import norm

# ---------- lognormal, mean mu, CV c ----------
def lognormal(mu, c):
    s2 = np.log(1 + c * c)
    return np.log(mu) - s2 / 2, np.sqrt(s2)

def ln_F(f, m, s):
    return norm.cdf((np.log(f) - m) / s)

def ln_G(f, m, s):  # 1/y-weighted distribution function
    return norm.cdf((np.log(f) - m) / s + s)

def ln_mae(f, m, s):
    mu = np.exp(m + s * s / 2)
    d = (np.log(f) - m) / s
    return 2 * (f * norm.cdf(d) - mu * norm.cdf(d - s)) - (f - mu)

def ln_mape(f, m, s):
    inv = np.exp(-m + s * s / 2)
    d = (np.log(f) - m) / s
    return 2 * (f * inv * norm.cdf(d + s) - norm.cdf(d)) - (f * inv - 1)

# ---------- sMAPE of y ~ sum w_k U[a_k, b_k], a_k > 0, exact ----------
def _prim_above(y, f):  # antiderivative of (y-f)/(y+f) for y >= f
    return y - 2 * f * np.log(y + f)

def _prim_below(y, f):  # antiderivative of (f-y)/(y+f) for y <= f
    return 2 * f * np.log(y + f) - y

def smape_unif(f, a, b):
    f = np.asarray(f, float)
    out = np.empty_like(f)
    for i, ff in enumerate(f.ravel()):
        if ff <= 0:
            out.ravel()[i] = 1.0
            continue
        if ff <= a:
            v = _prim_above(b, ff) - _prim_above(a, ff)
        elif ff >= b:
            v = _prim_below(b, ff) - _prim_below(a, ff)
        else:
            v = (_prim_below(ff, ff) - _prim_below(a, ff)) + (_prim_above(b, ff) - _prim_above(ff, ff))
        out.ravel()[i] = v / (b - a)
    return out

def smape_mix(f, mix):
    return sum(w * smape_unif(f, a, b) for w, a, b in mix)

# ---------- discrete distributions (atoms), exact ----------
def disc(f, ys, ps, term):
    f = np.atleast_1d(np.asarray(f, float))
    return (term(ys[None, :], f[:, None]) * ps[None, :]).sum(1)

def t_rmse(y, f): return (y - f) ** 2
def t_mae(y, f): return np.abs(y - f)
def t_mape(y, f): return np.abs(y - f) / np.abs(y)
def t_smape(y, f):
    den = np.abs(y) + np.abs(f)
    return np.where(den == 0, 0.0, np.abs(y - f) / np.where(den == 0, 1, den))
def t_msmape(nu):
    return lambda y, f: np.abs(f - y) / (f + np.maximum(y, nu))
