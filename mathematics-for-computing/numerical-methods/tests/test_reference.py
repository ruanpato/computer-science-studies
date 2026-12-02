"""The comparison with SciPy and NumPy, and with the gradient descent of the linear regression work."""

import sys
import unittest
from pathlib import Path

import numpy as np

from numerical_methods import studies
from numerical_methods.compare import compare
from numerical_methods.problems import FOUR_POINTS

REGRESSION = (
    Path(__file__).resolve().parents[3]
    / "self-study/machine-learning/linear-regression"
)


class Reference(unittest.TestCase):
    def test_every_routine_agrees_with_scipy(self) -> None:
        """On two seeds, each routine is within its tolerance of the routine of SciPy for the same problem."""
        for seed in (2026, 110):
            rows = compare(seed, 25)
            self.assertEqual(
                {row.routine for row in rows},
                {
                    "bisection",
                    "newton",
                    "secant",
                    "gauss_seidel",
                    "lagrange",
                    "newton_polynomial",
                    "trapezoid",
                    "simpson",
                    "rk4",
                    "adaptive",
                },
            )
            for row in rows:
                with self.subTest(routine=row.routine, seed=seed):
                    self.assertLessEqual(row.difference, row.allowed)


class Regression(unittest.TestCase):
    def test_gradient_descent_is_euler_on_the_gradient_flow(self) -> None:
        """The losses of `descend` in self-study/machine-learning/linear-regression are, step by step, those of
        Euler here, below the limit of the step and above it."""
        sys.path.insert(0, str(REGRESSION))
        try:
            from regression import Schedule, descend
        finally:
            sys.path.remove(str(REGRESSION))
        x, y = FOUR_POINTS
        for row in studies.descent_as_euler((0.5, 1.0, 1.9, 2.1), steps=40):
            run = descend(
                x[:, None], y, epochs=40, schedule=Schedule(eta0=row.rate), tol=1e-300
            )
            losses = np.array(row.gaps) + 0.0875
            np.testing.assert_allclose(run.losses, losses, rtol=1e-9)


if __name__ == "__main__":
    unittest.main()
