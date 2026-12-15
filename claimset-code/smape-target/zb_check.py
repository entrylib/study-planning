"""Numerical checks of H57 (one-sided derivatives of expected sMAPE and msMAPE, atoms included) and H58 (how far msMAPE
can be from sMAPE), proofs-zb.md. No random numbers.

    python3 zb_check.py [OUT_DIR]

Results go to $CLAIMSET_RESULTS (else OUT_DIR/results.json), a list of {variable, value, conditions}; a summary to
OUT_DIR/zb_check.txt.
"""
import json
import math
import os
import sys
import warnings

import numpy as np
from scipy import integrate, stats

RESULTS, LINES, CAUGHT = [], [], []
H = 1e-6


def result(variable, value, **conditions):
    RESULTS.append(dict(variable=variable, value=float(value), conditions=conditions))


def s(y, f):
    y = np.asarray(y, float); den = np.abs(y) + abs(f)
    return np.where(den > 0, np.abs(y - f) / np.where(den > 0, den, 1), 0.0)


def s_nu(y, f, nu):
    y = np.asarray(y, float); den = f + np.maximum(y, nu)
    return np.abs(f - y) / den


def a(y, f):
    y = np.asarray(y, float)
    return np.where(y > 0, 2 * y / (y + f) ** 2, 0.0)


def a_nu(y, f, nu):
    y = np.asarray(y, float)
    return np.where(y >= nu, 2 * y / (y + f) ** 2, (nu + y) / (f + nu) ** 2)


def sgn_p(y, f): return np.where(y <= f, 1.0, -1.0)
def sgn_m(y, f): return np.where(y < f, 1.0, -1.0)


def discrete_checks(name, ys, ps, fs, nus):
    """Exact expectations over a finite support: formula of H57 (a), (b), (d) against one-sided differences."""
    ys, ps = np.asarray(ys, float), np.asarray(ps, float)
    for measure, nu in [("sMAPE", None)] + [("msMAPE", v) for v in nus]:
        if measure == "msMAPE" and ys.min() < 0:
            continue
        L = (lambda f: float(ps @ s(ys, f))) if nu is None else (lambda f, nu=nu: float(ps @ s_nu(ys, f, nu)))
        A = (lambda f: a(ys, f)) if nu is None else (lambda f, nu=nu: a_nu(ys, f, nu))
        for f in fs:
            dp, dm = float(ps @ (A(f) * sgn_p(ys, f))), float(ps @ (A(f) * sgn_m(ys, f)))
            fdp, fdm = (L(f + H) - L(f)) / H, (L(f) - L(f - H)) / H
            patom = float(ps[np.isclose(ys, f)].sum())
            aff = 1 / (2 * f) if (nu is None or f >= nu) else 1 / (f + nu)
            c = dict(distribution=name, measure=measure, nu=nu if nu is not None else "none", forecast=f)
            result("right derivative, formula", dp, **c); result("right derivative, finite difference", fdp, **c)
            result("left derivative, formula", dm, **c); result("left derivative, finite difference", fdm, **c)
            result("right minus left derivative, formula", dp - dm, **c)
            result("2 a(f,f) P(y = f)", 2 * aff * patom, **c)
            result("largest gap between a derivative and its finite difference", max(abs(dp - fdp), abs(dm - fdm)), **c)
            p0 = float(ps[ys == 0].sum())
            if p0 > 0:
                zero = 0.0 if nu is None else p0 * nu / (f + nu) ** 2
                nz = ys != 0
                Lnz = (lambda g: float(ps[nz] @ s(ys[nz], g))) if nu is None else (lambda g: float(ps[nz] @ s_nu(ys[nz], g, nu)))
                fd0 = (L(f + H) - L(f - H)) / (2 * H) - (Lnz(f + H) - Lnz(f - H)) / (2 * H)
                result("zero actuals' share of the derivative, formula", zero, **c)
                result("zero actuals' share of the derivative, finite difference", fd0, **c)
            LINES.append(f"  {name}, {measure}{'' if nu is None else f' nu={nu}'}, f={f:g}: L'+ {dp:.7f} (fd {fdp:.7f}), "
                         f"L'- {dm:.7f} (fd {fdm:.7f}); jump {dp - dm:.7f} vs 2a(f,f)P(y=f) {2 * aff * patom:.7f}")


def main(out):
    os.makedirs(out, exist_ok=True)
    LINES.append("H57: one-sided derivatives against one-sided finite differences (h = 1e-6)")
    k = np.arange(0, 80)
    pois = stats.poisson.pmf(k, 4.0)
    discrete_checks("Poisson(4)", k, pois, [4.0, 3.5, 2.0, 0.6], [0.5, 1.0])
    result("P(y = 4), Poisson(4)", stats.poisson.pmf(4, 4.0), distribution="Poisson(4)")
    # zero-inflated counts y = B Z, B Bernoulli(p), Z = 1 + negative binomial (r = 2, success probability 0.4): E[Z] = 4
    zk = np.arange(0, 120); nb = stats.nbinom.pmf(zk, 2, 0.4)
    for p in (0.3, 0.7, 0.9):
        ys = np.concatenate([[0.0], zk + 1.0]); ps = np.concatenate([[1 - p], p * nb])
        mean = float(ps @ ys)
        discrete_checks(f"zero-inflated, p={p}", ys, ps, [mean, 4.0], [0.5, 1.0])
    # sMAPE with actuals of both signs and zero, an atom at the forecast
    discrete_checks("both signs {-2, 0, 1, 3, 5}", [-2, 0, 1, 3, 5], [.15, .2, .2, .25, .2], [3.0, 2.0], [])

    # H57 (d) at f = 0: L(0) = 1 - P(y = 0) and L(f) -> 1 as f decreases to 0 (expected sMAPE jumps down by P(y = 0))
    LINES.append("H57 (d): expected sMAPE at the zero forecast and just above it")
    laws = [("Poisson(4)", k, pois), ("both signs {-2, 0, 1, 3, 5}", np.array([-2, 0, 1, 3, 5.]), np.array([.15, .2, .2, .25, .2]))]
    for p in (0.3, 0.7, 0.9):
        laws.append((f"zero-inflated, p={p}", np.concatenate([[0.0], zk + 1.0]), np.concatenate([[1 - p], p * nb])))
    for name, ys, ps in laws:
        ys = np.asarray(ys, float); p0 = float(ps[ys == 0].sum())
        L0, Leps = float(ps @ s(ys, 0.0)), float(ps @ s(ys, 1e-9))
        c = dict(distribution=name, measure="sMAPE")
        result("expected sMAPE at f = 0", L0, **c); result("1 - P(y = 0)", 1 - p0, **c)
        result("expected sMAPE at f = 1e-9", Leps, **c)
        LINES.append(f"  {name}: L(0) {L0:.9f} vs 1 - P(y=0) {1 - p0:.9f}; L(1e-9) {Leps:.9f}")

    # a continuous law: gamma, shape 2, mean 4: no atoms, the two sides agree and the derivative is continuous
    LINES.append("H57 (c): gamma, shape 2, mean 4")
    g = stats.gamma(2, scale=2.0)
    for nu in (None, 1.0):
        def L(f):
            fun = (lambda y: s(y, f) * g.pdf(y)) if nu is None else (lambda y: s_nu(y, f, nu) * g.pdf(y))
            pts = sorted({f} | ({nu} if nu else set()))
            br = [0.0] + pts + [np.inf]
            return sum(integrate.quad(fun, lo, hi, epsabs=1e-13, epsrel=1e-12, limit=400)[0] for lo, hi in zip(br[:-1], br[1:]))
        def D(f):
            fun = (lambda y: a(y, f) * np.sign(f - y) * g.pdf(y)) if nu is None else (lambda y: a_nu(y, f, nu) * np.sign(f - y) * g.pdf(y))
            pts = sorted({f} | ({nu} if nu else set()))
            br = [0.0] + pts + [np.inf]
            return sum(integrate.quad(fun, lo, hi, epsabs=1e-13, epsrel=1e-12, limit=400)[0] for lo, hi in zip(br[:-1], br[1:]))
        for f in (0.5, 3.0, 8.0):
            hh = 1e-4
            fd = (L(f + hh) - L(f - hh)) / (2 * hh)
            c = dict(distribution="gamma, shape 2, mean 4", measure="sMAPE" if nu is None else "msMAPE",
                     nu=nu if nu else "none", forecast=f)
            result("derivative, formula", D(f), **c); result("derivative, central difference", fd, **c)
            result("derivative at f + 0.001 minus at f", D(f + 1e-3) - D(f), **c)
            LINES.append(f"  {c['measure']}, f={f}: formula {D(f):.8f}, central difference {fd:.8f}")

    LINES.append("H58: P(y < 1) for actuals with mean 100")
    for c in (0.5, 1.0, 1.5, 2.0, 3.0):
        k_ = 1 / c ** 2; s2 = math.log(1 + c * c); lam = 100 / c ** 2
        vals = {"gamma": stats.gamma.cdf(1, k_, scale=100 / k_),
                "lognormal": stats.lognorm.cdf(1, math.sqrt(s2), scale=100 * math.exp(-s2 / 2)),
                "inverse Gaussian": stats.invgauss.cdf(1, 100 / lam, scale=lam)}
        for fam, v in vals.items():
            result("P(y < 1)", v, family=fam, cv=c, mean=100)
        LINES.append(f"  c={c}: " + ", ".join(f"{fam} {v:.3g}" for fam, v in vals.items()))
    LINES.append("H58: |E s_nu - E s| against P(y < nu)")
    laws = {"Poisson(0.5)": (np.arange(60.0), stats.poisson.pmf(np.arange(60), 0.5)),
            "Poisson(4)": (k.astype(float), pois),
            "zero-inflated, p=0.3": (np.concatenate([[0.0], zk + 1.0]), np.concatenate([[0.7], 0.3 * nb]))}
    for name, (ys, ps) in laws.items():
        for nu in (0.5, 1.0, 2.5):
            fs = np.linspace(0, 12, 1201)
            diff = np.array([abs(ps @ s_nu(ys, f, nu) - ps @ s(ys, f)) for f in fs])
            bound = float(ps[ys < nu].sum())
            result("largest |E s_nu - E s| over the forecasts", diff.max(), distribution=name, nu=nu)
            result("P(y < nu)", bound, distribution=name, nu=nu)
            LINES.append(f"  {name}, nu={nu}: max |diff| {diff.max():.6f} <= P(y<nu) {bound:.6f}")
    for c in (2.0, 3.0):
        k_ = 1 / c ** 2; gm = stats.gamma(k_, scale=100 / k_); nu = 1.0
        worst = 0.0
        for f in np.geomspace(0.01, 1000, 41):
            fun = lambda y: abs(s_nu(y, f, nu) - s(y, f)) * gm.pdf(y)
            v = sum(integrate.quad(fun, lo, hi, epsabs=1e-14, epsrel=1e-10, limit=400)[0]
                    for lo, hi in ((0, min(f, nu)), (min(f, nu), nu)) if hi > lo)
            worst = max(worst, v)
        result("largest E|s_nu - s| over the forecasts", worst, distribution=f"gamma, mean 100, CV {c}", nu=nu)
        result("P(y < nu)", gm.cdf(nu), distribution=f"gamma, mean 100, CV {c}", nu=nu)
        LINES.append(f"  gamma CV {c}, nu=1: max E|s_nu - s| {worst:.6f} <= P(y<1) {gm.cdf(nu):.6f}")

    n_warn = sum(1 for w in CAUGHT if issubclass(w.category, integrate.IntegrationWarning))
    result("quadrature warnings", n_warn)
    LINES.append(f"quadrature warnings: {n_warn}")
    with open(os.path.join(out, "zb_check.txt"), "w") as fh:
        fh.write("\n".join(LINES) + "\n")
    print("\n".join(LINES))
    path = os.environ.get("CLAIMSET_RESULTS") or os.path.join(out, "results.json")
    with open(path, "w") as fh:
        json.dump(RESULTS, fh)


if __name__ == "__main__":
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        CAUGHT = caught
        main(os.environ.get("CLAIMSET_RUN_DIR", sys.argv[1] if len(sys.argv) > 1 else "."))
