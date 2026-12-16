"""Part B of Q3 (study zero-bias): the results of proofs.md checked on each draw, and the figures.

On the first 100 draws of part A for each setting and n (the same seeds), with mu = ybar and the admissible interval
I = [ybar(1 - delta), ybar(1 + delta)] of the draw, each forecast is computed from the definitions alone: the value of
each measure on the actuals, minimised over a set of candidate forecasts (a grid over [0, fmax], a fine grid near ybar,
the ends of I, ybar and the actuals) and refined with a bounded scalar minimiser between the neighbours of each local
minimum, then descended from the selected forecast to where the one-sided derivative of the objective (Lemma A plus
the penalty's) changes sign, located to 1e-15 ybar. The problems are the constrained one (over I, for each delta), and the penalised ones over all forecasts f >= 0:
the L1 penalty lambda R and the squared penalty lambda R^2 over grids of weights, and the dead-zone penalty
lambda (R - delta)_+ over a grid of weights that includes 1.01 and 10 times the bound lambda-bar of Result 1.4.

Then each computed quantity is compared with what proofs.md says for that draw, within tau = 1e-4 (relative to ybar for
forecasts, relative to the value for values of a measure, absolute for levels and shares). A level is checked in the
form that holds on a step distribution function: Q(f - tau ybar) - tau <= q <= Q(f + tau ybar) + tau.

Checks (the "check" condition of the results):
- constrained target (H46; Results 1.1, 1.6, 1.7, and 2.1 for RMSE)
- penalised forms (H47; Results 1.2 to 1.5)
- MAE and MAPE quantiles (H48; Results 2.2, 2.4, 1.9, and the derivative in Lemma A)
- sMAPE quantiles (H49; Result 2.6, 1.9, Lemma A)
- msMAPE (H50; Result 2.7, Lemma D, and its weighted quantile)

Usage: python3 -I part_b.py [--settings simulation|exploration] [--draws 100] [--ns 6,12,100,1000,10000]
       [--workers 4] [--figures]
"""
import argparse
import csv
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from scipy.optimize import brentq, minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DELTAS, MEASURES, NS, compress, draws, get_settings, nu_of, term, weight  # noqa: E402

TAU = 1e-4
DMAX = max(DELTAS)
TIE = 1e-12
REPS_A = 1000  # draws per block in part A: the blocks are regenerated in full, so the first draws are the same
CHECKS = ("constrained target", "penalised forms", "MAE and MAPE quantiles", "sMAPE quantiles", "msMAPE")


def quantile_check(measure):
    if measure in ("MAE", "MAPE"):
        return "MAE and MAPE quantiles"
    if measure == "sMAPE":
        return "sMAPE quantiles"
    return "msMAPE"


# ------------------------------------------------------------------ one draw
class Draw:
    def __init__(self, y, discrete):
        self.y = np.sort(np.asarray(y, float))
        self.v, self.w = compress(self.y, discrete)
        self.ybar = float(self.y.mean())
        self.var = float(((self.v - self.ybar) ** 2) @ self.w)
        self.fmax = max(float(self.v[-1]), self.ybar * (1 + DMAX)) * 1.02 + 1e-9
        absv = np.abs(self.v)
        inv = np.where(absv > 0, 1.0 / np.where(absv > 0, absv, 1.0), 0.0)
        c = lambda a: np.concatenate([[0.0], np.cumsum(a)])  # noqa: E731
        self.P = dict(w=c(self.w), wy=c(self.w * self.v), wi=c(self.w * inv), wyi=c(self.w * self.v * inv))

    def R(self, f):
        return np.abs(np.asarray(f) - self.ybar) / self.ybar

    def L(self, measure, fs):
        """Value of the measure on the actuals at each forecast (mean squared error for RMSE)."""
        fs = np.atleast_1d(np.asarray(fs, float))
        if measure == "RMSE":
            return self.var + (fs - self.ybar) ** 2
        if measure in ("MAE", "MAPE"):
            k = np.searchsorted(self.v, fs, side="left")
            A, B = (self.P["w"], self.P["wy"]) if measure == "MAE" else (self.P["wi"], self.P["wyi"])
            return fs * A[k] - B[k] + (B[-1] - B[k]) - fs * (A[-1] - A[k])
        out = np.empty(len(fs))
        step = max(1, 3_000_000 // len(self.v))
        for i in range(0, len(fs), step):
            out[i:i + step] = term(measure, self.v[None, :], fs[i:i + step, None]) @ self.w
        return out

    def a(self, measure, g):
        """Weights a_M(y, g) of the actuals (proofs.md, section 0), one row per forecast in g."""
        g = np.atleast_1d(np.asarray(g, float))
        return np.broadcast_to(weight(measure, self.v[None, :], g[:, None]), (len(g), len(self.v)))

    def deriv(self, measure, g, side):
        """One-sided derivative of the measure on the actuals at each g, by Lemma A (side +1 right, -1 left)."""
        g = np.atleast_1d(np.asarray(g, float))
        if measure == "RMSE":
            return 2.0 * (g - self.ybar)
        if measure in ("MAE", "MAPE"):  # weights free of g: prefix sums
            A = self.P["w"] if measure == "MAE" else self.P["wi"]
            k = np.searchsorted(self.v, g, side="right" if side > 0 else "left")
            return A[k] - (A[-1] - A[k])
        if len(g) * len(self.v) > 4_000_000:
            step = max(1, 4_000_000 // len(self.v))
            return np.concatenate([self.deriv(measure, g[i:i + step], side) for i in range(0, len(g), step)])
        V = self.v[None, :]
        G = g[:, None]
        sg = ((V <= G).astype(float) - (V > G)) if side > 0 else ((V < G).astype(float) - (V >= G))
        return (self.a(measure, g) * sg) @ self.w

    def abar(self, measure, f):
        return float(self.a(measure, f)[0] @ self.w)

    def Q(self, measure, f, x):
        """Distribution function at x of the actuals weighted by a_M(., f)."""
        aw = self.a(measure, f)[0] * self.w
        tot = aw.sum()
        return float(aw[self.v <= x].sum() / tot) if tot > 0 else float("nan")


# ------------------------------------------------------------------ penalties
class Pen:
    """A penalty of the forecast: its value, and its one-sided derivative (side +1 right, -1 left)."""

    def __init__(self, kind, lam=0.0, yb=1.0, lo=None, hi=None):
        self.kind, self.lam, self.yb, self.lo, self.hi = kind, lam, yb, lo, hi

    def __call__(self, f):
        f = np.asarray(f, float)
        lam, yb = self.lam, self.yb
        if self.kind == "zero":
            return np.zeros_like(f)
        if self.kind == "L1":
            return lam * np.abs(f - yb) / yb
        if self.kind == "squared":
            return lam * ((f - yb) / yb) ** 2
        return lam * np.maximum(np.maximum(self.lo - f, f - self.hi), 0.0) / yb  # dead-zone

    def d(self, x, side):
        lam, yb = self.lam, self.yb
        if self.kind == "zero":
            return 0.0
        if self.kind == "L1":
            up = x > yb or (x == yb and side > 0)
            return lam / yb * (1.0 if up else -1.0)
        if self.kind == "squared":
            return 2.0 * lam * (x - yb) / yb ** 2
        if x > self.hi or (x == self.hi and side > 0):
            return lam / yb
        if x < self.lo or (x == self.lo and side < 0):
            return -lam / yb
        return 0.0


# ------------------------------------------------------------------ minimisation over candidates
class Engine:
    """Minimises L_M + penalty over [lo, hi] for one draw and measure; L_M on the candidates is computed once."""

    def __init__(self, d, measure, setting_discrete):
        self.d, self.m = d, measure
        yb = d.ybar
        grid = np.unique(np.concatenate([np.linspace(0.0, d.fmax, 1501), np.linspace(yb * 0.85, yb * 1.15, 1501)]))
        special = [yb, d.fmax] + [yb * (1 + s * de) for de in DELTAS for s in (-1, 1)]
        if len(d.v) <= 2000:
            special += list(d.v[d.v >= 0])
        else:
            near = d.v[(d.v >= 0.85 * yb) & (d.v <= 1.15 * yb)]
            special += list(near[:: max(1, len(near) // 1000)])
        special = np.unique(np.asarray(special, float))
        # grid points within 1e-9 ybar of a special point are dropped, so that the neighbours of a candidate are apart
        k = np.searchsorted(special, grid)
        gap = np.minimum(np.abs(grid - special[np.clip(k - 1, 0, len(special) - 1)]),
                         np.abs(grid - special[np.clip(k, 0, len(special) - 1)]))
        c = np.unique(np.concatenate([grid[gap > 1e-9 * yb], special]))
        self.c = c[(c >= 0) & (c <= d.fmax)]
        self.Lc = d.L(measure, self.c)

    def f1(self, f, pen):
        return float(self.d.L(self.m, [f])[0] + pen(np.array([f]))[0])

    def D(self, x, side, pen):
        """One-sided derivative of the objective at x: Lemma A for the measure, plus the penalty's."""
        return float(self.d.deriv(self.m, [x], side)[0]) + pen.d(x, side)

    def polish(self, f, pen, lo, hi):
        """From f, descend to where the one-sided derivative of the objective changes sign (a local minimum, at a kink
        or where the derivative is 0), located to 1e-15 ybar: a minimiser of values alone places a flat minimum only
        to about 1e-8 ybar. The bracket is found by steps growing from 1e-10 ybar."""
        yb = self.d.ybar
        # a derivative within 1e-12 of its scale (the mean weight, plus the penalty's slope) is 0 up to rounding
        scale = (2.0 * yb if self.m == "RMSE" else self.d.abar(self.m, f)) + abs(pen.d(f, +1)) + abs(pen.d(f, -1))
        z = 1e-12 * scale
        dr, dl = self.D(f, +1, pen), self.D(f, -1, pen)
        if dr >= -z and dl <= z:
            return f
        right = dr < -z
        g = (lambda x: self.D(x, +1, pen) + z) if right else (lambda x: z - self.D(x, -1, pen))
        end = hi if right else lo
        x1, step = f, 1e-10 * yb
        for _ in range(60):
            x2 = min(f + step, end) if right else max(f - step, end)
            g2 = g(x2)
            if g2 >= 0:
                if g2 == 0:
                    return x2
                a, b = (x1, x2) if right else (x2, x1)
                try:
                    r = brentq(g, a, b, xtol=1e-15 * yb, rtol=4 * np.finfo(float).eps, maxiter=200)
                except RuntimeError:  # a jump that brentq does not close in: bisection
                    for _ in range(200):
                        mid = 0.5 * (a + b)
                        if b - a <= 1e-15 * yb or not a < mid < b:
                            break
                        if g(mid) < 0:
                            a = mid
                        else:
                            b = mid
                    r = b
                # the sign change lies within 1e-15 ybar of r: take the point near it where the objective is lowest
                cands = [r, np.nextafter(r, -np.inf), np.nextafter(r, np.inf)]
                cands = [c for c in cands if lo <= c <= hi]
                return min(cands, key=lambda c: self.f1(c, pen))
            if x2 == end:
                return end
            x1, step = x2, step * 4
        return f

    def solve(self, pen, lo=0.0, hi=None):
        """(forecast, value): a global minimiser over [lo, hi]; among ties, the one nearest ybar."""
        d = self.d
        hi = d.fmax if hi is None else hi
        sel = (self.c >= lo - 1e-15) & (self.c <= hi + 1e-15)
        c = self.c[sel]
        Lv = self.Lc[sel]
        extra = np.array([x for x in (lo, hi) if not np.any(np.abs(c - x) <= 1e-15 * max(1.0, abs(x)))], float)
        if len(extra):  # an end that is not a candidate: add it, with its value
            c = np.concatenate([c, extra])
            Lv = np.concatenate([Lv, d.L(self.m, extra)])
            o = np.argsort(c)
            c, Lv = c[o], Lv[o]
        vals = Lv + pen(c)
        n = len(c)
        left = np.concatenate([[np.inf], vals[:-1]])
        right = np.concatenate([vals[1:], [np.inf]])
        loc = np.flatnonzero((vals <= left) & (vals <= right))
        loc = loc[np.argsort(vals[loc])][:2]
        refined = []
        for i in loc:
            a, b = c[max(i - 1, 0)], c[min(i + 1, n - 1)]
            if b > a:
                r = minimize_scalar(lambda f: self.f1(f, pen), bounds=(a, b), method="bounded",
                                    options={"xatol": 1e-9 * d.ybar})
                refined.append((float(r.fun), float(r.x)))
        vmin = min([float(vals.min())] + [v for v, _ in refined])
        tol = TIE * max(abs(vmin), 1e-300)
        tied = list(c[vals <= vmin + tol]) + [x for v, x in refined if v <= vmin + tol]
        f = float(min(tied, key=lambda x: (abs(x - d.ybar), x)))
        if isinstance(pen, Pen):
            fp = float(self.polish(f, pen, lo, hi))
            if self.f1(fp, pen) <= self.f1(f, pen):
                f = fp
        # snap to an actual when within 1e-7 ybar (a kink), if no worse
        j = np.searchsorted(d.v, f)
        for k in (j - 1, j):
            if 0 <= k < len(d.v) and abs(d.v[k] - f) <= 1e-7 * d.ybar and lo <= d.v[k] <= hi:
                if self.f1(d.v[k], pen) <= vmin + tol:
                    f = float(d.v[k])
        return f, self.f1(f, pen)


# ------------------------------------------------------------------ the checks on one draw
class Tally:
    def __init__(self):
        self.made = {c: 0 for c in CHECKS}
        self.fail = {c: 0 for c in CHECKS}
        self.failures = []
        self.jumps = {}

    def __call__(self, check, ok, **info):
        self.made[check] += 1
        if not bool(ok):
            self.fail[check] += 1
            if len(self.failures) < 20000:
                self.failures.append(dict(check=check, **info))


def lam_bar(d, measure, delta, Lfstar):
    """The bound of Result 1.4 with eta = mu(1 - delta)/2."""
    mu = d.ybar
    eta = mu * (1 - delta) / 2
    g0 = mu * (1 - delta) - eta
    if measure == "RMSE":
        K = 2 * (delta * mu + eta)
    elif measure == "MAE":
        K = 1.0
    elif measure == "MAPE":
        K = float((1.0 / np.abs(d.v)) @ d.w)
    elif measure == "sMAPE":
        K = 2.0 / g0
    else:
        K = 2.0 / (nu_of(measure) + g0)
    return mu * max(K, Lfstar / eta)


def level_ok(d, measure, f, q, lower_only=False, upper_only=False):
    """Q(f - tau ybar) - tau <= q <= Q(f + tau ybar) + tau (one side only when asked)."""
    lo_q = d.Q(measure, f, f - TAU * d.ybar - 1e-300)
    hi_q = d.Q(measure, f, f + TAU * d.ybar)
    ok_lo = lo_q - TAU <= q
    ok_hi = q <= hi_q + TAU
    if lower_only:
        return ok_hi, (lo_q, hi_q)
    if upper_only:
        return ok_lo, (lo_q, hi_q)
    return ok_lo and ok_hi, (lo_q, hi_q)


def check_levels(T, d, measure, f, problem, lam, delta, info):
    """The level the results name for a selected forecast f > 0 (Results 2.2, 2.4, 2.6, 2.7 and 1.9)."""
    if measure == "RMSE" or f <= TAU * d.ybar:
        return
    yb = d.ybar
    ab = d.abar(measure, f)
    if not ab > 0:
        return
    chk = quantile_check(measure)
    near_mean = abs(f - yb) <= TAU * yb
    meta = dict(info, measure=measure, problem=problem, lam=lam, delta=delta, f=f)
    if problem == "constrained":
        lo, hi = yb * (1 - delta), yb * (1 + delta)
        if abs(f - lo) <= TAU * yb:  # at the lower end: L'_+(f) >= 0, Q(f) >= 1/2
            ok, qq = level_ok(d, measure, f, 0.5, lower_only=True)
        elif abs(f - hi) <= TAU * yb:  # at the upper end: L'_-(f) <= 0, Q(f-) <= 1/2
            ok, qq = level_ok(d, measure, f, 0.5, upper_only=True)
        else:  # inside: a median of the weighted actuals
            ok, qq = level_ok(d, measure, f, 0.5)
        T(chk, ok, **meta, levels=qq)
        return
    s = lam / (yb * ab)
    if problem == "L1":
        if near_mean:
            ok1, q1 = level_ok(d, measure, f, 0.5 * (1 + s), upper_only=True)
            ok2, q2 = level_ok(d, measure, f, 0.5 * (1 - s), lower_only=True)
            T(chk, ok1 and ok2, **meta, levels=(q1, q2))
        else:
            q = 0.5 * (1 + s) if f < yb else 0.5 * (1 - s)
            ok, qq = level_ok(d, measure, f, q)
            T(chk, ok, **meta, q=q, levels=qq)
    elif problem == "squared":
        q = 0.5 * (1 - 2 * lam * (f - yb) / (yb ** 2 * ab))
        ok, qq = level_ok(d, measure, f, q)
        T(chk, ok, **meta, q=q, levels=qq)
    elif problem == "dead-zone":
        lo, hi = yb * (1 - delta), yb * (1 + delta)
        if abs(f - lo) <= TAU * yb:
            ok1, q1 = level_ok(d, measure, f, 0.5, lower_only=True)
            ok2, q2 = level_ok(d, measure, f, 0.5 * (1 + s), upper_only=True)
            T(chk, ok1 and ok2, **meta, levels=(q1, q2))
        elif abs(f - hi) <= TAU * yb:
            ok1, q1 = level_ok(d, measure, f, 0.5, upper_only=True)
            ok2, q2 = level_ok(d, measure, f, 0.5 * (1 - s), lower_only=True)
            T(chk, ok1 and ok2, **meta, levels=(q1, q2))
        else:
            q = 0.5 if lo < f < hi else (0.5 * (1 + s) if f < lo else 0.5 * (1 - s))
            ok, qq = level_ok(d, measure, f, q)
            T(chk, ok, **meta, q=q, levels=qq)


def delta0(d, measure):
    """(sign of L'(ybar), eta/ybar): both one-sided derivatives have that sign on [ybar - eta, ybar + eta].

    None when ybar is an actual or L'(ybar) = 0 (the conditions of Result 1.6 fail). eta is found on a grid of step
    1e-4 ybar out to 0.12 ybar, with the actuals in that range, and taken one grid step short of the first point where
    a one-sided derivative has another sign (conservative)."""
    yb = d.ybar
    if np.any(d.v == yb):
        return None
    d0 = float(d.deriv(measure, [yb], +1)[0])
    zero = 1e-12 * d.abar(measure, yb)  # a derivative this small is 0 up to rounding
    if abs(d0) <= zero:
        return None
    sgn = 1.0 if d0 > 0 else -1.0
    step = 1e-4 if measure in ("MAE", "MAPE") or len(d.v) <= 1000 else 2e-4
    t = np.arange(1, int(round(0.12 / step)) + 1) * step * yb
    pts = [yb + t, yb - t]
    near = d.v[np.abs(d.v - yb) <= 0.12 * yb]
    if measure not in ("MAE", "MAPE") and len(near) > 1000:  # kinks of size about 1/(y n): too small to matter
        near = near[:0]
    eta = 0.12 * yb
    for p in pts + [near]:
        if len(p) == 0:
            continue
        bad = np.zeros(len(p), bool)
        for side in (+1, -1):
            bad |= sgn * d.deriv(measure, p, side) <= zero
        if bad.any():
            eta = min(eta, float(np.min(np.abs(p[bad] - yb))))
    eta -= step * yb
    return sgn, max(eta, 0.0) / yb


def run_draw(T, d, setting, info, lam_counts):
    yb = d.ybar
    has_zero = bool(np.any(d.v == 0))
    has_neg = bool(d.v[0] < 0)
    measures = [m for m in MEASURES if not (m == "MAPE" and has_zero) and not (m.startswith("msMAPE") and has_neg)]
    sol = {}
    engines = {}
    jumped = {}
    same_as_smape = []
    for m in measures:
        if m.startswith("msMAPE") and "sMAPE" in sol and d.v[0] >= nu_of(m):
            # no actual below nu: msMAPE is sMAPE at every forecast (Lemma D (1)); the values are compared below on
            # every candidate, and the problems are not solved again, since the same function gives the same forecasts
            same_as_smape.append(m)
            sol[m] = sol["sMAPE"]
            lam_counts[m] = lam_counts.get(m, 0) + (1 if jumped.get("sMAPE") else 0)
            continue
        E = Engine(d, m, setting.discrete)
        engines[m] = E
        zero = Pen("zero", yb=yb)
        res = dict(fstar={}, L1={}, sq={}, dz={})
        dz0 = delta0(d, m) if m != "RMSE" else None
        for de in DELTAS:
            lo, hi = yb * (1 - de), yb * (1 + de)
            f, val = E.solve(zero, lo, hi)
            res["fstar"][de] = (f, val)
            meta = dict(info, measure=m, delta=de, problem="constrained")
            # H46: exists and lies in I; RMSE at ybar; Result 1.6 end; Result 1.7 price
            T("constrained target", lo - TAU * yb <= f <= hi + TAU * yb, **meta, what="in I", f=f)
            if m == "RMSE":
                T("constrained target", abs(f - yb) <= TAU * yb, **meta, what="RMSE at the mean", f=f)
            price = float(d.L("RMSE", [f])[0] - d.L("RMSE", [yb])[0])
            T("constrained target", price <= (de * yb) ** 2 * (1 + TAU) + 1e-12 * yb * yb, **meta, what="price bound",
              price=price)
            if dz0 is not None and de < dz0[1]:
                end = yb * (1 - dz0[0] * de)
                T("constrained target", abs(f - end) <= TAU * yb, **meta, what="Result 1.6 end", f=f, end=end,
                  delta0=dz0[1])
                T("constrained target", abs(price - (de * yb) ** 2) <= TAU * (de * yb) ** 2 + 1e-12 * yb * yb,
                  **meta, what="price used in full", price=price)
            check_levels(T, d, m, f, "constrained", 0.0, de, info)

        # weights: L1 grid over [0, 1.5 lambda-bar(0)], with the multiplier weights; squared over a wide range
        Lmu = float(d.L(m, [yb])[0])
        lb0 = lam_bar(d, m, 0.0, Lmu)
        l1 = [0.0] + list(lb0 * np.geomspace(1e-3, 1.5, 20)) + [lb0 * 1.01]
        sq = [0.0] + list(lb0 * np.geomspace(1e-3, 1e3, 20))
        mult = {}
        if m in ("RMSE", "MAE", "MAPE"):
            thr = yb * max(float(d.deriv(m, [yb], -1)[0]), -float(d.deriv(m, [yb], +1)[0]))
            if thr > 0:
                l1.append(thr * (1 + 1e-6))
            for de in DELTAS:
                f = res["fstar"][de][0]
                lo, hi = yb * (1 - de), yb * (1 + de)
                dm, dp = float(d.deriv(m, [f], -1)[0]), float(d.deriv(m, [f], +1)[0])
                if abs(f - lo) <= 1e-9 * yb and f < yb:
                    k1 = (max(0.0, yb * dm), yb * dp)
                    k2 = (max(0.0, yb * dm / (2 * de)), yb * dp / (2 * de))
                elif abs(f - hi) <= 1e-9 * yb and f > yb:
                    k1 = (max(0.0, -yb * dp), -yb * dm)
                    k2 = (max(0.0, -yb * dp / (2 * de)), -yb * dm / (2 * de))
                else:
                    k1 = k2 = (0.0, 0.0)
                mult[de] = (0.5 * (k1[0] + k1[1]) if k1[1] >= k1[0] else k1[0],
                            0.5 * (k2[0] + k2[1]) if k2[1] >= k2[0] else k2[0])
                l1.append(mult[de][0])
                sq.append(mult[de][1])
        else:
            thr = None
        l1, sq = sorted(set(l1)), sorted(set(sq))

        def path(lams, kind):
            out = []
            for lam in lams:
                pen = Pen("L1" if kind == "L1" else "squared", lam, yb)
                f, val = E.solve(pen)
                out.append((lam, f, val))
                check_levels(T, d, m, f, kind if kind == "L1" else "squared", lam, None, info)
            return out

        p1 = path(l1, "L1")
        p2 = path(sq, "squared")
        for name, p in (("L1", p1), ("squared", p2)):
            for (la, fa, _), (lb, fb, _) in zip(p[:-1], p[1:]):
                T("penalised forms", d.R(fb) <= d.R(fa) + TAU, **info, measure=m, problem=name, what="R nonincreasing",
                  lam=lb, f=fb, f_prev=fa)
        for lam, f, val in p1:
            if lam > lb0 * (1 + 1e-9):  # Result 1.4 at delta = 0: the L1 penalty above lambda-bar gives the mean
                T("penalised forms", abs(f - yb) <= TAU * yb, **info, measure=m, problem="L1", what="mean above lambda-bar",
                  lam=lam, f=f)
            if thr is not None and thr > 0 and lam >= thr * (1 + 1e-7):  # Result 1.2: the mean at a finite weight
                T("penalised forms", abs(f - yb) <= TAU * yb, **info, measure=m, problem="L1", what="mean at the weight",
                  lam=lam, f=f)
        if m in ("RMSE", "MAE", "MAPE"):
            for de in DELTAS:
                fs_, vs_ = res["fstar"][de]
                for kind, lam in (("L1", mult[de][0]), ("squared", mult[de][1])):
                    pen = Pen(kind, lam, yb)
                    fg, vg = E.solve(pen)
                    vf = E.f1(fs_, pen)
                    T("penalised forms", vf <= vg + TAU * abs(vg) + 1e-14, **info, measure=m, problem=kind, delta=de,
                      what="constrained target minimises at the multiplier weight", lam=lam, fstar=fs_, f=fg, vf=vf, vg=vg)
        # jumps of the L1 path (sMAPE, msMAPE)
        if m.startswith("sMAPE") or m.startswith("msMAPE"):
            jumps = 0
            for (la, fa, _), (lb, fb, _) in zip(p1[:-1], p1[1:]):
                if abs(fb - fa) > 1e-3 * yb:
                    a_, b_, fa_, fb_ = la, lb, fa, fb
                    for _ in range(30):
                        mid = 0.5 * (a_ + b_)
                        fm, _v = E.solve(Pen("L1", mid, yb))
                        if abs(fm - fa_) <= abs(fm - fb_):
                            a_, fa_ = mid, fm
                        else:
                            b_, fb_ = mid, fm
                        if b_ - a_ <= 1e-9 * max(b_, 1e-300) or abs(fb_ - fa_) <= 1e-3 * yb:
                            break
                    if abs(fb_ - fa_) > 1e-3 * yb:
                        jumps += 1
            lam_counts[m] = lam_counts.get(m, 0) + (1 if jumps else 0)
            jumped[m] = bool(jumps)
        # dead-zone, every measure
        for de in DELTAS:
            fs_, vs_ = res["fstar"][de]
            lo, hi = yb * (1 - de), yb * (1 + de)
            lb = lam_bar(d, m, de, vs_)
            lams = list(lb * np.geomspace(1e-3, 0.5, 4)) + [1.01 * lb, 10 * lb]
            prev = None
            for lam in lams:
                pen = Pen("dead-zone", lam, yb, lo, hi)
                f, val = E.solve(pen)
                check_levels(T, d, m, f, "dead-zone", lam, de, info)
                if prev is not None:
                    T("penalised forms", d.R(f) <= d.R(prev) + TAU, **info, measure=m, problem="dead-zone", delta=de,
                      what="R nonincreasing", lam=lam, f=f, f_prev=prev)
                prev = f
                if lam > lb:
                    T("penalised forms", lo - TAU * yb <= f <= hi + TAU * yb and abs(val - vs_) <= TAU * abs(vs_) + 1e-14,
                      **info, measure=m, problem="dead-zone", delta=de, what="exact above lambda-bar", lam=lam, f=f,
                      val=val, fstar=fs_, vstar=vs_)
                    out_lo = E.solve(pen, 0.0, lo * (1 - 1e-9))[1] if lo > 0 else np.inf
                    out_hi = E.solve(pen, hi * (1 + 1e-9), d.fmax)[1]
                    T("penalised forms", min(out_lo, out_hi) >= vs_ - TAU * abs(vs_) - 1e-14, **info, measure=m,
                      problem="dead-zone", delta=de, what="outside I above lambda-bar", lam=lam,
                      out=min(out_lo, out_hi), vstar=vs_)
        # Lemma A: derivative from the weights against a numerical derivative, away from the actuals
        if m != "RMSE":
            for t in (-0.1, -0.05, 0.0, 0.05, 0.1):
                g = yb * (1 + t)
                hstep = 1e-7 * yb
                if np.any(np.abs(d.v - g) <= 10 * hstep) or g <= 2 * hstep:
                    continue
                num = float((d.L(m, [g + hstep])[0] - d.L(m, [g - hstep])[0]) / (2 * hstep))
                ab = d.abar(m, g)
                form = ab * (2 * d.Q(m, g, g) - 1)
                T(quantile_check(m), abs(num - form) <= TAU * max(ab, abs(form), 1e-300), **info, measure=m,
                  what="derivative = abar (2Q - 1)", g=g, num=num, form=form)
        sol[m] = res

    # msMAPE beside sMAPE (Result 2.7, Lemma D); only on draws with no negative actual
    if "sMAPE" in engines and not has_neg:
        Es = engines["sMAPE"]
        for m in MEASURES:
            if not m.startswith("msMAPE") or m not in sol:
                continue
            nu = nu_of(m)
            Lm = engines[m].Lc if m in engines else d.L(m, Es.c)
            below = float(d.w[d.v < nu].sum())
            gap = float(np.max(np.abs(Lm - Es.Lc)))
            T("msMAPE", gap <= below + 1e-12, **info, measure=m, what="Lemma D (2)", gap=gap, below=below)
            if below == 0:
                T("msMAPE", gap <= 1e-12, **info, measure=m, what="Lemma D (1) values", gap=gap)
            if not np.any(d.v == yb):
                dn = float(d.deriv(m, [yb], +1)[0])
                ds = float(d.deriv("sMAPE", [yb], +1)[0])
                if nu <= yb / 3:
                    ok = (dn - ds > 0) if below > 0 else abs(dn - ds) <= 1e-12 * max(abs(ds), 1e-300)
                    T("msMAPE", ok, **info, measure=m, what="Lemma D (3)", dn=dn, ds=ds, below=below)
                pos = d.v[d.v > 0]
                if setting.kind == "intermittent" and (len(pos) == 0 or pos.min() >= nu):
                    zeros = float(d.w[d.v == 0].sum())
                    zt = zeros * nu / (yb + nu) ** 2
                    s = ds + zt
                    # within tau of the size of the terms summed, so that a side that is 0 leaves room for rounding
                    T("msMAPE", abs(dn - s) <= TAU * max(abs(dn), abs(ds), zt, 1e-300), **info, measure=m,
                      what="Result 2.7 sum", dn=dn, sum=s)
    return sol


# ------------------------------------------------------------------ one setting and n
def one_block(args):
    which, index, n, ndraws = args
    setting = get_settings(which)[index]
    T = Tally()
    skipped = 0
    lam_counts = {}
    used = 0
    for nn, block in draws(setting, index, NS, REPS_A):
        if nn != n:
            continue
        for r in range(ndraws):
            y = block[r]
            if not y.mean() > 0:
                skipped += 1
                continue
            used += 1
            d = Draw(y, setting.discrete)
            run_draw(T, d, setting, dict(setting=setting.name, n=n, draw=r), lam_counts)
        break
    return dict(index=index, n=n, setting=setting.name, made=T.made, fail=T.fail, failures=T.failures,
                skipped=skipped, used=used, jumps=lam_counts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--settings", default="simulation", choices=["simulation", "exploration"])
    ap.add_argument("--draws", type=int, default=100)
    ap.add_argument("--ns", default=",".join(str(n) for n in NS))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--figures", action="store_true")
    a = ap.parse_args()
    ns = [int(x) for x in a.ns.split(",")]
    settings = get_settings(a.settings)
    tasks = [(a.settings, i, n, a.draws) for i in range(len(settings)) for n in ns]
    tasks.sort(key=lambda t: -(t[2] * (1 if settings[t[1]].discrete else 30)))
    with Pool(a.workers) as pool:
        blocks = list(pool.imap_unordered(one_block, tasks))
    blocks.sort(key=lambda b: (b["index"], b["n"]))
    run_dir = os.environ.get("CLAIMSET_RUN_DIR", ".")

    made = {c: sum(b["made"][c] for b in blocks) for c in CHECKS}
    fail = {c: sum(b["fail"][c] for b in blocks) for c in CHECKS}
    results = []
    for c in CHECKS:
        results.append({"variable": "comparisons failing", "value": fail[c], "conditions": {"check": c}})
        results.append({"variable": "comparisons made", "value": made[c], "conditions": {"check": c}})
    results.append({"variable": "draws skipped for a mean that is not positive",
                    "value": sum(b["skipped"] for b in blocks), "conditions": {}})
    for b in blocks:
        for m in MEASURES:
            if m == "sMAPE" or m.startswith("msMAPE"):
                results.append({"variable": "draws where the L1 path jumps", "value": b["jumps"].get(m, 0),
                                "conditions": {"setting": b["setting"], "n": b["n"], "measure": m}})
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(results, fh)
    with open(os.path.join(run_dir, "by_setting.csv"), "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["setting", "n", "draws used", "draws skipped"] + [f"{c}: made" for c in CHECKS]
                    + [f"{c}: failing" for c in CHECKS])
        for b in blocks:
            wr.writerow([b["setting"], b["n"], b["used"], b["skipped"]] + [b["made"][c] for c in CHECKS]
                        + [b["fail"][c] for c in CHECKS])
    fails = [f for b in blocks for f in b["failures"]]
    with open(os.path.join(run_dir, "failures.jsonl"), "w") as fh:
        for f in fails:
            fh.write(json.dumps(f, default=float) + "\n")
    for c in CHECKS:
        print(f"{c:<24} made {made[c]:>9}  failing {fail[c]:>7}")
    print("draws skipped", sum(b["skipped"] for b in blocks))
    for f in fails[:30]:
        print("  ", json.dumps(f, default=float)[:400])
    if a.figures:
        import figures
        figures.draw_all(a.settings, run_dir)


if __name__ == "__main__":
    main()
