"""Check 5, script 1: Lemma D (4) and the algebra of revision 12, symbolically and on grids.

Checks
  S1  the y<0 form of the msMAPE term and its derivative in f (Section 0, Result 2.7)
  S2  Lemma D (4): the polynomial P(y), P(t) = 4(1-t)^3, P'(y), the bound identity, the scaling
  S3  Lemma D (4), case nu <= y < mu: w(mu+u,mu) - w(mu-u,mu) > 0
  S4  Lemma D (3) added sentence: d(y) for y < 0
  S5  Lemma E: pointwise limits of f (s_nu - 1)
  N1  Lemma D (4) on a dense grid, exact rational arithmetic at the edge cases
  N2  P'(y) < 0 for y <= t on a grid, both branches of the proof
  N3  observation: does (4) need nu <= mu?
Run: python3 -I c1_lemmaD_symbolic.py
"""
from fractions import Fraction as Fr
import numpy as np
import sympy as sp

ok_all = True


def report(name, ok, extra=""):
    global ok_all
    ok_all = ok_all and bool(ok)
    print(f"[{'ok' if ok else 'FAIL'}] {name} {extra}")


y, f, nu, mu, u, t, k = sp.symbols("y f nu mu u t k", real=True)

# ---- S1 ---------------------------------------------------------------------------------------
term_neg = (f - y) / (f + nu)                       # |f-y|/(f+max{y,nu}) for y < 0 <= f
alt = 1 + (-y - nu) / (f + nu)                      # 1 + (|y|-nu)/(f+nu), |y| = -y
report("S1a term for y<0 equals 1+(|y|-nu)/(f+nu)", sp.simplify(term_neg - alt) == 0)
report("S1b d/df (f-y)/(f+nu) = (nu+y)/(f+nu)^2",
       sp.simplify(sp.diff(term_neg, f) - (nu + y) / (f + nu) ** 2) == 0)
report("S1c d/df (y-f)/(f+nu) = -(nu+y)/(f+nu)^2 (branch 0<=f<y<nu)",
       sp.simplify(sp.diff((y - f) / (f + nu), f) + (nu + y) / (f + nu) ** 2) == 0)
report("S1d d/df (f-y)/(f+y) = 2y/(f+y)^2 (branch y>=nu, f>y)",
       sp.simplify(sp.diff((f - y) / (f + y), f) - 2 * y / (f + y) ** 2) == 0)
report("S1e a_nu continuous in y at y=nu: 2nu/(nu+f)^2 both ways",
       sp.simplify(2 * nu / (nu + f) ** 2 - (nu + nu) / (f + nu) ** 2) == 0)

# ---- S2 ---------------------------------------------------------------------------------------
a_up = 2 * (2 - y) / (3 - y) ** 2                   # a_nu(2-y, 1), the sMAPE weight, mu = 1
a_lo = (t + y) / (1 + t) ** 2                       # a_nu(y, 1) for -t < y < t, nu = t
P = 2 * (2 - y) * (1 + t) ** 2 - (t + y) * (3 - y) ** 2
report("S2a P(y) is the numerator of a_up - a_lo over (1+t)^2 (3-y)^2",
       sp.simplify((a_up - a_lo) * (1 + t) ** 2 * (3 - y) ** 2 - P) == 0)
report("S2b P(t) = 4 (1-t)^3", sp.expand(P.subs(y, t) - 4 * (1 - t) ** 3) == 0)
report("S2b' P(t) = 2[(2-t)(1+t)^2 - t(3-t)^2]",
       sp.expand(P.subs(y, t) - 2 * ((2 - t) * (1 + t) ** 2 - t * (3 - t) ** 2)) == 0)
Pp = -2 * (1 + t) ** 2 - (3 - y) * (3 - 3 * y - 2 * t)
report("S2c P'(y) = -2(1+t)^2 - (3-y)(3-3y-2t)", sp.expand(sp.diff(P, y) - Pp) == 0)
lhs = (2 + 2 * t / 3) * (5 * t - 3)
rhs = 2 * (1 + t) ** 2 - (8 - 4 * t - sp.Rational(4, 3) * t ** 2)
report("S2d (2+2t/3)(5t-3) = 2(1+t)^2 - (8-4t-4t^2/3)", sp.expand(lhs - rhs) == 0)
q = 8 - 4 * t - sp.Rational(4, 3) * t ** 2
report("S2e 8-4t-4t^2/3 is decreasing on [0,1] and equals 8/3 at t=1",
       q.subs(t, 1) == sp.Rational(8, 3) and sp.diff(q, t).subs(t, 0) < 0 and sp.diff(q, t).subs(t, 1) < 0
       and sp.diff(q, t, 2) < 0)
# scaling: both branches of a_nu scale by 1/k
a_small = (nu + y) / (mu + nu) ** 2
a_big = 2 * y / (y + mu) ** 2
report("S2f scaling of (nu+y)/(mu+nu)^2 by 1/k",
       sp.simplify(a_small.subs({y: k * y, mu: k * mu, nu: k * nu}, simultaneous=True) - a_small / k) == 0)
report("S2g scaling of 2y/(y+mu)^2 by 1/k",
       sp.simplify(a_big.subs({y: k * y, mu: k * mu}, simultaneous=True) - a_big / k) == 0)
report("S2h weight of the actual above: 2w(2mu-y,mu) = 2(2mu-y)/(3mu-y)^2",
       sp.simplify(a_big.subs(y, 2 * mu - y) - 2 * (2 * mu - y) / (3 * mu - y) ** 2) == 0)

# ---- S3 ---------------------------------------------------------------------------------------
w = lambda yy, ff: yy / (yy + ff) ** 2
diff_w = sp.together(w(mu + u, mu) - w(mu - u, mu))
num, den = sp.fraction(diff_w)
report("S3 w(mu+u,mu)-w(mu-u,mu) = 2u^3 / ((2mu+u)^2 (2mu-u)^2)",
       sp.expand(num * (2 * mu + u) ** 2 * (2 * mu - u) ** 2 - 2 * u ** 3 * den) == 0,
       f"(numerator {sp.factor(num)}, denominator {sp.factor(den)})")

# ---- S4 ---------------------------------------------------------------------------------------
# d(y) = (nu+y)/(mu+nu)^2 - 2 w(y,mu); for y<0 the sMAPE weight is 0, so d(y) = (nu+y)/(mu+nu)^2.
# and for 0<y<nu the factorisation of the numerator used in the (old) proof of (3):
numer = (nu + y) * (y + mu) ** 2 - 2 * y * (mu + nu) ** 2
report("S4 numerator of d(y), 0<y<nu: (y-nu)(y^2+2(mu+nu)y-mu^2)",
       sp.expand(numer - (y - nu) * (y ** 2 + 2 * (mu + nu) * y - mu ** 2)) == 0)

# ---- S5 ---------------------------------------------------------------------------------------
fpos = sp.symbols("f", positive=True)
ypos = sp.symbols("y", positive=True)
lim_big = sp.limit(fpos * ((fpos - ypos) / (fpos + ypos) - 1), fpos, sp.oo)
report("S5a y>=nu: f (s_nu-1) -> -2y", sp.simplify(lim_big + 2 * ypos) == 0, f"(limit {lim_big})")
expr_small = f * ((f - y) / (f + nu) - 1)
report("S5b y<nu, f>y: f (s_nu-1) = -f (y+nu)/(f+nu)",
       sp.simplify(expr_small + f * (y + nu) / (f + nu)) == 0)
nup = sp.symbols("nu", positive=True)
lim_small = sp.limit(fpos * ((fpos - y) / (fpos + nup) - 1), fpos, sp.oo)
report("S5c y<nu: limit is -(y+nu)", sp.simplify(lim_small + y + nup) == 0, f"(limit {lim_small})")


# ---- N1 ---------------------------------------------------------------------------------------
def a_nu_fr(yv, fv, nv):
    """a_nu with exact rationals."""
    if yv >= nv:
        return 2 * yv / (yv + fv) ** 2
    return (nv + yv) / (fv + nv) ** 2


def a_nu_np(yv, fv, nv):
    yv = np.asarray(yv, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(yv >= nv, 2 * yv / (yv + fv) ** 2, (nv + yv) / (fv + nv) ** 2)


print("\nN1 Lemma D (4): min over y<mu of a_nu(2mu-y,mu) - a_nu(y,mu), mu = 100")
mu0 = 100.0
ygrid = np.concatenate([
    -np.logspace(8, -6, 4000),                # very negative to just below 0
    np.linspace(-300, 100, 400001)[:-1],      # dense near the interesting range, y < mu
    100 - np.logspace(1, -2, 2000),           # approaching mu from below; closer than 1e-4 mu the
])                                            # difference (about u^3/(4 mu^4)) is below float rounding:
                                              # that range is covered with exact rationals in N1b and N1c
worst = np.inf
for ratio in [1e-4, 0.01, 0.1, 1 / 3, 0.5, 0.9, 0.99, 0.999999, 1.0]:
    nv = ratio * mu0
    yy = np.unique(np.concatenate([ygrid, [-nv, nv, np.nextafter(nv, -np.inf), np.nextafter(-nv, np.inf),
                                           np.nextafter(-nv, -np.inf)]]))
    yy = yy[yy <= mu0 - 1e-2]
    d = a_nu_np(2 * mu0 - yy, mu0, nv) - a_nu_np(yy, mu0, nv)
    i = int(np.argmin(d))
    worst = min(worst, d[i])
    print(f"   nu/mu = {ratio:<9g} min difference = {d[i]:.3e} at y = {yy[i]:.9g}   (grid of {yy.size} points)")
report("N1a difference positive on the whole grid for nu/mu in (0,1]", worst > 0, f"(smallest {worst:.3e})")

# exact rational edge cases: y = -nu, y just below nu, y = nu, nu = mu, y close to mu
cases = []
for nv in [Fr(1, 100), Fr(1, 3), Fr(1, 2), Fr(99, 100), Fr(1)]:
    for yv in [-nv - Fr(10 ** 6), -nv - Fr(1, 10 ** 9), -nv, -nv + Fr(1, 10 ** 9), Fr(0),
               nv - Fr(1, 10 ** 12), nv, (nv + 1) / 2, Fr(1) - Fr(1, 10 ** 12)]:
        if yv < 1:
            dd = a_nu_fr(2 - yv, Fr(1), nv) - a_nu_fr(yv, Fr(1), nv)
            cases.append((nv, yv, dd))
bad = [c for c in cases if c[2] <= 0]
report("N1b exact rationals at the edges (y=-nu, y=nu-, y=nu, nu=mu, y->mu): all strictly positive",
       not bad, f"({len(cases)} cases; smallest {float(min(c[2] for c in cases)):.3e})")
c = min(cases, key=lambda c: c[2])
print(f"   smallest exact case: nu={c[0]}, y={float(c[1]):.15g}, difference={float(c[2]):.3e}")
# nu = mu, y -> mu: the difference tends to 0 (equality only in the limit)
for eps in [Fr(1, 10), Fr(1, 1000), Fr(1, 10 ** 6)]:
    dd = a_nu_fr(1 + eps, Fr(1), Fr(1)) - a_nu_fr(1 - eps, Fr(1), Fr(1))
    print(f"   nu=mu=1, y=1-{float(eps):g}: difference = {float(dd):.3e}  (= P/denominator, P = {float(2*(1+eps)*4 - (2-eps)*(2+eps)**2):.3e})")

# N1c: random exact rationals, t = nu/mu in (0,1], y < 1 (mu = 1), including y within 1e-15 of mu
import random
random.seed(5)
nbad = 0
smallest = None
for _ in range(20000):
    tv = Fr(random.randint(1, 10 ** 6), 10 ** 6)
    kind = random.random()
    if kind < 0.3:
        yv = 1 - Fr(1, 10 ** random.randint(1, 15)) * random.randint(1, 9)
    elif kind < 0.6:
        yv = Fr(random.randint(-10 ** 6, 10 ** 6 - 1), 10 ** 6)
    elif kind < 0.8:
        yv = -tv + Fr(random.randint(-1000, 1000), 10 ** 9)
    else:
        yv = -Fr(random.randint(1, 10 ** 9), random.randint(1, 1000))
    if yv >= 1:
        continue
    dd = a_nu_fr(2 - yv, Fr(1), tv) - a_nu_fr(yv, Fr(1), tv)
    if dd <= 0:
        nbad += 1
    if smallest is None or dd < smallest[2]:
        smallest = (tv, yv, dd)
report("N1c 20000 random exact-rational cases (t in (0,1], y<1): all strictly positive", nbad == 0,
       f"(smallest {float(smallest[2]):.3e} at t={float(smallest[0]):.6f}, y={float(smallest[1]):.16g})")

# ---- N2 ---------------------------------------------------------------------------------------
print("\nN2 P'(y) < 0 for y <= t, t in (0,1]")
tt = np.linspace(1e-6, 1.0, 2001)[:, None]
yy = np.concatenate([-np.logspace(6, -6, 1500), np.linspace(0, 1, 2001)])[None, :]
mask = yy <= tt
Ppv = -2 * (1 + tt) ** 2 - (3 - yy) * (3 - 3 * yy - 2 * tt)
mx = np.max(np.where(mask, Ppv, -np.inf))
report("N2a max of P'(y) over y<=t", mx < 0, f"(max {mx:.4f}; the proof's bound is -8/3 = {-8/3:.4f} in the second case)")
second = mask & (3 - 3 * yy - 2 * tt < 0)
report("N2b second case (3-3y-2t<0) occurs and there P' <= -8/3", second.any() and np.max(np.where(second, Ppv, -np.inf)) <= -8 / 3 + 1e-12,
       f"(max there {np.max(np.where(second, Ppv, -np.inf)):.4f}; needs t > 3/5: smallest t with the case {tt[second.any(axis=1)].min():.4f})")
Pv = 2 * (2 - yy) * (1 + tt) ** 2 - (tt + yy) * (3 - yy) ** 2
strict = mask & (yy < tt)
report("N2c P(y) > 0 for y < t", np.min(np.where(strict, Pv, np.inf)) > 0, f"(min {np.min(np.where(strict, Pv, np.inf)):.3e})")

# ---- N3 ---------------------------------------------------------------------------------------
print("\nN3 observation: nu > mu (outside the lemma)")
# the two identities that extend the proof of (4) to t = nu/mu > 1 (mu = 1): on y <= 2 - t the actual above
# has the sMAPE weight and the same P applies, with P(2-t) = 2(t-1)(1+t)^2 > 0, and in the case 3-3y-2t < 0
# (which needs t < 3) the product (3-y)(3y+2t-3) is below (2+2t/3)(3-t) = 6 - 2t^2/3 < 8 <= 2(1+t)^2
report("N3a P(2-t) = 2(t-1)(1+t)^2", sp.expand(P.subs(y, 2 - t) - 2 * (t - 1) * (1 + t) ** 2) == 0)
report("N3b (2+2t/3)(3-t) = 6 - 2t^2/3", sp.expand((2 + 2 * t / 3) * (3 - t) - (6 - sp.Rational(2, 3) * t ** 2)) == 0)
worst = np.inf
for ratio in [1.000001, 1.01, 1.5, 2, 3, 5, 10, 100, 1e4]:
    nv = ratio * mu0
    yy = np.unique(np.concatenate([ygrid, -nv + np.linspace(-1, 1, 2001), 2 * mu0 - nv + np.linspace(-1, 1, 2001),
                                   -np.logspace(8, 2, 2000) * ratio]))
    yy = yy[yy <= mu0 - 1e-2]
    d = a_nu_np(2 * mu0 - yy, mu0, nv) - a_nu_np(yy, mu0, nv)
    i = int(np.argmin(d))
    worst = min(worst, d[i])
    print(f"   nu/mu = {ratio:<9g} min difference = {d[i]:.3e} at y = {yy[i]:.9g}")
nbad = 0
for _ in range(20000):
    tv = 1 + Fr(random.randint(1, 10 ** 7), 10 ** 4)
    yv = random.choice([1 - Fr(1, 10 ** random.randint(1, 15)), Fr(random.randint(-10 ** 7, 10 ** 4 - 1), 10 ** 4),
                        2 - tv + Fr(random.randint(-1000, 1000), 10 ** 6), -tv + Fr(random.randint(-1000, 1000), 10 ** 6)])
    if yv >= 1:
        continue
    if a_nu_fr(2 - yv, Fr(1), tv) - a_nu_fr(yv, Fr(1), tv) <= 0:
        nbad += 1
print(f"   20000 random exact-rational cases with nu/mu in (1, 1001]: {nbad} violations")
print(f"   -> on these grids the inequality of (4) also holds for nu > mu (smallest {worst:.3e});"
      " the condition nu <= mu is sufficient, and no counterexample to (4) was found beyond it")

print("\nALL CHECKS PASSED" if ok_all else "\nSOME CHECKS FAILED")
