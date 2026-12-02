"""The sampler: its counts, the same topics from the same seed, and known topics found again."""

import math
import os
import subprocess
import sys
import unittest

import numpy as np
from scipy import sparse
from scipy.optimize import linear_sum_assignment

from newstopics import gibbs
from newstopics.others import variational_lda
from newstopics.paths import WORK
from newstopics.synthetic import bars

QUICK = {"sweeps": 60, "burn_in": 40, "lag": 10}


def worst_distance(found: np.ndarray, known: np.ndarray) -> float:
    """The largest total variation between a known topic and the one matched with it."""
    cost = np.abs(known[:, None, :] - found[None, :, :]).sum(axis=2) / 2
    rows, columns = linear_sum_assignment(cost)
    return float(cost[rows, columns].max())


class Sampler(unittest.TestCase):
    COUNTS = np.random.default_rng(1).poisson(0.8, size=(30, 12))

    def state(self, topics: int = 3):
        documents, words = gibbs.tokens_of(sparse.csr_array(self.COUNTS))
        z = np.random.default_rng(2).integers(topics, size=len(words), dtype=np.int32)
        document_topic = np.zeros((30, topics), dtype=np.int32)
        word_topic = np.zeros((12, topics), dtype=np.int32)
        np.add.at(document_topic, (documents, z), 1)
        np.add.at(word_topic, (words, z), 1)
        return (
            documents,
            words,
            z,
            document_topic,
            word_topic,
            word_topic.sum(0, np.int32),
        )

    def test_a_sweep_keeps_the_counts_of_documents_and_words(self) -> None:
        documents, words, z, by_document, by_word, totals = self.state()
        uniforms = np.random.default_rng(3).random(len(z))
        gibbs.sweep(
            documents, words, z, by_document, by_word, totals, 0.5, 0.1, uniforms
        )
        np.testing.assert_array_equal(by_document.sum(axis=1), self.COUNTS.sum(axis=1))
        np.testing.assert_array_equal(by_word.sum(axis=1), self.COUNTS.sum(axis=0))
        again = np.zeros_like(by_word)
        np.add.at(again, (words, z), 1)
        np.testing.assert_array_equal(again, by_word)
        np.testing.assert_array_equal(again.sum(axis=0), totals)

    def test_the_compiled_sweep_is_the_python_one(self) -> None:
        uniforms = np.random.default_rng(3).random(len(self.state()[2]))
        compiled, plain = self.state(), self.state()
        gibbs.sweep(*compiled, 0.5, 0.1, uniforms)
        gibbs.sweep.py_func(*plain, 0.5, 0.1, uniforms)
        for a, b in zip(compiled, plain, strict=True):
            np.testing.assert_array_equal(a, b)

    def test_one_token_is_drawn_with_the_probabilities_of_the_formula(self) -> None:
        # The token is word 0 of document 0. Without it: n_dk = 2, 1; n_kw = 3, 0; n_k = 5, 3; V = 2.
        alpha, beta = 0.5, 0.1
        weights = [(2 + alpha) * (3 + beta) / 5.2, (1 + alpha) * (0 + beta) / 3.2]
        edge = weights[0] / sum(weights)
        for uniform, expected in ((edge - 1e-9, 0), (edge + 1e-9, 1)):
            z = np.array([1], dtype=np.int32)
            by_document = np.array([[2, 2]], dtype=np.int32)
            by_word = np.array([[3, 1], [2, 3]], dtype=np.int32)
            totals = np.array([5, 4], dtype=np.int32)
            zero = np.zeros(1, dtype=np.int32)
            gibbs.sweep(
                zero,
                zero,
                z,
                by_document,
                by_word,
                totals,
                alpha,
                beta,
                np.array([uniform]),
            )
            self.assertEqual(z[0], expected)

    def test_the_joint_probability_by_hand(self) -> None:
        # One document with one token: its topic is one of K and its word one of V, all alike.
        value = gibbs.log_joint(
            np.array([[1, 0]]),
            np.array([[1, 0], [0, 0], [0, 0]]),
            np.array([1, 0]),
            0.5,
            0.1,
        )
        self.assertAlmostEqual(value, math.log(1 / 2) + math.log(1 / 3))

    def test_every_row_is_a_distribution(self) -> None:
        result = gibbs.fit(sparse.csr_array(self.COUNTS), gibbs.Settings(4, 9, **QUICK))
        np.testing.assert_allclose(result.topic_word.sum(axis=1), 1)
        np.testing.assert_allclose(result.document_topic.sum(axis=1), 1)
        self.assertAlmostEqual(result.topic_tokens.sum(), self.COUNTS.sum())

    def test_settings_that_cannot_run_are_refused(self) -> None:
        for wrong in (
            {"topics": 1},
            {"sweeps": 10, "burn_in": 10},
            {"sweeps": 10, "burn_in": 5, "lag": 6},
            {"beta": 0.0},
        ):
            with self.assertRaises(ValueError):
                gibbs.Settings(**{"topics": 3, "seed": 1, **wrong})


class SameSeed(unittest.TestCase):
    """The same seed gives the same topics, and neither the process nor its threads change them."""

    SCRIPT = (
        "import hashlib; from scipy import sparse; from newstopics import gibbs; "
        "from newstopics.others import nmf, variational_lda; from newstopics.synthetic import bars; "
        "m = sparse.csr_array(bars(documents=60)[1]); "
        "r = gibbs.fit(m, gibbs.Settings(10, 7, sweeps=40, burn_in=20, lag=10)); "
        "parts = [r.topic_word, r.document_topic, *nmf(m, 10, 7), *variational_lda(m, 10, 7, 0.5, 0.01)]; "
        "print([hashlib.sha256(p.tobytes()).hexdigest() for p in parts])"
    )

    def output(self, threads: int) -> str:
        names = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMBA_NUM_THREADS")
        return subprocess.run(
            [sys.executable, "-c", self.SCRIPT],
            env={**os.environ, **dict.fromkeys(names, str(threads))},
            cwd=WORK,
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def test_one_thread_and_four_give_the_same_bytes(self) -> None:
        self.assertEqual(self.output(1), self.output(4))

    def test_another_seed_gives_another_chain(self) -> None:
        matrix = sparse.csr_array(bars(documents=60)[1])
        one, two, other = (
            gibbs.fit(matrix, gibbs.Settings(10, seed, **QUICK)).topic_word
            for seed in (7, 7, 8)
        )
        np.testing.assert_array_equal(one, two)
        self.assertFalse(np.array_equal(one, other))


class Bars(unittest.TestCase):
    """Documents drawn from ten known topics, the rows and the columns of a square, give them back."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.known, counts = bars()
        cls.matrix = sparse.csr_array(counts)

    def test_the_sampler_finds_the_ten_bars(self) -> None:
        settings = gibbs.Settings(
            10, 102, alpha_sum=10, sweeps=400, burn_in=300, lag=10
        )
        result = gibbs.fit(self.matrix, settings)
        self.assertLess(worst_distance(result.topic_word, self.known), 0.1)
        self.assertGreater(result.log_joint[-1][1], result.log_joint[0][1])

    def test_so_does_the_variational_lda_of_scikit_learn(self) -> None:
        found, _ = variational_lda(self.matrix, 10, 3, 1.0, 0.01, iterations=200)
        self.assertLess(worst_distance(found, self.known), 0.1)


if __name__ == "__main__":
    unittest.main()
