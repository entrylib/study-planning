"""Checks of mape_sim.py against exact results: python3 -m unittest test_mape_sim"""
import math
import unittest
import warnings

import numpy as np

import mape_sim as M

warnings.simplefilter("ignore", RuntimeWarning)


class TestMinimiser(unittest.TestCase):
    def test_weighted_median_minimises_mape(self):
        g = np.random.default_rng(5)
        for _ in range(3000):
            n = int(g.integers(1, 9))
            y = np.round(g.normal(1, 1.5, n), 1)          # ties and both signs
            y = y[y != 0]
            if len(y) == 0:
                continue
            m = M.weighted_median_rows(y[None, :])[0]
            grid = np.r_[y, 0.0, np.linspace(y.min() - 1, y.max() + 1, 201)]
            best = min(np.mean(np.abs(y - f) / np.abs(y)) for f in grid)
            self.assertLessEqual(np.mean(np.abs(y - m) / np.abs(y)), best + 1e-12)


class TestTheory(unittest.TestCase):
    def test_closed_forms(self):
        for d in (M.lognormal(0.3), M.lognormal(1.5), M.gamma(0.2), M.gamma(0.9)):
            m, _ = M.target(d)
            self.assertAlmostEqual(m / d.closed, 1, delta=1e-10)

    def test_lognormal_variance(self):
        for cv in (0.1, 0.7, 2.0):
            d = M.lognormal(cv)
            m, _ = M.target(d)
            s2 = math.log1p(cv * cv)
            self.assertAlmostEqual(M.h6_variance(d, m) / (math.pi / 2 * s2 * math.exp(s2)), 1, delta=1e-9)

    def test_uniform_exact(self):
        for c in (0.05, 0.25):
            m, _ = M.target(M.symmetric("uniform", c))
            self.assertAlmostEqual(m / 100, math.sqrt(1 - 3 * c * c), delta=1e-12)

    def test_samplers_match_laws(self):
        g = np.random.default_rng(9)
        for d in M.SETTINGS:
            y = d.draw(g, 20000)
            for q in (0.1, 0.5, 0.9):
                x = np.quantile(y, q)
                self.assertLess(abs(float(d.cdf(x)) - q), 0.02, d.name)


if __name__ == "__main__":
    unittest.main()
