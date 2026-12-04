"""The kernels, and the map that they save us from."""

import unittest
from math import comb, exp

import numpy as np

from svm.kernels import Kernel, polynomial_features, scale_gamma


class Kernels(unittest.TestCase):
    def test_three_products_by_hand(self) -> None:
        """x = (1, 2) and z = (3, -1): x.z = 1, (2 * 1 + 1)^2 = 9, and exp(-0.1 * (4 + 9)) for the RBF."""
        x, z = np.array([[1.0, 2.0]]), np.array([[3.0, -1.0]])
        self.assertEqual(Kernel("linear")(x, z)[0, 0], 1.0)
        self.assertEqual(Kernel("poly", gamma=2.0, degree=2)(x, z)[0, 0], 9.0)
        self.assertAlmostEqual(Kernel("rbf", gamma=0.1)(x, z)[0, 0], exp(-1.3), 14)

    def test_the_polynomial_kernel_is_the_product_of_its_monomials(self) -> None:
        """The kernel trick: for 1 to 4 features and degrees 1 to 5, the matrix of the kernel equals the products of the
        features written out, of which there are C(d + p, p)."""
        rng = np.random.default_rng(1)
        for d in range(1, 5):
            for degree in range(1, 6):
                for coef0 in (0.0, 1.0, 2.5):
                    X, Z = rng.standard_normal((6, d)), rng.standard_normal((4, d))
                    phi = polynomial_features(X, degree, 0.7, coef0)
                    psi = polynomial_features(Z, degree, 0.7, coef0)
                    self.assertEqual(phi.shape, (6, comb(d + degree, degree)))
                    np.testing.assert_allclose(
                        phi @ psi.T,
                        Kernel("poly", 0.7, degree, coef0)(X, Z),
                        rtol=1e-10,
                        atol=1e-10,
                    )

    def test_the_six_features_of_degree_two(self) -> None:
        """(x.z + 1)^2 in the plane is the product of (1, sqrt(2) x, sqrt(2) y, x^2, sqrt(2) x y, y^2)."""
        root = np.sqrt(2.0)
        np.testing.assert_allclose(
            polynomial_features(np.array([[2.0, 3.0]]), 2, 1.0, 1.0)[0],
            [1.0, 2 * root, 3 * root, 4.0, 6 * root, 9.0],
        )

    def test_every_matrix_is_positive_semidefinite(self) -> None:
        """No eigenvalue of the matrix of 40 samples, some of them repeated, is below 0 by more than rounding."""
        rng = np.random.default_rng(2)
        X = rng.standard_normal((40, 3))
        X[30:] = X[:10]
        for kernel in (
            Kernel("linear"),
            Kernel("poly", 0.5, 3, 1.0),
            Kernel("poly", 0.5, 4, 0.0),
            Kernel("rbf", 0.3),
            Kernel("rbf", 30.0),
        ):
            K = kernel(X, X)
            values = np.linalg.eigvalsh(K)
            self.assertGreater(values.min(), -1e-9 * values.max(), str(kernel))
            np.testing.assert_allclose(K, K.T, atol=1e-12)

    def test_the_rbf_goes_from_one_to_nothing(self) -> None:
        """K(x, x) = 1, and the value falls with the distance and with gamma."""
        X = np.array([[0.0, 0.0], [1.0, 0.0], [5.0, 0.0]])
        K = Kernel("rbf", 0.5)(X, X)
        self.assertEqual(K[0, 0], 1.0)
        self.assertTrue(K[0, 0] > K[0, 1] > K[0, 2] > 0)
        self.assertLess(Kernel("rbf", 5.0)(X, X)[0, 1], K[0, 1])

    def test_the_scale_does_not_mind_the_units(self) -> None:
        """In centimetres gamma is 10,000 times smaller than in metres, and the kernel is the same; a table of equal
        numbers gets 1."""
        X = np.random.default_rng(3).standard_normal((20, 2))
        self.assertAlmostEqual(scale_gamma(100 * X) * 1e4, scale_gamma(X))
        for name in ("poly", "rbf"):
            np.testing.assert_allclose(
                Kernel(name, scale_gamma(100 * X))(100 * X, 100 * X),
                Kernel(name, scale_gamma(X))(X, X),
                atol=1e-9,
            )
        self.assertEqual(scale_gamma(np.ones((3, 2))), 1.0)

    def test_kernels_that_are_not_products_are_refused(self) -> None:
        """Each message says what would do."""
        for options, message in (
            ({"name": "sigmoid"}, "linear, poly, rbf"),
            ({"name": "rbf", "gamma": 0.0}, "gamma must be positive"),
            ({"name": "poly", "degree": 0}, "from 1 up"),
            ({"name": "poly", "degree": 2.5}, "whole number"),
            ({"name": "poly", "coef0": -1.0}, "coef0 must be 0 or more"),
        ):
            with self.assertRaisesRegex(ValueError, message):
                Kernel(**options)


if __name__ == "__main__":
    unittest.main()
