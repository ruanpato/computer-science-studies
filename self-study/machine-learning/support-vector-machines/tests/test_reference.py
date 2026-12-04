"""The same machines of scikit-learn, on the same data."""

import unittest

import numpy as np
from sklearn.svm import SVC

from svm.data import fresh, load
from svm.experiments import parts
from svm.kernels import scale_gamma
from svm.linear import LinearSVM
from svm.machine import KernelSVM
from svm.reference import compare_kernels, linear_models


class AgainstSVC(unittest.TestCase):
    def test_the_road_of_a_calm_day(self) -> None:
        """On separable data both of ours and SVC find the same road: the same three support vectors, the same width to
        half a centimetre, and the same answer for 4,000 new samples."""
        data, new = load("village"), fresh("village")
        theirs = SVC(C=1.0, kernel="linear", tol=1e-8).fit(data.X, data.y)
        width = 2 / np.linalg.norm(theirs.coef_)
        dual = KernelSVM(1.0, "linear", tol=1e-8).fit(data.X, data.y)
        descent = LinearSVM(1.0, steps=100_000, tol=1e-4).fit(data.X, data.y)
        self.assertEqual(dual.support_.tolist(), sorted(theirs.support_.tolist()))
        self.assertEqual(len(dual.support_), 3)
        self.assertAlmostEqual(2 * dual.half_width_, width, places=5)
        self.assertAlmostEqual(2 * descent.half_width_, width, delta=5e-3)
        for ours in (dual, descent):
            self.assertTrue(np.all(ours.predict(data.X) == data.y))
            np.testing.assert_array_equal(ours.predict(new.X), theirs.predict(new.X))

    def test_four_kernels_on_five_datasets(self) -> None:
        """For each kernel, with a small and a large C: the two values differ by no more than their two gaps allow and
        are equal to four digits, f differs by less than 0.005 on the new samples, and the answers are the same for 999 of
        1000 or more."""
        for name in (
            "windy",
            "ditches",
            "sourdough",
            "breast-cancer",
            "three-or-eight",
        ):
            data = parts(load(name))
            for C in (0.1, 5.0):
                for row in compare_kernels(data, C):
                    with self.subTest(dataset=name, C=C, model=row.model):
                        self.assertLessEqual(
                            abs(row.ours - row.reference), row.gaps + 1e-9 * row.ours
                        )
                        self.assertLess(row.gaps, 1e-4 * row.ours)
                        self.assertLess(row.apart, 5e-3)
                        self.assertGreaterEqual(row.agreement, 0.999)

    def test_the_same_support_vectors_when_no_sample_is_repeated(self) -> None:
        """The multipliers of the RBF machine are unique then, and equal to those of SVC."""
        data = load("ditches")
        ours = KernelSVM(1.0, "rbf", tol=1e-7).fit(data.X, data.y)
        theirs = SVC(C=1.0, tol=1e-7).fit(data.X, data.y)
        order = np.argsort(theirs.support_)
        np.testing.assert_array_equal(ours.support_, theirs.support_[order])
        np.testing.assert_allclose(ours.beta_, theirs.dual_coef_[0][order], atol=1e-4)

    def test_repeated_samples_share_their_multiplier_as_they_like(self) -> None:
        """With every sample twice the two programs may divide a multiplier in different ways. The sum over the copies
        and f are the same."""
        data = load("ditches")
        X, y = np.vstack([data.X, data.X]), np.append(data.y, data.y)
        n = len(data.y)
        ours = KernelSVM(0.5, "rbf", tol=1e-7).fit(X, y)
        theirs = SVC(C=0.5, gamma=ours.kernel_.gamma, tol=1e-7).fit(X, y)
        sums = []
        for support, beta in (
            (ours.support_, ours.beta_),
            (theirs.support_, theirs.dual_coef_[0]),
        ):
            whole = np.zeros(2 * n)
            whole[support] = beta
            sums.append(whole[:n] + whole[n:])
        np.testing.assert_allclose(*sums, atol=1e-4)
        np.testing.assert_allclose(
            ours.decision_function(data.X), theirs.decision_function(data.X), atol=1e-4
        )

    def test_gamma_scale_means_the_same(self) -> None:
        """With gamma="scale" both programs give the same f, so it is the same number."""
        data = parts(load("breast-cancer"))
        by_name = SVC(tol=1e-8).fit(data.X, data.y)
        by_number = SVC(tol=1e-8, gamma=scale_gamma(data.X)).fit(data.X, data.y)
        np.testing.assert_allclose(
            by_name.decision_function(data.X_new),
            by_number.decision_function(data.X_new),
            atol=1e-9,
        )


class WhichProblem(unittest.TestCase):
    def test_each_linear_model_is_the_best_of_its_own_problem(self) -> None:
        """Five lines, and three problems valued at each. The hinge with a free intercept is won by LinearSVM and SVC, the
        penalised intercept by LinearSVM(intercept="penalised") and LinearSVC(loss="hinge"), and the squared hinge by
        LinearSVC() alone. Winning is being within 0.1% of the least; everybody else is at least 2% above it."""
        lines = linear_models(parts(load("windy")), 1.0)
        table = np.array([line.values for line in lines])
        ratio = table / table.min(axis=0)
        winners = [np.flatnonzero(column < 1.001).tolist() for column in ratio.T]
        self.assertEqual(winners, [[0, 1], [2, 3], [4]])
        self.assertGreater(ratio[ratio >= 1.001].min(), 1.02)


if __name__ == "__main__":
    unittest.main()
