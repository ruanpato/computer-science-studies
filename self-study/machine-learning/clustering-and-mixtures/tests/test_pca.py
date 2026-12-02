"""The singular value decomposition and the principal components."""

import unittest

import numpy as np

from clusters.data import digits, socks
from clusters.pca import METHODS, PCA, covariance
from clusters.svd import svd

from linear_algebra import lauchli, symmetric_eigenpairs  # isort: skip


class Decomposition(unittest.TestCase):
    def test_a_matrix_by_hand(self) -> None:
        """For [[3, 0], [4, 5]], A^T A = [[25, 20], [20, 25]] has the eigenvalues 45 and 5, so the singular values are
        their square roots, and the first right vector is the diagonal (1, 1)/sqrt(2)."""
        found = svd(np.array([[3.0, 0.0], [4.0, 5.0]]))
        np.testing.assert_allclose(found.s, [np.sqrt(45), np.sqrt(5)])
        np.testing.assert_allclose(np.abs(found.vt[0]), [np.sqrt(0.5)] * 2)

    def test_the_factors_of_random_matrices(self) -> None:
        """Over 60 shapes, tall and wide: U diag(s) V^T gives the matrix back, the factors are orthonormal, and the
        singular values are those of NumPy."""
        rng = np.random.default_rng(1)
        for _ in range(60):
            m, n = (int(v) for v in rng.integers(1, 15, 2))
            A = rng.normal(size=(m, n)) * 10.0 ** rng.integers(-3, 4)
            u, s, vt = svd(A)
            scale = max(1.0, s[0])
            np.testing.assert_allclose((u * s) @ vt, A, atol=1e-12 * scale)
            eye = np.eye(min(m, n))
            np.testing.assert_allclose(u.T @ u, eye, atol=1e-11)
            np.testing.assert_allclose(vt @ vt.T, eye, atol=1e-11)
            np.testing.assert_allclose(
                s, np.linalg.svd(A, compute_uv=False), atol=1e-12 * scale
            )

    def test_a_matrix_without_full_rank(self) -> None:
        """Two equal columns and a column of zeros leave one singular value, and the product is still the matrix."""
        column = np.arange(1.0, 6.0)
        A = np.column_stack([column, column, np.zeros(5)])
        u, s, vt = svd(A)
        np.testing.assert_allclose(s, [np.sqrt(2 * 55), 0, 0], atol=1e-12)
        np.testing.assert_allclose((u * s) @ vt, A, atol=1e-12)

    def test_the_square_loses_what_the_svd_keeps(self) -> None:
        """The matrix of Lauchli with 1e-9, [[1, 1], [1e-9, 0], [0, 1e-9]], has the singular values sqrt(2) and 1e-9. The
        SVD finds the small one to six digits. In A^T A it is 1e-18 beside ones, which rounding erases, and the
        eigenvalue found there says nothing about it."""
        A = lauchli(1e-9)
        np.testing.assert_allclose(svd(A).s, [np.sqrt(2), 1e-9], rtol=1e-6)
        small = symmetric_eigenpairs(A.T @ A, 2)[1].value
        self.assertGreater(abs(small - 1e-18), 1e-19)


class Components(unittest.TestCase):
    def test_three_points_on_a_line_by_hand(self) -> None:
        """(0, 0), (1, 2) and (2, 4): all the variance, 1 + 4 = 5, is along (1, 2)/sqrt(5), and the coordinates are
        -sqrt(5), 0 and sqrt(5)."""
        X = np.array([[0.0, 0.0], [1.0, 2.0], [2.0, 4.0]])
        for method in METHODS:
            pca = PCA(1, method).fit(X)
            np.testing.assert_allclose(
                pca.components_, np.array([[1, 2]]) / np.sqrt(5), atol=1e-9
            )
            np.testing.assert_allclose(pca.variance_, [5.0])
            np.testing.assert_allclose(pca.ratio_, [1.0])
            np.testing.assert_allclose(
                pca.transform(X).ravel(), [-np.sqrt(5), 0, np.sqrt(5)], atol=1e-9
            )

    def test_the_two_roads_meet(self) -> None:
        """On the socks and on the digits, the SVD of the data and the power method on the covariance give the same
        components and variances."""
        for data, q in ((socks(), 2), (digits(), 8)):
            a, b = (PCA(q, method).fit(data.X) for method in METHODS)
            np.testing.assert_allclose(a.components_, b.components_, atol=1e-7)
            np.testing.assert_allclose(a.variance_, b.variance_, rtol=1e-9)

    def test_the_coordinates_are_uncorrelated(self) -> None:
        """The covariance of the projected digits is diagonal, with the variances of the components."""
        X = digits().X
        pca = PCA(6).fit(X)
        np.testing.assert_allclose(
            covariance(pca.transform(X)), np.diag(pca.variance_), atol=1e-9
        )

    def test_no_direction_has_more_variance_than_the_first(self) -> None:
        """Along 2000 random directions, the variance of the socks is between the last and the first one."""
        X = socks().X
        pca = PCA(2).fit(X)
        directions = np.random.default_rng(2).normal(size=(2000, 2))
        directions /= np.linalg.norm(directions, axis=1, keepdims=True)
        variances = (X @ directions.T).var(axis=0, ddof=1)
        self.assertLessEqual(variances.max(), pca.variance_[0] + 1e-9)
        self.assertGreaterEqual(variances.min(), pca.variance_[1] - 1e-9)

    def test_what_is_not_explained_is_what_is_lost(self) -> None:
        """The mean squared distance from the digits to their projections is the variance of the components that were
        dropped."""
        X = digits().X
        everything = PCA(64).fit(X)
        self.assertAlmostEqual(float(everything.ratio_.sum()), 1.0)
        for q in (1, 10, 40):
            Z = (X - everything.mean_) @ everything.components_[:q].T
            back = everything.mean_ + Z @ everything.components_[:q]
            self.assertAlmostEqual(
                float(np.sum((X - back) ** 2) / (len(X) - 1)),
                float(everything.variance_[q:].sum()),
                places=7,
            )

    def test_what_is_refused(self) -> None:
        """More components than features, none, one sample, and an unknown method."""
        X = socks().X
        for q in (0, 3):
            with self.assertRaisesRegex(ValueError, "from 1 to 2"):
                PCA(q).fit(X)
        with self.assertRaises(ValueError):
            PCA(1).fit(X[:1])
        with self.assertRaises(ValueError):
            PCA(1, "guess")


if __name__ == "__main__":
    unittest.main()
