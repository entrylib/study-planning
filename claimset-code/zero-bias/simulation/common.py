"""Settings, sampling and measures for the simulations of Q3 (study zero-bias).

The 56 simulation settings (TM33) and, for testing the code only, the exploration settings of Q1 (TM19).
Each setting can draw actuals and compute its expected measures exactly (sums) or by quadrature.
Measures are written as in proofs.md, section 0, without the factors 100 or 200.
"""
import math

import numpy as np
from scipy import integrate, stats

DELTAS = (0.01, 0.025, 0.05, 0.1)
NS = (6, 12, 100, 1000, 10000)
NUS = (0.1, 0.5, 1.0)
SEED0 = 20261215
MEASURES = ("RMSE", "MAE", "MAPE", "sMAPE") + tuple(f"msMAPE (nu = {nu:g})" for nu in NUS)


def nu_of(measure):
    return float(measure.split("= ")[1].rstrip(")")) if measure.startswith("msMAPE") else None


# ------------------------------------------------------------------ settings
class Continuous:
    """A continuous distribution, or a finite mixture of continuous distributions."""

    discrete = False

    def __init__(self, name, family, kind, comps, weights=(1.0,), lo=None, hi=None):
        self.name, self.family, self.kind = name, family, kind
        self.comps, self.weights = list(comps), np.asarray(weights, float)
        self.mean = float(sum(w * d.mean() for w, d in zip(self.weights, self.comps)))
        self.lo = min(d.ppf(1e-15) for d in self.comps) if lo is None else lo
        self.hi = max(d.isf(1e-15) for d in self.comps) if hi is None else hi
        self.support_lo = min(d.support()[0] for d in self.comps)
        self.nonneg = self.support_lo >= 0
        # E[1/|y|] is finite when the density vanishes fast enough at 0 (set by the constructors below)
        self.einv_finite = True
        self.zero_atom = False

    def sample(self, rng, size):
        if len(self.comps) == 1:
            return self.comps[0].rvs(size=size, random_state=rng)
        k = rng.choice(len(self.comps), size=size, p=self.weights)
        out = np.empty(size)
        for j, d in enumerate(self.comps):
            m = k == j
            out[m] = d.rvs(size=int(m.sum()), random_state=rng)
        return out

    def pdf(self, y):
        return sum(w * d.pdf(y) for w, d in zip(self.weights, self.comps))

    def expect(self, g, f):
        """E[g(y)] by quadrature, with break points at 0 and at the forecast f."""
        pts = sorted({p for p in (0.0, f) if self.lo < p < self.hi})
        edges = [self.lo] + pts + [self.hi]
        tot = 0.0
        for a, b in zip(edges[:-1], edges[1:]):
            if b - a <= 0:
                continue
            v, _ = integrate.quad(lambda y: g(y) * self.pdf(y), a, b, limit=400, epsabs=1e-13, epsrel=1e-11)
            tot += v
        # mass beyond the integration range (at most 2e-15 per component) is ignored
        return tot


class Discrete:
    discrete = True

    def __init__(self, name, family, kind, values, probs, zmin=None, p=None):
        self.name, self.family, self.kind = name, family, kind
        keep = probs > 0
        self.values, self.probs = np.asarray(values, float)[keep], np.asarray(probs, float)[keep]
        self.probs = self.probs / self.probs.sum()
        self.mean = float(np.sum(self.values * self.probs))
        self.nonneg = bool(self.values.min() >= 0)
        self.zero_atom = bool(np.any(self.values == 0))
        self.einv_finite = not self.zero_atom
        self.zmin, self.p = zmin, p
        self._cum = np.cumsum(self.probs)

    def sample(self, rng, size):
        u = rng.random(size)
        idx = np.searchsorted(self._cum, u, side="right")
        return self.values[np.minimum(idx, len(self.values) - 1)]


def _intermittent(p, ez, name_prefix="intermittent"):
    q = 2.0 / (ez + 1.0)  # W ~ NB(size 2, prob q): E[W] = 2(1-q)/q = ez - 1
    top = int(stats.nbinom(2, q).isf(1e-17)) + 1  # the tail beyond carries less than 1e-17
    w = np.arange(0, top + 1)
    pw = stats.nbinom(2, q).pmf(w)
    vals = np.concatenate([[0.0], 1.0 + w])
    probs = np.concatenate([[1.0 - p], p * pw])
    return Discrete(f"{name_prefix} p={p:g}, E[Z]={ez:g}", "intermittent", "intermittent", vals, probs, zmin=1.0, p=p)


def simulation_settings():
    """The 56 simulation settings (TM33), in a fixed order: the index sets the seed."""
    mu = 100.0
    out = []
    for c in (0.1, 0.25, 0.5, 1.0):
        d = Continuous(f"normal c={c:g}", "normal", "symmetric", [stats.norm(mu, mu * c)])
        d.einv_finite = False
        out.append(d)
    for c in (0.1, 0.25, 0.5, 1.0):
        d = Continuous(f"Laplace c={c:g}", "Laplace", "symmetric", [stats.laplace(mu, mu * c / math.sqrt(2))])
        d.einv_finite = False
        out.append(d)
    for c in (0.1, 0.25, 0.5, 1.0):
        a = math.sqrt(3) * mu * c
        d = Continuous(f"uniform c={c:g}", "uniform", "symmetric", [stats.uniform(mu - a, 2 * a)],
                       lo=mu - a, hi=mu + a)
        d.einv_finite = (mu - a) > 0
        out.append(d)
    for c in (0.25, 0.75, 1.0, 1.5):
        s = math.sqrt(math.log(1 + c * c))
        out.append(Continuous(f"lognormal c={c:g}", "lognormal", "right-skewed",
                              [stats.lognorm(s, scale=mu * math.exp(-s * s / 2))], lo=0.0))
    for c in (0.25, 0.5, 1.0, 1.5):
        k = 1 / c ** 2
        d = Continuous(f"gamma c={c:g}", "gamma", "right-skewed", [stats.gamma(k, scale=mu / k)], lo=0.0)
        d.einv_finite = k > 1
        out.append(d)
    for c in (0.25, 0.5, 1.0, 1.5):
        out.append(Continuous(f"inverse Gaussian c={c:g}", "inverse Gaussian", "right-skewed",
                              [stats.invgauss(c ** 2, scale=mu / c ** 2)], lo=0.0))
    d = Continuous("bimodal (a)", "bimodal", "bimodal", [stats.norm(50, 15), stats.norm(150, 15)], [0.5, 0.5])
    d.einv_finite = False
    out.append(d)
    d = Continuous("bimodal (b)", "bimodal", "bimodal", [stats.norm(80, 10), stats.norm(147, 15)], [0.7, 0.3])
    d.einv_finite = False
    out.append(d)
    for ez in (2.0, 5.0, 10.0):
        for p in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
            out.append(_intermittent(p, ez))
    assert len(out) == 56
    return out


def exploration_settings():
    """The exploration settings of Q1 (TM19): used only to test this code."""
    out = []
    out.append(Continuous("Weibull shape 1.5", "Weibull", "right-skewed", [stats.weibull_min(1.5, scale=100)], lo=0.0))
    out.append(Continuous("log-logistic shape 3", "log-logistic", "right-skewed", [stats.fisk(3, scale=100)], lo=0.0))
    s = math.sqrt(3) / math.pi
    for c in (0.3, 1.0):
        d = Continuous(f"logistic c={c:g}", "logistic", "symmetric", [stats.logistic(loc=100, scale=100 * c * s)])
        d.einv_finite = False
        out.append(d)
    d = Continuous("normal mixture 60/140", "bimodal", "bimodal", [stats.norm(60, 10), stats.norm(140, 10)], [0.5, 0.5])
    d.einv_finite = False
    out.append(d)
    k = np.arange(0, 80)
    for p in (0.3, 0.7):
        vals = np.concatenate([[0.0], 1.0 + k])
        probs = np.concatenate([[1 - p], p * stats.poisson(3).pmf(k)])
        out.append(Discrete(f"Bernoulli({p}) x (1+Poisson(3))", "intermittent", "intermittent", vals, probs,
                            zmin=1.0, p=p))
    out.append(Discrete("Poisson(4)", "Poisson", "other", k.astype(float), stats.poisson(4).pmf(k)))
    return out


def get_settings(which):
    return simulation_settings() if which == "simulation" else exploration_settings()


# ------------------------------------------------------------------ measures
def term(measure, y, f):
    """The term of a measure for actuals y and forecasts f (broadcast)."""
    if measure == "RMSE":
        return (y - f) ** 2
    if measure == "MAE":
        return np.abs(y - f)
    if measure == "MAPE":
        return np.abs(y - f) / np.abs(y)
    if measure == "sMAPE":
        den = np.abs(y) + np.abs(f)
        return np.where(den > 0, np.abs(y - f) / np.where(den > 0, den, 1.0), 0.0)
    nu = nu_of(measure)
    return np.abs(f - y) / (f + np.maximum(y, nu))


def weight(measure, y, f):
    """The weight a_M(y, f) of section 0 of proofs.md (not for RMSE)."""
    if measure == "MAE":
        return np.ones_like(y, dtype=float)
    if measure == "MAPE":
        return 1.0 / np.abs(y)
    pos = y > 0
    w = np.where(pos, y / np.where(pos, (y + f) ** 2, 1.0), 0.0)
    if measure == "sMAPE":
        return 2.0 * w
    nu = nu_of(measure)
    return np.where(y >= nu, 2.0 * w, (nu + y) / (f + nu) ** 2)


def measure_values(measure, y, w, fs, chunk=4_000_000):
    """Values on the actuals (y with weights w summing to 1) of a measure at each forecast in fs."""
    fs = np.atleast_1d(np.asarray(fs, float))
    out = np.empty(len(fs))
    step = max(1, chunk // max(1, len(y)))
    for i in range(0, len(fs), step):
        f = fs[i:i + step, None]
        out[i:i + step] = term(measure, y[None, :], f) @ w
    return out


def defined_on(measure, y):
    """Whether the measure is defined on these actuals (MAPE: no zero actual; msMAPE: no negative actual)."""
    if measure == "MAPE":
        return bool(np.all(y != 0))
    if measure.startswith("msMAPE"):
        return bool(np.all(y >= 0))
    return True


def compress(y, discrete):
    """Actuals as distinct values with weights summing to 1 (exact for integer actuals)."""
    if discrete:
        v, c = np.unique(y, return_counts=True)
        return v.astype(float), c / c.sum()
    return np.asarray(y, float), np.full(len(y), 1.0 / len(y))


def draws(setting, index, n_list=NS, reps=1000):
    """Yield (n, block of reps draws of n actuals) for one setting, in the order part A uses: one generator per setting."""
    rng = np.random.default_rng(SEED0 + index)
    for n in n_list:
        yield n, setting.sample(rng, (reps, n))
