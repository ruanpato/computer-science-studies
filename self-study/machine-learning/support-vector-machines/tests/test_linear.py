"""The linear machine by subgradient descent."""

import unittest

import numpy as np

from svm.data import load
from svm.linear import LinearSVM
from svm.machine import KernelSVM
from svm.objective import certificate, primal, signs


class Descent(unittest.TestCase):
    def test_the_road_of_the_six_stakes(self) -> None:
        """It walks to w = (1/2, 1/2) and b = -2, and the road is 2 sqrt(2) wide, to within a thousandth."""
        data = load("six-stakes")
        model = LinearSVM(1.0, steps=50_000, tol=1e-4).fit(data.X, data.y)
        self.assertTrue(model.converged_)
        np.testing.assert_allclose(model.w_, [0.5, 0.5], atol=1e-3)
        self.assertAlmostEqual(model.b_, -2.0, delta=1e-3)
        self.assertAlmostEqual(model.half_width_, np.sqrt(2.0), delta=1e-3)

    def test_the_gap_never_promises_too_much(self) -> None:
        """At every step of the descent on the windy morning, the best primal value is above the true one, the best dual
        value is below it, and the two only get closer. The true one comes from the other solver."""
        data = load("windy")
        true = KernelSVM(1.0, "linear", tol=1e-8).fit(data.X, data.y).certificate_
        self.assertLess(true.gap, 1e-5)
        model = LinearSVM(1.0, steps=3_000, tol=0.0).fit(data.X, data.y)
        history = np.array(model.history_)
        self.assertTrue(np.all(history[:, 0] >= true.dual - 1e-9))
        self.assertTrue(np.all(history[:, 1] <= true.primal + 1e-9))
        self.assertTrue(np.all(np.diff(history[:, 0]) <= 0))
        self.assertTrue(np.all(np.diff(history[:, 1]) >= 0))

    def test_the_primal_and_the_dual_value_are_what_they_say(self) -> None:
        """Computed again from w, b and beta, they are the same, and beta respects the limits of the dual."""
        data = load("windy")
        _, s = signs(data.y)
        model = LinearSVM(0.5).fit(data.X, data.y)
        self.assertAlmostEqual(
            primal(model.w_, model.b_, data.X, s, 0.5), model.primal_, places=10
        )
        found = certificate(data.X @ data.X.T, s, 0.5, model.beta_, 0.0)
        self.assertAlmostEqual(found.dual, model.dual_, places=9)
        self.assertLess(found.outside, 1e-12)
        self.assertLess(found.balance, 1e-9)

    def test_it_stops_when_the_promise_is_kept(self) -> None:
        """With a tolerance of 10% it needs fewer steps than with 1%, and each time the gap is within it; with too few
        steps it says that it did not get there."""
        data = load("windy")
        rough, fine = (
            LinearSVM(1.0, tol=tol).fit(data.X, data.y) for tol in (0.1, 0.01)
        )
        self.assertLess(len(rough.history_), len(fine.history_))
        self.assertLessEqual(rough.gap_, 0.1 * rough.primal_)
        self.assertLessEqual(fine.gap_, 0.01 * fine.primal_)
        self.assertFalse(LinearSVM(1.0, steps=5).fit(data.X, data.y).converged_)

    def test_the_other_side_of_the_mirror(self) -> None:
        """With the two labels exchanged the line is the same and the answers are the labels exchanged."""
        data = load("windy")
        one = LinearSVM(1.0).fit(data.X, data.y)
        other = LinearSVM(1.0).fit(data.X, 1 - data.y)
        np.testing.assert_allclose(one.w_, -other.w_, atol=1e-9)
        np.testing.assert_array_equal(one.predict(data.X), 1 - other.predict(data.X))

    def test_a_tiny_price_buys_no_road(self) -> None:
        """With C = 1e-6 every sample is on a road hundreds of metres wide, and the larger class gets everybody."""
        data = load("pond")
        model = LinearSVM(1e-6).fit(data.X, data.y)
        self.assertGreater(model.half_width_, 500.0)
        self.assertEqual(set(model.predict(data.X).tolist()), {1})

    def test_the_penalised_intercept_is_another_problem(self) -> None:
        """It pays for b: the value of its own problem is lower than at the other line, b is closer to 0, and its gap
        is within the tolerance too."""
        data = load("windy")
        _, s = signs(data.y)
        free = LinearSVM(1.0, tol=1e-4, steps=50_000).fit(data.X, data.y)
        paid = LinearSVM(1.0, tol=1e-4, steps=50_000, intercept="penalised").fit(
            data.X, data.y
        )

        def value(model: LinearSVM) -> float:
            return primal(model.w_, model.b_, data.X, s, 1.0) + 0.5 * model.b_**2

        self.assertTrue(paid.converged_)
        self.assertAlmostEqual(value(paid), paid.primal_, places=10)
        self.assertLess(value(paid), value(free) - 0.1)
        self.assertLess(abs(paid.b_), abs(free.b_))

    def test_wrong_requests(self) -> None:
        """An unknown treatment of the intercept, and a descent of no steps."""
        with self.assertRaisesRegex(ValueError, "free, penalised"):
            LinearSVM(intercept="gratis")
        with self.assertRaisesRegex(ValueError, "at least 1 step"):
            LinearSVM(steps=0)


if __name__ == "__main__":
    unittest.main()
