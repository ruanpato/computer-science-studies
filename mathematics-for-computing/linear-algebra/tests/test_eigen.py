"""The power method, inverse iteration and deflation on matrices with known eigenvalues."""

import unittest
from itertools import pairwise

import numpy as np

from linear_algebra.eigen import inverse_iteration, power_method, symmetric_eigenpairs
from linear_algebra.errors import NotConvergedError, ShapeError

GOSSIP = np.array(
    [
        [0.5, 0.3, 0.1, 0.2],
        [0.2, 0.4, 0.3, 0.2],
        [0.2, 0.1, 0.5, 0.2],
        [0.1, 0.2, 0.1, 0.4],
    ]
)


class PowerMethod(unittest.TestCase):
    def test_a_diagonal_matrix(self) -> None:
        pair = power_method(np.diag([1.0, -3.0, 2.0]))
        self.assertAlmostEqual(pair.value, -3.0, places=9)
        np.testing.assert_allclose(pair.vector, [0.0, 1.0, 0.0], atol=1e-9)
        self.assertTrue(pair.converged)

    def test_a_two_by_two_with_eigenvalues_3_and_1(self) -> None:
        a = np.array([[2.0, 1.0], [1.0, 2.0]])
        pair = power_method(a)
        self.assertAlmostEqual(pair.value, 3.0, places=10)
        np.testing.assert_allclose(pair.vector, [2**-0.5, 2**-0.5], atol=1e-9)

    def test_the_eigenvalue_of_a_column_stochastic_matrix_is_one(self) -> None:
        pair = power_method(GOSSIP)
        self.assertAlmostEqual(pair.value, 1.0, places=9)
        np.testing.assert_allclose(GOSSIP @ pair.vector, pair.vector, atol=1e-9)
        self.assertTrue(np.all(pair.vector > 0))

    def test_the_error_shrinks_like_the_ratio_of_the_two_largest(self) -> None:
        """For a symmetric matrix the Rayleigh quotient converges like (lambda_2 / lambda_1)^(2k)."""
        a = np.diag([4.0, 2.0, 1.0])
        pair = power_method(a, tol=1e-14, start=[1.0, 1.0, 1.0])
        errors = [abs(v - 4.0) for v in pair.history[2:8]]
        for before, after in pairwise(errors):
            self.assertAlmostEqual(after / before, 0.25, delta=0.02)

    def test_eigenvalues_of_equal_size_do_not_converge(self) -> None:
        a = np.diag([2.0, -2.0])
        with self.assertRaises(NotConvergedError) as caught:
            power_method(a, max_iterations=200, start=[1.0, 1.0])
        self.assertFalse(caught.exception.result.converged)
        loose = power_method(a, max_iterations=200, start=[1.0, 1.0], strict=False)
        self.assertFalse(loose.converged)
        self.assertEqual(loose.iterations, 200)

    def test_a_nilpotent_matrix_has_eigenvalue_zero(self) -> None:
        pair = power_method(np.array([[0.0, 1.0], [0.0, 0.0]]))
        self.assertEqual(pair.value, 0.0)

    def test_the_same_seed_gives_the_same_run(self) -> None:
        first, second = power_method(GOSSIP, seed=4), power_method(GOSSIP, seed=4)
        self.assertEqual(first.history, second.history)

    def test_a_bad_start_vector_is_refused(self) -> None:
        with self.assertRaisesRegex(ShapeError, "4 entries"):
            power_method(GOSSIP, start=[1.0, 1.0])
        with self.assertRaisesRegex(ShapeError, "zero"):
            power_method(GOSSIP, start=[0.0, 0.0, 0.0, 0.0])


class InverseIteration(unittest.TestCase):
    def test_the_eigenvalue_nearest_the_shift(self) -> None:
        a = np.diag([1.0, 5.0, 9.0])
        self.assertAlmostEqual(inverse_iteration(a, 4.0).value, 5.0, places=10)
        self.assertAlmostEqual(inverse_iteration(a, 0.0).value, 1.0, places=10)
        self.assertAlmostEqual(inverse_iteration(a, 100.0).value, 9.0, places=10)

    def test_a_shift_equal_to_an_eigenvalue_still_works(self) -> None:
        a = np.array([[2.0, 1.0], [1.0, 2.0]])
        pair = inverse_iteration(a, 1.0)
        self.assertAlmostEqual(pair.value, 1.0, places=10)
        np.testing.assert_allclose(abs(pair.vector), [2**-0.5, 2**-0.5], atol=1e-9)


class Deflation(unittest.TestCase):
    def test_all_eigenpairs_of_a_symmetric_matrix(self) -> None:
        a = np.array([[4.0, 2.0, 0.6], [2.0, 3.0, 0.4], [0.6, 0.4, 0.5]])
        pairs = symmetric_eigenpairs(a, 3)
        vectors = np.column_stack([pair.vector for pair in pairs])
        values = np.array([pair.value for pair in pairs])
        np.testing.assert_allclose(vectors.T @ vectors, np.eye(3), atol=1e-9)
        np.testing.assert_allclose(vectors @ np.diag(values) @ vectors.T, a, atol=1e-9)
        self.assertTrue(values[0] > values[1] > values[2] > 0)
        self.assertAlmostEqual(float(values.sum()), float(np.trace(a)), places=9)

    def test_a_rank_one_matrix_has_one_nonzero_eigenvalue(self) -> None:
        u = np.array([1.0, 2.0, 2.0]) / 3
        pairs = symmetric_eigenpairs(6 * np.outer(u, u), 2)
        self.assertAlmostEqual(pairs[0].value, 6.0, places=9)
        self.assertAlmostEqual(pairs[1].value, 0.0, places=9)

    def test_only_symmetric_matrices_and_a_valid_count(self) -> None:
        with self.assertRaisesRegex(ShapeError, "symmetric"):
            symmetric_eigenpairs(GOSSIP, 2)
        with self.assertRaisesRegex(ShapeError, "count"):
            symmetric_eigenpairs(np.eye(2), 3)


if __name__ == "__main__":
    unittest.main()
