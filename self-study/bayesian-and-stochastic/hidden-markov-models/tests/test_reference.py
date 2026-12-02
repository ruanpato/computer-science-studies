"""The comparison with the hidden Markov models of NLTK, nltk.tag.hmm, on the same tables and sequences.

NLTK works in base 2, in plain Python, and its Baum-Welch does not update the initial probabilities; the
comparison turns that off here too.
"""

import contextlib
import io
import math
import unittest

import numpy as np

try:
    from nltk.probability import DictionaryConditionalProbDist, DictionaryProbDist
    from nltk.tag.hmm import HiddenMarkovModelTagger, HiddenMarkovModelTrainer
except ImportError:
    raise unittest.SkipTest(
        "NLTK is not installed; the container image has it"
    ) from None

from hmm.decoding import decode
from hmm.inference import backward_log, forward_log, log_likelihood
from hmm.learning import baum_welch
from hmm.model import Model, load_model, model_names, random_model, safe_log


def distribution(names: tuple[str, ...], row: np.ndarray) -> DictionaryProbDist:
    return DictionaryProbDist(dict(zip(names, map(float, row), strict=True)))


def in_nltk(model: Model) -> HiddenMarkovModelTagger:
    def rows(
        table: np.ndarray, names: tuple[str, ...]
    ) -> DictionaryConditionalProbDist:
        return DictionaryConditionalProbDist(
            {
                state: distribution(names, row)
                for state, row in zip(model.states, table, strict=True)
            }
        )

    return HiddenMarkovModelTagger(
        model.symbols,
        model.states,
        rows(model.transition, model.states),
        rows(model.emission, model.symbols),
        distribution(model.states, model.initial),
    )


def unlabelled(model: Model, observations: np.ndarray) -> list[tuple[str, None]]:
    return [(model.symbols[k], None) for k in observations]


def cases():
    rng = np.random.default_rng(2026)
    for name in model_names():
        model = load_model(name)
        yield model, model.sample(40, rng)[1]
    for n, m in ((2, 3), (3, 2), (4, 5), (5, 4)):
        model = random_model(
            [f"s{i}" for i in range(n)], [f"o{k}" for k in range(m)], rng
        )
        yield model, model.sample(40, rng)[1]


class AgainstNltk(unittest.TestCase):
    def test_forward_backward_and_the_likelihood_are_the_same(self) -> None:
        """Seven models, 40 symbols each: ln alpha, ln beta and ln P(o) agree to 1e-9."""
        for model, observations in cases():
            reference, sequence = in_nltk(model), unlabelled(model, observations)
            b = model.likelihoods(observations)
            logs = [safe_log(x) for x in (model.initial, model.transition, b)]
            alpha = reference._forward_probability(sequence) * math.log(2)
            beta = reference._backward_probability(sequence) * math.log(2)
            mine, log_p = forward_log(*logs)
            possible = np.isfinite(mine)  # NLTK writes log 0 as -1e300
            np.testing.assert_allclose(mine[possible], alpha[possible], atol=1e-9)
            np.testing.assert_allclose(backward_log(*logs[1:]), beta, atol=1e-9)
            self.assertAlmostEqual(
                log_p, reference.log_probability(sequence) * math.log(2), places=9
            )

    def test_the_viterbi_path_is_the_same(self) -> None:
        for model, observations in cases():
            symbols = [model.symbols[k] for k in observations]
            path = [model.states[i] for i in decode(model, observations).path]
            self.assertEqual(path, in_nltk(model).best_path_simple(symbols))

    def test_ten_iterations_of_baum_welch_give_the_same_tables(self) -> None:
        """Three sequences, the initial probabilities kept: every learned probability agrees to 1e-8."""
        rng = np.random.default_rng(10)
        model = random_model(["s0", "s1", "s2"], ["a", "b", "c", "d"], rng)
        sequences = [rng.integers(0, 4, length) for length in (30, 17, 25)]
        mine = baum_welch(model, sequences, 10, -np.inf, update_initial=False)
        trainer = HiddenMarkovModelTrainer(list(model.states), list(model.symbols))
        with contextlib.redirect_stdout(io.StringIO()):
            learned = trainer.train_unsupervised(
                [unlabelled(model, sequence) for sequence in sequences],
                model=in_nltk(model),
                max_iterations=10,
                convergence_logprob=0,
            )
        for i, state in enumerate(model.states):
            transition = [learned._transitions[state].prob(s) for s in model.states]
            emission = [learned._outputs[state].prob(s) for s in model.symbols]
            np.testing.assert_allclose(mine.model.transition[i], transition, atol=1e-8)
            np.testing.assert_allclose(mine.model.emission[i], emission, atol=1e-8)
        total = sum(log_likelihood(mine.model, sequence) for sequence in sequences)
        self.assertAlmostEqual(total, mine.history[-1], places=9)


if __name__ == "__main__":
    unittest.main()
