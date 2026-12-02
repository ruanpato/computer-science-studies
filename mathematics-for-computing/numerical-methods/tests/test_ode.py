"""Euler, Runge-Kutta and the adaptive method: steps by hand, the limit of the step, and runs that blow up."""

import math
import unittest
from fractions import Fraction
from itertools import pairwise

import numpy as np

from numerical_methods import (
    DivergedError,
    InvalidInputError,
    NotConvergedError,
    adaptive,
    euler,
    rk4,
    solve_fixed,
    studies,
)
from numerical_methods.ode import DP_A, DP_B4, DP_C, STEPS, amplification
from numerical_methods.problems import CUCKOO, RUMOUR, THERMOSTAT


def growth(_t, y):
    return y


class Steps(unittest.TestCase):
    def test_euler_by_hand(self) -> None:
        """y' = y from 1 with h = 1/2: 1, 3/2, 9/4."""
        run = euler(growth, 0, 1, 1, 2)
        np.testing.assert_array_equal(run.y, [1, 1.5, 2.25])
        np.testing.assert_array_equal(run.t, [0, 0.5, 1])
        self.assertEqual(run.evaluations, 2)

    def test_rk4_by_hand(self) -> None:
        """One step of h = 1 on y' = y is 1 + 1 + 1/2 + 1/6 + 1/24 = 65/24, against e."""
        run = rk4(growth, 0, 1, 1, 1)
        self.assertAlmostEqual(run.y[-1], 65 / 24, places=15)
        self.assertEqual(run.evaluations, 4)

    def test_rk4_without_y_is_simpson(self) -> None:
        """When f does not depend on y, the four slopes are Simpson's rule with half steps."""
        run = rk4(lambda t, _y: math.exp(t), 0, 0, 1, 1)
        self.assertAlmostEqual(
            run.y[-1], (1 + 4 * math.exp(0.5) + math.e) / 6, places=15
        )

    def test_a_vector_is_a_system(self) -> None:
        """The cuckoo on its spring comes back to (1, 0) after 2 pi."""
        run = rk4(CUCKOO.f, CUCKOO.t0, CUCKOO.y0, CUCKOO.t1, 400)
        self.assertEqual(run.y.shape, (401, 2))
        np.testing.assert_allclose(run.y[-1], [1, 0], atol=1e-8)

    def test_euler_gives_the_cuckoo_energy(self) -> None:
        """Each Euler step multiplies x^2 + v^2 by 1 + h^2: the spring swings wider and wider."""
        n = 100
        run = euler(CUCKOO.f, 0, CUCKOO.y0, CUCKOO.t1, n)
        energy = np.sum(run.y**2, axis=1)
        h = CUCKOO.t1 / n
        np.testing.assert_allclose(energy, (1 + h * h) ** np.arange(n + 1))

    def test_the_tableau_meets_the_order_conditions(self) -> None:
        """The rows add up to the fractions of the step, and the weights integrate t^k exactly up to t^4 (t^3 for
        the lower order): sum b_i c_i^k = 1 / (k + 1)."""

        def exact(x):
            return Fraction(x).limit_denominator(400_000)

        c = [exact(x) for x in DP_C]
        for row, fraction in zip(DP_A, c, strict=True):
            self.assertEqual(sum(map(exact, row)), fraction)
        high, low = [*map(exact, DP_A[-1]), Fraction(0)], [*map(exact, DP_B4)]
        for k in range(5):
            self.assertEqual(
                sum(b * x**k for b, x in zip(high, c, strict=True)), Fraction(1, k + 1)
            )
        for k in range(4):
            self.assertEqual(
                sum(b * x**k for b, x in zip(low, c, strict=True)), Fraction(1, k + 1)
            )
        self.assertNotEqual(
            sum(b * x**4 for b, x in zip(low, c, strict=True)), Fraction(1, 5)
        )


class Stability(unittest.TestCase):
    def test_the_limits_of_the_step(self) -> None:
        """Euler stops shrinking errors at h lambda = 2, and Runge-Kutta at 2.7853, where its polynomial is 1."""
        self.assertAlmostEqual(studies.stability_limit("euler"), 2, places=12)
        z = -studies.stability_limit("rk4")
        self.assertAlmostEqual(1 + z / 2 + z**2 / 6 + z**3 / 24, 0, places=12)
        self.assertAlmostEqual(-z, 2.785293563405, places=11)

    def test_the_amplification_is_the_start_of_the_exponential(self) -> None:
        for z in (-3.0, -0.5, 0.1):
            self.assertAlmostEqual(amplification("euler", z), 1 + z)
            self.assertAlmostEqual(
                amplification("rk4", z), sum(z**k / math.factorial(k) for k in range(5))
            )

    def test_a_step_too_long_for_a_stiff_problem(self) -> None:
        """On the thermostat 45 Euler steps are useless and 55 are fine; more accuracy is not what changed."""
        errors = {
            row.steps: row.errors for row in studies.stiff_table((35, 37, 45, 55))
        }
        self.assertGreater(errors[45]["euler"], 1)
        self.assertLess(errors[55]["euler"], 1e-3)
        self.assertGreater(errors[35]["rk4"], 50 * errors[37]["rk4"])

    def test_the_adaptive_method_finds_the_step_by_itself(self) -> None:
        """Its steps average near the limit of stability, 3.3 / 50, whatever the loose tolerance."""
        run = adaptive(
            THERMOSTAT.f, THERMOSTAT.t0, THERMOSTAT.y0, THERMOSTAT.t1, 1e-3, 1e-5
        )
        self.assertLess(np.max(np.abs(run.y - np.cos(run.t))), 2e-3)
        average = float(np.mean(np.diff(run.t)))
        self.assertTrue(
            0.8 < average * 50 / studies.stability_limit("dormand-prince") < 1.1
        )

    def test_a_run_that_overflows_says_when(self) -> None:
        """y' = -1000 y with ten steps is multiplied by -99 a step, and 200 steps of that overflow."""
        with self.assertRaisesRegex(DivergedError, "take more steps") as caught:
            euler(lambda _t, y: -1000 * y, 0, 1, 20, 200)
        partial = caught.exception.result
        self.assertTrue(np.all(np.isfinite(partial.y)))
        np.testing.assert_allclose(partial.y[:3], [1, -99, 9801])


class Adaptive(unittest.TestCase):
    def test_the_error_follows_the_tolerance(self) -> None:
        """A hundred times less tolerance, at least thirty times less error."""
        rows = studies.adaptive_table(RUMOUR, (1e-4, 1e-6, 1e-8, 1e-10))
        for before, after in pairwise(rows):
            self.assertGreater(before.error / after.error, 30)
            self.assertLess(after.error, 10 * after.rtol)

    def test_it_ends_exactly_at_the_end(self) -> None:
        for end in np.random.default_rng(5).uniform(0.1, 3, 40):
            run = adaptive(growth, 0.1 * end, 1, end)
            self.assertEqual(run.t[-1], end)
            self.assertGreater(np.min(np.diff(run.t)), 1e-6)
            self.assertAlmostEqual(run.y[-1], math.exp(0.9 * end), places=4)

    def test_a_component_that_stays_at_zero(self) -> None:
        """The absolute tolerance gives a scale to a value that is 0, where a relative one has none."""
        run = adaptive(lambda _t, y: np.array([0 * y[0], y[1]]), 0, (0, 1), 1)
        self.assertEqual(run.y[-1][0], 0)
        self.assertAlmostEqual(run.y[-1][1], math.e, places=5)

    def test_a_solution_without_a_bound_is_not_crossed(self) -> None:
        """y' = y^2 from 1 is 1 / (1 - t): nothing can step over t = 1."""
        with self.assertRaises(NotConvergedError) as caught:
            adaptive(lambda _t, y: y * y, 0, 1, 2)
        self.assertAlmostEqual(caught.exception.result.t[-1], 1, places=5)

    def test_too_few_steps_allowed(self) -> None:
        with self.assertRaisesRegex(NotConvergedError, "stiff"):
            adaptive(THERMOSTAT.f, 0, 1, 2, 1e-10, 1e-12, max_steps=20)


class Arguments(unittest.TestCase):
    def test_wrong_arguments_are_refused(self) -> None:
        for call in (
            lambda: euler(growth, 0, 1, 1, 0),
            lambda: euler(growth, 1, 1, 1, 5),
            lambda: rk4(growth, 0, math.nan, 1, 5),
            lambda: solve_fixed("magic", growth, 0, 1, 1, 5),
            lambda: adaptive(growth, 0, 1, 1, rtol=0),
        ):
            with self.assertRaises(InvalidInputError):
                call()

    def test_the_precision_is_the_one_asked_for(self) -> None:
        for method in STEPS:
            for dtype in (np.float16, np.float32, np.float64):
                run = solve_fixed(method, RUMOUR.f, 0, 0.05, 4, 8, dtype)
                self.assertEqual(run.y.dtype, dtype)


if __name__ == "__main__":
    unittest.main()
