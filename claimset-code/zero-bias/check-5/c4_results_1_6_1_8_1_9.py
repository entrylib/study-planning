"""Check 5, script 4: Results 1.6, 1.8 and 1.9 for msMAPE with real-valued actuals.

Checks
  R6  Result 1.6: with P(y=mu)=0 and L'(mu) != 0, for small delta the constrained target is unique and
      equals mu(1 - sgn(L'(mu)) delta); actuals with a heavy negative part, atoms elsewhere allowed
  R8  Result 1.8: at a constrained target path of two periods (positive forecasts, no atoms there) the
      derivatives of the two periods are equal, = -kappa, with the stated sign of kappa
  R9  Result 1.9: with P(y_t < -nu) = 0 (negative actuals in (-nu, 0) allowed) the weighted actuals are a
      distribution and Q(f_t) = (1 - kappa/abar_t)/2; with P(y_t < -nu) > 0 the first-order condition
      still holds but Q is not a distribution function
Run: python3 -I c4_results_1_6_1_8_1_9.py
"""
import math
import numpy as np
from scipy.optimize import minimize_scalar

GLX, GLW = np.polynomial.legendre.leggauss(20)
ok_all = True


def report(name, ok, extra=""):
    global ok_all
    ok_all = ok_all and bool(ok)
    print(f"[{'ok' if ok else 'FAIL'}] {name} {extra}")


def s_nu(y, f, nu):
    return np.abs(f - y) / (f + np.maximum(y, nu))


def a_nu(y, f, nu):
    y = np.asarray(y, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(y >= nu, 2 * y / (y + f) ** 2, (nu + y) / (f + nu) ** 2)


class Disc:
    def __init__(self, name, ys, ps):
        self.name, self.ys, self.ps = name, np.array(ys, float), np.array(ps, float)
        assert abs(self.ps.sum() - 1) < 1e-12
        self.mean = float(self.ys @ self.ps)

    def E(self, g, breaks=()):
        return float(self.ps @ g(self.ys))

    def atoms(self):
        return [float(v) for v in self.ys]


class Cont:
    def __init__(self, name, pdf, lo, hi, mean, panel, kinks=()):
        self.name, self.pdf, self.lo, self.hi, self.mean, self.panel, self.kinks = name, pdf, lo, hi, mean, panel, tuple(kinks)

    def E(self, g, breaks=()):
        pts = np.unique([self.lo, self.hi] + [b for b in tuple(breaks) + self.kinks if self.lo < b < self.hi])
        edges = [pts[:1]]
        for a, b in zip(pts[:-1], pts[1:]):
            n = max(1, int(math.ceil((b - a) / self.panel)))
            edges.append(np.linspace(a, b, n + 1)[1:])
        e = np.concatenate(edges)
        mid, half = (e[1:] + e[:-1]) / 2, (e[1:] - e[:-1]) / 2
        x = (mid[:, None] + half[:, None] * GLX[None, :]).ravel()
        w = (half[:, None] * GLW[None, :]).ravel()
        return float(np.sum(w * g(x) * self.pdf(x)))

    def atoms(self):
        return []


def normal(mu, c):
    s = c * mu
    return Cont(f"normal({mu:g}, c={c})", lambda x: np.exp(-0.5 * ((x - mu) / s) ** 2) / (s * math.sqrt(2 * math.pi)),
                mu - 12 * s, mu + 12 * s, mu, s / 3)


def laplace(mu, c):
    b = c * mu / math.sqrt(2)
    return Cont(f"Laplace({mu:g}, c={c})", lambda x: np.exp(-np.abs(x - mu) / b) / (2 * b), mu - 45 * b, mu + 45 * b, mu, b / 2,
                kinks=(mu,))


def unif(lo, hi):
    return Cont(f"uniform[{lo:g}, {hi:g}]", lambda x: np.full_like(x, 1 / (hi - lo)), lo, hi, (lo + hi) / 2, (hi - lo) / 40)


def shifted_exp(shift, scale):
    return Cont(f"{shift:g} + Exp(mean {scale:g})", lambda x: np.exp(-(x - shift) / scale) / scale, shift, shift + 45 * scale,
                shift + scale, scale / 4)


def L(dist, f, nu):
    return dist.E(lambda y: s_nu(y, f, nu), breaks=(f, nu))


def dL(dist, f, nu, side=0):
    if side > 0:
        sg = lambda y: np.where(y <= f, 1.0, -1.0)
    elif side < 0:
        sg = lambda y: np.where(y < f, 1.0, -1.0)
    else:
        sg = lambda y: np.sign(f - y)
    return dist.E(lambda y: a_nu(y, f, nu) * sg(y), breaks=(f, nu))


def dL_smape(dist, f):
    """Derivative of expected sMAPE at f > 0: 2 E[w sgn], w = y/(y+f)^2 for y > 0 and 0 otherwise."""
    def g(y):
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.where(y > 0, 2 * y / (y + f) ** 2, 0.0) * np.sign(f - y)
    return dist.E(g, breaks=(f, 0.0))


MU = 100.0

# ---- R6 -----------------------------------------------------------------------------------------
print("R6 Result 1.6: small tolerance; target on a grid of A_delta (401 points and the atoms in it)")
dists = [
    Disc("two-point {-900: .1, 211.11: .9}", [-900.0, 1900 / 9], [0.1, 0.9]),
    Disc("two-point {-50: .6, 325: .4}", [-50.0, 325.0], [0.6, 0.4]),
    Disc("two-point {-1e6: 1e-4, 200.02}", [-1e6, 200 / (1 - 1e-4)], [1e-4, 1 - 1e-4]),
    Disc("four-point {-400: .2, 5: .3, 150: .3, 667.5: .2}", [-400.0, 5.0, 150.0, 667.5], [0.2, 0.3, 0.3, 0.2]),
    Disc("four-point {-30: .3, 0: .3, 90: .2, 455: .2}", [-30.0, 0.0, 90.0, 455.0], [0.3, 0.3, 0.2, 0.2]),
    Disc("atoms next to mu {-120: .2, 99.9: .3, 100.1: .3, 320: .2}", [-120.0, 99.9, 100.1, 320.0], [0.2, 0.3, 0.3, 0.2]),
    normal(MU, 0.3), normal(MU, 1.5), laplace(MU, 0.3), laplace(MU, 1.5),
    unif(MU - 1.5 * math.sqrt(3) * MU, MU + 1.5 * math.sqrt(3) * MU),
    shifted_exp(-20.0, 120.0), shifted_exp(-200.0, 300.0),
]
deltas = [1e-5, 1e-4, 1e-3, 1e-2, 0.05, 0.2]
all_ok, flips = True, []
for nu in [1.0, 10.0, 100.0]:
    for d in dists:
        assert abs(d.mean - MU) < 1e-8, (d.name, d.mean)
        assert MU not in d.atoms()
        slope = dL(d, MU, nu)
        assert abs(dL(d, MU, nu, +1) - dL(d, MU, nu, -1)) < 1e-15
        sg = math.copysign(1.0, slope)
        ssm = dL_smape(d, MU)
        if ssm != 0 and math.copysign(1.0, ssm) != sg:
            flips.append((nu, d.name, slope, ssm))
        held = []
        for dl in deltas:
            lo, hi = MU * (1 - dl), MU * (1 + dl)
            grid = np.unique(np.concatenate([np.linspace(lo, hi, 401), [v for v in d.atoms() if lo <= v <= hi]]))
            Lg = np.array([L(d, f, nu) for f in grid])
            pred = MU * (1 - sg * dl)
            i = int(np.argmin(Lg))
            order = np.sort(Lg)
            # unique minimiser at the predicted end, and L strictly monotone on the grid of A_delta
            mono = np.all(np.diff(Lg) * sg > 0)
            held.append(bool(abs(grid[i] - pred) < 1e-12 and order[1] > order[0] and mono))
        first_fail = next((dl for dl, h in zip(deltas, held) if not h), None)
        small_ok = held[0] and held[1]
        all_ok = all_ok and small_ok
        print(f"   nu={nu:<4g} {d.name:<58s} L'(mu)={slope:+.3e} -> target mu(1{'-' if sg > 0 else '+'}delta); "
              f"holds for delta = {[dl for dl, h in zip(deltas, held) if h]}"
              + ("" if first_fail is None else f"; not at {first_fail:g} (delta_0 is below it)"))
report("R6 for delta = 1e-5 and 1e-4 the constrained target is the predicted end, unique, L strictly monotone", all_ok)
print("   cases where actuals below nu change the direction against sMAPE (L_nu'(mu) and L_sMAPE'(mu) of opposite sign):")
for nu, name, a, b in flips:
    print(f"      nu={nu:g} {name}: L_nu'(mu)={a:+.3e}, L_sMAPE'(mu)={b:+.3e}")

# ---- R8, R9 ---------------------------------------------------------------------------------------


def solve_path(d1, d2, nu, delta):
    """Constrained target path of two periods: minimise L1(f1)+L2(f2), |f1+f2-(mu1+mu2)| <= delta (mu1+mu2)."""
    tot = d1.mean + d2.mean
    S_lo, S_hi = tot * (1 - delta), tot * (1 + delta)

    def best_for(S):
        phi = lambda f1: L(d1, f1, nu) + L(d2, S - f1, nu)
        g = np.linspace(0, S, 241)
        v = np.array([phi(x) for x in g])
        i = int(np.argmin(v))
        a, b = g[max(i - 1, 0)], g[min(i + 1, g.size - 1)]
        r = minimize_scalar(phi, bounds=(a, b), method="bounded", options={"xatol": 1e-11})
        return (r.fun, r.x) if r.fun <= v[i] else (v[i], g[i])

    Ss = np.unique(np.concatenate([np.linspace(S_lo, S_hi, 9 if delta > 0 else 1)]))
    vals = [best_for(S) for S in Ss]
    j = int(np.argmin([v[0] for v in vals]))
    S = Ss[j]
    if delta > 0 and 0 < j < len(Ss) - 1:                 # interior total: refine S
        r = minimize_scalar(lambda S: best_for(S)[0], bounds=(Ss[j - 1], Ss[j + 1]), method="bounded", options={"xatol": 1e-9})
        S = r.x
    val, f1 = best_for(S)
    side = "equality" if delta == 0 else ("upper" if abs(S - S_hi) < 1e-7 else "lower" if abs(S - S_lo) < 1e-7 else "none")
    return f1, S - f1, val, side, (S_lo, S_hi)


def check_local_min(d1, d2, nu, f1, f2, val, band, rng):
    """No feasible path within 0.5 of (f1, f2) has a lower total."""
    worst = 0.0
    for _ in range(300):
        r = 10 ** rng.uniform(-4, -0.3)
        th = rng.uniform(0, 2 * math.pi)
        g1, g2 = f1 + r * math.cos(th), f2 + r * math.sin(th)
        if g1 < 0 or g2 < 0:
            continue
        s = g1 + g2
        if s < band[0]:
            g1, g2 = g1 + (band[0] - s) / 2, g2 + (band[0] - s) / 2
        if s > band[1]:
            g1, g2 = g1 - (s - band[1]) / 2, g2 - (s - band[1]) / 2
        worst = min(worst, L(d1, g1, nu) + L(d2, g2, nu) - val)
    return worst


def Q_curve(d, f, nu, xs):
    abar = d.E(lambda y: a_nu(y, f, nu), breaks=(f, nu))
    return abar, np.array([d.E(lambda y: a_nu(y, f, nu) * (y <= x), breaks=(f, nu, x)) for x in xs]) / abar


settings = [
    ("A: actuals below -nu (symmetric)", normal(100.0, 1.5), laplace(60.0, 1.0), 10.0),
    ("B: no actual below -nu, negative actuals in (-nu,0)", unif(-8.0, 208.0), unif(-9.0, 129.0), 10.0),
    ("C: actuals below -nu (right-skewed)", shifted_exp(-20.0, 120.0), shifted_exp(-15.0, 75.0), 10.0),
    ("D: one period of each kind", unif(-8.0, 208.0), normal(60.0, 1.0), 10.0),
]
rng = np.random.default_rng(5)
print("\nR8/R9 forecast paths of two periods, nu = 10")
ok8, ok9, okq = True, True, True
for label, d1, d2, nu in settings:
    for delta in [0.0, 0.05, 0.3]:
        f1, f2, val, side, band = solve_path(d1, d2, nu, delta)
        g1, g2 = dL(d1, f1, nu), dL(d2, f2, nu)
        kappa = -(g1 + g2) / 2
        loc = check_local_min(d1, d2, nu, f1, f2, val, band, rng)
        sign_ok = (side == "upper" and kappa >= -1e-9) or (side == "lower" and kappa <= 1e-9) or \
                  (side == "none" and abs(kappa) < 1e-7) or side == "equality"
        eq = abs(g1 - g2) < 2e-8
        ok8 = ok8 and eq and sign_ok and loc > -1e-10 and f1 > 0 and f2 > 0
        row = [f"   {label}; delta={delta:g}: path=({f1:.4f}, {f2:.4f}), side {side}, L1'={g1:+.3e}, L2'={g2:+.3e}, "
               f"kappa={kappa:+.3e}, lowest nearby feasible total minus optimum {loc:+.1e}"]
        for t, (d, f) in enumerate([(d1, f1), (d2, f2)], 1):
            xs = np.linspace(d.lo, d.hi, 400)
            abar, Q = Q_curve(d, f, nu, xs)
            Qf = d.E(lambda y: a_nu(y, f, nu) * (y <= f), breaks=(f, nu)) / abar
            level = 0.5 * (1 - kappa / abar)
            p_below = d.E(lambda y: (y < -nu) * 1.0, breaks=(-nu,))
            ident = abs(Qf - level) < 1e-6
            ok9 = ok9 and ident
            is_df = np.all(np.diff(Q) >= -1e-12) and Q.min() >= -1e-12 and abs(Q[-1] - 1) < 1e-9
            if p_below == 0:
                okq = okq and is_df and abar > 0 and 0 <= level <= 1
            else:
                okq = okq and (not is_df)
            row.append(f"        period {t} ({d.name}): P(y<-nu)={p_below:.3f}, abar={abar:.3e}, Q(f)={Qf:.6f}, "
                       f"(1-kappa/abar)/2={level:.6f}, min Q={Q.min():+.4f}, Q is a distribution function: {bool(is_df)}")
        print("\n".join(row))
report("R8 the two derivatives are equal (= -kappa), kappa has the sign of the active side, and the path is a local minimum", ok8)
report("R9a Q_t(f_t) = (1 - kappa/abar_t)/2 in every period (also with negative weights, as algebra)", ok9)
report("R9b Q_t is a distribution function exactly in the periods with P(y_t < -nu) = 0", okq)

# with a heavy negative atom the expected weight itself can be negative: the condition 0 < abar fails
d = Disc("two-point {-900: .1, 211.11: .9}", [-900.0, 1900 / 9], [0.1, 0.9])
for nu in [1.0, 10.0]:
    f = 100.0
    abar = d.E(lambda y: a_nu(y, f, nu))
    part = d.E(lambda y: a_nu(y, f, nu) * (y <= f))
    print(f"   {d.name}, nu={nu:g}, f=100: abar={abar:+.5f}, E[a 1(y<=f)]={part:+.5f}, 'Q(f)'={part / abar:+.3f}, "
          f"L'(f)={dL(d, f, nu):+.5f}")
print("   -> with an atom below -nu the 'level' is outside [0,1]: the first-order condition is not a quantile, as the text says")

print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED")
