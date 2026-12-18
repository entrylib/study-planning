"""Check 5, script 5: Result 2.7 (bullets "Negative actuals", "Relation to sMAPE", "Symmetric",
"Weighted quantile"), the added sentence of Lemma D (3), and the Summary row for symmetric actuals.

Checks
  T1  the bound L_nu(f) <= 1 + E[(-y-nu)_+]/(f+nu), and that L_nu can exceed 1
  T2  msMAPE against sMAPE with negative actuals: the terms differ by (|y|-nu)/(f+nu); where the bound
      |L_nu - L_sMAPE| <= P(y<nu) of Lemma D (2) fails and where it still holds
  T3  Lemma D (3), added sentence: L_nu'(mu) - L_sMAPE'(mu) = E[d(y) 1{0<=y<nu}] + E[(nu+y) 1{y<0}]/(mu+nu)^2,
      and the extra term takes either sign
  T4  Symmetric actuals, nu <= mu: the symmetry formula for L_nu'(mu), its sign, and the constrained target
      mu(1+delta) for small delta; where the interior minimum above mu lies (so how small delta_0 is)
  T5  Weighted quantile: with no actual below -nu, Q_f is a distribution function and
      L_nu'(f) = abar(f) (2 Q_f(f) - 1); a zero and an actual in (-nu,0) lower the weighted quantile
  T6  observation: symmetric actuals with nu > mu
Actuals: mean 100; normal, Laplace, uniform, logistic with c in {0.3, 0.5, 1, 1.5}; symmetric two-point.
Run: python3 -I c5_result_2_7_summary.py
"""
import math
import numpy as np
from scipy.optimize import brentq

GLX, GLW = np.polynomial.legendre.leggauss(20)
ok_all = True


def report(name, ok, extra=""):
    global ok_all
    ok_all = ok_all and bool(ok)
    print(f"[{'ok' if ok else 'FAIL'}] {name} {extra}")


def s_nu(y, f, nu):
    return np.abs(f - y) / (f + np.maximum(y, nu))


def s_smape(y, f):
    den = np.abs(y) + np.abs(f)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den > 0, np.abs(y - f) / den, 0.0)


def a_nu(y, f, nu):
    y = np.asarray(y, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(y >= nu, 2 * y / (y + f) ** 2, (nu + y) / (f + nu) ** 2)


def w2(y, f):
    """2 w(y,f), the sMAPE weight."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(y > 0, 2 * y / (y + f) ** 2, 0.0)


class Disc:
    def __init__(self, name, ys, ps):
        self.name, self.ys, self.ps = name, np.array(ys, float), np.array(ps, float)
        assert abs(self.ps.sum() - 1) < 1e-12
        self.mean = float(self.ys @ self.ps)

    def E(self, g, breaks=()):
        return float(self.ps @ g(self.ys))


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


def normal(mu, c):
    s = c * mu
    return Cont(f"normal c={c}", lambda x: np.exp(-0.5 * ((x - mu) / s) ** 2) / (s * math.sqrt(2 * math.pi)),
                mu - 12 * s, mu + 12 * s, mu, s / 3)


def laplace(mu, c):
    b = c * mu / math.sqrt(2)
    return Cont(f"Laplace c={c}", lambda x: np.exp(-np.abs(x - mu) / b) / (2 * b), mu - 45 * b, mu + 45 * b, mu, b / 2,
                kinks=(mu,))


def uniform(mu, c):
    h = math.sqrt(3) * c * mu
    return Cont(f"uniform c={c}", lambda x: np.full_like(x, 1 / (2 * h)), mu - h, mu + h, mu, h / 20)


def logistic(mu, c):
    s = c * mu * math.sqrt(3) / math.pi
    return Cont(f"logistic c={c}", lambda x: 0.25 / s / np.cosh((x - mu) / (2 * s)) ** 2, mu - 45 * s, mu + 45 * s, mu, s / 2)


def unif(lo, hi):
    return Cont(f"uniform[{lo:g}, {hi:g}]", lambda x: np.full_like(x, 1 / (hi - lo)), lo, hi, (lo + hi) / 2, (hi - lo) / 40)


def shifted_exp(shift, scale):
    return Cont(f"{shift:g} + Exp(mean {scale:g})", lambda x: np.exp(-(x - shift) / scale) / scale, shift, shift + 45 * scale,
                shift + scale, scale / 4)


def L(dist, f, nu):
    return dist.E(lambda y: s_nu(y, f, nu), breaks=(f, nu))


def Ls(dist, f):
    return dist.E(lambda y: s_smape(y, f), breaks=(f, 0.0))


def dL(dist, f, nu):
    return dist.E(lambda y: a_nu(y, f, nu) * np.sign(f - y), breaks=(f, nu))


def dLs(dist, f):
    return dist.E(lambda y: w2(y, f) * np.sign(f - y), breaks=(f, 0.0))


MU = 100.0
NUS = [1.0, 10.0, 100 / 3, 50.0, 100.0]
sym = [mk(MU, c) for mk in (normal, laplace, uniform, logistic) for c in (0.3, 0.5, 1.0, 1.5)]
other = [
    Disc("two-point {-900: .1, 211.11: .9}", [-900.0, 1900 / 9], [0.1, 0.9]),
    Disc("two-point {-50: .6, 325: .4}", [-50.0, 325.0], [0.6, 0.4]),
    Disc("two-point {-1e6: 1e-4, 200.02}", [-1e6, 200 / (1 - 1e-4)], [1e-4, 1 - 1e-4]),
    Disc("four-point {-30: .3, 0: .3, 90: .2, 455: .2}", [-30.0, 0.0, 90.0, 455.0], [0.3, 0.3, 0.2, 0.2]),
    shifted_exp(-20.0, 120.0), shifted_exp(-200.0, 300.0), unif(-8.0, 208.0),
]

# ---- T1 -----------------------------------------------------------------------------------------
print("T1 L_nu(f) <= 1 + E[(-y-nu)_+]/(f+nu)")
fs = [0.0, 1e-6, 1.0, 10.0, 50.0, 100.0, 150.0, 400.0, 1e4, 1e7]
worst, biggest = -np.inf, (0, None)
for nu in NUS:
    for d in sym + other:
        Eneg = d.E(lambda y: np.maximum(-y - nu, 0.0), breaks=(-nu,))
        for f in fs:
            v = L(d, f, nu)
            worst = max(worst, v - (1 + Eneg / (f + nu)))
            if v > biggest[0]:
                biggest = (v, (d.name, nu, f, 1 + Eneg / (f + nu)))
report("T1a the bound holds at every forecast tried", worst <= 1e-9, f"(largest L - bound = {worst:.2e})")
report("T1b L_nu exceeds 1", biggest[0] > 1, f"(largest: L_nu = {biggest[0]:.4f} for {biggest[1][0]}, nu={biggest[1][1]:g}, f={biggest[1][2]:g}; bound {biggest[1][3]:.4f})")
d = normal(MU, 1.5)
print("   normal c=1.5, nu=10: " + ", ".join(f"L({f:g})={L(d, f, 10.0):.4f}" for f in [0, 10, 100, 1000, 1e5]))

# ---- T2 -----------------------------------------------------------------------------------------
print("\nT2 msMAPE against sMAPE with negative actuals")
rng = np.random.default_rng(5)
y = -np.exp(rng.uniform(-6, 12, 200000))
f = np.exp(rng.uniform(-9, 12, 200000))
nu = np.exp(rng.uniform(-3, 6, 200000))
diff = s_nu(y, f, nu) - s_smape(y, f)
pred = (np.abs(y) - nu) / (f + nu)
report("T2a for y<0<f: sMAPE term is 1 and the two terms differ by (|y|-nu)/(f+nu)",
       np.allclose(s_smape(y, f), 1.0, rtol=0, atol=1e-15) and np.allclose(diff, pred, rtol=1e-9, atol=1e-12),
       f"(largest difference in the sample {diff.max():.3e}: unbounded)")
print("   distribution, nu: sup over f of |L_nu - L_sMAPE|, against P(y<nu)")
fails, holds = [], []
fscan = np.concatenate([[1e-9, 1e-6, 1e-3], np.linspace(0.01, 400, 400)])
cases = [(dd, nv) for dd in other + [normal(MU, 1.5), normal(MU, 0.3)] for nv in (1.0, 10.0, 100.0)]
cases += [(Disc("{-15: .5, 215: .5} (negative actuals within [-2nu,0))", [-15.0, 215.0], [0.5, 0.5]), 10.0),
          (Disc("{-20: .5, 220: .5} (y = -2nu)", [-20.0, 220.0], [0.5, 0.5]), 10.0),
          (Disc("{-30: .5, 230: .5} (y = -3nu)", [-30.0, 230.0], [0.5, 0.5]), 10.0)]
for dd, nv in cases:
    gap = max(abs(L(dd, ff, nv) - Ls(dd, ff)) for ff in fscan)
    pb = dd.E(lambda yy: (yy < nv) * 1.0, breaks=(nv,))
    p2 = dd.E(lambda yy: (yy < -2 * nv) * 1.0, breaks=(-2 * nv,))
    (fails if gap > pb + 1e-12 else holds).append((dd.name, nv, gap, pb, p2))
    print(f"      {dd.name:<52s} nu={nv:<5g} sup|L_nu-L_s|={gap:<10.4f} P(y<nu)={pb:.4f}  P(y<-2nu)={p2:.4f}  "
          f"{'bound FAILS' if gap > pb + 1e-12 else 'bound holds'}")
report("T2b the bound of Lemma D (2) fails for some actuals with negative values", len(fails) > 0,
       f"({len(fails)} of {len(cases)} cases)")
report("T2c ... but not for all: it holds in every case tried with no actual below -2nu, negative actuals included",
       any(h[4] == 0 and h[3] > 0 for h in holds) and all(c[4] > 0 for c in fails),
       f"({sum(1 for h in holds if h[4] == 0)} cases with P(y<-2nu)=0 hold; every failing case has P(y<-2nu)>0)")
# why: pointwise, |s_nu - s| <= 1{y<nu} for every y >= -2nu and every f >= 0
yy = np.concatenate([-2 * np.ones(1), rng.uniform(-2, 0, 300000), rng.uniform(0, 1, 300000), np.exp(rng.uniform(0, 8, 100000)), [0.0, 1.0]])
ff = np.concatenate([np.zeros(1), np.exp(rng.uniform(-12, 10, yy.size - 1))])
ff[1:1000] = 0.0
gap = np.abs(s_nu(yy, ff, 1.0) - s_smape(yy, ff))
report("T2d pointwise |s_nu - s| <= 1{y<nu} for y >= -2nu and f >= 0 (nu = 1; the terms scale)",
       np.all(gap <= (yy < 1.0) + 1e-12), f"(largest gap {gap.max():.6f}; so Lemma D (2) holds whenever P(y < -2nu) = 0)")

# ---- T3 -----------------------------------------------------------------------------------------
print("\nT3 Lemma D (3) with negative actuals (nu <= mu/3): the slope difference and its extra term")
ok3, signs = True, set()
for dd in other + [normal(MU, 1.5), laplace(MU, 0.5), Disc("{-15: .5, 215: .5}", [-15.0, 215.0], [0.5, 0.5])]:
    for nv in (1.0, 10.0, 100 / 3):
        lhs = dL(dd, MU, nv) - dLs(dd, MU)
        old = dd.E(lambda yy: ((yy >= 0) & (yy < nv)) * ((nv + yy) / (MU + nv) ** 2 - w2(yy, MU)), breaks=(0.0, nv))
        extra = dd.E(lambda yy: (yy < 0) * (nv + yy), breaks=(0.0,)) / (MU + nv) ** 2
        ok3 = ok3 and abs(lhs - old - extra) < 1e-12 and old >= -1e-15
        signs.add(int(np.sign(round(extra, 15))))
        print(f"      {dd.name:<44s} nu={nv:<7.4g} L_nu'-L_s'={lhs:+.3e} = part on [0,nu) {old:+.3e} + extra {extra:+.3e}")
report("T3 decomposition exact; the part on [0,nu) is >= 0; the extra term occurs with both signs", ok3 and {1, -1} <= signs)

# ---- T4 -----------------------------------------------------------------------------------------
print("\nT4 symmetric actuals, nu <= mu")
ok_sign, ok_form, ok_small = True, True, True
rows = []
for d in sym:
    for nv in NUS:
        slope = dL(d, MU, nv)
        # the symmetry formula: E[(a(mu-U) - a(mu+U)) 1{U>0}], computed over y > mu with y = mu + U
        form = d.E(lambda yy: (yy > MU) * (a_nu(2 * MU - yy, MU, nv) - a_nu(yy, MU, nv)), breaks=(MU, nv, 2 * MU - nv))
        ok_form = ok_form and abs(slope - form) < 1e-12
        ok_sign = ok_sign and slope < 0
        # small delta: L strictly decreasing on A_delta, so the constrained target is the upper end
        res = {}
        for dl in (1e-4, 1e-3):
            g = np.linspace(MU * (1 - dl), MU * (1 + dl), 201)
            v = np.array([L(d, x, nv) for x in g])
            res[dl] = bool(np.all(np.diff(v) < 0))
        ok_small = ok_small and all(res.values())
        # the first stationary point above mu: delta_0 cannot exceed its relative distance from mu
        g = MU * (1 + np.concatenate([np.linspace(0, 0.1, 201)[1:], np.linspace(0.1, 30, 600)[1:]]))
        dv = np.array([dL(d, x, nv) for x in g])
        j = np.argmax(dv >= 0) if np.any(dv >= 0) else None
        if j is None:
            first = math.inf
        else:
            first = brentq(lambda x: dL(d, x, nv), g[j - 1] if j > 0 else MU, g[j], xtol=1e-10)
        rows.append((d.name, nv, slope, first / MU - 1))
        print(f"      {d.name:<16s} nu={nv:<7.4g} L_nu'(mu)={slope:+.3e}  target mu(1+delta) at delta=1e-4, 1e-3: {res[1e-4]}, {res[1e-3]}"
              f"   first zero of L' above mu at mu(1+{first / MU - 1:.4f})")
report("T4a L_nu'(mu) equals the symmetry formula of Result 2.7", ok_form)
report("T4b L_nu'(mu) < 0 for all 16 symmetric distributions and 5 values of nu in (0, mu]", ok_sign,
       f"(largest {max(r[2] for r in rows):+.3e})")
report("T4c for delta = 1e-4 and 1e-3, L_nu is strictly decreasing on A_delta: the target is mu(1+delta)", ok_small)
small = sorted(rows, key=lambda r: r[3])[:6]
print("   the smallest upper limits for delta_0 (relative distance from mu to the first zero of L' above mu):")
for r in small:
    print(f"      {r[0]}, nu={r[1]:.4g}: delta_0 <= {r[3]:.4f}")
print("   -> on symmetric actuals with a small CV the tolerance is used in full only for delta below about 0.4% to 1.1%")

# symmetric two-point actuals (no atom at mu): y = mu -+ u, each with probability 1/2
ok_tp = True
for u in [1.0, 50.0, 99.0, 100.0, 101.0, 150.0, 1e3, 1e6]:
    for nv in NUS:
        d = Disc(f"mu -+ {u:g}", [MU - u, MU + u], [0.5, 0.5])
        ok_tp = ok_tp and dL(d, MU, nv) < 0
report("T4d symmetric two-point actuals mu -+ u (u from 1 to 1e6): L_nu'(mu) < 0", ok_tp)

# ---- T5 -----------------------------------------------------------------------------------------
print("\nT5 weighted quantile with no actual below -nu")
ok5 = True
nv = 10.0
for d in [unif(-8.0, 208.0), Disc("{-10: .2, -4: .1, 0: .2, 6: .1, 50: .1, 325: .3}", [-10.0, -4.0, 0.0, 6.0, 50.0, 325.0],
                                   [0.2, 0.1, 0.2, 0.1, 0.1, 0.3])]:
    for f in [20.0, 80.0, 100.0, 160.0]:
        abar = d.E(lambda yy: a_nu(yy, f, nv), breaks=(f, nv))
        xs = np.linspace(-12, 330, 500)
        Q = np.array([d.E(lambda yy: a_nu(yy, f, nv) * (yy <= x), breaks=(f, nv, x)) for x in xs]) / abar
        Qf = d.E(lambda yy: a_nu(yy, f, nv) * (yy <= f), breaks=(f, nv)) / abar
        good = abar > 0 and np.all(np.diff(Q) >= -1e-13) and abs(Q[0]) < 1e-13 and abs(Q[-1] - 1) < 1e-12 \
            and abs(dL(d, f, nv) - abar * (2 * Qf - 1)) < 1e-13
        ok5 = ok5 and good
    print(f"      {d.name}: mean {d.mean:g}, Q_f is a distribution function and L'(f) = abar (2Q_f(f)-1) at f = 20, 80, 100, 160: {ok5}")
report("T5a weighted-quantile identity with nonnegative weights (actuals in [-nu, 0) included)", ok5)
f = 100.0
print(f"      weights at f=100, nu=10: y=-10: {float(a_nu(-10.0, f, nv)):.6f} (none), y=-4: {float(a_nu(-4.0, f, nv)):.6f}, "
      f"y=0: {float(a_nu(0.0, f, nv)):.6f}, y=6: {float(a_nu(6.0, f, nv)):.6f}; all = (nu+y)/(f+nu)^2")

# ---- T6 -----------------------------------------------------------------------------------------
print("\nT6 observation: symmetric actuals with nu > mu (outside the claim)")
mx = -np.inf
for d in sym:
    for nv in [101.0, 150.0, 300.0, 1000.0, 1e5]:
        mx = max(mx, dL(d, MU, nv))
print(f"      largest L_nu'(mu) over the 16 symmetric distributions and nu in {{101, 150, 300, 1000, 1e5}}: {mx:+.3e}"
      f" ({'still negative: the condition nu <= mu looks sufficient but not necessary' if mx < 0 else 'positive somewhere'})")

print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED")
