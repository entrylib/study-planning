"""Check 5, script 6: Lemma E (the restated condition at infinity, the "Right side" part of the proof, and the
paragraph "The condition at infinity holds for all five measures") for msMAPE with real-valued actuals.

Checks
  E1  domination: |f (s_nu(y,f) - 1)| <= 2|y| + 3nu for all y and all f >= 0
  E2  f (L_nu(f) - 1) -> -(mu + E max{y,nu}) < 0 as f -> infinity
  E3  with actuals below -nu, sup L_nu > 1 = limit (the first form of the condition fails) while L_nu(f) < 1
      for every large f (the second form holds)
  E4  the lemma itself on random continuous functions (piecewise linear, then a monotone tail to a limit):
      exactly one local minimum + the condition => unimodal; and the condition cannot be dropped
  E5  msMAPE examples with negative actuals and exactly one local minimum: unimodal, and the constrained
      target is the clipped target (Result 1.1 (4))
Run: python3 -I c6_lemmaE.py
"""
import math
import numpy as np

GLX, GLW = np.polynomial.legendre.leggauss(20)
ok_all = True


def report(name, ok, extra=""):
    global ok_all
    ok_all = ok_all and bool(ok)
    print(f"[{'ok' if ok else 'FAIL'}] {name} {extra}")


def s_nu(y, f, nu):
    return np.abs(f - y) / (f + np.maximum(y, nu))


def f_s_minus_1(y, f, nu):
    """f (s_nu(y,f) - 1), written without cancellation."""
    m = np.maximum(y, nu)
    return np.where(f > y, -f * (y + m) / (f + m), f * (y - 2 * f - m) / (f + m))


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


def shifted_exp(shift, scale):
    return Cont(f"{shift:g} + Exp(mean {scale:g})", lambda x: np.exp(-(x - shift) / scale) / scale, shift, shift + 45 * scale,
                shift + scale, scale / 4)


def L(dist, f, nu):
    return dist.E(lambda y: s_nu(y, f, nu), breaks=(f, nu))


def dL(dist, f, nu):
    return dist.E(lambda y: a_nu(y, f, nu) * np.sign(f - y), breaks=(f, nu))


MU = 100.0
dists = [
    Disc("two-point {-900: .1, 211.11: .9}", [-900.0, 1900 / 9], [0.1, 0.9]),
    Disc("two-point {-50: .6, 325: .4}", [-50.0, 325.0], [0.6, 0.4]),
    Disc("two-point {-1e6: 1e-4, 200.02}", [-1e6, 200 / (1 - 1e-4)], [1e-4, 1 - 1e-4]),
    Disc("four-point {-30: .3, 0: .3, 90: .2, 455: .2}", [-30.0, 0.0, 90.0, 455.0], [0.3, 0.3, 0.2, 0.2]),
    normal(MU, 0.3), normal(MU, 1.5), laplace(MU, 1.5), uniform(MU, 1.5), shifted_exp(-200.0, 300.0),
]

# ---- E1 -----------------------------------------------------------------------------------------
rng = np.random.default_rng(5)
n = 2_000_000
y = np.where(rng.random(n) < 0.5, -1.0, 1.0) * np.exp(rng.uniform(-10, 16, n))
nu = np.exp(rng.uniform(-6, 8, n))
f = np.exp(rng.uniform(-12, 20, n))
y[:6] = [0.0, 1.0, -1.0, 5.0, 5.0, -5.0]
nu[:6] = [1.0, 1.0, 1.0, 5.0, 10.0, 5.0]
f[:6] = [0.0, 1.0, 0.0, 5.0, 3.0, 1e9]
# also f just below, at and just above y, and y at +-nu
y2 = np.concatenate([y, nu[: n // 4], -nu[: n // 4], f[: n // 4]])
nu2 = np.concatenate([nu, nu[: n // 4], nu[: n // 4], nu[: n // 4]])
f2 = np.concatenate([f, f[: n // 4], f[: n // 4], f[: n // 4] * (1 + rng.normal(0, 1e-6, n // 4))])
lhs = np.abs(f_s_minus_1(y2, f2, nu2))
rhs = 2 * np.abs(y2) + 3 * nu2
direct = np.abs(f2 * (s_nu(y2, f2, nu2) - 1))
agree = np.max(np.abs(direct - lhs) / (1 + f2 * 1e-15 + lhs)) < 1e-6
report("E1 |f (s_nu - 1)| <= 2|y| + 3nu on 3.5 million random (y, nu, f), f >= 0", np.all(lhs <= rhs * (1 + 1e-12)) and agree,
       f"(largest lhs/rhs = {np.max(lhs / rhs):.6f}; the sharp constant in the sample is below 1)")

# ---- E2, E3 -------------------------------------------------------------------------------------
print("\nE2/E3 the limit of f (L_nu(f) - 1) and the two forms of the condition at infinity")
ok2, ok3 = True, True
for nu0 in [1.0, 10.0, 100.0]:
    for d in dists:
        lim = -(d.mean + d.E(lambda yy: np.maximum(yy, nu0), breaks=(nu0,)))
        vals = [d.E(lambda yy: f_s_minus_1(yy, ff, nu0), breaks=(ff, nu0)) for ff in (1e4, 1e6, 1e8, 1e10)]
        # for a two-point distribution with an atom at -1e6 the limit is reached only for f >> 1e6
        conv = abs(vals[-1] - lim) < 1e-3 * abs(lim) and abs(vals[-1] - lim) <= abs(vals[0] - lim) + 1e-9
        ok2 = ok2 and conv and lim < 0
        # sup L against the limit 1, and the last forecast at which L >= 1
        grid = np.concatenate([[0.0], np.logspace(-6, 10, 1300)])
        Lg = np.array([L(d, ff, nu0) for ff in grid])
        sup = Lg.max()
        above = np.nonzero(Lg >= 1)[0]
        last = grid[above.max()] if above.size else None
        Pbelow = d.E(lambda yy: (yy < -nu0) * 1.0, breaks=(-nu0,))
        tail_below = np.all(Lg[grid >= 1e7] < 1) and np.all(np.array(vals) < 0)
        ok3 = ok3 and tail_below and abs(Lg[-1] - 1) < 1e-6
        form = "second form only (sup L > 1)" if sup > 1 else "first form (L <= 1)"
        print(f"   nu={nu0:<4g} {d.name:<46s} limit={lim:<12.4f} f(L-1) at 1e4,1e6,1e8,1e10: "
              + ", ".join(f"{v:.4f}" for v in vals)
              + f"; sup L={sup:.4f}, L>=1 last at f={'none' if last is None else format(last, '.3g')}; {form}; P(y<-nu)={Pbelow:.3f}")
report("E2 f (L_nu(f) - 1) converges to -(mu + E max{y,nu}), which is negative", ok2)
report("E3 L_nu(f) < 1 for every large f in every case, also where sup L_nu > 1", ok3)

# ---- E4 -----------------------------------------------------------------------------------------
print("\nE4 Lemma E on random continuous functions: linear between knots 0..N, then v_N + (l - v_N)(1 - exp(-(f-N)))")
n_one, n_cond, n_second_only, n_viol, n_nocond_bad = 0, 0, 0, 0, 0
example = None
for _ in range(200000):
    N = int(rng.integers(1, 7))
    v = rng.permutation(20)[: N + 1].astype(float) + rng.random(N + 1) * 0.5       # distinct values: no flat piece
    ell = float(rng.integers(-2, 23)) + 0.25                                       # never equal to a knot value
    # local minima: knots only (pieces are strictly monotone, the tail is strictly monotone)
    mins = []
    for i in range(N + 1):
        left_ok = i == 0 or v[i] < v[i - 1]
        right_ok = (v[i] < v[i + 1]) if i < N else (ell > v[N])
        if left_ok and right_ok:
            mins.append(i)
    if len(mins) != 1:
        continue
    n_one += 1
    k = mins[0]
    sup = max(v.max(), ell)
    form1 = ell >= sup
    form2 = v[N] < ell                    # L(f) < l for every large f
    unimodal = np.all(np.diff(v[: k + 1]) <= 0) and np.all(np.diff(v[k:]) >= 0) and (ell > v[N])
    if form1 or form2:
        n_cond += 1
        n_second_only += int(form2 and not form1)
        n_viol += int(not unimodal)
    elif not unimodal:
        n_nocond_bad += 1
        if example is None:
            example = (v.round(2).tolist(), ell)
report("E4a exactly one local minimum and the condition (either form) => unimodal", n_viol == 0 and n_cond > 1000,
       f"({n_cond} functions with one local minimum and the condition, {n_second_only} of them under the second form only; "
       f"{n_viol} not unimodal)")
report("E4b without the condition, one local minimum does not give a unimodal function", n_nocond_bad > 0,
       f"({n_nocond_bad} of {n_one - n_cond} such functions are not unimodal; e.g. knot values {example[0]} with limit {example[1]})")

# ---- E5 -----------------------------------------------------------------------------------------
print("\nE5 msMAPE with negative actuals: one local minimum => unimodal, constrained target = clipped target")
ok5 = True
for d, nu0 in [(normal(MU, 1.5), 10.0), (laplace(MU, 1.5), 1.0), (uniform(MU, 1.5), 100.0), (shifted_exp(-200.0, 300.0), 10.0),
               (normal(MU, 0.3), 10.0)]:
    grid = np.concatenate([[0.0], np.logspace(-4, 7, 3000)])
    grid = np.unique(np.concatenate([grid, np.linspace(0, 600, 2401)]))
    Lg = np.array([L(d, ff, nu0) for ff in grid])
    dv = np.sign(np.diff(Lg))
    changes = np.nonzero(np.diff(dv) != 0)[0]
    one_min = changes.size == 1 and dv[0] < 0 and dv[-1] > 0
    i = int(np.argmin(Lg))
    m = grid[i]
    uni = np.all(np.diff(Lg[: i + 1]) <= 0) and np.all(np.diff(Lg[i:]) >= 0)
    clip_ok = True
    for dl in [0.05, 0.3, 0.9]:
        lo, hi = MU * (1 - dl), MU * (1 + dl)
        A = np.unique(np.concatenate([np.linspace(lo, hi, 801)]))
        LA = np.array([L(d, ff, nu0) for ff in A])
        target = A[int(np.argmin(LA))]
        clip = min(max(m, lo), hi)
        clip_ok = clip_ok and abs(target - clip) <= max(2 * (hi - lo) / 800, 0.26)
    ok5 = ok5 and one_min and uni and clip_ok
    print(f"   {d.name}, nu={nu0:g}: L(0)={Lg[0]:.4f}, minimum {Lg[i]:.4f} at f={m:.2f}, L(1e7)={Lg[-1]:.6f}; one sign change of "
          f"the slope: {bool(one_min)}; unimodal: {bool(uni)}; constrained target = clip for delta 0.05, 0.3, 0.9: {bool(clip_ok)}")
report("E5 in the five examples L_nu has one local minimum on [0, 1e7], is unimodal, and the clip formula holds", ok5)

print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED")
