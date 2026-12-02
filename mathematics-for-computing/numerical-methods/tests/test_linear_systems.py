"""Gauss-Seidel: sweeps by hand, the conditions for convergence, the rate, and the systems where it fails."""

import unittest

import numpy as np
from linear_algebra import ShapeError, solve

from numerical_methods import (
    DivergedError,
    InvalidInputError,
    NotConvergedError,
    ZeroDiagonalError,
    convergence,
    dominant_order,
    gauss_seidel,
    is_dominant,
    iteration_matrix,
    spectral_radius,
)
from numerical_methods.linear_systems import observed_rate
from numerical_methods.problems import stalls, stalls_radius, stalls_solution

SOUP = np.array([[8.0, -2, -1], [-3, 10, -2], [-1, -4, 9]])
SOUP_SIDE = np.array([19.0, 9, -2])


class GaussSeidel(unittest.TestCase):
    def test_the_first_sweeps_by_hand(self) -> None:
        """For 2x + y = 3, x + 2y = 3 from 0: (3/2, 3/4), then (9/8, 15/16)."""
        run = gauss_seidel([[2, 1], [1, 2]], [3, 3])
        np.testing.assert_array_equal(run.history[0], [0, 0])
        np.testing.assert_array_equal(run.history[1], [3 / 2, 3 / 4])
        np.testing.assert_array_equal(run.history[2], [9 / 8, 15 / 16])
        np.testing.assert_allclose(run.x, [1, 1], atol=1e-11)

    def test_the_rate_of_that_system_is_a_quarter(self) -> None:
        """T = [[0, -1/2], [0, 1/4]], so each sweep divides the error by four."""
        t = iteration_matrix([[2, 1], [1, 2]])
        np.testing.assert_allclose(t, [[0, -0.5], [0, 0.25]], atol=1e-16)
        self.assertAlmostEqual(spectral_radius(t), 0.25, places=12)
        run = gauss_seidel([[2, 1], [1, 2]], [3, 3])
        self.assertAlmostEqual(observed_rate(run.history, np.ones(2)), 0.25, places=6)

    def test_it_is_the_solution_of_the_direct_method(self) -> None:
        """The soup of the three cooks is (3, 2, 1), by sweeps and by the LU of linear_algebra."""
        run = gauss_seidel(SOUP, SOUP_SIDE)
        np.testing.assert_allclose(run.x, [3, 2, 1], atol=1e-11)
        np.testing.assert_allclose(run.x, solve(SOUP, SOUP_SIDE), atol=1e-11)

    def test_it_stops_at_the_tolerance_and_not_before(self) -> None:
        """The last residual is within tol (||A|| max |x| + max |b|), and the one before is not, whatever the scale
        of the matrix."""
        for scale in (1e-3, 1, 1e3):
            run = gauss_seidel(scale * SOUP, SOUP_SIDE, tol=1e-6)
            limits = [1e-6 * (scale * 15 * np.max(np.abs(x)) + 19) for x in run.history]
            self.assertLessEqual(run.residuals[-1], limits[-1])
            self.assertGreater(run.residuals[-2], limits[-2])

    def test_a_residual_may_grow_before_it_shrinks(self) -> None:
        """With a large entry above the diagonal the first sweep multiplies the residual by ten thousand, and the
        others bring it down, because the spectral radius is 0.1."""
        run = gauss_seidel([[1, 1e4], [1e-5, 1]], [1, 1])
        self.assertGreater(run.residuals[1], 5000 * run.residuals[0])
        np.testing.assert_allclose(run.x, solve([[1, 1e4], [1e-5, 1]], [1, 1]))

    def test_the_start_can_be_given(self) -> None:
        """From the solution there is nothing to do, and the array given is not changed."""
        start = np.array([3.0, 2, 1])
        self.assertEqual(gauss_seidel(SOUP, SOUP_SIDE, start).sweeps, 0)
        other = np.array([100.0, -100, 100])
        np.testing.assert_allclose(gauss_seidel(SOUP, SOUP_SIDE, other).x, [3, 2, 1])
        np.testing.assert_array_equal(other, [100, -100, 100])

    def test_the_zero_right_side_has_the_zero_solution(self) -> None:
        np.testing.assert_array_equal(gauss_seidel(SOUP, np.zeros(3)).x, np.zeros(3))

    def test_the_rate_on_the_stalls_is_the_squared_cosine(self) -> None:
        """For the row of n llamas the spectral radius is cos^2(pi / (n + 1)), and the sweeps follow it."""
        for n in (2, 5, 12):
            matrix, side = stalls(n, 10, 38)
            run = gauss_seidel(matrix, side)
            exact = stalls_solution(n, 10, 38)
            np.testing.assert_allclose(run.x, exact, atol=1e-8)
            self.assertAlmostEqual(
                spectral_radius(iteration_matrix(matrix)), stalls_radius(n), places=10
            )
            self.assertAlmostEqual(
                observed_rate(run.history, exact), stalls_radius(n), places=5
            )


class Failures(unittest.TestCase):
    def test_it_diverges_when_the_spectral_radius_is_above_one(self) -> None:
        """The two stubborn goats multiply the error by 12 in each sweep; the error says so and has the sweeps."""
        with self.assertRaisesRegex(DivergedError, "diverged") as caught:
            gauss_seidel([[1, 3], [4, 1]], [5, 9])
        residuals = caught.exception.result.residuals
        self.assertAlmostEqual(residuals[-1] / residuals[-2], 12, places=6)

    def test_with_the_rows_swapped_it_converges(self) -> None:
        """The same equations in the other order have a spectral radius of 1/12."""
        matrix, side = np.array([[1.0, 3], [4, 1]]), np.array([5.0, 9])
        self.assertEqual(dominant_order(matrix), [1, 0])
        run = gauss_seidel(matrix[[1, 0]], side[[1, 0]])
        np.testing.assert_allclose(run.x, [2, 1], atol=1e-11)
        self.assertAlmostEqual(convergence(matrix[[1, 0]]).spectral_radius, 1 / 12)

    def test_a_radius_of_exactly_one_never_settles(self) -> None:
        """x + y = 2, x - y = 1 swings between two points for ever: not diverging, not converging."""
        self.assertAlmostEqual(
            convergence([[1, 1], [1, -1]]).spectral_radius, 1, places=12
        )
        with self.assertRaisesRegex(NotConvergedError, "50 sweeps") as caught:
            gauss_seidel([[1, 1], [1, -1]], [2, 1], max_sweeps=50)
        self.assertNotIsInstance(caught.exception, DivergedError)
        self.assertEqual(caught.exception.result.sweeps, 50)

    def test_a_zero_on_the_diagonal_is_refused(self) -> None:
        with self.assertRaisesRegex(ZeroDiagonalError, "row 2"):
            gauss_seidel([[1, 2], [3, 0]], [1, 1])

    def test_wrong_shapes_and_tolerances_are_refused(self) -> None:
        with self.assertRaises(ShapeError):
            gauss_seidel([[1, 2, 3], [4, 5, 6]], [1, 1])
        with self.assertRaises(InvalidInputError):
            gauss_seidel(np.eye(2), np.eye(2))
        with self.assertRaises(InvalidInputError):
            gauss_seidel(np.eye(2), [1, 1], tol=0)


class Conditions(unittest.TestCase):
    def test_a_dominant_matrix(self) -> None:
        known = convergence(SOUP)
        self.assertTrue(known.dominant and known.converges)
        self.assertFalse(known.positive_definite)
        self.assertFalse(is_dominant([[2, 2], [0, 1]]))  # equal is not larger

    def test_a_positive_definite_matrix_that_is_not_dominant(self) -> None:
        """0.6 + 0.6 > 1, and yet it converges, because the matrix is symmetric positive definite."""
        owls = np.full((3, 3), 0.6) + 0.4 * np.eye(3)
        known = convergence(owls)
        self.assertTrue(known.positive_definite and known.converges)
        self.assertFalse(known.dominant)
        np.testing.assert_allclose(gauss_seidel(owls, owls.sum(axis=1)).x, np.ones(3))

    def test_neither_condition_is_necessary(self) -> None:
        """[[1, 2], [0.1, 1]] is neither, and its spectral radius is 0.2."""
        known = convergence([[1, 2], [0.1, 1]])
        self.assertFalse(known.dominant or known.positive_definite)
        self.assertAlmostEqual(known.spectral_radius, 0.2)
        self.assertTrue(known.converges)

    def test_a_triangular_system_takes_one_sweep(self) -> None:
        """Without U, a sweep is the forward substitution, and the spectral radius is 0."""
        known = convergence([[1, 0], [5, 1]])
        self.assertEqual((known.spectral_radius, known.sweeps_per_digit), (0, 1))
        self.assertEqual(gauss_seidel([[1, 0], [5, 1]], [1, 7]).sweeps, 1)

    def test_the_order_of_rows_that_helps_is_found_or_there_is_none(self) -> None:
        shuffled = SOUP[[2, 0, 1]]
        np.testing.assert_array_equal(shuffled[dominant_order(shuffled)], SOUP)
        self.assertIsNone(dominant_order([[1, 1], [1, -1]]))


class Properties(unittest.TestCase):
    def test_the_spectral_radius_against_the_eigenvalues_of_numpy(self) -> None:
        """On random matrices, whose largest eigenvalues are often a complex pair."""
        rng = np.random.default_rng(7)
        pairs = 0
        for _ in range(100):
            matrix = rng.normal(size=(int(rng.integers(1, 9)),) * 2)
            values = np.linalg.eigvals(matrix)
            largest = values[np.argmax(np.abs(values))]
            pairs += abs(largest.imag) > 1e-9
            self.assertAlmostEqual(spectral_radius(matrix), abs(largest), places=9)
        self.assertGreater(pairs, 20)

    def test_the_spectral_radius_decides(self) -> None:
        """On random systems, it converges exactly when the radius is below 1 (away from 1 itself)."""
        rng = np.random.default_rng(8)
        outcomes = {True: 0, False: 0}
        for _ in range(200):
            n = int(rng.integers(2, 6))
            matrix = rng.normal(size=(n, n)) + rng.uniform(0, 3) * np.eye(n)
            radius = convergence(matrix).spectral_radius
            if 0.95 < radius < 1.05:
                continue
            try:
                run = gauss_seidel(matrix, np.ones(n), max_sweeps=3000)
                self.assertLess(
                    np.max(np.abs(matrix @ run.x - 1)), 1e-9 * (1 + np.abs(run.x).max())
                )
                converged = True
            except DivergedError:
                converged = False
            self.assertEqual(converged, radius < 1, msg=radius)
            outcomes[converged] += 1
        self.assertGreater(min(outcomes.values()), 40)


if __name__ == "__main__":
    unittest.main()
