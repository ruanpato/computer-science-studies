"""The objective: gradients against finite differences, a worked example, and what the model converges to."""

import sys
import unittest
from math import exp, log
from pathlib import Path

import numpy as np
from sklearn.metrics import log_loss

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wordvec import gradient_check
from wordvec.model import descend, gradients, losses
from wordvec.training import Training, step


class GradientTest(unittest.TestCase):
    def test_every_entry_of_both_matrices_agrees_with_finite_differences(self):
        for model in ("skipgram", "cbow"):
            for seed in range(5):
                for found in gradient_check.check(model, seed):
                    with self.subTest(model=model, seed=seed, matrix=found.matrix):
                        self.assertGreater(found.largest, 0.1)
                        self.assertLess(found.difference, 1e-8)

    def test_a_row_that_appears_twice_receives_both_gradients(self):
        rng = np.random.default_rng(2)
        rows = rng.integers(6, size=40)
        gradient = rng.normal(size=(40, 3))
        mine, reference = np.ones((6, 3)), np.ones((6, 3))
        descend(mine, rows, gradient, 0.1)
        np.subtract.at(reference, rows, 0.1 * gradient)
        np.testing.assert_allclose(mine, reference, atol=1e-12)


class LossTest(unittest.TestCase):
    def test_the_loss_is_the_one_of_k_plus_one_logistic_regressions(self):
        rng = np.random.default_rng(3)
        h, u = rng.normal(size=(8, 5)), rng.normal(size=(8, 4, 5))
        labels = np.zeros((8, 4))
        labels[:, 0] = 1
        probability = 1 / (1 + np.exp(-np.einsum("ed,ekd->ek", h, u)))
        for example in range(8):
            reference = log_loss(
                labels[example], probability[example], normalize=False, labels=[0, 1]
            )
            self.assertAlmostEqual(float(losses(h, u)[example]), reference, places=9)

    def test_large_scores_do_not_overflow(self):
        h, u = np.array([[1000.0]]), np.array([[[-1.0], [1.0]]])
        with np.errstate(over="raise"):
            self.assertEqual(float(losses(h, u)[0]), 2000.0)

    def test_gradients_of_one_pair_by_hand(self):
        # h = (1, 0), the word to predict has u = (ln 3, 0) and the negative word (0, 1): the scores are ln 3 and 0.
        h, u = np.array([[1.0, 0.0]]), np.array([[[log(3), 0.0], [0.0, 1.0]]])
        self.assertAlmostEqual(float(losses(h, u)[0]), log(4 / 3) + log(2))
        by_h, by_u = gradients(h, u)
        np.testing.assert_allclose(by_h, [[-0.25 * log(3), 0.5]])
        np.testing.assert_allclose(by_u, [[[-0.25, 0.0], [0.5, 0.0]]])


class OptimumTest(unittest.TestCase):
    def test_the_products_of_the_vectors_converge_to_the_shifted_mutual_information(
        self,
    ):
        """With as many dimensions as words, u_o . v_c tends to ln P(c, o) / (P(c) Q(o)) - ln k, the mutual information of
        the pair shifted by ln k. The pairs are drawn from a known table, so that nothing is estimated."""
        words, k = 5, 2
        rng = np.random.default_rng(4)
        joint = rng.uniform(0.5, 3.0, size=(words, words))
        joint = (joint + joint.T) / (2 * joint.sum())
        noise = np.full(words, 1 / words)
        state = Training(
            rng.normal(scale=0.1, size=(words, words)), np.zeros((words, words))
        )
        steps = 6000
        for number in range(steps):
            pairs = rng.choice(words**2, size=500, p=joint.ravel())
            negatives = rng.choice(words, size=(500, k), p=noise)
            targets = np.column_stack([pairs % words, negatives])
            step(state, pairs // words, targets, 0.005 * (1 - number / steps) + 1e-5)
        expected = np.log(joint / (joint.sum(axis=1, keepdims=True) * noise)) - log(k)
        difference = np.abs(state.input @ state.output.T - expected).max()
        self.assertGreater(np.ptp(expected), 0.8)
        self.assertLess(difference, 0.1)
        self.assertAlmostEqual(
            float(exp(expected[0, 0]) * k * noise[0]), joint[0, 0] / joint[0].sum()
        )


if __name__ == "__main__":
    unittest.main()
