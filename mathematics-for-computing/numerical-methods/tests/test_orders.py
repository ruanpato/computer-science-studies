"""The measured orders against the theory, where rounding takes over, and the measuring tools themselves."""

import unittest

import numpy as np

from numerical_methods import InvalidInputError, orders, problems, studies


class Tools(unittest.TestCase):
    def test_the_order_of_errors_made_to_order(self) -> None:
        """Errors of exactly 5 h^3 have order 3, and the ones under the floor do not count."""
        steps = [2.0**-k for k in range(10)]
        errors = [5 * h**3 for h in steps]
        self.assertAlmostEqual(orders.step_order(steps, errors), 3, places=12)
        self.assertAlmostEqual(orders.order_between(0.1, 8e-3, 0.05, 1e-3), 3)
        noisy = [max(e, 1e-5) for e in errors]
        self.assertAlmostEqual(orders.step_order(steps, noisy, floor=1.1e-5), 3)
        with self.assertRaises(InvalidInputError):
            orders.step_order(steps, errors, floor=1)

    def test_the_order_of_an_iteration_made_to_order(self) -> None:
        """e, e^2, e^4, e^8 has order 2; errors that halve have order 1 and a rate of 1/2."""
        for order in orders.iteration_orders([1e-1, 1e-2, 1e-4, 1e-8]):
            self.assertAlmostEqual(order, 2)
        halves = [0.5**k for k in range(10)]
        self.assertAlmostEqual(orders.iteration_orders(halves)[-1], 1)
        self.assertAlmostEqual(orders.iteration_rate(halves), 0.5)

    def test_the_turning_point(self) -> None:
        """The last error before the order falls under half of the promised one, or the first near the smallest."""
        errors = [16.0**-k for k in range(8)] + [1e-8, 2e-8]
        self.assertEqual(orders.turning_point(errors, 4), 7)
        self.assertIsNone(orders.turning_point(errors[:6], 4))
        self.assertEqual(orders.turning_point([1, 1e-4, 1.5e-9, 1e-9, 1e-7]), 2)
        self.assertEqual(orders.turning_point([1, 1e-2, 1e-4, 0, 0], 4), 3)


class Measured(unittest.TestCase):
    def test_every_order_agrees_with_the_theory(self) -> None:
        """Bisection 1/2 per step, Newton 2, the secant method 1.618, Gauss-Seidel its spectral radius,
        interpolation the number of nodes, trapezoids 2, Simpson 4, Euler 1, Runge-Kutta 4, Dormand-Prince 5."""
        rows = studies.order_table()
        for row in rows:
            with self.subTest(method=row.method, problem=row.problem):
                self.assertLessEqual(abs(row.measured - row.theory), row.tolerance)
        wanted = {
            ("bisection", 0.5),
            ("newton", 2),
            ("secant", studies.GOLDEN),
            ("newton", 0.5),
            ("trapezoid", 2),
            ("simpson", 4),
            ("trapezoid", 1.5),
            ("simpson", 1.5),
            ("euler", 1),
            ("rk4", 4),
            ("dormand-prince", 5),
        }
        self.assertLessEqual(wanted, {(row.method, row.theory) for row in rows})

    def test_the_tolerances_tell_the_orders_apart(self) -> None:
        """No tolerance is wide enough to accept the order next to the right one."""
        self.assertLessEqual(max(row.tolerance for row in studies.order_table()), 0.15)


class Rounding(unittest.TestCase):
    """Where each curve stops following its method: the ring in the charts."""

    def assert_turns(self, curve: studies.Curve, low: int, high: int) -> None:
        count, error = curve.turning
        self.assertTrue(low <= count <= high, msg=(curve.name, count))
        self.assertLess(error, 20 * max(min(curve.errors), 1e-17))

    def test_in_fewer_bits_rounding_comes_earlier(self) -> None:
        self.assert_turns(studies.quadrature_curve("simpson", np.float32, 16), 8, 64)
        self.assert_turns(studies.quadrature_curve("simpson", largest=16), 1024, 8192)
        self.assert_turns(studies.ode_curve("euler", dtype=np.float16), 64, 512)
        self.assert_turns(studies.ode_curve("rk4", dtype=np.float32), 32, 256)
        self.assert_turns(studies.ode_curve("rk4", largest=14), 2048, 16384)

    def test_the_rounding_of_many_steps_adds_up(self) -> None:
        """Past the turning point of Euler in 16 bits, more steps make the answer worse."""
        curve = studies.ode_curve("euler", dtype=np.float16)
        self.assertGreater(curve.errors[-1], 5 * curve.turning[1])

    def test_euler_in_double_precision_is_not_there_yet(self) -> None:
        """Its error after 16384 steps is still the one of the method, 1e-4."""
        self.assertIsNone(studies.ode_curve("euler", largest=14).turning)

    def test_interpolation_amplifies_rounding(self) -> None:
        """For exp the error falls to about 1e-13 at 14 equally spaced nodes and is back above 0.01 at 60, while
        Chebyshev nodes keep it near 1e-15."""
        even = studies.interpolation_curve(np.exp, "equispaced")
        self.assert_turns(even, 12, 18)
        self.assertGreater(even.errors[-1], 1e-2)
        close = studies.interpolation_curve(np.exp, "chebyshev")
        self.assertLess(max(close.errors[close.counts.index(16) :]), 5e-14)

    def test_the_iterations_end_at_the_precision_of_a_double(self) -> None:
        """Simple roots end near 2e-16, and the double root near its square root, 1e-8."""
        for curve in studies.root_curves():
            floor = curve.turning[1]
            if curve.name == "newton, double root":
                self.assertTrue(1e-9 < floor < 1e-7)
            else:
                self.assertLess(floor, 1e-15)

    def test_the_sweeps_end_near_the_error_of_the_direct_method(self) -> None:
        for n in (4, 16):
            study = studies.sweep_study(n)
            self.assertLess(study.curve.errors[-1], 1e-13)
            self.assertLess(study.direct_error, 1e-14)


class Descent(unittest.TestCase):
    def test_the_first_step_of_the_note_on_linear_regression(self) -> None:
        """With a rate of 1 / L = 0.2380 the first step gives w = 1.0708 and b = 0.5354, as worked by hand there."""
        hessian, side = problems.regression_system()
        np.testing.assert_allclose(hessian, [[3.5, 1.5], [1.5, 1]])
        row = studies.descent_as_euler((1.0,), steps=1)[0]
        self.assertAlmostEqual(row.rate, 0.2380, places=4)
        np.testing.assert_allclose(row.rate * side, [1.0708, 0.5354], atol=5e-5)
        self.assertAlmostEqual(row.gaps[0], 3.125 - 0.0875)
        self.assertAlmostEqual(row.gaps[1], 0.1116 - 0.0875, places=4)

    def test_it_diverges_past_two_over_the_largest_eigenvalue(self) -> None:
        """In the direction of L each step multiplies the error by 1 - h L, the number of Euler's stability."""
        for row in studies.descent_as_euler(
            (0.5, 1.0, 1.9, 1.99, 2.01, 2.1), steps=400
        ):
            if row.share < 2:
                self.assertLess(row.gaps[-1], 1e-2)
            else:
                self.assertGreater(row.gaps[-1], row.gaps[0])


if __name__ == "__main__":
    unittest.main()
