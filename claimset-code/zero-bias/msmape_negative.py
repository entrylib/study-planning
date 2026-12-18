"""Numerical checks of the extension of msMAPE to negative actuals (proofs.md, revision 12).

The formula of the msMAPE term, |f - y| / (f + max(y, nu)), is applied to a negative actual as it stands. Every
expected measure is computed on the distribution itself by quadrature, with the engine of explore.py. The checks:

  lemma_d4      Lemma D (4): for every nu, of two actuals equally far from the mean, the one above has the larger
                weight at a forecast equal to the mean; and the polynomial P of its proof, which falls in y, so that
                (P(y) - P(nu)) / (nu - y) is positive
  derivative    Lemma A for real actuals: the derivative of expected msMAPE is the expectation of the signed weights
  symmetric     Result 2.7, symmetric actuals: the slope at the mean is negative, the target lies above the mean, and
                a small tolerance is used in full at the upper end (Result 1.6)
  pull          Result 2.7, negative actuals: moving the negative actuals further below -nu moves the target up
  bounds        Result 2.7 and Lemma D: msMAPE can exceed 1 and can differ from sMAPE by more than P(y < nu)
  infinity      Lemma E: f (L(f) - 1) tends to -(mu + E max(y, nu)), so L < 1 for every large forecast
  dead_zone     Result 1.4 with the Lipschitz constant for negative actuals: the bound on the weight holds

Writes what it computes to $CLAIMSET_RESULTS (when set) and prints it.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # python3 -I leaves the script's folder out

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

import explore as X  # noqa: E402
import q1_figures as Q  # noqa: E402

put = Q.put
MU = Q.MU
NUS = (1.0, 10.0, MU / 3, MU, 3 * MU)


def ms(nu):
    return f"msMAPE nu={nu}"


def symmetric():
    return [f(c) for c in (0.3, 0.6, 1.0) for f in (Q.normal, Q.laplace, Q.uniform)]


def lemma_d4():
    """a_nu(y, 1) < a_nu(2 - y, 1) for y < 1, on a grid of nu = t in (0, 1] and beyond (1.5 to 20), and y from
    -(t + 5) to 1."""
    a = lambda y, f, nu: (nu + y) / (f + nu) ** 2 if y < nu else 2 * y / (y + f) ** 2
    worst, worst_p, worst_pt = np.inf, np.inf, 0.0
    for t in list(np.linspace(0.01, 1.0, 100)) + [1.5, 2.0, 3.0, 5.0, 10.0, 20.0]:
        for y in np.linspace(-(t + 5.0), 1.0, 1401)[:-1]:
            worst = min(worst, a(2 - y, 1.0, t) - a(y, 1.0, t))
            if t <= 1 and -t < y < t - 1e-9:
                P = lambda v: 2 * (2 - v) * (1 + t) ** 2 - (t + v) * (3 - v) ** 2
                worst_p = min(worst_p, (P(y) - P(t)) / (t - y))
        if t <= 1:
            worst_pt = max(worst_pt, abs(2 * (2 - t) * (1 + t) ** 2 - 2 * t * (3 - t) ** 2 - 4 * (1 - t) ** 3))
    put("smallest weight of the actual above minus weight of the actual below, mean 1", worst, check="lemma_d4")
    put("smallest (P(y) - P(nu)) / (nu - y) for y between -nu and nu, nu at most 1", worst_p, check="lemma_d4")
    put("largest distance of P(nu) from 4 (1 - nu)^3, nu at most 1", worst_pt, check="lemma_d4")


def derivative():
    gaps = []
    for D in symmetric():
        for nu in NUS:
            M = ms(nu)
            for f in (0.3 * MU, MU, 1.5 * MU):
                h = 1e-4 * MU
                fd = (X.L(D, M, f + h) - X.L(D, M, f - h)) / (2 * h)
                gaps.append(abs(fd - X.dL(D, M, f)) * MU)
    put("largest distance of the expected signed weight from a central difference of the expected measure, times the "
        "mean", max(gaps), check="derivative")
    put("cases compared", len(gaps), check="derivative")


def symmetric_direction():
    slopes, ends, n = [], [], 0
    for D in symmetric():
        put("share of the actuals below zero", D.dist.cdf(0.0), check="symmetric", setting=D.name)
        for nu in NUS:
            M = ms(nu)
            cond = dict(check="symmetric", setting=D.name, measure=M)
            s = MU * X.dL(D, M, MU)
            m = X.minimise_on(D, M, 0.02 * MU, 6 * MU, n=200)[0]
            put("slope of the expected measure at the mean, times the mean", s, **cond)
            put("slope of expected sMAPE at the mean, times the mean", MU * X.dL(D, "sMAPE", MU), **cond)
            put("relative bias of the measure's target", m / MU - 1, **cond)
            de = (m / MU - 1) / 2
            f = Q.cons_target(D, M, de)
            ends.append(abs((f / MU - 1) / de - 1))
            slopes.append(s)
            n += 1
    put("largest slope of expected msMAPE at the mean, times the mean, over the cases", max(slopes), check="symmetric")
    put("largest distance of the relative bias of the constrained target over the tolerance from +1, each case at "
        "half the distance of its target from the mean", max(ends), check="symmetric")
    put("cases checked", n, check="symmetric")


def pull():
    """70% of the actuals are normal around 200; 30% are normal around -a, with standard deviation 5. Moving the
    negative actuals further down moves the mean down and, below -nu, the msMAPE target up."""
    nu = MU / 3
    for a in (10.0, 20.0, nu, 60.0, 150.0, 400.0):
        D = X.Mixture(f"0.3 N(-{a:g}, 5) + 0.7 N(200, 40)", [stats.norm(-a, 5), stats.norm(200, 40)], [0.3, 0.7], False)
        cond = dict(check="pull", setting=D.name, measure=ms(nu))
        put("mean of the actuals", D.mu, **cond)
        put("msMAPE target", X.minimise_on(D, ms(nu), 1.0, 1200.0, n=240)[0], **cond)
        put("sMAPE target", X.minimise_on(D, "sMAPE", 1.0, 1200.0, n=240)[0], **cond)


def bounds():
    for D in (Q.normal(1.0), Q.laplace(1.0)):
        for nu in (1.0, 10.0):
            M = ms(nu)
            cond = dict(check="bounds", setting=D.name, measure=M)
            grid = np.linspace(0.0, 2.0, 21) * MU
            put("largest expected msMAPE on forecasts from 0 to twice the mean", max(X.L(D, M, f) for f in grid), **cond)
            put("largest distance between expected msMAPE and expected sMAPE on forecasts from 0.1 to 2 times the mean",
                max(abs(X.L(D, M, f) - X.L(D, "sMAPE", f)) for f in grid[1:]), **cond)
            put("share of the actuals below nu", D.dist.cdf(nu), **cond)


def infinity():
    for D in (Q.normal(1.0), Q.uniform(1.0)):
        for nu in (1.0, MU / 3):
            M = ms(nu)
            cond = dict(check="infinity", setting=D.name, measure=M)
            lim = -(MU + D.expect(lambda y: max(y, nu), points=(nu,)))
            put("minus the mean minus the expectation of the larger of the actual and nu", lim, **cond)
            for f in (1e3 * MU, 1e4 * MU):
                # the expectation of f (term - 1) itself, split where the actuals lie, so that the quadrature finds them
                v = D.expect(lambda y: f * (X.term(M, y, f) - 1), points=(0.0, nu, MU, 4 * MU, 8 * MU, f))
                put("forecast times (expected msMAPE minus 1)", v, forecast=f, **cond)


def dead_zone():
    """Result 1.4 on normal actuals with CV 1: K, the bound on the weight, the largest slope of the expected measure
    on J, and the smallest weight that gives the constrained target."""
    D = Q.normal(1.0)
    for nu in (10.0, MU / 3):
        for delta in (0.0, 0.1):
            M = ms(nu)
            cond = dict(check="dead_zone", setting=D.name, measure=M, delta=delta)
            eta = MU * (1 - delta) / 2
            g0 = MU * (1 - delta) - eta
            below = D.expect(lambda y: max(-y - nu, 0.0), points=(-nu,))
            K = (2 + below / (g0 + nu)) / (nu + g0)
            fstar = Q.cons_target(D, M, delta)
            Ls = X.L(D, M, fstar)
            bound = MU * max(K, Ls / eta)
            J = np.linspace(g0, MU * (1 + delta) + eta, 61)
            slope = max(abs(X.dL(D, M, f)) for f in J)
            out = np.concatenate([np.linspace(0.0, MU * (1 - delta), 100, endpoint=False),
                                  MU * (1 - delta) * (1 - np.geomspace(1e-6, 1e-2, 9)),
                                  MU * (1 + delta) * (1 + np.geomspace(1e-6, 1e-2, 9)),
                                  np.linspace(MU * (1 + delta), 8 * MU, 201)[1:]])
            need = max((Ls - X.L(D, M, f)) / (abs(f - MU) / MU - delta) for f in out)
            put("Lipschitz constant K of the result, times the mean", K * MU, **cond)
            put("largest slope of the expected measure on J, times the mean", slope * MU, **cond)
            put("bound on the weight", bound, **cond)
            put("smallest weight that gives the constrained target, on the forecasts scanned", need, **cond)


def main():
    for check in (lemma_d4, derivative, symmetric_direction, pull, bounds, infinity, dead_zone):
        print(f"--- {check.__name__}", flush=True)
        check()
    path = os.environ.get("CLAIMSET_RESULTS")
    if path:
        with open(path, "w") as fh:
            json.dump(list(Q.results), fh)


if __name__ == "__main__":
    sys.exit(main())
