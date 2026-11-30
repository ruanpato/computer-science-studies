"""Logistic regression: the gradient against finite differences, and properties of the fitted model."""

import unittest

import numpy as np
from scipy import sparse

from classifiers.gradient_check import check_binary, check_softmax
from classifiers.logistic import (
    LogisticRegression,
    binary_loss_and_gradient,
    descend,
    largest_gram_eigenvalue,
    sigmoid,
    softmax,
    softmax_loss_and_gradient,
)


def blobs(n: int, k: int, d: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    y = rng.integers(0, k, n)
    centres = rng.normal(0.0, 2.0, (k, d))
    return centres[y] + rng.standard_normal((n, d)), y


class Gradient(unittest.TestCase):
    def test_sigmoid_gradient_matches_finite_differences(self) -> None:
        for seed in range(5):
            self.assertLess(check_binary(seed), 1e-6)

    def test_softmax_gradient_matches_finite_differences(self) -> None:
        for seed in range(5):
            self.assertLess(check_softmax(seed, k=4), 1e-6)

    def test_gradients_without_a_penalty_match_too(self) -> None:
        self.assertLess(check_binary(9, C=None), 1e-6)
        self.assertLess(check_softmax(9, C=None), 1e-6)

    def test_the_loss_at_zero_is_log_2(self) -> None:
        X, y = blobs(30, 2, 3, 1)
        loss, _, _ = binary_loss_and_gradient(np.zeros(3), 0.0, X, y.astype(float))
        self.assertAlmostEqual(loss, np.log(2))


class Functions(unittest.TestCase):
    def test_sigmoid_and_softmax_do_not_overflow(self) -> None:
        np.testing.assert_allclose(
            sigmoid(np.array([-1000.0, 0.0, 1000.0])), [0.0, 0.5, 1.0]
        )
        p = softmax(np.array([[1000.0, 0.0, -1000.0]]))
        np.testing.assert_allclose(p, [[1.0, 0.0, 0.0]])

    def test_largest_gram_eigenvalue_against_numpy(self) -> None:
        X, _ = blobs(50, 2, 4, 2)
        A = np.column_stack([X, np.ones(50)])
        expected = np.linalg.eigvalsh(A.T @ A / 50).max()
        self.assertAlmostEqual(
            largest_gram_eigenvalue(X, iterations=500), expected, places=8
        )


class Fitting(unittest.TestCase):
    def test_plain_descent_never_raises_the_loss_with_step_one_over_l(self) -> None:
        X, y = blobs(120, 2, 3, 3)
        model = LogisticRegression(method="plain", max_iter=300).fit(X, y)
        self.assertTrue(np.all(np.diff(model.loss_history_) <= 1e-12))

    def test_plain_and_nesterov_reach_the_same_minimum(self) -> None:
        X, y = blobs(120, 3, 3, 4)
        plain = LogisticRegression(method="plain", max_iter=200000, tol=1e-8).fit(X, y)
        fast = LogisticRegression(tol=1e-8).fit(X, y)
        self.assertTrue(plain.converged_ and fast.converged_)
        self.assertLess(fast.n_iter_, plain.n_iter_)
        np.testing.assert_allclose(plain.coef_, fast.coef_, atol=1e-5)

    def test_softmax_of_two_classes_is_the_sigmoid_with_twice_the_c(self) -> None:
        # With W = (w0, w1), only w1 - w0 matters, and the penalty is smallest at w0 = -w1:
        # ||w0||^2 + ||w1||^2 = ||w1 - w0||^2 / 2, so the softmax penalty is that of the sigmoid with 2 C.
        X, y = blobs(150, 2, 3, 5)
        Y = np.eye(2)[y]

        d = X.shape[1]

        def objective(p: np.ndarray):
            loss, gW, gb = softmax_loss_and_gradient(p[:d], p[d], X, Y, 1.0)
            return loss, np.vstack([gW, gb])

        step = 1.0 / (0.5 * largest_gram_eigenvalue(X) + 1.0 / len(y))
        params, *_ = descend(
            objective, np.zeros((d + 1, 2)), step, "nesterov", 20000, 1e-11
        )
        binary = LogisticRegression(C=2.0, tol=1e-11).fit(X, y)
        np.testing.assert_allclose(
            params[:d, 1] - params[:d, 0], binary.coef_[0], atol=1e-7
        )

    def test_labels_come_back_as_they_were_given(self) -> None:
        X, y = blobs(60, 3, 2, 6)
        names = np.array(["moonplum", "grumbleberry", "fizzpear"])[y]
        model = LogisticRegression().fit(X, names)
        self.assertEqual(set(model.predict(X)), set(names))
        np.testing.assert_array_equal(model.classes_, sorted(set(names)))

    def test_sparse_input_gives_the_dense_answer(self) -> None:
        X, y = blobs(80, 3, 5, 7)
        X[X < 0.5] = 0.0
        dense = LogisticRegression().fit(X, y)
        sparse_model = LogisticRegression().fit(sparse.csr_matrix(X), y)
        np.testing.assert_allclose(sparse_model.coef_, dense.coef_, atol=1e-9)
        np.testing.assert_allclose(
            sparse_model.predict_proba(sparse.csr_matrix(X)),
            dense.predict_proba(X),
            atol=1e-9,
        )

    def test_one_class_or_an_unknown_method_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            LogisticRegression().fit(np.ones((3, 1)), [1, 1, 1])
        with self.assertRaises(ValueError):
            LogisticRegression(method="newton").fit(np.eye(2), [0, 1])

    def test_a_stronger_penalty_shrinks_the_weights(self) -> None:
        X, y = blobs(100, 2, 3, 8)
        norms = [
            np.linalg.norm(LogisticRegression(C=C).fit(X, y).coef_)
            for C in (0.01, 0.1, 1.0)
        ]
        self.assertTrue(norms[0] < norms[1] < norms[2])


if __name__ == "__main__":
    unittest.main()
