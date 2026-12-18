"""Check 5, script 3: Result 1.4 for msMAPE with real-valued actuals.

Checks
  K1  the per-term inequalities of the msMAPE bullet, on random (y, f, g) with f, g >= g0:
        |s(f)-s(g)| <= |f-g|/(m+f) (1 + |y-g|/(m+g)),   m = max{y,nu}
        |y-g|/(m+g) <= 1                                 for y >= 0
        |y-g|/(m+g) <= 1 + (|y|-nu)_+/(g0+nu)            for y < 0
        |s(f)-s(g)| <= |f-g| (2 + (-y-nu)_+/(g0+nu)) / (nu+g0)
  K2  K = (2 + E[(-y-nu)_+]/(g0+nu))/(nu+g0) is at least the largest slope of L_nu on J
  K3  the conclusion of Result 1.4: for a weight above lambda-bar, the minimisers of the dead-zone
      penalised msMAPE over a grid of forecasts f >= 0 are exactly the constrained targets
Actuals: mean 100; two-point and four-point distributions with very negative values, normal, Laplace,
uniform with c in {0.3, 1.5}; nu in {1, 10, 100}; delta in {0, 0.1, 0.5, 0.9}; eta = mu(1-delta)/2.
Run: python3 -I c3_result_1_4.py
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


def slope_abs(dist, f, nu):
    """Largest absolute one-sided derivative of L_nu at f (Lemma A)."""
    p = dist.E(lambda y: a_nu(y, f, nu) * np.where(y <= f, 1.0, -1.0), breaks=(f, nu))
    m = dist.E(lambda y: a_nu(y, f, nu) * np.where(y < f, 1.0, -1.0), breaks=(f, nu))
    return max(abs(p), abs(m))


MU = 100.0
rng = np.random.default_rng(5)

# ---- K1 -----------------------------------------------------------------------------------------
print("K1 per-term inequalities on random (y, f, g), f, g >= g0")
n = 400000
viol = [0, 0, 0, 0]
tight = [0.0, 0.0, 0.0, 0.0]
for nu in [1.0, 10.0, 100.0]:
    for g0 in [1e-6, 5.0, 45.0, 90.0]:
        y = np.where(rng.random(n) < 0.5, -np.exp(rng.uniform(-8, 14, n)), np.exp(rng.uniform(-8, 14, n)))
        y[:8] = [-nu, 0.0, nu, -nu - 1e-9, -2 * nu, nu / 2, g0, -1e9]
        f = g0 + np.exp(rng.uniform(-10, 12, n)) * (rng.random(n) < 0.97)
        g = g0 + np.exp(rng.uniform(-10, 12, n)) * (rng.random(n) < 0.97)
        g = np.where(rng.random(n) < 0.3, f + rng.normal(0, 1e-3, n) * f, g)
        g = np.maximum(g, g0)
        m = np.maximum(y, nu)
        lhs = np.abs(s_nu(y, f, nu) - s_nu(y, g, nu))
        r1 = np.abs(f - g) / (m + f) * (1 + np.abs(y - g) / (m + g))
        ratio = np.abs(y - g) / (m + g)
        b_neg = 1 + np.maximum(np.abs(y) - nu, 0) / (g0 + nu)
        r4 = np.abs(f - g) * (2 + np.maximum(-y - nu, 0) / (g0 + nu)) / (nu + g0)
        tol = 1e-12
        # lhs is a difference of two terms of size up to |y|/nu: allow its rounding error
        fl = 1e-13 * np.maximum(1.0, np.maximum(s_nu(y, f, nu), s_nu(y, g, nu)))
        viol[0] += int(np.sum(lhs > r1 * (1 + 1e-9) + fl))
        viol[1] += int(np.sum((y >= 0) & (ratio > 1 + tol)))
        viol[2] += int(np.sum((y < 0) & (ratio > b_neg * (1 + tol))))
        viol[3] += int(np.sum(lhs > r4 * (1 + 1e-9) + fl))
        nz = (np.abs(f - g) > 1e-9 * (f + g)) & (lhs > 1e4 * fl)
        tight[0] = max(tight[0], float(np.max(lhs[nz] / r1[nz])))
        tight[1] = max(tight[1], float(np.max(ratio[y >= 0])))
        tight[2] = max(tight[2], float(np.max((ratio / b_neg)[y < 0])))
        tight[3] = max(tight[3], float(np.max(lhs[nz] / r4[nz])))
names = ["first inequality (m in place of |y|)", "|y-g|/(m+g) <= 1 for y >= 0",
         "|y-g|/(m+g) <= 1+(|y|-nu)_+/(g0+nu) for y < 0", "per-term Lipschitz bound with the constant behind K"]
for i in range(4):
    report(f"K1.{i + 1} {names[i]}", viol[i] == 0, f"(violations {viol[i]} of {12 * n}; largest lhs/rhs {tight[i]:.6f})")

# ---- distributions -------------------------------------------------------------------------------
dists = [
    Disc("two-point {-900: .1, 211.11: .9}", [-900.0, 1900 / 9], [0.1, 0.9]),
    Disc("two-point {-50: .6, 325: .4}", [-50.0, 325.0], [0.6, 0.4]),
    Disc("two-point {-1e6: 1e-4, 200.02}", [-1e6, 200 / (1 - 1e-4)], [1e-4, 1 - 1e-4]),
    Disc("four-point {-400: .2, 5: .3, 150: .3, 667.5: .2}", [-400.0, 5.0, 150.0, 667.5], [0.2, 0.3, 0.3, 0.2]),
    Disc("four-point {-30: .3, 0: .3, 90: .2, 455: .2}", [-30.0, 0.0, 90.0, 455.0], [0.3, 0.3, 0.2, 0.2]),
    normal(MU, 0.3), normal(MU, 1.5), laplace(MU, 0.3), laplace(MU, 1.5), uniform(MU, 0.3), uniform(MU, 1.5),
]
for d in dists:
    assert abs(d.mean - MU) < 1e-9, (d.name, d.mean)

deltas = [0.0, 0.1, 0.5, 0.9]
ends = sorted({MU * (1 + s * dl) for dl in deltas for s in (-1, 1)})
near = sorted({e + s * t for e in ends for s in (-1, 1) for t in (1e-9, 1e-6, 1e-4, 1e-2, 0.3)})
base = np.concatenate([np.linspace(0, 400, 1601), np.logspace(math.log10(400), 7, 120), ends, near])

print("\nK2/K3 by distribution; 'slope' is the largest one-sided |L'| found on J, 'smallest' the smallest weight")
print("      that works on the grid, max over f outside A_delta of (L(f*)-L(f))/(R(f)-delta)")
worst_ratio = 0.0
all_exact = True
for nu in [1.0, 10.0, 100.0]:
    for d in dists:
        grid = np.unique(np.concatenate([base, [v for v in d.atoms() if v >= 0]]))
        grid = grid[grid >= 0]
        Lg = np.array([L(d, f, nu) for f in grid])
        assert np.all(Lg >= 0) and np.all(np.isfinite(Lg))
        Eneg = d.E(lambda y: np.maximum(-y - nu, 0.0), breaks=(-nu,))
        line = []
        for dl in deltas:
            lo, hi = MU * (1 - dl), MU * (1 + dl)
            eta = MU * (1 - dl) / 2
            g0 = lo - eta
            K = (2 + Eneg / (g0 + nu)) / (nu + g0)
            # largest slope on J: one-sided derivatives on a grid of J, and secant slopes between neighbours
            Jg = np.unique(np.concatenate([np.linspace(g0, hi + eta, 301), [v for v in d.atoms() if g0 <= v <= hi + eta]]))
            smax = max(slope_abs(d, f, nu) for f in Jg)
            # secants only between grid points at least 0.01 apart: closer pairs only measure the
            # rounding of the computed L (about 1e-13) divided by the spacing
            gJ, LJ = grid[(grid >= g0) & (grid <= hi + eta)], Lg[(grid >= g0) & (grid <= hi + eta)]
            keep = [0]
            for i in range(1, gJ.size):
                if gJ[i] - gJ[keep[-1]] >= 0.01:
                    keep.append(i)
            sec = np.max(np.abs(np.diff(LJ[keep]) / np.diff(gJ[keep])))
            assert sec <= smax * (1 + 1e-6) + 1e-12, (sec, smax)      # a secant slope cannot exceed the largest derivative
            smax = max(smax, sec)
            worst_ratio = max(worst_ratio, smax / K)
            inA = (grid >= lo) & (grid <= hi)
            Lstar = Lg[inA].min()
            targets = set(grid[inA][Lg[inA] <= Lstar + 1e-13])
            lam_bar = MU * max(K, Lstar / eta)
            R = np.abs(grid - MU) / MU
            exact = True
            for lam in [lam_bar * 1.0001, 3 * lam_bar]:
                pen = Lg + lam * np.maximum(R - dl, 0)
                mins = set(grid[pen <= pen.min() + 1e-13])
                exact = exact and mins == targets and np.all(pen[~inA] > Lstar)
            out = ~inA
            smallest = np.max((Lstar - Lg[out]) / (R[out] - dl))
            # a weight clearly below 'smallest' must fail, if 'smallest' is positive (the test has power)
            if smallest > 1e-9:
                pen = Lg + 0.9 * smallest * np.maximum(R - dl, 0)
                assert pen.min() < Lstar - 1e-15
            all_exact = all_exact and exact and smallest <= lam_bar
            line.append(f"d={dl:g}: K={K:.4g} slope={smax:.4g} L*={Lstar:.3f} lam-bar={lam_bar:.4g} smallest={smallest:.4g} {'exact' if exact else 'NOT EXACT'}")
        print(f"   nu={nu:<4g} {d.name}")
        for ln in line:
            print("        " + ln)
report("K2 K is at least the largest slope of L_nu on J in every case", worst_ratio <= 1 + 1e-9,
       f"(largest slope/K = {worst_ratio:.4f})")
report("K3 above lambda-bar the dead-zone minimisers are exactly the constrained targets, in every case", all_exact)

print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED")
