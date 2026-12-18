"""Check 5, script 2: Section 0 (the L_nu bullet, the sign of the weights) and Lemma A, "msMAPE with
negative actuals", plus the last sentence of the lemma's closing paragraph.

Checks, for msMAPE with real-valued actuals (mean 100):
  A1  term bound s_nu(y,f) <= max{1, |y|/nu} for all f >= 0; term > 1 and decreasing in f for y < -nu
  A2  weight bound |a_nu(y,g)| <= C(y) = (2nu + (|y|-nu)_+)/nu^2 for all g >= 0; sign of a_nu
  A3  one-sided derivatives of L_nu at f > 0 equal E[a_nu sgn^+-] (finite differences), atoms included;
      the two sides differ by 2 a_nu(f,f) P(y=f); a negative atom puts no kink and adds (nu+y)/(f+nu)^2 p
  A4  (2): one-sided derivatives at g tend to L'(f) as g -> f where P(y=f)=0
  A5  (3): |L(f)-L(g)| <= E[C(y)] |f-g| on [0,inf), at 0 included
Run: python3 -I c2_section0_lemmaA.py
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


def a_nu(y, f, nu):
    y = np.asarray(y, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(y >= nu, 2 * y / (y + f) ** 2, (nu + y) / (f + nu) ** 2)


def sgn_p(y, f):
    return np.where(y <= f, 1.0, -1.0)


def sgn_m(y, f):
    return np.where(y < f, 1.0, -1.0)


class Disc:
    def __init__(self, name, ys, ps):
        self.name, self.ys, self.ps = name, np.array(ys, float), np.array(ps, float)
        assert abs(self.ps.sum() - 1) < 1e-12
        self.mean = float(self.ys @ self.ps)

    def E(self, g, breaks=()):
        return float(self.ps @ g(self.ys))

    def atom(self, x):
        return float(self.ps[self.ys == x].sum())


class Cont:
    """Continuous actuals; expectations by composite Gauss-Legendre, panels cut at the given breaks."""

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

    def atom(self, x):
        return 0.0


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


def L(dist, f, nu):
    return dist.E(lambda y: s_nu(y, f, nu), breaks=(f, nu))


def dLp(dist, f, nu):
    return dist.E(lambda y: a_nu(y, f, nu) * sgn_p(y, f), breaks=(f, nu))


def dLm(dist, f, nu):
    return dist.E(lambda y: a_nu(y, f, nu) * sgn_m(y, f), breaks=(f, nu))


def C(y, nu):
    return (2 * nu + np.maximum(np.abs(y) - nu, 0)) / nu ** 2


MU = 100.0

# ---- A1, A2: pointwise bounds on a grid of (y, f) --------------------------------------------------
print("A1/A2 pointwise bounds, nu in {1, 10, 100}")
fgrid = np.concatenate([[0.0], np.logspace(-9, 7, 700)])
for nu in [1.0, 10.0, 100.0]:
    ygrid = np.unique(np.concatenate([-np.logspace(-6, 7, 500), np.linspace(-5 * nu, 5 * nu, 2001), np.logspace(-6, 7, 500),
                                      [-nu, 0.0, nu, np.nextafter(nu, 0), np.nextafter(-nu, 0), np.nextafter(-nu, -1e9)]]))
    Y, Fg = np.meshgrid(ygrid, fgrid, indexing="ij")
    S = s_nu(Y, Fg, nu)
    bound = np.maximum(1.0, np.abs(Y) / nu)
    report(f"A1a nu={nu:g}: s_nu <= max(1,|y|/nu) on {S.size} points", np.all(S <= bound * (1 + 1e-12)),
           f"(max of s/bound = {np.max(S / bound):.12f}; attained with y<-nu at f=0: {np.max((S / bound)[Y < -nu]):.12f})")
    neg = ygrid < -nu
    Sneg = S[neg]
    # in floating point the excess (|y|-nu)/(f+nu) is lost against 1 for huge f, so the float grid is
    # tested with a tolerance of a few ulp, and strictness with exact rationals below (A1d)
    excess = (np.abs(Y[neg]) - nu) / (Fg[neg] + nu)
    big = excess > 1e-9
    dS = np.diff(Sneg, axis=1)
    report(f"A1b nu={nu:g}: for y<-nu the term is >1 at every f and decreasing in f (float grid)",
           np.all(Sneg >= 1) and np.all(Sneg[big] > 1) and np.all(dS <= 1e-15 * Sneg[:, 1:]) and np.all(excess > 0),
           f"(exact excess (|y|-nu)/(f+nu) > 0 on all {excess.size} points, smallest {excess.min():.1e})")
    eq = S[ygrid == -nu]
    report(f"A1c nu={nu:g}: y=-nu has the term 1 at every f", np.allclose(eq, 1.0, rtol=0, atol=1e-15))
    A = a_nu(Y, Fg, nu)
    Cb = C(Y, nu)
    report(f"A2a nu={nu:g}: |a_nu(y,g)| <= C(y) for g>=0", np.all(np.abs(A) <= Cb * (1 + 1e-12)),
           f"(max |a|/C = {np.max(np.abs(A) / Cb):.6f})")
    sign_ok = np.all(A[ygrid < -nu] < 0) and np.all(A[ygrid == -nu] == 0) and np.all(A[ygrid > -nu] > 0)
    report(f"A2b nu={nu:g}: a_nu<0 iff y<-nu, =0 at y=-nu, >0 above", sign_ok)

# A1d: exact rationals: y < -nu gives a term above 1 that falls strictly in f; the term never exceeds max{1,|y|/nu}
from fractions import Fraction as Fr
import random
random.seed(5)
bad = 0
for _ in range(5000):
    nv = Fr(random.randint(1, 10 ** 4), 100)
    yv = random.choice([-nv - Fr(random.randint(1, 10 ** 9), 10 ** 6), -nv - Fr(1, 10 ** 12),
                        Fr(random.randint(-10 ** 6, 10 ** 6), 1000), -nv, nv, Fr(0)])
    f1 = Fr(random.randint(0, 10 ** 9), 10 ** random.randint(0, 6))
    f2 = f1 + Fr(random.randint(1, 10 ** 6), 10 ** random.randint(0, 9))
    t1, t2 = abs(f1 - yv) / (f1 + max(yv, nv)), abs(f2 - yv) / (f2 + max(yv, nv))
    if max(t1, t2) > max(Fr(1), abs(yv) / nv):
        bad += 1
    if yv < -nv and not (t1 > t2 > 1):
        bad += 1
    if yv == -nv and not (t1 == t2 == 1):
        bad += 1
    if yv < 0 and t1 != 1 + (abs(yv) - nv) / (f1 + nv):
        bad += 1
report("A1d 5000 exact-rational cases: bound, >1 and strictly falling for y<-nu, =1 at y=-nu, the y<0 form", bad == 0)

# ---- distributions ------------------------------------------------------------------------------


def dists_for(nu):
    out = [
        Disc("two-point {-900: .1, 211.11: .9}", [-900.0, 1900 / 9], [0.1, 0.9]),
        Disc("two-point {-50: .6, 325: .4} (heavy negative mass)", [-50.0, 325.0], [0.6, 0.4]),
        Disc("two-point {-1e6: 1e-4, 200.02: 1-1e-4}", [-1e6, (100 + 100) / (1 - 1e-4)], [1e-4, 1 - 1e-4]),
    ]
    # atoms at -nu, 0, nu/2, nu and a positive atom that makes the mean 100
    ps = [0.2, 0.1, 0.1, 0.2, 0.4]
    ys = [-nu, 0.0, nu / 2, nu]
    top = (MU - sum(p * v for p, v in zip(ps, ys))) / ps[-1]
    out.append(Disc(f"atoms at -nu, 0, nu/2, nu and {top:g}", ys + [top], ps))
    out += [normal(MU, 0.3), normal(MU, 1.5), laplace(MU, 0.3), laplace(MU, 1.5), uniform(MU, 0.3), uniform(MU, 1.5)]
    return out


print("\nA3 one-sided derivatives against one-sided second-order finite differences (h = 1e-5)")
h = 1e-5
worst_fd, worst_kink = 0.0, 0.0
for nu in [1.0, 10.0, 100.0]:
    for d in dists_for(nu):
        assert abs(d.mean - MU) < 1e-6 or isinstance(d, Cont), (d.name, d.mean)
        fs = [1e-3, 0.5, nu / 2, nu, 37.0, 100.0, 150.0, 325.0, 1900 / 9, 1000.0]
        if isinstance(d, Disc):
            fs += [float(v) for v in d.ys if v > 0]
        err = 0.0
        for f in sorted(set(fs)):
            hh = min(h, f / 8)
            L0 = L(d, f, nu)
            fd_p = (-3 * L0 + 4 * L(d, f + hh, nu) - L(d, f + 2 * hh, nu)) / (2 * hh)
            fd_m = (3 * L0 - 4 * L(d, f - hh, nu) + L(d, f - 2 * hh, nu)) / (2 * hh)
            fp, fm = dLp(d, f, nu), dLm(d, f, nu)
            err = max(err, abs(fd_p - fp), abs(fd_m - fm))
            kink = fp - fm
            pred = 2 * float(a_nu(f, f, nu)) * d.atom(f)
            worst_kink = max(worst_kink, abs(kink - pred))
            if d.atom(f) > 0:
                assert kink > 0
        worst_fd = max(worst_fd, err)
        print(f"   nu={nu:<5g} {d.name:<48s} max |finite difference - formula| = {err:.2e}")
report("A3a one-sided derivative formula E[a_nu sgn^+-] at f>0", worst_fd < 1e-6, f"(worst {worst_fd:.2e}; "
       "the finite difference is accurate to about h^2 times the third derivative plus rounding/h)")
report("A3b the two sides differ by 2 a_nu(f,f) P(y=f), an upward kink at a positive atom", worst_kink < 1e-14,
       f"(worst deviation {worst_kink:.1e})")

# a negative atom: no kink on (0, inf) and contribution (nu+y)/(f+nu)^2 * p to the derivative
nu = 10.0
d = Disc("{-900: .1, 211.11: .9}", [-900.0, 1900 / 9], [0.1, 0.9])
rows = []
for f in [1e-3, 5.0, 50.0, 100.0, 200.0]:
    contrib = 0.1 * (nu + (-900.0)) / (f + nu) ** 2
    pos_part = 0.9 * float(a_nu(1900 / 9, f, nu)) * (-1.0)       # the positive atom is above f
    rows.append((f, dLp(d, f, nu) - dLm(d, f, nu), dLp(d, f, nu) - (contrib + pos_part)))
report("A3c negative atom y=-900 (p=.1), nu=10: no kink at any f>0, derivative = (nu+y)/(f+nu)^2 p + rest",
       all(r[1] == 0 and abs(r[2]) < 1e-15 for r in rows),
       f"(contribution at f=100: {0.1 * (nu - 900) / (100 + nu) ** 2:.6f} < 0: it pulls the forecast up)")
d2 = Disc("{-5: .5, 205: .5}", [-5.0, 205.0], [0.5, 0.5])
print(f"   y=-5 in (-nu,0), p=.5, nu=10, f=100: contribution {0.5 * (nu - 5) / 110 ** 2:.6f} > 0 (pulls down); "
      f"a zero with the same p would add {0.5 * nu / 110 ** 2:.6f}")

print("\nA4 (2): one-sided derivatives at g -> f where P(y=f)=0")
worst, worst_rel = 0.0, 0.0
for nu in [1.0, 10.0, 100.0]:
    for d in dists_for(nu):
        for f in [0.37, 33.3, 100.0, 271.0]:
            if d.atom(f) > 0:
                continue
            target = dLp(d, f, nu)
            assert abs(target - dLm(d, f, nu)) < 1e-13
            gaps = []
            for eps in [1e-2, 1e-5, 1e-8]:
                gaps.append(max(abs(dLp(d, f + s * eps, nu) - target) for s in (-1, 1))
                            + max(abs(dLm(d, f + s * eps, nu) - target) for s in (-1, 1)))
            worst = max(worst, gaps[-1])
            worst_rel = max(worst_rel, gaps[-1] / max(gaps[0], 1e-300))
            assert gaps[2] <= gaps[1] + 1e-13 <= gaps[0] + 2e-13
report("A4 one-sided derivatives at f +- 1e-8 are within 1e-5 of L'(f), and the gap shrinks with the distance",
       worst < 1e-5 and worst_rel < 1e-3, f"(worst gap at 1e-8: {worst:.2e}; worst ratio gap(1e-8)/gap(1e-2): {worst_rel:.1e})")
# and the claim fails, as it should, at an atom (kink): f = nu for the atoms distribution
d = dists_for(10.0)[3]
print(f"   at the atom f=nu=10 of '{d.name}': right {dLp(d, 10.0, 10.0):+.6f}, left {dLm(d, 10.0, 10.0):+.6f} "
      f"(kink {dLp(d, 10.0, 10.0) - dLm(d, 10.0, 10.0):.6f} = 2 a(f,f) p = {2 * float(a_nu(10.0, 10.0, 10.0)) * 0.2:.6f})")

print("\nA5 (3): Lipschitz constant E[C(y)] on [0, inf), at 0 included; L_nu finite at every forecast")
rng = np.random.default_rng(5)
worst_ratio = 0.0
for nu in [1.0, 10.0, 100.0]:
    for d in dists_for(nu):
        EC = d.E(lambda y: C(y, nu), breaks=(-nu, nu, 0.0))
        fs = np.concatenate([[0.0, 1e-9, 1e-6, 1e-3], rng.uniform(0, 5, 6), rng.uniform(0, 400, 6), [1e4, 1e6]])
        Ls = np.array([L(d, f, nu) for f in fs])
        assert np.all(np.isfinite(Ls)) and np.all(Ls >= 0)
        Ebound = d.E(lambda y: np.maximum(1.0, np.abs(y) / nu), breaks=(-nu, nu))
        assert np.all(Ls <= Ebound + 1e-9)
        i, j = np.triu_indices(fs.size, 1)
        ratio = np.max(np.abs(Ls[i] - Ls[j]) / (np.abs(fs[i] - fs[j]) * EC))
        worst_ratio = max(worst_ratio, ratio)
        print(f"   nu={nu:<5g} {d.name:<48s} E[C]={EC:<10.4g} L(0)={Ls[0]:<9.4f} max L={Ls.max():<9.4f} "
              f"max |dL|/(E[C]|df|) = {ratio:.4f}")
report("A5 |L(f)-L(g)| <= E[C] |f-g| on all sampled pairs, 0 included", worst_ratio <= 1 + 1e-9, f"(worst ratio {worst_ratio:.4f})")

print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED")
