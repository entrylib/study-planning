"""Checks of cv_target.py against a case known in closed form (python3 -m unittest test_cv_target).

The uniform actual on (0, 2 mu) has CV 1/sqrt(3); with t = f / mu its weights balance where
ln((t + 2) / (4 t)) + t / (t + 2) = 0 (integrating y / (y + t)^2 on each side of t), which is solved here by bisection,
independently of cv_target.G. The setting is not one of the plan's CVs."""
import math
import unittest

import numpy as np

import cv_target as ct

CV = 1 / math.sqrt(3)
UNIFORM = ct.SHAPES[2]


def closed_form_root():
    fn = lambda t: math.log((t + 2) / (4 * t)) + t / (t + 2)
    a, b = 0.5, 2.0
    for _ in range(200):
        m = (a + b) / 2
        a, b = (m, b) if fn(m) > 0 else (a, m)
    return (a + b) / 2


class TestUniformOnZeroToTwiceTheMean(unittest.TestCase):
    def test_the_equation_has_the_closed_form_root(self):
        rs = ct.roots(UNIFORM, CV)
        self.assertEqual([k for _, k in rs], ["minimum"])
        self.assertAlmostEqual(rs[0][0], closed_form_root(), delta=1e-10)

    def test_direct_minimisation_finds_it_too(self):
        f, _ = ct.direct_minimum(UNIFORM, CV)
        self.assertAlmostEqual(f / ct.MU, closed_form_root(), delta=1e-6)

    def test_negative_actuals_add_their_share(self):
        cv = 1.0                                       # uniform on (-73.2, 273.2)
        p0 = ct.p_nonpositive(UNIFORM, cv)
        self.assertAlmostEqual(p0, (math.sqrt(3) - 1) / (2 * math.sqrt(3)), delta=1e-12)
        for f in (5.0, 100.0, 250.0):
            full = ct.expected_smape(UNIFORM, cv, f)
            pos = ct.expected_smape(UNIFORM, cv, f, part="positive")
            self.assertAlmostEqual(full - pos, p0, delta=1e-12)

    def test_no_actual_at_or_below_zero_when_the_support_is_positive(self):
        for cv in (0.01, 0.1, 0.5):                    # -1/cv below -sqrt(3): the uniform is positive
            self.assertEqual(ct.p_nonpositive(UNIFORM, cv), 0.0)
            for f in (50.0, 100.0):
                full = ct.expected_smape(UNIFORM, cv, f)
                pos = ct.expected_smape(UNIFORM, cv, f, part="positive")
                self.assertAlmostEqual(full - pos, 0.0, delta=1e-12)

    def test_the_test_set_minimiser_takes_either_sign(self):
        y = np.array([-5.0, -4.0, -3.0, 1.0])
        f, positive = ct._test_set_minimiser(y)
        self.assertFalse(positive)
        self.assertLess(f, 0)


if __name__ == "__main__":
    unittest.main()
