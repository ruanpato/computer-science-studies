"""Every number of the worked examples of the concept note self-study/notes/hidden-markov-models.md."""

import unittest

import numpy as np

from hmm.brute_force import enumerate_paths
from hmm.decoding import decode, path_log_probability, posterior_decoding
from hmm.inference import backward_log, forward_log, forward_scaled, posteriors
from hmm.learning import baum_welch
from hmm.model import load_model, safe_log

WEATHER = load_model("weather")
SEEN = WEATHER.encode(["nap", "box", "splash"])
LIKELIHOODS = WEATHER.likelihoods(SEEN)
LOGS = [safe_log(x) for x in (WEATHER.initial, WEATHER.transition, LIKELIHOODS)]


class Weather(unittest.TestCase):
    def test_the_forward_table(self) -> None:
        log_alpha, log_p = forward_log(*LOGS)
        table = [[0.35, 0.05], [0.06, 0.04], [0.0064, 0.018]]
        np.testing.assert_allclose(np.exp(log_alpha), table)
        self.assertAlmostEqual(np.exp(log_p), 0.0244)

    def test_the_backward_table(self) -> None:
        table = [[0.056, 0.096], [0.18, 0.34], [1, 1]]
        np.testing.assert_allclose(np.exp(backward_log(*LOGS[1:])), table)

    def test_the_scales(self) -> None:
        """The scales 0.4, 0.25 and 0.244 multiply to the likelihood 0.0244."""
        scales = forward_scaled(WEATHER.initial, WEATHER.transition, LIKELIHOODS).scales
        np.testing.assert_allclose(scales, [0.4, 0.25, 0.244])
        self.assertAlmostEqual(scales.prod(), 0.0244)

    def test_the_posteriors(self) -> None:
        gamma = posteriors(WEATHER.initial, WEATHER.transition, LIKELIHOODS).gamma
        np.testing.assert_allclose(gamma[:, 0] * 0.0244, [0.0196, 0.0108, 0.0064])
        np.testing.assert_allclose(gamma[:, 0].round(4), [0.8033, 0.4426, 0.2623])

    def test_the_viterbi_table(self) -> None:
        best = decode(WEATHER, SEEN)
        table = [[0.35, 0.05], [0.056, 0.028], [0.00448, 0.0084]]
        np.testing.assert_allclose(np.exp(best.log_delta), table)
        np.testing.assert_array_equal(best.previous, [[-1, -1], [0, 0], [0, 1]])
        self.assertEqual([WEATHER.states[i][0] for i in best.path], ["s", "r", "r"])

    def test_the_table_of_the_eight_paths(self) -> None:
        paths = {
            (0, 0, 0): 0.00448,
            (0, 0, 1): 0.0056,
            (0, 1, 0): 0.00112,
            (0, 1, 1): 0.0084,
            (1, 0, 0): 0.00032,
            (1, 0, 1): 0.0004,
            (1, 1, 0): 0.00048,
            (1, 1, 1): 0.0036,
        }
        for path, value in paths.items():
            log_p = path_log_probability(WEATHER, SEEN, np.array(path))
            self.assertAlmostEqual(np.exp(log_p), value, places=12)
        self.assertAlmostEqual(sum(paths.values()), 0.0244)

    def test_one_step_of_baum_welch(self) -> None:
        """The expected transitions, the new tables and the likelihood before and after the step."""
        xi = posteriors(WEATHER.initial, WEATHER.transition, LIKELIHOODS).xi
        np.testing.assert_allclose(
            xi * 0.0244, [[0.01488, 0.01552], [0.00232, 0.01608]], atol=1e-12
        )
        fit = baum_welch(WEATHER, [SEEN], max_iterations=1)
        self.assertAlmostEqual(np.exp(fit.history[0]), 0.0244)
        np.testing.assert_allclose(
            fit.model.transition.round(4), [[0.4895, 0.5105], [0.1261, 0.8739]]
        )
        np.testing.assert_allclose(fit.model.initial.round(4), [0.8033, 0.1967])
        np.testing.assert_allclose(
            fit.model.emission.round(4),
            [[0.5326, 0.2935, 0.1739], [0.1319, 0.3736, 0.4945]],
        )
        self.assertAlmostEqual(np.exp(fit.history[1]), 0.0620, places=4)

    def test_one_short_sequence_is_learned_by_heart(self) -> None:
        """On three symbols the likelihood climbs to 1/4, with a sunny day that always means a nap."""
        fit = baum_welch(WEATHER, [SEEN], tolerance=1e-12)
        self.assertAlmostEqual(np.exp(fit.history[-1]), 0.25, places=8)
        np.testing.assert_allclose(
            fit.model.emission, [[1, 0, 0], [0, 0.5, 0.5]], atol=1e-6
        )


class Coffee(unittest.TestCase):
    def test_posterior_decoding_gives_a_path_the_machine_cannot_follow(self) -> None:
        """Silence, silence, beep, beep: cold, cold, ready, ready has the best states and probability zero."""
        coffee = load_model("coffee")
        heard = coffee.encode(["silence", "silence", "beep", "beep"])
        choice, gamma = posterior_decoding(coffee, heard)
        self.assertEqual(list(choice), [0, 0, 2, 2])
        np.testing.assert_allclose(gamma[1].round(4), [0.4952, 0.4143, 0.0905])
        self.assertEqual(path_log_probability(coffee, heard, choice), -np.inf)
        best = decode(coffee, heard)
        self.assertEqual(list(best.path), [0, 1, 2, 2])
        self.assertAlmostEqual(np.exp(best.log_probability), 0.0028672)
        reference = enumerate_paths(
            coffee.initial, coffee.transition, coffee.likelihoods(heard)
        )
        self.assertEqual(list(reference.best_path), [0, 1, 2, 2])


if __name__ == "__main__":
    unittest.main()
