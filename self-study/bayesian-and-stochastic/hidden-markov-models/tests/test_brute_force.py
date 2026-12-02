"""The fast algorithms against the enumeration of every path, on models and sequences drawn at random."""

import unittest

import numpy as np

from hmm.brute_force import enumerate_paths
from hmm.decoding import viterbi
from hmm.inference import (
    backward_log,
    backward_scaled,
    forward_log,
    forward_scaled,
    log_sum,
    posteriors,
)
from hmm.model import random_model, safe_log


def cases(count: int, zeros: bool):
    """Random tables of 1 to 4 states and 1 to 6 positions; some with impossible transitions or an ending."""
    rng = np.random.default_rng(116)
    for index in range(count):
        n, m, length = rng.integers(1, 5), rng.integers(1, 5), rng.integers(1, 7)
        model = random_model(
            [f"s{i}" for i in range(n)], [f"o{k}" for k in range(m)], rng
        )
        transition = model.transition.copy()
        if zeros and n > 1:
            transition[rng.random((n, n)) < 0.3] = 0
        final = rng.random(n) if index % 2 else None
        likelihoods = model.likelihoods(rng.integers(0, m, length))
        yield model.initial, transition, likelihoods, final


class AgainstEveryPath(unittest.TestCase):
    def test_forward_backward_and_viterbi_agree_with_the_enumeration(self) -> None:
        """200 random models: the likelihood, the posteriors, the expected transitions and the best path."""
        possible = 0
        for initial, transition, b, final in cases(200, zeros=True):
            reference = enumerate_paths(initial, transition, b, final)
            logs = [safe_log(x) for x in (initial, transition, b)]
            log_final = None if final is None else safe_log(final)
            log_beta = backward_log(*logs[1:], log_final)
            best = viterbi(*logs, log_final)
            for log_p in (
                forward_scaled(initial, transition, b, final).log_likelihood,
                forward_log(*logs, log_final)[1],
                log_sum(logs[0] + logs[2][0] + log_beta[0]),
            ):
                np.testing.assert_allclose(
                    np.exp(log_p), reference.likelihood, rtol=1e-10
                )
            np.testing.assert_allclose(
                np.exp(best.log_probability), reference.best_probability, rtol=1e-10
            )
            if reference.likelihood == 0:
                with self.assertRaisesRegex(ValueError, "probability zero"):
                    posteriors(initial, transition, b, final)
                continue
            possible += 1
            np.testing.assert_array_equal(best.path, reference.best_path)
            result = posteriors(initial, transition, b, final)
            np.testing.assert_allclose(result.gamma, reference.gamma, atol=1e-10)
            np.testing.assert_allclose(result.xi, reference.xi, atol=1e-10)
        self.assertGreater(possible, 150)

    def test_the_scaled_and_the_logarithmic_tables_are_the_same(self) -> None:
        """Alpha and beta with scaling, multiplied back by the scales, are alpha and beta."""
        for initial, transition, b, _ in cases(30, zeros=False):
            alpha, scales, _ = forward_scaled(initial, transition, b)
            beta = backward_scaled(transition, b, scales)
            before = np.cumprod(scales)[:, None]
            after = before[-1] / before
            logs = [safe_log(x) for x in (initial, transition, b)]
            np.testing.assert_allclose(alpha * before, np.exp(forward_log(*logs)[0]))
            np.testing.assert_allclose(beta * after, np.exp(backward_log(*logs[1:])))

    def test_too_many_paths_are_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, r"4\^20 paths are too many"):
            enumerate_paths(np.ones(4) / 4, np.ones((4, 4)) / 4, np.ones((20, 4)))


class LongSequences(unittest.TestCase):
    def test_a_probability_below_the_smallest_double_has_a_logarithm(self) -> None:
        """5,000 symbols: P(o) is zero as a double, and both forms give the same logarithm."""
        rng = np.random.default_rng(5)
        model = random_model("abc", "xyz", rng)
        _, observations = model.sample(5000, rng)
        b = model.likelihoods(observations)
        logs = [safe_log(x) for x in (model.initial, model.transition, b)]
        scaled = forward_scaled(model.initial, model.transition, b).log_likelihood
        log_p = forward_log(*logs)[1]
        self.assertEqual(np.exp(log_p), 0.0)
        self.assertAlmostEqual(scaled / log_p, 1, places=12)
        gamma = posteriors(model.initial, model.transition, b).gamma
        np.testing.assert_allclose(gamma.sum(axis=1), 1)
        self.assertLess(viterbi(*logs).log_probability, log_p)


if __name__ == "__main__":
    unittest.main()
